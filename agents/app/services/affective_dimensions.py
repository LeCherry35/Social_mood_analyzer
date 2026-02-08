from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent
from app.prompts import affective_dimensions_prompt


class AffectiveDimensionsAgent(Agent):
    """Valence–Arousal–Dominance values."""

    async def __call__(self, payload: SecondStepPayload) -> Dict[str, Any]:
        return await self.topic_processing(payload, affective_dimensions_prompt)
