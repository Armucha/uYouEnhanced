from pydantic import BaseModel
from typing import Optional
from datetime import date


class PerformanceTrend(BaseModel):
    discipline: str
    metric: str
    dates: list[date]
    values: list[Optional[float]]
    trend_direction: str  # "improving", "declining", "stable"
    trend_rate: Optional[float] = None
    confidence: float = 0.0


class RecoveryStatus(BaseModel):
    date: date
    status: str  # "fresh", "optimal", "tired", "overreaching", "overtraining_risk"
    tsb: float
    hrv_trend: Optional[str] = None
    sleep_quality: Optional[float] = None
    readiness_score: float
    recommended_load: str  # "rest", "easy", "moderate", "hard"
    notes: list[str] = []


class DisciplineProgression(BaseModel):
    discipline: str
    current_fitness: float
    four_week_change: float
    twelve_week_change: float
    peak_fitness: float
    peak_fitness_date: Optional[date] = None
    current_vs_peak_pct: float
    recent_pbs: list[dict] = []
    vo2max_estimate: Optional[float] = None
    threshold_estimate: Optional[float] = None


class PredictiveAnalytics(BaseModel):
    athlete_id: str
    forecast_date: date
    predicted_ctl_4weeks: float
    predicted_ctl_8weeks: float
    predicted_ctl_12weeks: float
    injury_risk_score: float  # 0-100
    overtraining_risk: str  # "low", "medium", "high"
    race_readiness: Optional[float] = None
    predicted_ftp: Optional[int] = None
    predicted_run_pace_improvement: Optional[float] = None
    recommendations: list[str] = []


class GoalProgress(BaseModel):
    goal_type: str
    current_value: Optional[float] = None
    target_value: Optional[float] = None
    progress_pct: Optional[float] = None
    weeks_remaining: Optional[int] = None
    on_track: bool = True
    adjustment_needed: bool = False
    notes: str = ""


class PerformanceSummary(BaseModel):
    athlete_id: str
    generated_at: date
    fitness_trends: list[PerformanceTrend]
    recovery_status: RecoveryStatus
    discipline_progressions: list[DisciplineProgression]
    predictive_analytics: PredictiveAnalytics
    goal_progress: list[GoalProgress]
    weekly_compliance: float
    training_distribution: dict[str, float]
    key_insights: list[str]
    action_items: list[str]
