from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent
from app.prompts.emotion import emotion_prompt


class EmotionAgent(Agent):
    """Returns emotions for a given topic."""

    async def __call__(self, payload: SecondStepPayload) -> Dict[str, Any]:
        return await self.topic_processing(payload, emotion_prompt)
