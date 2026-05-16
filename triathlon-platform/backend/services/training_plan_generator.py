"""Orchestrates training plan generation using adaptive periodization."""

import uuid
from datetime import datetime

from models.athlete import AthleteProfile, FitnessMetrics
from models.training import TrainingPlan, UserGoal
from services.periodization_engine import PeriodizationEngine


class TrainingPlanGenerator:
    def __init__(self, profile: AthleteProfile, current_fitness: FitnessMetrics = None):
        self.profile = profile
        self.fitness = current_fitness
        self.engine = PeriodizationEngine(profile, current_fitness)

    def generate(self, goal: UserGoal) -> TrainingPlan:
        weeks = self.engine.generate_weeks(goal)
        total_weeks = len(weeks)
        period_schedule = self.engine.build_period_schedule(goal, total_weeks)

        recommendations = self._build_recommendations(goal, weeks)
        peak_ctl = self._estimate_peak_ctl(goal)
        model = self._periodization_model_name(goal)

        return TrainingPlan(
            id=str(uuid.uuid4()),
            athlete_id=self.profile.id,
            goal_type=goal.goal_type,
            goal_description=goal.description,
            race_date=goal.race_date,
            race_distance=goal.race_distance,
            created_at=datetime.now(),
            weeks=weeks,
            total_weeks=total_weeks,
            periodization_model=model,
            target_peak_ctl=peak_ctl,
            recommendations=recommendations,
        )

    def _estimate_peak_ctl(self, goal: UserGoal) -> float:
        current = self.fitness.ctl if self.fitness else 50.0
        weekly_ramp = 2.5  # conservative CTL ramp
        total_weeks = self.engine.determine_total_weeks(goal)
        return round(current + weekly_ramp * total_weeks * 0.6, 1)

    def _periodization_model_name(self, goal: UserGoal) -> str:
        from models.training import GoalType
        models = {
            GoalType.RACE_PREPARATION: "Adaptive Polarized Periodization (80/20 rule with race-specific build)",
            GoalType.FTP_DEVELOPMENT: "Threshold-focused Progressive Overload (Sweet Spot + VO2max)",
            GoalType.ENDURANCE_IMPROVEMENT: "Traditional Base-Build-Peak (aerobic foundation priority)",
            GoalType.PACE_OPTIMIZATION: "Pyramidal Intensity Distribution (speed-endurance focus)",
            GoalType.RECOVERY_MANAGEMENT: "Regenerative Periodization (stress/recovery rebalancing)",
            GoalType.INJURY_PREVENTION: "Conservative Load Management (Gabbett ACWR model)",
        }
        return models.get(goal.goal_type, "Adaptive Training Plan")

    def _build_recommendations(self, goal: UserGoal, weeks: list) -> list[str]:
        recs = []
        current_ctl = self.fitness.ctl if self.fitness else 50.0

        if goal.race_date:
            recs.append(
                f"Your plan builds across {len(weeks)} weeks toward {goal.race_date.strftime('%B %d, %Y')}. "
                "Every 4th week is a recovery week — don't skip these."
            )

        recs.append(
            "Follow the 80/20 rule: 80% of training at easy/aerobic effort (can hold a full conversation), "
            "20% at moderate-hard effort. Most athletes train too hard on easy days."
        )

        if self.profile.ftp:
            recs.append(
                f"Your current FTP is {self.profile.ftp}W. Retest every 6-8 weeks using a 20-minute effort × 0.95."
            )

        if current_ctl < 40:
            recs.append(
                "Your current fitness base is developing. Start conservatively — the first 4-6 weeks are about "
                "consistency, not intensity. Aerobic capacity takes time to build."
            )
        elif current_ctl > 80:
            recs.append(
                "You have a strong aerobic base. Focus on specificity and quality over raw volume. "
                "Recovery is now your primary performance lever."
            )

        recs.append(
            "Nutrition timing matters: consume 30-60g carbs/hour during sessions >75 minutes. "
            "Post-workout protein (20-30g) within 30 minutes accelerates recovery."
        )

        recs.append(
            "Sleep 7-9 hours per night. HRV tracking helps identify when to back off — "
            "a >10% drop below your 7-day average is a signal to reduce load."
        )

        return recs
