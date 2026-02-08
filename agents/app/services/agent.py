import random
from typing import Any, Dict

from fastapi import Request

from app.core.dependencies import get_llm_client
from app.utils import llm_call, get_uuid
from app.schemas import FirstStepPayload, SecondStepPayload


class Agent:
    """Base agent with shared LLM client and llm_call utility."""

    def __init__(self, request: Request) -> None:
        self.llm_client = get_llm_client(request)
        self.llm_call = llm_call


class TopicAgent(Agent):
    """Identifies topics, targets, categories, keywords."""

    async def __call__(self, payload: FirstStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        # Accept both Pydantic model and plain dict for flexibility
        if isinstance(payload, dict):
            doc_id = payload.get("id") or get_uuid()
        else:
            doc_id = payload.id or get_uuid()

        topics = [
            {
                "topic_id": get_uuid(),
                "topic": "pricing_policy_change",
                "weight": 0.46,
                "target": "Apple company",
                "categories": ["Business & Economy", "Technology & Digital Life"],
                "keywords": ["keyword1", "keyword2"],
            },
            {
                "topic_id": get_uuid(),
                "topic": "loss_of_trust",
                "weight": 0.29,
                "target": "Apple management",
                "categories": ["Business & Economy"],
                "keywords": ["keyword3", "keyword4"],
            },
        ]
        return {"id": doc_id, "topics": topics, "dominant_topic": "pricing_policy_change"}


class GeoLanguageAgent(Agent):
    """Infers language and country distributions."""

    async def __call__(self, payload: FirstStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            doc_id = payload.get("id") or get_uuid()
        else:
            doc_id = payload.id or get_uuid()

        countries = {"US": 0.32, "unknown": 0.68}
        languages = {"en": 0.54, "de": 0.31, "uk": 0.15}
        return {"id": doc_id, "countries": countries, "languages": languages}


class ContextMoodAgent(Agent):
    """Evaluates trust level and mood distribution."""

    async def __call__(self, payload: FirstStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            doc_id = payload.get("id") or get_uuid()
        else:
            doc_id = payload.id or get_uuid()

        trust_level = round(random.uniform(0.4, 0.9), 2)
        return {"id": doc_id, "trust_level": trust_level, "mood": "neutral"}


class EmotionAgent(Agent):
    """Returns emotions for a given topic."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            topic = payload.get("topic") or "Apple management"
            target = payload.get("target") or "company_decision"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "Apple management"
            # 'target' may live inside topic dict
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "company_decision"
            topic_id = payload.topic_id or get_uuid()

        emotions = [
            {
                "emotion": "Anger",
                "intensity": 0.78,
                "cause": "change_of_company_policy",
                "description": "There is description the emotion and the reason in one sentence.",
            },
            {
                "emotion": "Disappointment",
                "intensity": 0.62,
                "cause": "change_of_company_policy",
                "description": "There is description the emotion and the reason in one sentence.",
            },
        ]
        return {"emotions": emotions, "topic_id": topic_id, "target": target, "topic": topic}


class StanceAgent(Agent):
    """Stance distribution for a given topic."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            topic = payload.get("topic") or "Apple management"
            target = payload.get("target") or "company_decision"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "Apple management"
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "company_decision"
            topic_id = payload.topic_id or get_uuid()

        return {"stance_distribution": "oppose", "topic_id": topic_id, "target": target, "topic": topic}


class PolarizationAgent(Agent):
    """Polarization degree, conflict intensity, and communication style."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            topic = payload.get("topic") or "Apple management"
            target = payload.get("target") or "company_decision"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "Apple management"
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "company_decision"
            topic_id = payload.topic_id or get_uuid()

        return {
            "polarization_degree": 0.09,
            "conflict_intensity": 0.0,
            "communication_style": {
                "aggressive": 0.0,
                "ironic": 0.0,
                "constructive": 0.19,
                "passive": 0.18,
                "positive": 0.63,
            },
            "bipolar_structure": False,
            "topic_id": topic_id,
            "target": target,
            "topic": topic,
        }


class AffectiveDimensionsAgent(Agent):
    """Valence–Arousal–Dominance values."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            topic = payload.get("topic") or "pricing_policy_change"
            target = payload.get("target") or "Apple company"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "pricing_policy_change"
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "Apple company"
            topic_id = payload.topic_id or get_uuid()

        vad = {
            "valence": round(random.uniform(0.3, 0.8), 2),
            "arousal": round(random.uniform(0.2, 0.7), 2),
            "dominance": round(random.uniform(0.3, 0.7), 2),
        }
        return {"vad": vad, "topic_id": topic_id, "topic": topic, "target": target}


class CompetitiveAgent(Agent):
    """Competitor mentions, comparisons, switching intent and reasons."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        if isinstance(payload, dict):
            topic = payload.get("topic") or "pricing_policy_change"
            target = payload.get("target") or "Apple company"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "pricing_policy_change"
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "Apple company"
            topic_id = payload.topic_id or get_uuid()

        competitor_mentions = [
            {"name": "Google", "share": 0.18, "sentiment": "positive"},
            {"name": "Microsoft", "share": 0.11, "sentiment": "neutral"},
        ]
        comparisons = [
            {"aspect": "price", "direction": "competitor_better", "weight": 0.42},
            {"aspect": "support", "direction": "we_better", "weight": 0.21},
        ]
        switching_intent = round(random.uniform(0.1, 0.4), 2)
        churn_reasons = ["high_price", "slow_support"]
        competitive_disadvantage_detected = True

        return {
            "competitor_mentions": competitor_mentions,
            "comparisons": comparisons,
            "switching_intent": switching_intent,
            "churn_reasons": churn_reasons,
            "competitive_disadvantage_detected": competitive_disadvantage_detected,
            "topic_id": topic_id,
            "topic": topic,
            "target": target,
        }
