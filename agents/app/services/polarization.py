from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent
from app.prompts import polarization_prompt


class PolarizationAgent(Agent):
    """Polarization degree, conflict intensity, and communication style."""

    async def __call__(self, payload: SecondStepPayload) -> Dict[str, Any]:
        return await self.topic_processing(payload, polarization_prompt)
