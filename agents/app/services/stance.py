from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent


class StanceAgent(Agent):
    """Stance distribution for a given topic."""

    async def __call__(self, payload: SecondStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        from app.utils import get_uuid
        if isinstance(payload, dict):
            topic = payload.get("topic") or "Apple management"
            target = payload.get("target") or "company_decision"
            topic_id = payload.get("topic_id") or get_uuid()
        else:
            topic = payload.topic or "Apple management"
            target = (payload.topic or {}).get("target") if isinstance(payload.topic, dict) else None
            target = target or "company_decision"
            topic_id = payload.topic_id or get_uuid()

        return {"stance_distribution": "oppose", "topic_id": topic_id, "target": target, "topic": topic}
