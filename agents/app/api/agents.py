import random
from typing import Any, Dict, List

from fastapi import APIRouter, Body

from app.utils import get_uuid

router = APIRouter()


# ---------- Helpers (internal) ----------




def _norm_distribution(keys: List[str]) -> Dict[str, float]:
    # Create a normalized distribution over given keys
    vals = [random.random() for _ in keys]
    s = sum(vals) or 1.0
    return {k: round(v / s, 2) for k, v in zip(keys, vals)}


def _pick_high_low_variant() -> bool:
    # Return True for "high" scenario vs low
    return random.random() > 0.5


# ---------- Endpoints (mocks) ----------

@router.post("/topic")
async def topic_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: returns two topics with fixed labels and generated UUIDs/weights
    doc_id = payload.get("id") or get_uuid()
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
    return {
        "id": doc_id,
        "topics": topics,
        "dominant_topic": "pricing_policy_change",
    }


@router.post("/geo_language")
async def geo_language_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: returns plausible language/country distribution
    doc_id = payload.get("id") or get_uuid()
    countries = {"US": 0.32, "unknown": 0.68}
    languages = {"en": 0.54, "de": 0.31, "uk": 0.15}
    return {
        "id": doc_id,
        "countries": countries,
        "languages": languages,
    }


@router.post("/context_mood")
async def context_mood_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: returns trust level and mood distribution
    doc_id = payload.get("id") or get_uuid()
    trust_level = round(random.uniform(0.4, 0.9), 2)
    mood = _norm_distribution(["positive", "neutral", "negative"])
    return {
        "id": doc_id,
        "trust_level": trust_level,
        "mood": mood,
    }


@router.post("/emotion")
async def emotion_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: returns two emotions for a given topic
    topic = payload.get("topic") or "Apple management"
    target = payload.get("target") or "company_decision"
    topic_id = payload.get("topic_id") or get_uuid()
    emotions = [
        {
            "emotion": "Anger",
            "intensity": 0.78,
            "cause": "change_of_company_policy",
            "description": "There is description the emotion and the reason in one sentence.",
        },
        {
            "emotion": "Disappointment",
            "intensity": 0.62,
            "cause": "change_of_company_policy",
            "description": "There is description the emotion and the reason in one sentence.",
        },
    ]
    return {
        "emotions": emotions,
        "topic_id": topic_id,
        "target": target,
        "topic": topic,
    }


@router.post("/stance")
async def stance_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: stance distribution for a given topic
    topic = payload.get("topic") or "Apple management"
    target = payload.get("target") or "company_decision"
    topic_id = payload.get("topic_id") or get_uuid()
    stance_dist = _norm_distribution(["support", "oppose", "neutral", "indifferent"])
    return {
        "stance_distribution": stance_dist,
        "topic_id": topic_id,
        "target": target,
        "topic": topic,
    }


@router.post("/polarization")
async def polarization_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: returns either high or low polarization scenario
    topic = payload.get("topic") or "Apple management"
    target = payload.get("target") or "company_decision"
    topic_id = payload.get("topic_id") or get_uuid()

    if _pick_high_low_variant():
        return {
            "polarization_degree": 0.74,
            "conflict_intensity": 0.69,
            "communication_style": {
                "aggressive": 0.41,
                "ironic": 0.22,
                "constructive": 0.19,
                "passive": 0.18,
                "positive": 0.0,
            },
            "bipolar_structure": True,
            "topic_id": topic_id,
            "target": target,
            "topic": topic,
        }
    else:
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


@router.post("/affective_dimensions")
async def affective_dimensions_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: returns VAD values
    topic = payload.get("topic") or "pricing_policy_change"
    target = payload.get("target") or "Apple company"
    topic_id = payload.get("topic_id") or get_uuid()

    vad = {
        "valence": round(random.uniform(0.3, 0.8), 2),
        "arousal": round(random.uniform(0.2, 0.7), 2),
        "dominance": round(random.uniform(0.3, 0.7), 2),
    }
    return {
        "vad": vad,
        "topic_id": topic_id,
        "topic": topic,
        "target": target,
    }


@router.post("/competitive")
async def competitive_agent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    # Mock: competitive snapshot with mentions, comparisons, and churn intent
    topic = payload.get("topic") or "pricing_policy_change"
    target = payload.get("target") or "Apple company"
    topic_id = payload.get("topic_id") or get_uuid()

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