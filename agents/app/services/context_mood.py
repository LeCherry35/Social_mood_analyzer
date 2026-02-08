from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent
from app.prompts import context_mood_prompt


class ContextMoodAgent(Agent):
    """Evaluates trust level and mood distribution."""

    async def __call__(self, payload: FirstStepPayload) -> Dict[str, Any]:
        return await self.frame_processing(payload, context_mood_prompt)
