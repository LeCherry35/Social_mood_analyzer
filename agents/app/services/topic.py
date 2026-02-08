from typing import Any, Dict

from app.schemas import FirstStepPayload
from app.services.agent import Agent


class TopicAgent(Agent):
    """Identifies topics, targets, categories, keywords."""

    async def __call__(self, payload: FirstStepPayload | Dict[str, Any]) -> Dict[str, Any]:
        # Accept both Pydantic model and plain dict for flexibility
        from app.utils import get_uuid
        if isinstance(payload, dict):
            doc_id = payload.get("id") or get_uuid()
        else:
            doc_id = payload.id or get_uuid()

        topics = [
            {
                "topic_id": get_uuid(),
                "topic": "pricing_policy_change",
                "weight": 0.46,
                "target": "Apple company",
                "categories": ["Business & Economy", "Technology & Digital Life"],
                "keywords": ["keyword1", "keyword2"],
            },
            {
                "topic_id": get_uuid(),
                "topic": "loss_of_trust",
                "weight": 0.29,
                "target": "Apple management",
                "categories": ["Business & Economy"],
                "keywords": ["keyword3", "keyword4"],
            },
        ]
        return {"id": doc_id, "topics": topics, "dominant_topic": "pricing_policy_change"}
