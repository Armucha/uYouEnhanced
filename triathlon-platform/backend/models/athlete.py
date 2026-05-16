from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class AthleteProfile(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    sex: Optional[str] = None
    dob: Optional[date] = None
    weight: Optional[float] = None
    ftp: Optional[int] = None
    lthr: Optional[int] = None
    run_ftp: Optional[float] = None
    swim_threshold: Optional[float] = None
    timezone: Optional[str] = None
    sport_types: list[str] = ["Ride", "Run", "Swim"]


class FitnessMetrics(BaseModel):
    date: date
    ctl: float  # Chronic Training Load (fitness)
    atl: float  # Acute Training Load (fatigue)
    tsb: float  # Training Stress Balance (form)
    ctl_run: Optional[float] = None
    atl_run: Optional[float] = None
    ctl_ride: Optional[float] = None
    atl_ride: Optional[float] = None
    ctl_swim: Optional[float] = None
    atl_swim: Optional[float] = None
    ramprate: Optional[float] = None


class WellnessData(BaseModel):
    date: date
    hrv: Optional[float] = None
    rhr: Optional[int] = None
    sleep_secs: Optional[int] = None
    sleep_quality: Optional[int] = None
    fatigue: Optional[int] = None
    mood: Optional[int] = None
    motivation: Optional[int] = None
    soreness: Optional[int] = None
    weight: Optional[float] = None
    kcal_intake: Optional[int] = None
    notes: Optional[str] = None


class PowerCurve(BaseModel):
    date: date
    sport_type: str
    values: dict[str, Optional[float]]  # duration_seconds -> watts


class AthleteStats(BaseModel):
    profile: AthleteProfile
    current_fitness: Optional[FitnessMetrics] = None
    recent_wellness: Optional[WellnessData] = None
    seven_day_load: Optional[float] = None
    twenty_eight_day_load: Optional[float] = None
    peak_ctl: Optional[float] = None
    training_age_weeks: Optional[int] = None
