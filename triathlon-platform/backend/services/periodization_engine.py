"""Adaptive periodization engine implementing evidence-based endurance training models."""

from datetime import date, timedelta
from typing import Optional
import math

from models.training import (
    PeriodizationType,
    GoalType,
    Discipline,
    TrainingWeek,
    PlannedWorkout,
    WorkoutInterval,
    UserGoal,
)
from models.athlete import AthleteProfile, FitnessMetrics
from utils.sports_science import zone_distribution_recommendation


RACE_DISTANCE_WEEKS = {
    "sprint": 12,
    "olympic": 16,
    "70.3": 20,
    "ironman": 28,
    "marathon": 16,
    "half_marathon": 12,
    "5k": 8,
    "10k": 10,
}

PERIOD_STRUCTURE = {
    # goal -> [(period, weeks_fraction)]
    GoalType.RACE_PREPARATION: [
        (PeriodizationType.BASE, 0.35),
        (PeriodizationType.BUILD, 0.35),
        (PeriodizationType.PEAK, 0.20),
        (PeriodizationType.RACE, 0.10),
    ],
    GoalType.FTP_DEVELOPMENT: [
        (PeriodizationType.BASE, 0.25),
        (PeriodizationType.BUILD, 0.50),
        (PeriodizationType.PEAK, 0.15),
        (PeriodizationType.RECOVERY, 0.10),
    ],
    GoalType.ENDURANCE_IMPROVEMENT: [
        (PeriodizationType.BASE, 0.50),
        (PeriodizationType.BUILD, 0.35),
        (PeriodizationType.PEAK, 0.15),
    ],
    GoalType.PACE_OPTIMIZATION: [
        (PeriodizationType.BASE, 0.30),
        (PeriodizationType.BUILD, 0.45),
        (PeriodizationType.PEAK, 0.25),
    ],
    GoalType.RECOVERY_MANAGEMENT: [
        (PeriodizationType.RECOVERY, 0.50),
        (PeriodizationType.TRANSITION, 0.30),
        (PeriodizationType.BASE, 0.20),
    ],
    GoalType.INJURY_PREVENTION: [
        (PeriodizationType.RECOVERY, 0.30),
        (PeriodizationType.BASE, 0.50),
        (PeriodizationType.BUILD, 0.20),
    ],
}

# TSS targets by period (% of peak weekly TSS)
PERIOD_TSS_FACTOR = {
    PeriodizationType.BASE: 0.70,
    PeriodizationType.BUILD: 0.85,
    PeriodizationType.PEAK: 1.00,
    PeriodizationType.RACE: 0.50,
    PeriodizationType.RECOVERY: 0.40,
    PeriodizationType.TRANSITION: 0.35,
}

# 3:1 loading pattern (3 weeks progressive, 1 recovery)
LOADING_PATTERN = [1.00, 1.08, 1.15, 0.65]


class PeriodizationEngine:
    def __init__(self, profile: AthleteProfile, current_fitness: Optional[FitnessMetrics] = None):
        self.profile = profile
        self.fitness = current_fitness

    def determine_total_weeks(self, goal: UserGoal) -> int:
        if goal.race_date:
            delta = (goal.race_date - date.today()).days
            return max(4, min(delta // 7, 32))
        if goal.race_distance:
            return RACE_DISTANCE_WEEKS.get(goal.race_distance.lower(), 16)
        return 12

    def calculate_peak_weekly_tss(self, goal: UserGoal) -> float:
        base_ctl = self.fitness.ctl if self.fitness else 50.0
        hours = goal.weekly_hours_available or 10.0

        if goal.goal_type == GoalType.RACE_PREPARATION:
            if goal.race_distance and "ironman" in goal.race_distance.lower():
                return max(base_ctl * 7 * 1.3, hours * 80)
            return max(base_ctl * 7 * 1.2, hours * 70)
        elif goal.goal_type == GoalType.FTP_DEVELOPMENT:
            return max(base_ctl * 7 * 1.1, hours * 75)
        elif goal.goal_type in (GoalType.RECOVERY_MANAGEMENT, GoalType.INJURY_PREVENTION):
            return min(base_ctl * 7 * 0.6, hours * 40)
        return max(base_ctl * 7, hours * 65)

    def build_period_schedule(
        self, goal: UserGoal, total_weeks: int
    ) -> list[tuple[PeriodizationType, int]]:
        structure = PERIOD_STRUCTURE.get(goal.goal_type, PERIOD_STRUCTURE[GoalType.ENDURANCE_IMPROVEMENT])
        schedule = []
        for period, fraction in structure:
            weeks = max(1, round(total_weeks * fraction))
            schedule.append((period, weeks))

        # Adjust to exactly total_weeks
        actual = sum(w for _, w in schedule)
        if actual != total_weeks:
            diff = total_weeks - actual
            last_period, last_weeks = schedule[-1]
            schedule[-1] = (last_period, max(1, last_weeks + diff))

        return schedule

    def generate_weeks(self, goal: UserGoal) -> list[TrainingWeek]:
        total_weeks = self.determine_total_weeks(goal)
        peak_tss = self.calculate_peak_weekly_tss(goal)
        period_schedule = self.build_period_schedule(goal, total_weeks)

        weeks = []
        week_num = 0
        start = date.today()

        # Account for day-of-week alignment (start Monday)
        days_to_monday = (7 - start.weekday()) % 7
        if days_to_monday > 0:
            start += timedelta(days=days_to_monday)

        for period, period_weeks in period_schedule:
            period_tss_factor = PERIOD_TSS_FACTOR.get(period, 0.80)
            base_period_tss = peak_tss * period_tss_factor

            for i in range(period_weeks):
                week_num += 1
                cycle_pos = i % 4
                loading_factor = LOADING_PATTERN[cycle_pos]

                # Recovery weeks every 4th week
                if cycle_pos == 3:
                    period_override = PeriodizationType.RECOVERY
                    tss_factor = 0.65
                else:
                    period_override = period
                    tss_factor = loading_factor

                target_tss = base_period_tss * tss_factor
                target_hours = target_tss / 65  # ~65 TSS/hour average

                week_start = start + timedelta(weeks=week_num - 1)
                week_end = week_start + timedelta(days=6)

                workouts = self._generate_week_workouts(
                    week_num=week_num,
                    period=period_override,
                    goal=goal,
                    target_tss=target_tss,
                    week_start=week_start,
                )

                focus = self._week_focus(period_override, goal, i, period_weeks)
                notes = self._coaching_notes(period_override, goal, target_tss, cycle_pos)

                weeks.append(
                    TrainingWeek(
                        week_number=week_num,
                        start_date=week_start,
                        end_date=week_end,
                        period_type=period_override,
                        workouts=workouts,
                        target_tss=round(target_tss),
                        target_hours=round(target_hours, 1),
                        key_sessions=[w.name for w in workouts if w.is_key_session],
                        weekly_focus=focus,
                        coaching_notes=notes,
                    )
                )

        return weeks

    def _generate_week_workouts(
        self,
        week_num: int,
        period: PeriodizationType,
        goal: UserGoal,
        target_tss: float,
        week_start: date,
    ) -> list[PlannedWorkout]:
        workouts = []
        disciplines = self._get_discipline_split(goal)

        # Standard triathlon week structure
        day_assignments = self._assign_days(disciplines, period, goal)

        for day_offset, (discipline, session_type, is_key) in enumerate(day_assignments):
            workout_date = week_start + timedelta(days=day_offset)
            tss_share = self._discipline_tss_share(disciplines, discipline, target_tss)

            workout = self._create_workout(
                workout_date=workout_date,
                discipline=discipline,
                session_type=session_type,
                period=period,
                tss_target=tss_share,
                is_key=is_key,
                goal=goal,
                week_num=week_num,
            )
            workouts.append(workout)

        return workouts

    def _get_discipline_split(self, goal: UserGoal) -> dict[str, float]:
        if goal.priority_disciplines:
            split = {d.value: 0.15 for d in [Discipline.SWIM, Discipline.BIKE, Discipline.RUN]}
            per_priority = 0.55 / len(goal.priority_disciplines)
            for d in goal.priority_disciplines:
                split[d.value] = split.get(d.value, 0) + per_priority
            total = sum(split.values())
            return {k: v / total for k, v in split.items()}

        if goal.goal_type == GoalType.FTP_DEVELOPMENT:
            return {"bike": 0.60, "run": 0.30, "swim": 0.10}
        elif goal.goal_type == GoalType.PACE_OPTIMIZATION:
            return {"run": 0.55, "bike": 0.30, "swim": 0.15}
        # Default triathlon split
        return {"swim": 0.20, "bike": 0.45, "run": 0.35}

    def _assign_days(
        self, disciplines: dict, period: PeriodizationType, goal: UserGoal
    ) -> list[tuple[str, str, bool]]:
        if period == PeriodizationType.RECOVERY:
            return [
                ("run", "easy", False),
                ("swim", "easy", False),
                ("bike", "easy", False),
                ("rest", "rest", False),
                ("run", "easy", False),
                ("bike", "easy", False),
                ("rest", "rest", False),
            ]

        if period == PeriodizationType.PEAK:
            return [
                ("swim", "threshold", True),
                ("bike", "intervals", True),
                ("run", "tempo", False),
                ("swim", "easy", False),
                ("bike", "long", True),
                ("run", "long", True),
                ("rest", "rest", False),
            ]

        return [
            ("swim", "technique", False),
            ("bike", "intervals" if period == PeriodizationType.BUILD else "endurance", True),
            ("run", "easy", False),
            ("swim", "endurance", False),
            ("bike", "long", True),
            ("run", "long", False),
            ("rest", "rest", False),
        ]

    def _discipline_tss_share(
        self, disciplines: dict, discipline: str, total_tss: float
    ) -> float:
        if discipline == "rest":
            return 0
        share = disciplines.get(discipline, 0.33)
        return total_tss * share * 1.2

    def _create_workout(
        self,
        workout_date: date,
        discipline: str,
        session_type: str,
        period: PeriodizationType,
        tss_target: float,
        is_key: bool,
        goal: UserGoal,
        week_num: int,
    ) -> PlannedWorkout:
        import uuid

        ftp = self.profile.ftp or 200
        run_ftp = self.profile.run_ftp or 4.5  # min/km
        swim_threshold = self.profile.swim_threshold or 100.0  # sec/100m

        if discipline == "rest":
            return PlannedWorkout(
                id=str(uuid.uuid4()),
                date=workout_date,
                discipline=Discipline.REST,
                name="Rest / Active Recovery",
                description="Full rest or very light movement (walk, yoga, stretching).",
                duration_target_secs=0,
                tss_target=0,
                rationale="Scheduled rest promotes supercompensation and tissue repair.",
                period_type=period,
            )

        templates = WORKOUT_TEMPLATES.get((discipline, session_type), WORKOUT_TEMPLATES.get((discipline, "endurance"), {}))
        name = templates.get("name", f"{discipline.title()} {session_type.title()}")
        description = templates.get("description", "")
        duration = max(1800, min(int(tss_target * 45), 14400))

        intervals = self._build_intervals(discipline, session_type, duration, ftp, run_ftp, swim_threshold)

        return PlannedWorkout(
            id=str(uuid.uuid4()),
            date=workout_date,
            discipline=Discipline(discipline) if discipline in [d.value for d in Discipline] else Discipline.BIKE,
            name=name,
            description=description,
            duration_target_secs=duration,
            tss_target=round(tss_target),
            intervals=intervals,
            zone_distribution=zone_distribution_recommendation(goal.goal_type.value, period.value),
            rationale=templates.get("rationale", ""),
            is_key_session=is_key,
            period_type=period,
        )

    def _build_intervals(
        self,
        discipline: str,
        session_type: str,
        duration: int,
        ftp: int,
        run_ftp: float,
        swim_threshold: float,
    ) -> list[WorkoutInterval]:
        if session_type in ("easy", "endurance", "long", "technique", "rest"):
            return [WorkoutInterval(
                duration_secs=duration,
                power_target=int(ftp * 0.65) if discipline == "bike" else None,
                rpe=5,
                description="Steady aerobic effort, conversational pace.",
            )]

        if session_type == "intervals" and discipline == "bike":
            warmup = WorkoutInterval(duration_secs=1200, power_target=int(ftp * 0.55), rpe=4, description="Warm-up")
            main_set = [
                WorkoutInterval(duration_secs=300, power_target=int(ftp * 1.10), rpe=8, description="5min VO2 interval")
                for _ in range(5)
            ]
            recoveries = [
                WorkoutInterval(duration_secs=180, power_target=int(ftp * 0.50), rpe=3, description="Recovery")
                for _ in range(5)
            ]
            cooldown = WorkoutInterval(duration_secs=600, power_target=int(ftp * 0.55), rpe=4, description="Cool-down")
            merged = [warmup]
            for m, r in zip(main_set, recoveries):
                merged.extend([m, r])
            merged.append(cooldown)
            return merged

        if session_type == "threshold" and discipline == "bike":
            return [
                WorkoutInterval(duration_secs=900, power_target=int(ftp * 0.60), rpe=5, description="Warm-up"),
                WorkoutInterval(duration_secs=1200, power_target=int(ftp * 0.97), rpe=8, description="Threshold block 1"),
                WorkoutInterval(duration_secs=300, power_target=int(ftp * 0.55), rpe=3, description="Rest"),
                WorkoutInterval(duration_secs=1200, power_target=int(ftp * 0.97), rpe=8, description="Threshold block 2"),
                WorkoutInterval(duration_secs=600, power_target=int(ftp * 0.55), rpe=4, description="Cool-down"),
            ]

        if session_type == "tempo" and discipline == "run":
            return [
                WorkoutInterval(duration_secs=900, rpe=4, description="Easy warm-up"),
                WorkoutInterval(duration_secs=1800, rpe=7, description="Tempo run at threshold pace"),
                WorkoutInterval(duration_secs=600, rpe=4, description="Cool-down"),
            ]

        if session_type == "threshold" and discipline == "swim":
            return [
                WorkoutInterval(duration_secs=600, rpe=4, description="Easy 400m warm-up"),
                WorkoutInterval(duration_secs=300, rpe=8, description="200m CSS effort"),
                WorkoutInterval(duration_secs=120, rpe=3, description="30s rest"),
                WorkoutInterval(duration_secs=300, rpe=8, description="200m CSS effort"),
                WorkoutInterval(duration_secs=120, rpe=3, description="30s rest"),
                WorkoutInterval(duration_secs=300, rpe=8, description="200m CSS effort"),
                WorkoutInterval(duration_secs=400, rpe=4, description="Easy cool-down"),
            ]

        return [WorkoutInterval(duration_secs=duration, rpe=6, description=f"{discipline.title()} {session_type}")]

    def _week_focus(
        self, period: PeriodizationType, goal: UserGoal, week_in_period: int, period_weeks: int
    ) -> str:
        focuses = {
            PeriodizationType.BASE: "Aerobic foundation building — high volume, low intensity",
            PeriodizationType.BUILD: "Lactate threshold and race-pace development",
            PeriodizationType.PEAK: "Sharpening and performance optimization",
            PeriodizationType.RACE: "Race preparation — taper and activation",
            PeriodizationType.RECOVERY: "Active recovery — promote supercompensation",
            PeriodizationType.TRANSITION: "Unstructured training — recharge mentally and physically",
        }
        return focuses.get(period, "General fitness development")

    def _coaching_notes(
        self, period: PeriodizationType, goal: UserGoal, target_tss: float, cycle_pos: int
    ) -> str:
        if cycle_pos == 3:
            return f"Recovery week: TSS target {round(target_tss)} — prioritize sleep, nutrition, and easy movement."
        if period == PeriodizationType.BASE:
            return f"Keep 80%+ of training in Z1-Z2. Target TSS: {round(target_tss)}. Resist the urge to go hard."
        if period == PeriodizationType.BUILD:
            return f"Include quality sessions. Monitor recovery between hard days. Target TSS: {round(target_tss)}."
        if period == PeriodizationType.PEAK:
            return f"Maintain intensity, reduce volume. You're nearly there. Target TSS: {round(target_tss)}."
        return f"Target TSS: {round(target_tss)}. Listen to your body."


WORKOUT_TEMPLATES: dict[tuple, dict] = {
    ("bike", "endurance"): {
        "name": "Aerobic Endurance Ride",
        "description": "Steady Z2 ride. Keep power 60-75% FTP, HR conversational. Focus on aerobic fat-burning adaptation.",
        "rationale": "Z2 training develops mitochondrial density and fat oxidation — the aerobic engine for all triathlon distances.",
    },
    ("bike", "intervals"): {
        "name": "VO2max Intervals",
        "description": "5×5min at 105-115% FTP with 3min recovery. This is your hardest session of the week.",
        "rationale": "Short, intense VO2max intervals raise your aerobic ceiling and improve power at threshold.",
    },
    ("bike", "threshold"): {
        "name": "FTP Threshold Blocks",
        "description": "2×20min at 95-100% FTP with 5min rest. Controlled, sustainable hard effort.",
        "rationale": "Sustained threshold work is the highest-ROI session for FTP improvement in trained cyclists.",
    },
    ("bike", "long"): {
        "name": "Long Aerobic Ride",
        "description": "Long Z1-Z2 ride. Keep HR and power conservative. Include some race-pace segments in last third.",
        "rationale": "Long rides build aerobic base, improve glycogen storage efficiency, and simulate race demands.",
    },
    ("run", "easy"): {
        "name": "Easy Recovery Run",
        "description": "Fully conversational pace. HR below 75% max. Focus on form — cadence 170-180 spm.",
        "rationale": "Easy runs promote blood flow and recovery while maintaining aerobic stimulus.",
    },
    ("run", "tempo"): {
        "name": "Tempo Run",
        "description": "20-30min at comfortably hard pace (85-90% max HR). Run tall, quick turnover.",
        "rationale": "Tempo running builds lactate clearance capacity and improves running economy at race pace.",
    },
    ("run", "long"): {
        "name": "Long Endurance Run",
        "description": "Long easy run at Z1-Z2 effort. Walk breaks permitted if HR rises. Include negative split.",
        "rationale": "Long runs develop slow-twitch fiber endurance, fat adaptation, and mental resilience.",
    },
    ("swim", "technique"): {
        "name": "Technique & Drills Session",
        "description": "400m warm-up, 800m drill sets (catch-up, fingertip drag, kick sets), 400m cool-down.",
        "rationale": "Efficient swim technique pays exponential dividends at every triathlon distance.",
    },
    ("swim", "endurance"): {
        "name": "Aerobic Swim",
        "description": "Continuous or short-rest sets at CSS+10sec/100m. Focus on stroke count and bilateral breathing.",
        "rationale": "Aerobic swim builds swim-specific fitness and pacing sense for open-water racing.",
    },
    ("swim", "threshold"): {
        "name": "CSS Threshold Sets",
        "description": "Main set: 3-5×200m at Critical Swim Speed with 30s rest. Controlled breathing.",
        "rationale": "CSS training directly targets swim threshold pace, the key predictor of triathlon swim performance.",
    },
}
