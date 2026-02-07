import json
import asyncio
from typing import Any, Dict, List, Tuple

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.core.config import settings
from app.core import logger


class AgentsPipeline:
    """
    Orchestrates multi-agent analysis pipeline:
    1) Calls Topic, GeoLanguage, and ContextMood agents in parallel.
    2) For each topic, calls Emotion, Stance, Polarization, AffectiveDimensions, Competitive agents in parallel.
    3) Assembles analytics result and persists both source doc and analytics to MongoDB.
    """

    # Static HTTP caller with retries and timeouts
    @staticmethod
    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(httpx.RequestError),
        reraise=True,
    )
    async def call_agent(url: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Each call uses a short-lived client; for very high RPS consider reusing a client instance
        async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0)) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()

    def __init__(self, app, doc: Dict[str, Any]) -> None:
        # Runtime context
        self.app = app
        self.doc = doc

        # Extracted input
        self.doc_id: Any = doc.get("id")
        self.content: Any = doc.get("content")

        # Derived attributes
        self.texts: str | None = None  # JSON string of content
        self.base_url: str = settings.AGENTS_BASE_URL

        # Results placeholders
        self.topic_result: Dict[str, Any] | None = None
        self.geo_lang_result: Dict[str, Any] | None = None
        self.context_mood_result: Dict[str, Any] | None = None

        # Collections (Motor)
        self.sources_col = getattr(self.app.state, "mongo_sources_col", None)
        self.analytics_col = getattr(self.app.state, "mongo_analytics_col", None)

    def validate_input(self) -> None:
        """Validate existence of content; raise exception if invalid"""
        if not self.content:
            logger.info(f"No texts found for {self.doc_id}")
            raise ValueError("No content found")
        # Pre-serialize content once for consistent downstream usage
        self.texts = json.dumps(self.content, indent=2, ensure_ascii=False)

    def build_first_step_payload(self) -> Dict[str, Any]:
        """Prepare payload shared across first-stage agents"""
        return {
            "id": self.doc_id,
            "content": self.texts,
        }

    async def call_first_stage_agents(self, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
        """Call Topic, GeoLanguage, ContextMood in parallel"""
        tasks = [
            self.call_agent(url=f"{self.base_url}{settings.TOPIC_AGENT}", payload=payload),
            self.call_agent(url=f"{self.base_url}{settings.GEO_LANGUAGE_AGENT}", payload=payload),
            self.call_agent(url=f"{self.base_url}{settings.CONTEXT_MOOD_AGENT}", payload=payload),
        ]
        topic_result, geo_lang_result, context_mood_result = await asyncio.gather(*tasks)
        logger.info(f"TopicAgent result: {topic_result}")
        logger.info(f"GeoLanguageAgent result: {geo_lang_result}")
        logger.info(f"ContextMoodAgent result: {context_mood_result}")
        return topic_result, geo_lang_result, context_mood_result

    async def _enrich_single_topic(self, topic: Dict[str, Any]) -> Dict[str, Any]:
        """Call second-stage agents for a single topic in parallel and merge results into topic"""
        second_step_data = {
            "topic_id": topic.get("topic_id"),
            "topic": topic,
            "content": self.texts,
        }
        tasks = [
            self.call_agent(url=f"{self.base_url}{settings.EMOTION_AGENT}", payload=second_step_data),
            self.call_agent(url=f"{self.base_url}{settings.STANCE_AGENT}", payload=second_step_data),
            self.call_agent(url=f"{self.base_url}{settings.POLARIZATION_AGENT}", payload=second_step_data),
            self.call_agent(url=f"{self.base_url}{settings.AFFECTIVE_DIMENSIONS_AGENT}", payload=second_step_data),
            self.call_agent(url=f"{self.base_url}{settings.COMPETITIVE_AGENT}", payload=second_step_data),
        ]
        (
            emotion_result,
            stance_result,
            polarization_result,
            affective_dimensions_result,
            competitive_result,
        ) = await asyncio.gather(*tasks)

        logger.info(f"EmotionAgent result: {emotion_result}")
        logger.info(f"StanceAgent result: {stance_result}")
        logger.info(f"PolarizationAgent result: {polarization_result}")
        logger.info(f"AffectiveDimensionsAgent result: {affective_dimensions_result}")
        logger.info(f"CompetitiveAgent result: {competitive_result}")

        # Merge all results into topic dict
        topic.update(emotion_result or {})
        topic.update(stance_result or {})
        topic.update(polarization_result or {})
        topic.update(affective_dimensions_result or {})
        topic.update(competitive_result or {})
        return topic

    async def enrich_topics(self, topic_result: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich each topic by calling second-stage agents in parallel per topic"""
        topics: List[Dict[str, Any]] = list(topic_result.get("topics") or [])
        if not topics:
            logger.info("No topics to enrich.")
            return topic_result

        # Process topics sequentially but each topic's agents in parallel (keeps memory bounded)
        enriched_topics: List[Dict[str, Any]] = []
        for topic in topics:
            try:
                enriched = await self._enrich_single_topic(topic)
                enriched_topics.append(enriched)
            except Exception as e:
                logger.error(f"Error enriching topic {topic.get('topic_id') or topic.get('topic')}: {e}")
                # Depending on policy, either skip topic or abort pipeline:
                # Here we abort the whole pipeline to keep consistency
                raise

        topic_result["topics"] = enriched_topics
        return topic_result

    def assemble_analytics(self) -> Dict[str, Any]:
        """Assemble final analytics document for storage"""
        analytics: Dict[str, Any] = {"id": self.doc_id}
        if self.topic_result:
            analytics.update(self.topic_result)
        if self.geo_lang_result:
            analytics.update(self.geo_lang_result)
        if self.context_mood_result:
            analytics.update(self.context_mood_result)
        return analytics

    async def persist(self, analytics_doc: Dict[str, Any]) -> None:
        """Persist original doc into sources and analytics document into analytics collection"""
        if not self.sources_col or not self.analytics_col:
            raise RuntimeError("MongoDB collections are not initialized in app.state")

        inserted_sources = await self.sources_col.insert_one(self.doc)
        logger.info(f"Inserted document into MongoDB (sources): _id={inserted_sources.inserted_id}")

        inserted_analytics = await self.analytics_col.insert_one(analytics_doc)
        logger.info(f"Inserted document into MongoDB (analytics): _id={inserted_analytics.inserted_id}")

    async def __call__(self) -> bool:
        """Orchestrate the full pipeline; return True if success, False otherwise"""
        try:
            self.validate_input()
            first_payload = self.build_first_step_payload()
            self.topic_result, self.geo_lang_result, self.context_mood_result = await self.call_first_stage_agents(first_payload)
            self.topic_result = await self.enrich_topics(self.topic_result or {})
            analytics_doc = self.assemble_analytics()
            await self.persist(analytics_doc)
            return True
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            return False
