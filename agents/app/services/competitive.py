from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent
from app.prompts import competitive_prompt


class CompetitiveAgent(Agent):
    """Competitor mentions, comparisons, switching intent and reasons."""

    async def __call__(self, payload: SecondStepPayload) -> Dict[str, Any]:
        return await self.topic_processing(payload, competitive_prompt)
