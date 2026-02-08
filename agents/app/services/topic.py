from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent
from app.prompts import topic_prompt


class TopicAgent(Agent):
    """Identifies topics, targets, categories, keywords."""

    async def __call__(self, payload: FirstStepPayload) -> Dict[str, Any]:
        return await self.frame_processing(payload, topic_prompt)
