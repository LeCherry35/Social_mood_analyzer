from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent
from app.prompts import geo_language


class GeoLanguageAgent(Agent):
    """Infers language and country distributions."""

    async def __call__(self, payload: FirstStepPayload) -> Dict[str, Any]:
        return await self.frame_processing(payload, geo_language)
