from fastapi import APIRouter, HTTPException, Query
from datetime import date, timedelta

from services.intervals_client import IntervalsClient
from services.athlete_analyzer import AthleteAnalyzer
from models.athlete import AthleteStats

router = APIRouter(prefix="/athlete", tags=["athlete"])


@router.get("/profile")
async def get_athlete_profile(api_key: str = Query(...), athlete_id: str = Query("i0")):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        return profile
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/stats")
async def get_athlete_stats(api_key: str = Query(...), athlete_id: str = Query("i0")):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=90))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=30))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=30))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        current = analyzer.current_fitness()
        latest_wellness = analyzer.latest_wellness()

        peak_ctl = max((f.ctl for f in fitness), default=0)

        return AthleteStats(
            profile=profile,
            current_fitness=current,
            recent_wellness=latest_wellness,
            seven_day_load=round(analyzer.seven_day_tss(), 1),
            twenty_eight_day_load=round(analyzer.twenty_eight_day_tss(), 1),
            peak_ctl=round(peak_ctl, 1),
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/fitness-history")
async def get_fitness_history(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    days: int = Query(90, ge=7, le=365),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        oldest = date.today() - timedelta(days=days)
        history = await client.get_fitness_history(oldest=oldest)
        return [h.model_dump() for h in history]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/wellness")
async def get_wellness(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    days: int = Query(30, ge=7, le=90),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        oldest = date.today() - timedelta(days=days)
        data = await client.get_wellness(oldest=oldest)
        return [w.model_dump() for w in data]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/activities")
async def get_activities(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    days: int = Query(30, ge=7, le=180),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        oldest = date.today() - timedelta(days=days)
        activities = await client.get_activities(oldest=oldest)
        return [a.model_dump() for a in activities]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/recovery")
async def get_recovery_status(api_key: str = Query(...), athlete_id: str = Query("i0")):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=30))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=14))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=14))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        return analyzer.assess_recovery_status()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
