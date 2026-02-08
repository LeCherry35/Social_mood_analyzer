from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent
from app.prompts import stance_prompt


class StanceAgent(Agent):
    """Stance distribution for a given topic."""

    async def __call__(self, payload: SecondStepPayload) -> Dict[str, Any]:
        return await self.topic_processing(payload, stance_prompt)