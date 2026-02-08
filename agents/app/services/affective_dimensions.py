from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent


class AffectiveDimensionsAgent(Agent):
    """Valence–Arousal–Dominance values."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        import random
        from app.utils import get_uuid
        if isinstance(payload, dict):
            topic = payload.get("topic") or "pricing_policy_change"
            target = payload.get("target") or "Apple company"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "pricing_policy_change"
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "Apple company"
            topic_id = payload.topic_id or get_uuid()

        vad = {
            "valence": round(random.uniform(0.3, 0.8), 2),
            "arousal": round(random.uniform(0.2, 0.7), 2),
            "dominance": round(random.uniform(0.3, 0.7), 2),
        }
        return {"vad": vad, "topic_id": topic_id, "topic": topic, "target": target}
