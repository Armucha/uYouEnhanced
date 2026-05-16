from fastapi import APIRouter, HTTPException, Query, Body
from datetime import date, timedelta
from typing import Optional

from services.intervals_client import IntervalsClient
from services.athlete_analyzer import AthleteAnalyzer
from services.performance_forecaster import PerformanceForecaster
from models.training import UserGoal

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/performance-summary")
async def get_performance_summary(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=180))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=60))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=90))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        forecaster = PerformanceForecaster(analyzer)
        summary = forecaster.build_full_summary()
        return summary
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/predict")
async def get_predictions(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    goal: Optional[UserGoal] = Body(None),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=90))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=30))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=90))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        forecaster = PerformanceForecaster(analyzer)
        return forecaster.generate_predictions(goal)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/trends")
async def get_performance_trends(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    days: int = Query(90, ge=28, le=365),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=days))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=days))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=days))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        return analyzer.performance_trends()
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/injury-risk")
async def get_injury_risk(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=30))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=14))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=14))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        forecaster = PerformanceForecaster(analyzer)
        score, level = forecaster.estimate_injury_risk()
        current = analyzer.current_fitness()
        from utils.sports_science import chronic_acute_ratio
        acwr = chronic_acute_ratio(current.ctl, current.atl) if current else 0

        return {
            "injury_risk_score": score,
            "risk_level": level,
            "acwr": round(acwr, 2),
            "tsb": round(current.tsb, 1) if current else None,
            "recommendations": forecaster._generate_predictive_recommendations(
                score, level, current, None
            ),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
