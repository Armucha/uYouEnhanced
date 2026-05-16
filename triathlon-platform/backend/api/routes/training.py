from fastapi import APIRouter, HTTPException, Query, Body
from datetime import date, timedelta

from services.intervals_client import IntervalsClient
from services.athlete_analyzer import AthleteAnalyzer
from services.training_plan_generator import TrainingPlanGenerator
from models.training import UserGoal, TrainingPlan

router = APIRouter(prefix="/training", tags=["training"])


@router.post("/generate-plan")
async def generate_training_plan(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    goal: UserGoal = Body(...),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=60))

        current_fitness = fitness[-1] if fitness else None
        generator = TrainingPlanGenerator(profile, current_fitness)
        plan = generator.generate(goal)
        return plan
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/upcoming-workouts")
async def get_upcoming_workouts(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    days: int = Query(7, ge=1, le=28),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        oldest = date.today()
        newest = date.today() + timedelta(days=days)
        events = await client.get_planned_events(oldest=oldest, newest=newest)
        return events
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/sync-plan")
async def sync_plan_to_intervals(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    plan: TrainingPlan = Body(...),
):
    """Push a generated training plan to Intervals.icu as calendar events."""
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        synced = []
        errors = []

        for week in plan.weeks[:4]:  # Sync first 4 weeks
            for workout in week.workouts:
                if workout.discipline.value == "rest":
                    continue
                event = {
                    "start_date_local": workout.date.isoformat(),
                    "type": _discipline_to_intervals_type(workout.discipline.value),
                    "name": workout.name,
                    "description": f"{workout.description}\n\nRationale: {workout.rationale}",
                    "moving_time": workout.duration_target_secs,
                    "icu_training_load": workout.tss_target,
                    "category": "WORKOUT",
                }
                try:
                    result = await client.create_event(event)
                    synced.append(result.get("id"))
                except Exception as e:
                    errors.append(f"{workout.name}: {str(e)}")

        return {
            "synced_count": len(synced),
            "event_ids": synced,
            "errors": errors,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/discipline-progression")
async def get_discipline_progression(
    api_key: str = Query(...),
    athlete_id: str = Query("i0"),
    discipline: str = Query("bike"),
):
    try:
        client = IntervalsClient(api_key=api_key, athlete_id=athlete_id)
        profile = await client.get_athlete()
        fitness = await client.get_fitness_history(oldest=date.today() - timedelta(days=180))
        wellness = await client.get_wellness(oldest=date.today() - timedelta(days=30))
        activities = await client.get_activities(oldest=date.today() - timedelta(days=90))

        analyzer = AthleteAnalyzer(profile, fitness, wellness, activities)
        return analyzer.discipline_progression(discipline)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def _discipline_to_intervals_type(discipline: str) -> str:
    mapping = {
        "bike": "Ride",
        "run": "Run",
        "swim": "Swim",
        "strength": "WeightTraining",
        "brick": "Ride",
    }
    return mapping.get(discipline, "Workout")
