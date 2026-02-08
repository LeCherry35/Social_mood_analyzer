from uuid import uuid4
from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent
from app.prompts import topic_prompt


class TopicAgent(Agent):
    """Identifies topics, targets, categories, keywords."""

    async def __call__(self, payload: FirstStepPayload) -> Dict[str, Any]:
        result = await self.frame_processing(payload, topic_prompt)
        for topic in result["topics"]:
            topic["topic_id"] = uuid4()
        return result
