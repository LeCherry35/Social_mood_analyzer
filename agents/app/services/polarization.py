from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent


class PolarizationAgent(Agent):
    """Polarization degree, conflict intensity, and communication style."""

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

        return {
            "polarization_degree": 0.09,
            "conflict_intensity": 0.0,
            "communication_style": {
                "aggressive": 0.0,
                "ironic": 0.0,
                "constructive": 0.19,
                "passive": 0.18,
                "positive": 0.63,
            },
            "bipolar_structure": False,
            "topic_id": topic_id,
            "target": target,
            "topic": topic,
        }
