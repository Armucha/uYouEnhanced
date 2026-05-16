"""Predictive analytics and performance forecasting for triathlon athletes."""

from datetime import date, timedelta
from typing import Optional

from models.athlete import AthleteProfile, FitnessMetrics
from models.training import CompletedActivity, GoalType, UserGoal
from models.analytics import PredictiveAnalytics, GoalProgress, PerformanceSummary
from services.athlete_analyzer import AthleteAnalyzer
from utils.sports_science import chronic_acute_ratio, ramp_rate_risk


class PerformanceForecaster:
    def __init__(self, analyzer: AthleteAnalyzer):
        self.analyzer = analyzer

    def forecast_ctl(self, weeks: int, planned_weekly_tss: float = None) -> float:
        current = self.analyzer.current_fitness()
        if not current:
            return 50.0

        ctl = current.ctl
        if planned_weekly_tss is None:
            recent_weekly = self.analyzer.seven_day_tss()
            planned_weekly_tss = recent_weekly * 1.05

        daily_tss = planned_weekly_tss / 7
        import math
        ctl_decay = math.exp(-1 / 42)

        for _ in range(weeks * 7):
            ctl = ctl * ctl_decay + daily_tss * (1 - ctl_decay)

        return round(ctl, 1)

    def estimate_injury_risk(self) -> tuple[float, str]:
        current = self.analyzer.current_fitness()
        if not current:
            return 20.0, "low"

        score = 0.0
        acwr = chronic_acute_ratio(current.ctl, current.atl)
        ramp = ramp_rate_risk(current.ramprate or 0)

        # ACWR risk (Gabbett 2016)
        if acwr > 1.5:
            score += 50
        elif acwr > 1.3:
            score += 30
        elif acwr < 0.7:
            score += 10
        else:
            score += 0

        # Ramp rate risk
        ramp_scores = {"low": 0, "moderate": 10, "elevated": 25, "high": 40}
        score += ramp_scores.get(ramp, 0)

        # Wellness signals
        wellness = self.analyzer.latest_wellness()
        if wellness:
            if wellness.soreness and wellness.soreness >= 7:
                score += 20
            if wellness.fatigue and wellness.fatigue >= 8:
                score += 15
            if wellness.sleep_secs and wellness.sleep_secs < 21600:  # <6h
                score += 10

        score = min(100, score)

        if score < 25:
            level = "low"
        elif score < 50:
            level = "medium"
        else:
            level = "high"

        return round(score, 1), level

    def estimate_race_readiness(
        self, race_date: Optional[date] = None, race_distance: Optional[str] = None
    ) -> Optional[float]:
        current = self.analyzer.current_fitness()
        if not current:
            return None

        # Readiness based on CTL, TSB, and weeks to race
        ctl_score = min(current.ctl / 80 * 100, 100)
        tsb = current.tsb
        tsb_score = 100 - abs(tsb - 10) * 2  # ideal TSB around 5-25

        if race_date:
            days_to_race = (race_date - date.today()).days
            if days_to_race < 0:
                return None
            if days_to_race < 7:
                timing_score = 90
            elif days_to_race < 21:
                timing_score = 80
            else:
                timing_score = 60
        else:
            timing_score = 70

        return round(max(0, min(100, ctl_score * 0.5 + tsb_score * 0.3 + timing_score * 0.2)), 1)

    def generate_predictions(
        self, goal: Optional[UserGoal] = None
    ) -> PredictiveAnalytics:
        today = date.today()
        current = self.analyzer.current_fitness()

        weekly_tss = self.analyzer.seven_day_tss()
        planned_tss = weekly_tss * 1.05 if weekly_tss > 0 else 300

        ctl_4w = self.forecast_ctl(4, planned_tss)
        ctl_8w = self.forecast_ctl(8, planned_tss)
        ctl_12w = self.forecast_ctl(12, planned_tss)

        injury_score, overtraining_risk = self.estimate_injury_risk()

        race_readiness = None
        if goal:
            race_readiness = self.estimate_race_readiness(goal.race_date, goal.race_distance)

        predicted_ftp = None
        if self.analyzer.profile.ftp and current:
            ctl_improvement = max(0, ctl_12w - current.ctl)
            predicted_ftp = int(self.analyzer.profile.ftp + ctl_improvement * 0.5)

        recs = self._generate_predictive_recommendations(
            injury_score, overtraining_risk, current, goal
        )

        return PredictiveAnalytics(
            athlete_id=self.analyzer.profile.id,
            forecast_date=today,
            predicted_ctl_4weeks=ctl_4w,
            predicted_ctl_8weeks=ctl_8w,
            predicted_ctl_12weeks=ctl_12w,
            injury_risk_score=injury_score,
            overtraining_risk=overtraining_risk,
            race_readiness=race_readiness,
            predicted_ftp=predicted_ftp,
            recommendations=recs,
        )

    def assess_goal_progress(self, goal: UserGoal) -> GoalProgress:
        current = self.analyzer.current_fitness()
        profile = self.analyzer.profile

        if goal.goal_type == GoalType.FTP_DEVELOPMENT and goal.target_ftp and profile.ftp:
            progress_pct = (profile.ftp / goal.target_ftp) * 100
            weeks_remaining = None
            if goal.race_date:
                weeks_remaining = (goal.race_date - date.today()).days // 7
            on_track = profile.ftp >= goal.target_ftp * 0.90
            return GoalProgress(
                goal_type="ftp_development",
                current_value=float(profile.ftp),
                target_value=float(goal.target_ftp),
                progress_pct=round(progress_pct, 1),
                weeks_remaining=weeks_remaining,
                on_track=on_track,
                notes=f"Current FTP {profile.ftp}W vs target {goal.target_ftp}W.",
            )

        if goal.goal_type == GoalType.RACE_PREPARATION and goal.race_date and current:
            days_to_race = (goal.race_date - date.today()).days
            weeks_remaining = days_to_race // 7
            progress_pct = max(0, 100 - (weeks_remaining / 20 * 100))
            return GoalProgress(
                goal_type="race_preparation",
                current_value=current.ctl,
                weeks_remaining=weeks_remaining,
                progress_pct=round(progress_pct, 1),
                on_track=current.ctl > 50,
                notes=f"{days_to_race} days to race. Current fitness (CTL): {round(current.ctl, 1)}.",
            )

        return GoalProgress(
            goal_type=goal.goal_type.value,
            on_track=True,
            notes="Goal tracking active. Keep following your plan consistently.",
        )

    def _generate_predictive_recommendations(
        self,
        injury_score: float,
        overtraining_risk: str,
        current: Optional[FitnessMetrics],
        goal: Optional[UserGoal],
    ) -> list[str]:
        recs = []

        if overtraining_risk == "high":
            recs.append(
                "High overtraining risk detected. Take 3-5 days of complete rest or very easy activity. "
                "Do not train through fatigue — recovery IS training."
            )
        elif overtraining_risk == "medium":
            recs.append(
                "Elevated fatigue signals. Reduce training intensity this week. "
                "Prioritize sleep and carbohydrate intake."
            )

        if injury_score > 50:
            recs.append(
                "Injury risk is elevated due to high training load spikes. "
                "Apply the 10% weekly volume rule and include more strength/mobility work."
            )

        if current and current.ctl > 0:
            acwr = chronic_acute_ratio(current.ctl, current.atl)
            if acwr > 1.3:
                recs.append(
                    f"Acute:Chronic workload ratio ({acwr:.2f}) is above the safe zone. "
                    "Reduce training load until it returns below 1.3."
                )
            elif acwr < 0.8:
                recs.append(
                    f"Acute:Chronic ratio ({acwr:.2f}) is below 0.8 — you may be under-training. "
                    "Gradually increase weekly volume by 5-10%."
                )

        if not recs:
            recs.append("Training load is well balanced. Continue following your plan and monitor wellness daily.")

        return recs

    def build_full_summary(
        self, goal: Optional[UserGoal] = None
    ) -> PerformanceSummary:
        today = date.today()
        trends = self.analyzer.performance_trends()
        recovery = self.analyzer.assess_recovery_status()
        progressions = [
            self.analyzer.discipline_progression(d)
            for d in ["bike", "run", "swim"]
        ]
        predictions = self.generate_predictions(goal)
        goal_progress = [self.assess_goal_progress(goal)] if goal else []

        recent = self.analyzer.activities[-14:] if self.analyzer.activities else []
        discipline_count: dict[str, float] = {}
        for a in recent:
            sport = a.sport_type or "Other"
            discipline_count[sport] = discipline_count.get(sport, 0) + (a.training_load or 0)
        total = sum(discipline_count.values()) or 1
        training_dist = {k: round(v / total * 100, 1) for k, v in discipline_count.items()}

        insights = self._key_insights(recovery, progressions, predictions)
        actions = self._action_items(recovery, predictions, goal)

        return PerformanceSummary(
            athlete_id=self.analyzer.profile.id,
            generated_at=today,
            fitness_trends=trends,
            recovery_status=recovery,
            discipline_progressions=progressions,
            predictive_analytics=predictions,
            goal_progress=goal_progress,
            weekly_compliance=self.analyzer.weekly_compliance(),
            training_distribution=training_dist,
            key_insights=insights,
            action_items=actions,
        )

    def _key_insights(self, recovery, progressions, predictions) -> list[str]:
        insights = []
        if recovery.status in ("overtraining_risk", "overreaching"):
            insights.append(f"Recovery alert: status is '{recovery.status}' — readiness {recovery.readiness_score}/100.")
        else:
            insights.append(f"Recovery status: {recovery.status} — readiness {recovery.readiness_score}/100.")

        for prog in progressions:
            if prog.four_week_change > 3:
                insights.append(f"{prog.discipline.title()} fitness improving strongly (+{prog.four_week_change} CTL in 4 weeks).")
            elif prog.four_week_change < -3:
                insights.append(f"{prog.discipline.title()} fitness declining ({prog.four_week_change} CTL in 4 weeks) — review training balance.")

        if predictions.injury_risk_score > 40:
            insights.append(f"Injury risk score: {predictions.injury_risk_score}/100. Reduce load spikes.")

        return insights

    def _action_items(self, recovery, predictions, goal) -> list[str]:
        actions = []
        if recovery.recommended_load in ("rest", "easy"):
            actions.append("Schedule a rest or very easy day today based on current recovery status.")
        if predictions.overtraining_risk == "high":
            actions.append("Block recovery week immediately — skip or reduce all intensity sessions.")
        if goal and goal.race_date:
            days = (goal.race_date - date.today()).days
            if 14 <= days <= 21:
                actions.append("Begin taper — reduce volume by 20-30% while maintaining some intensity.")
            elif 7 <= days < 14:
                actions.append("Final taper week — easy sessions only, stay off legs, dial nutrition.")
        return actions or ["Follow your training plan for this week. Stay consistent."]
