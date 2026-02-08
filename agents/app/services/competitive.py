from typing import Any, Dict

from app.schemas import SecondStepPayload
from app.services.agent import Agent


class CompetitiveAgent(Agent):
    """Competitor mentions, comparisons, switching intent and reasons."""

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

        competitor_mentions = [
            {"name": "Google", "share": 0.18, "sentiment": "positive"},
            {"name": "Microsoft", "share": 0.11, "sentiment": "neutral"},
        ]
        comparisons = [
            {"aspect": "price", "direction": "competitor_better", "weight": 0.42},
            {"aspect": "support", "direction": "we_better", "weight": 0.21},
        ]
        switching_intent = round(random.uniform(0.1, 0.4), 2)
        churn_reasons = ["high_price", "slow_support"]
        competitive_disadvantage_detected = True

        return {
            "competitor_mentions": competitor_mentions,
            "comparisons": comparisons,
            "switching_intent": switching_intent,
            "churn_reasons": churn_reasons,
            "competitive_disadvantage_detected": competitive_disadvantage_detected,
            "topic_id": topic_id,
            "topic": topic,
            "target": target,
        }
