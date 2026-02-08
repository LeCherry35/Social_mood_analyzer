from typing import Any, Dict

from fastapi import APIRouter, Request

from app.schemas import FirstStepPayload, SecondStepPayload
from app.services.agent import (
    TopicAgent,
    GeoLanguageAgent,
    ContextMoodAgent,
    EmotionAgent,
    StanceAgent,
    PolarizationAgent,
    AffectiveDimensionsAgent,
    CompetitiveAgent,
)

router = APIRouter()


@router.post("/topic")
async def topic_agent(payload: FirstStepPayload, request: Request) -> Dict[str, Any]:
    """Identify and structure topics, targets, categories, and keywords."""
    agent = TopicAgent(request)
    return await agent(payload)


@router.post("/geo_language")
async def geo_language_agent(payload: FirstStepPayload, request: Request) -> Dict[str, Any]:
    """Infer language and country distributions from content."""
    agent = GeoLanguageAgent(request)
    return await agent(payload)


@router.post("/context_mood")
async def context_mood_agent(payload: FirstStepPayload, request: Request) -> Dict[str, Any]:
    """Evaluate trust level and mood distribution for the content."""
    agent = ContextMoodAgent(request)
    return await agent(payload)


@router.post("/emotion")
async def emotion_agent(payload: SecondStepPayload, request: Request) -> Dict[str, Any]:
    """Return emotions for a given topic including intensity and causes."""
    agent = EmotionAgent(request)
    return await agent(payload)


@router.post("/stance")
async def stance_agent(payload: SecondStepPayload, request: Request) -> Dict[str, Any]:
    """Return stance distribution (support/oppose/neutral/indifferent) for a given topic."""
    agent = StanceAgent(request)
    return await agent(payload)


@router.post("/polarization")
async def polarization_agent(payload: SecondStepPayload, request: Request) -> Dict[str, Any]:
    """Return polarization degree, conflict intensity, and communication style for a topic."""
    agent = PolarizationAgent(request)
    return await agent(payload)


@router.post("/affective_dimensions")
async def affective_dimensions_agent(payload: SecondStepPayload, request: Request) -> Dict[str, Any]:
    """Return Valence–Arousal–Dominance (VAD) values for a topic."""
    agent = AffectiveDimensionsAgent(request)
    return await agent(payload)


@router.post("/competitive")
async def competitive_agent(payload: SecondStepPayload, request: Request) -> Dict[str, Any]:
    """Competitive snapshot with mentions, comparisons, and churn intent."""
    agent = CompetitiveAgent(request)
    return await agent(payload)
