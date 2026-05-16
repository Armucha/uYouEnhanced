from fastapi import APIRouter, HTTPException, Query, Body
from datetime import date, timedelta
from pydantic import BaseModel
from typing import Optional

from services.intervals_client import IntervalsClient
from services.athlete_analyzer import AthleteAnalyzer
from services.ai_coach import AiCoach

router = APIRouter(prefix="/chat", tags=["chat"])

_coach_sessions: dict[str, AiCoach] = {}


class ChatRequest(BaseModel):
    message: str
    api_key: str
    athlete_id: str = "i0"
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    session_id: str
    tokens_used: int


@router.post("/message", response_model=ChatResponse)
async def send_message(request: ChatRequest = Body(...)):
    try:
        session_key = f"{request.athlete_id}:{request.session_id}"
        if session_key not in _coach_sessions:
            _coach_sessions[session_key] = AiCoach()
        coach = _coach_sessions[session_key]

        # Load athlete context on each message (fresh data)
        client = IntervalsClient(api_key=request.api_key, athlete_id=request.athlete_id)
        try:
            profile = await client.get_athlete()
            fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=30))
            wellness = await client.get_wellness(oldest=date.today() - timedelta(days=14))
            activities = await client.get_activities(oldest=date.today() - timedelta(days=30))

            analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
            current_fitness = analyzer.current_fitness()
            latest_wellness = analyzer.latest_wellness()
            recovery = analyzer.assess_recovery_status()
        except Exception:
            profile = None
            current_fitness = None
            latest_wellness = None
            activities = []
            recovery = None

        result = await coach.chat(
            user_message=request.message,
            profile=profile,
            fitness=current_fitness,
            wellness=latest_wellness,
            recent_activities=activities if activities else None,
            recovery=recovery,
        )

        return ChatResponse(
            response=result["response"],
            session_id=request.session_id,
            tokens_used=result["tokens_used"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session/{athlete_id}/{session_id}")
async def reset_session(athlete_id: str, session_id: str = "default"):
    session_key = f"{athlete_id}:{session_id}"
    if session_key in _coach_sessions:
        del _coach_sessions[session_key]
    return {"status": "reset", "session_id": session_id}


@router.get("/history/{athlete_id}/{session_id}")
async def get_history(athlete_id: str, session_id: str = "default"):
    session_key = f"{athlete_id}:{session_id}"
    if session_key not in _coach_sessions:
        return {"history": []}
    return {"history": _coach_sessions[session_key].get_conversation_history()}
