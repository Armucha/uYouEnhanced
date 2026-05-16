"""Evidence-based sports science calculations for endurance training."""

import math
from typing import Optional


# PMC (Performance Management Chart) constants
CTL_DECAY = math.exp(-1 / 42)   # 42-day time constant
ATL_DECAY = math.exp(-1 / 7)    # 7-day time constant


def calculate_tss_from_power(
    duration_secs: int,
    normalized_power: float,
    ftp: int,
    intensity_factor: float = None,
) -> float:
    if intensity_factor is None:
        intensity_factor = normalized_power / ftp
    return (duration_secs * normalized_power * intensity_factor) / (ftp * 3600) * 100


def calculate_tss_from_hr(
    duration_secs: int,
    avg_hr: float,
    lthr: int,
    hrr: float = 0.0,
) -> float:
    hr_ratio = avg_hr / lthr
    return (duration_secs / 3600) * (hr_ratio ** 2) * 100


def calculate_run_tss(
    duration_secs: int,
    distance_m: float,
    run_ftp_pace_per_km: float,  # seconds per km at threshold
) -> float:
    actual_pace = (duration_secs / 60) / (distance_m / 1000)  # min/km
    pace_ratio = run_ftp_pace_per_km / actual_pace
    intensity = pace_ratio ** 1.06  # Skiba's rTSS formula approximation
    return (duration_secs / 3600) * (intensity ** 2) * 100


def calculate_swim_tss(
    duration_secs: int,
    distance_m: float,
    swim_threshold_pace_per_100m: float,  # seconds per 100m at threshold
) -> float:
    actual_pace = (duration_secs / 60) / (distance_m / 100)  # min/100m
    pace_ratio = swim_threshold_pace_per_100m / (actual_pace * 60)
    intensity = pace_ratio
    return (duration_secs / 3600) * (intensity ** 2) * 100


def update_pmc(
    previous_ctl: float,
    previous_atl: float,
    todays_tss: float,
) -> tuple[float, float, float]:
    new_ctl = previous_ctl * CTL_DECAY + todays_tss * (1 - CTL_DECAY)
    new_atl = previous_atl * ATL_DECAY + todays_tss * (1 - ATL_DECAY)
    new_tsb = new_ctl - new_atl
    return new_ctl, new_atl, new_tsb


def estimate_vo2max_from_ftp(ftp_watts: int, weight_kg: float) -> float:
    return (ftp_watts / weight_kg) * 10.8 + 7


def estimate_ftp_from_20min_power(twenty_min_avg: float) -> float:
    return twenty_min_avg * 0.95


def estimate_vdot(race_time_secs: int, distance_m: float) -> float:
    t_minutes = race_time_secs / 60
    v = distance_m / 1000 / t_minutes  # km/min
    vo2 = -4.60 + 0.182258 * v + 0.000104 * v ** 2
    pvo2 = 0.8 + 0.1894393 * math.exp(-0.012778 * t_minutes) + 0.2989558 * math.exp(-0.1932605 * t_minutes)
    return vo2 / pvo2


def optimal_tsb_for_race(race_importance: str = "A") -> tuple[float, float]:
    """Returns (min_tsb, max_tsb) optimal range for race day."""
    ranges = {
        "A": (5, 25),
        "B": (0, 15),
        "C": (-5, 10),
    }
    return ranges.get(race_importance, (5, 25))


def ramp_rate_risk(ctl_change_per_week: float) -> str:
    """Assess injury risk based on ATL ramp rate (Gabbett et al.)."""
    if abs(ctl_change_per_week) < 5:
        return "low"
    elif abs(ctl_change_per_week) < 8:
        return "moderate"
    elif abs(ctl_change_per_week) < 12:
        return "elevated"
    return "high"


def chronic_acute_ratio(ctl: float, atl: float) -> float:
    """Acute:Chronic workload ratio (ACWR). Optimal: 0.8-1.3."""
    if ctl == 0:
        return 0.0
    return atl / ctl


def zone_distribution_recommendation(
    goal_type: str, period: str
) -> dict[str, float]:
    """Returns recommended % time in each zone (Z1-Z5) based on polarized/pyramidal model."""
    distributions = {
        ("endurance_improvement", "base"): {"Z1": 0.70, "Z2": 0.20, "Z3": 0.05, "Z4": 0.04, "Z5": 0.01},
        ("ftp_development", "build"): {"Z1": 0.50, "Z2": 0.15, "Z3": 0.10, "Z4": 0.20, "Z5": 0.05},
        ("race_preparation", "peak"): {"Z1": 0.55, "Z2": 0.10, "Z3": 0.05, "Z4": 0.20, "Z5": 0.10},
        ("race_preparation", "base"): {"Z1": 0.75, "Z2": 0.15, "Z3": 0.05, "Z4": 0.04, "Z5": 0.01},
        ("recovery_management", "recovery"): {"Z1": 0.90, "Z2": 0.09, "Z3": 0.01, "Z4": 0.00, "Z5": 0.00},
    }
    default = {"Z1": 0.65, "Z2": 0.20, "Z3": 0.08, "Z4": 0.05, "Z5": 0.02}
    return distributions.get((goal_type, period), default)


def estimate_race_time(
    discipline: str,
    distance_m: float,
    current_threshold: float,
    fitness_ctl: float,
) -> Optional[float]:
    """Rough race time estimate in seconds."""
    if discipline == "bike" and distance_m > 0 and current_threshold > 0:
        avg_power = current_threshold * 0.82  # ~82% FTP for long efforts
        speed_ms = (avg_power / 75) ** (1 / 3) * 3.6 / 3.6
        return distance_m / max(speed_ms, 1)
    return None


def calculate_training_monotony(daily_tss_values: list[float]) -> float:
    """Banister's training monotony. Lower is better (< 2.0 recommended)."""
    if not daily_tss_values:
        return 0.0
    mean = sum(daily_tss_values) / len(daily_tss_values)
    variance = sum((x - mean) ** 2 for x in daily_tss_values) / len(daily_tss_values)
    std = math.sqrt(variance) if variance > 0 else 1
    return mean / std


def calculate_training_strain(
    weekly_tss: float, monotony: float
) -> float:
    """Banister's training strain = weekly TSS × monotony."""
    return weekly_tss * monotony
