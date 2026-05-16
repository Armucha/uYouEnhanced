"""Analyze athlete data to derive fitness, fatigue, recovery, and progression metrics."""

from datetime import date, timedelta
from typing import Optional
import statistics

from models.athlete import AthleteProfile, FitnessMetrics, WellnessData
from models.training import CompletedActivity
from models.analytics import (
    RecoveryStatus,
    DisciplineProgression,
    PerformanceTrend,
    GoalProgress,
)
from utils.sports_science import (
    chronic_acute_ratio,
    ramp_rate_risk,
    calculate_training_monotony,
)


SPORT_TYPE_MAP = {
    "Ride": "bike",
    "VirtualRide": "bike",
    "Run": "run",
    "VirtualRun": "run",
    "Swim": "swim",
    "TrailRun": "run",
    "Walk": "run",
    "Rowing": "swim",
}


class AthleteAnalyzer:
    def __init__(
        self,
        profile: AthleteProfile,
        fitness_history: list[FitnessMetrics],
        wellness_history: list[WellnessData],
        activities: list[CompletedActivity],
    ):
        self.profile = profile
        self.fitness = sorted(fitness_history, key=lambda x: x.date)
        self.wellness = sorted(wellness_history, key=lambda x: x.date)
        self.activities = sorted(activities, key=lambda x: x.date)

    def current_fitness(self) -> Optional[FitnessMetrics]:
        return self.fitness[-1] if self.fitness else None

    def latest_wellness(self) -> Optional[WellnessData]:
        return self.wellness[-1] if self.wellness else None

    def seven_day_tss(self) -> float:
        cutoff = date.today() - timedelta(days=7)
        return sum(
            a.training_load or 0
            for a in self.activities
            if a.date >= cutoff
        )

    def twenty_eight_day_tss(self) -> float:
        cutoff = date.today() - timedelta(days=28)
        return sum(
            a.training_load or 0
            for a in self.activities
            if a.date >= cutoff
        )

    def assess_recovery_status(self) -> RecoveryStatus:
        current = self.current_fitness()
        wellness = self.latest_wellness()
        today = date.today()

        if current is None:
            return RecoveryStatus(
                date=today,
                status="unknown",
                tsb=0.0,
                readiness_score=50.0,
                recommended_load="easy",
            )

        tsb = current.tsb
        acwr = chronic_acute_ratio(current.ctl, current.atl)

        # Readiness score composition (0-100)
        # TSB contribution: optimal 5-25, penalize extremes
        if 5 <= tsb <= 25:
            tsb_score = 80 + (tsb - 15) * 1.0
        elif tsb > 25:
            tsb_score = 70  # detraining risk
        elif -10 <= tsb < 5:
            tsb_score = 55 + tsb * 2
        else:
            tsb_score = max(10, 55 + tsb * 1.5)

        tsb_score = max(0, min(100, tsb_score))

        # HRV/wellness contribution
        wellness_score = 70.0
        hrv_trend = None
        if wellness:
            scores = []
            if wellness.sleep_quality:
                scores.append(wellness.sleep_quality * 10)
            if wellness.fatigue:
                scores.append((10 - wellness.fatigue) * 10)
            if wellness.mood:
                scores.append(wellness.mood * 10)
            if wellness.motivation:
                scores.append(wellness.motivation * 10)
            if wellness.soreness:
                scores.append((10 - wellness.soreness) * 10)
            if scores:
                wellness_score = statistics.mean(scores)

            if wellness.hrv:
                hrv_trend = "normal"

        readiness = tsb_score * 0.6 + wellness_score * 0.4

        # Determine status
        if acwr > 1.5 or tsb < -30:
            status = "overtraining_risk"
            recommended = "rest"
        elif acwr > 1.3 or tsb < -15:
            status = "overreaching"
            recommended = "easy"
        elif tsb < 0:
            status = "tired"
            recommended = "easy" if tsb < -8 else "moderate"
        elif 5 <= tsb <= 25:
            status = "optimal"
            recommended = "hard" if readiness > 75 else "moderate"
        elif tsb > 25:
            status = "fresh"
            recommended = "hard"
        else:
            status = "fresh"
            recommended = "moderate"

        notes = []
        ramp_risk = ramp_rate_risk(current.ramprate or 0)
        if ramp_risk in ("elevated", "high"):
            notes.append(f"Load ramp rate is {ramp_risk} — reduce intensity or volume this week.")
        if acwr > 1.3:
            notes.append(f"Acute:Chronic ratio {acwr:.2f} exceeds safe zone (>1.3). Prioritize recovery.")
        if wellness and wellness.sleep_secs and wellness.sleep_secs < 25200:
            notes.append("Sleep below 7 hours detected. Sleep is the #1 recovery tool.")

        return RecoveryStatus(
            date=today,
            status=status,
            tsb=tsb,
            hrv_trend=hrv_trend,
            sleep_quality=wellness.sleep_quality if wellness else None,
            readiness_score=round(readiness, 1),
            recommended_load=recommended,
            notes=notes,
        )

    def discipline_progression(self, discipline: str) -> DisciplineProgression:
        ctl_field = {"bike": "ctl_ride", "run": "ctl_run", "swim": "ctl_swim"}.get(discipline)

        ctl_values = []
        for f in self.fitness:
            val = getattr(f, ctl_field, None) if ctl_field else None
            if val is not None:
                ctl_values.append((f.date, val))

        current_ctl = ctl_values[-1][1] if ctl_values else 0.0
        peak_ctl = max((v for _, v in ctl_values), default=0.0)
        peak_date = next((d for d, v in ctl_values if v == peak_ctl), None)

        four_week_ago_ctl = 0.0
        twelve_week_ago_ctl = 0.0
        cutoff_4w = date.today() - timedelta(days=28)
        cutoff_12w = date.today() - timedelta(days=84)

        for d, v in ctl_values:
            if abs((d - cutoff_4w).days) <= 3:
                four_week_ago_ctl = v
            if abs((d - cutoff_12w).days) <= 3:
                twelve_week_ago_ctl = v

        sport_map = {"bike": ["Ride", "VirtualRide"], "run": ["Run", "VirtualRun", "TrailRun"], "swim": ["Swim"]}
        sport_types = sport_map.get(discipline, [])

        recent_activities = [
            a for a in self.activities
            if a.sport_type in sport_types and a.date >= date.today() - timedelta(days=90)
        ]

        threshold_estimate = None
        if discipline == "bike" and self.profile.ftp:
            threshold_estimate = float(self.profile.ftp)
        elif discipline == "run" and self.profile.run_ftp:
            threshold_estimate = self.profile.run_ftp
        elif discipline == "swim" and self.profile.swim_threshold:
            threshold_estimate = self.profile.swim_threshold

        vo2max_est = None
        if discipline == "bike" and self.profile.ftp and self.profile.weight:
            vo2max_est = round((self.profile.ftp / self.profile.weight) * 10.8 + 7, 1)

        return DisciplineProgression(
            discipline=discipline,
            current_fitness=round(current_ctl, 1),
            four_week_change=round(current_ctl - four_week_ago_ctl, 1),
            twelve_week_change=round(current_ctl - twelve_week_ago_ctl, 1),
            peak_fitness=round(peak_ctl, 1),
            peak_fitness_date=peak_date,
            current_vs_peak_pct=round(current_ctl / peak_ctl * 100, 1) if peak_ctl > 0 else 0.0,
            vo2max_estimate=vo2max_est,
            threshold_estimate=threshold_estimate,
        )

    def performance_trends(self) -> list[PerformanceTrend]:
        trends = []

        # Overall CTL trend
        if len(self.fitness) >= 7:
            recent = self.fitness[-28:]
            ctl_dates = [f.date for f in recent]
            ctl_vals = [f.ctl for f in recent]
            direction = self._trend_direction(ctl_vals)
            trends.append(
                PerformanceTrend(
                    discipline="overall",
                    metric="fitness_ctl",
                    dates=ctl_dates,
                    values=ctl_vals,
                    trend_direction=direction,
                    trend_rate=self._trend_rate(ctl_vals),
                    confidence=0.85,
                )
            )

        # Discipline-specific trends
        for discipline, field in [("bike", "ctl_ride"), ("run", "ctl_run"), ("swim", "ctl_swim")]:
            vals = [(f.date, getattr(f, field)) for f in self.fitness if getattr(f, field) is not None]
            if len(vals) >= 7:
                dates = [d for d, _ in vals[-28:]]
                values = [v for _, v in vals[-28:]]
                trends.append(
                    PerformanceTrend(
                        discipline=discipline,
                        metric="fitness_ctl",
                        dates=dates,
                        values=values,
                        trend_direction=self._trend_direction(values),
                        trend_rate=self._trend_rate(values),
                        confidence=0.80,
                    )
                )

        return trends

    def weekly_compliance(self, planned_tss: float = None) -> float:
        if planned_tss is None or planned_tss == 0:
            return 1.0
        actual = self.seven_day_tss()
        return min(actual / planned_tss, 1.5)

    def _trend_direction(self, values: list[float]) -> str:
        if len(values) < 2:
            return "stable"
        first_half = statistics.mean(values[: len(values) // 2])
        second_half = statistics.mean(values[len(values) // 2 :])
        diff = second_half - first_half
        if diff > 2:
            return "improving"
        elif diff < -2:
            return "declining"
        return "stable"

    def _trend_rate(self, values: list[float]) -> Optional[float]:
        if len(values) < 2:
            return None
        return round((values[-1] - values[0]) / len(values), 2)
