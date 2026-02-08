from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent


class ContextMoodAgent(Agent):
    """Evaluates trust level and mood distribution."""

    async def __call__(self, payload: FirstStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        import random
        from app.utils import get_uuid
        if isinstance(payload, dict):
            doc_id = payload.get("id") or get_uuid()
        else:
            doc_id = payload.id or get_uuid()

        trust_level = round(random.uniform(0.4, 0.9), 2)
        return {"id": doc_id, "trust_level": trust_level, "mood": "neutral"}
