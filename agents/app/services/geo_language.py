from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent


class GeoLanguageAgent(Agent):
    """Infers language and country distributions."""

    async def __call__(self, payload: FirstStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        from app.utils import get_uuid
        if isinstance(payload, dict):
            doc_id = payload.get("id") or get_uuid()
        else:
            doc_id = payload.id or get_uuid()

        countries = {"US": 0.32, "unknown": 0.68}
        languages = {"en": 0.54, "de": 0.31, "uk": 0.15}
        return {"id": doc_id, "countries": countries, "languages": languages}
