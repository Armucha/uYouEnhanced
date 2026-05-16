"""AI coaching chatbot powered by Claude with full athlete context."""

import anthropic
from datetime import date

from config import settings
from models.athlete import AthleteProfile, FitnessMetrics, WellnessData
from models.training import CompletedActivity, TrainingPlan
from models.analytics import RecoveryStatus


SYSTEM_PROMPT = """You are an elite triathlon and endurance sports coach with deep expertise in:
- Exercise physiology and sports science (Coggan, Friel, Seiler methodologies)
- Triathlon training across all distances (sprint to Ironman)
- Swimming, cycling, and running biomechanics and training
- Adaptive periodization and training plan design
- Recovery, nutrition, and performance optimization
- Injury prevention and load management
- Heart rate variability and physiological monitoring

You have access to the athlete's live training data from Intervals.icu, including their fitness metrics
(CTL/ATL/TSB), workout history, recovery status, and performance trends. Use this data to give
highly personalized, evidence-based coaching advice.

Be direct, specific, and practical. Reference the athlete's actual numbers when relevant.
Explain the WHY behind recommendations using sports science principles.
If you recommend changing the training plan, be specific about what to modify and why.

Guidelines:
- Always ground advice in the athlete's current data
- Use the Polarized Training model (80/20 principle) as default
- Reference CTL (fitness), ATL (fatigue), TSB (form) when discussing load management
- Acknowledge uncertainty — recommend consulting a medical professional for injury/health concerns
- Keep responses focused and actionable, not overly long
- Use metric units (km, watts, bpm) by default"""


class AiCoach:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.conversation_history: list[dict] = []

    def _build_athlete_context(
        self,
        profile: AthleteProfile,
        fitness: FitnessMetrics = None,
        wellness: WellnessData = None,
        recent_activities: list[CompletedActivity] = None,
        training_plan: TrainingPlan = None,
        recovery: RecoveryStatus = None,
    ) -> str:
        lines = [
            f"=== ATHLETE DATA (as of {date.today()}) ===",
            f"Name: {profile.name}",
            f"FTP: {profile.ftp}W" if profile.ftp else "FTP: Not set",
            f"LTHR: {profile.lthr} bpm" if profile.lthr else "",
            f"Run Threshold Pace: {profile.run_ftp} min/km" if profile.run_ftp else "",
            f"Swim CSS: {profile.swim_threshold} sec/100m" if profile.swim_threshold else "",
            f"Weight: {profile.weight} kg" if profile.weight else "",
        ]

        if fitness:
            lines += [
                "",
                "=== CURRENT FITNESS METRICS ===",
                f"CTL (Fitness): {round(fitness.ctl, 1)}",
                f"ATL (Fatigue): {round(fitness.atl, 1)}",
                f"TSB (Form): {round(fitness.tsb, 1)} {'(fresh/ready)' if fitness.tsb > 5 else '(tired/building)'}",
                f"Bike CTL: {round(fitness.ctl_ride, 1)}" if fitness.ctl_ride else "",
                f"Run CTL: {round(fitness.ctl_run, 1)}" if fitness.ctl_run else "",
                f"Swim CTL: {round(fitness.ctl_swim, 1)}" if fitness.ctl_swim else "",
            ]

        if recovery:
            lines += [
                "",
                "=== RECOVERY STATUS ===",
                f"Status: {recovery.status}",
                f"Readiness Score: {recovery.readiness_score}/100",
                f"Recommended Load: {recovery.recommended_load}",
            ]
            if recovery.notes:
                lines.append(f"Alerts: {'; '.join(recovery.notes)}")

        if wellness:
            lines += [
                "",
                "=== LATEST WELLNESS ===",
                f"Date: {wellness.date}",
            ]
            if wellness.hrv:
                lines.append(f"HRV: {wellness.hrv}")
            if wellness.rhr:
                lines.append(f"Resting HR: {wellness.rhr} bpm")
            if wellness.sleep_secs:
                lines.append(f"Sleep: {round(wellness.sleep_secs/3600, 1)} hours")
            if wellness.fatigue:
                lines.append(f"Fatigue: {wellness.fatigue}/10")
            if wellness.soreness:
                lines.append(f"Soreness: {wellness.soreness}/10")
            if wellness.motivation:
                lines.append(f"Motivation: {wellness.motivation}/10")

        if recent_activities:
            lines += ["", "=== RECENT ACTIVITIES (last 10) ==="]
            for a in recent_activities[-10:]:
                tss_str = f"TSS:{round(a.training_load or 0)}" if a.training_load else ""
                dist_str = f"{round(a.distance/1000, 1)}km" if a.distance else ""
                time_str = f"{a.moving_time//3600}h{(a.moving_time%3600)//60}m" if a.moving_time else ""
                lines.append(f"  {a.date} | {a.sport_type} | {a.name} | {dist_str} {time_str} {tss_str}".strip())

        if training_plan:
            lines += [
                "",
                "=== CURRENT TRAINING PLAN ===",
                f"Goal: {training_plan.goal_description}",
                f"Model: {training_plan.periodization_model}",
                f"Duration: {training_plan.total_weeks} weeks",
            ]
            # Show next 2 weeks
            upcoming = [w for w in training_plan.weeks if w.start_date >= date.today()][:2]
            for week in upcoming:
                lines.append(f"  Week {week.week_number} ({week.start_date}): {week.weekly_focus}")
                lines.append(f"    Target TSS: {week.target_tss}, Hours: {week.target_hours}")

        return "\n".join(line for line in lines if line is not None and line != "")

    def reset_conversation(self) -> None:
        self.conversation_history = []

    async def chat(
        self,
        user_message: str,
        profile: AthleteProfile = None,
        fitness: FitnessMetrics = None,
        wellness: WellnessData = None,
        recent_activities: list[CompletedActivity] = None,
        training_plan: TrainingPlan = None,
        recovery: RecoveryStatus = None,
    ) -> dict:
        context = ""
        if profile:
            context = self._build_athlete_context(
                profile, fitness, wellness, recent_activities, training_plan, recovery
            )

        self.conversation_history.append({"role": "user", "content": user_message})

        messages = self.conversation_history.copy()

        system = SYSTEM_PROMPT
        if context:
            system = f"{SYSTEM_PROMPT}\n\n{context}"

        response = self.client.messages.create(
            model="claude-opus-4-7-20251101",
            max_tokens=1500,
            system=system,
            messages=messages,
        )

        assistant_message = response.content[0].text
        self.conversation_history.append({"role": "assistant", "content": assistant_message})

        return {
            "response": assistant_message,
            "tokens_used": response.usage.input_tokens + response.usage.output_tokens,
        }

    def get_conversation_history(self) -> list[dict]:
        return self.conversation_history.copy()
