from pydantic import BaseModel
from typing import Optional, Literal
from datetime import date, datetime
from enum import Enum


class Discipline(str, Enum):
    SWIM = "swim"
    BIKE = "bike"
    RUN = "run"
    STRENGTH = "strength"
    REST = "rest"
    BRICK = "brick"


class TrainingZone(str, Enum):
    Z1 = "Z1"
    Z2 = "Z2"
    Z3 = "Z3"
    Z4 = "Z4"
    Z5 = "Z5"
    Z6 = "Z6"
    Z7 = "Z7"


class GoalType(str, Enum):
    RACE_PREPARATION = "race_preparation"
    ENDURANCE_IMPROVEMENT = "endurance_improvement"
    FTP_DEVELOPMENT = "ftp_development"
    PACE_OPTIMIZATION = "pace_optimization"
    RECOVERY_MANAGEMENT = "recovery_management"
    INJURY_PREVENTION = "injury_prevention"


class PeriodizationType(str, Enum):
    BASE = "base"
    BUILD = "build"
    PEAK = "peak"
    RACE = "race"
    RECOVERY = "recovery"
    TRANSITION = "transition"


class WorkoutInterval(BaseModel):
    duration_secs: int
    power_target: Optional[int] = None
    pace_target: Optional[str] = None
    hr_zone: Optional[str] = None
    rpe: Optional[int] = None
    description: str = ""


class PlannedWorkout(BaseModel):
    id: str
    date: date
    discipline: Discipline
    name: str
    description: str
    duration_target_secs: int
    tss_target: Optional[float] = None
    distance_target_m: Optional[float] = None
    intervals: list[WorkoutInterval] = []
    zone_distribution: dict[str, float] = {}
    rationale: str = ""
    is_key_session: bool = False
    period_type: PeriodizationType = PeriodizationType.BASE


class TrainingWeek(BaseModel):
    week_number: int
    start_date: date
    end_date: date
    period_type: PeriodizationType
    workouts: list[PlannedWorkout]
    target_tss: float
    target_hours: float
    key_sessions: list[str] = []
    weekly_focus: str = ""
    coaching_notes: str = ""


class TrainingPlan(BaseModel):
    id: str
    athlete_id: str
    goal_type: GoalType
    goal_description: str
    race_date: Optional[date] = None
    race_distance: Optional[str] = None
    created_at: datetime
    weeks: list[TrainingWeek]
    total_weeks: int
    periodization_model: str
    target_peak_ctl: Optional[float] = None
    recommendations: list[str] = []


class CompletedActivity(BaseModel):
    id: str
    date: date
    name: str
    sport_type: str
    distance: Optional[float] = None
    moving_time: Optional[int] = None
    elapsed_time: Optional[int] = None
    total_elevation_gain: Optional[float] = None
    average_speed: Optional[float] = None
    average_heartrate: Optional[float] = None
    max_heartrate: Optional[float] = None
    average_watts: Optional[float] = None
    normalized_power: Optional[float] = None
    weighted_average_watts: Optional[float] = None
    tss: Optional[float] = None
    if_score: Optional[float] = None
    training_load: Optional[float] = None
    suffer_score: Optional[int] = None
    calories: Optional[int] = None
    perceived_exertion: Optional[int] = None
    pace_zone: Optional[str] = None
    power_zone: Optional[str] = None
    description: Optional[str] = None


class UserGoal(BaseModel):
    goal_type: GoalType
    description: str
    race_date: Optional[date] = None
    race_distance: Optional[str] = None
    race_name: Optional[str] = None
    target_ftp: Optional[int] = None
    target_run_pace: Optional[str] = None
    target_swim_pace: Optional[str] = None
    weekly_hours_available: Optional[float] = None
    priority_disciplines: list[Discipline] = []
