"""Intervals.icu API client for ingesting athlete data."""

import httpx
from datetime import date, timedelta
from typing import Optional
import logging

from config import settings
from models.athlete import AthleteProfile, FitnessMetrics, WellnessData, PowerCurve
from models.training import CompletedActivity

logger = logging.getLogger(__name__)

BASE_URL = "https://intervals.icu/api/v1"


class IntervalsClient:
    def __init__(self, api_key: str = None, athlete_id: str = None):
        self.api_key = api_key or settings.intervals_api_key
        self.athlete_id = athlete_id or settings.intervals_athlete_id
        self.auth = ("API_KEY", self.api_key)

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            auth=self.auth,
            timeout=30.0,
            headers={"Content-Type": "application/json"},
        )

    async def get_athlete(self) -> AthleteProfile:
        async with self._client() as client:
            r = await client.get(f"{BASE_URL}/athlete/{self.athlete_id}")
            r.raise_for_status()
            data = r.json()
            return AthleteProfile(
                id=str(data.get("id", self.athlete_id)),
                name=data.get("name", "Athlete"),
                email=data.get("email"),
                sex=data.get("sex"),
                weight=data.get("weight"),
                ftp=data.get("ftp"),
                lthr=data.get("lthr"),
                run_ftp=data.get("run_ftp"),
                swim_threshold=data.get("swim_threshold"),
                timezone=data.get("timezone"),
            )

    async def get_fitness_history(
        self, oldest: date = None, newest: date = None
    ) -> list[FitnessMetrics]:
        if oldest is None:
            oldest = date.today() - timedelta(days=180)
        if newest is None:
            newest = date.today()

        async with self._client() as client:
            r = await client.get(
                f"{BASE_URL}/athlete/{self.athlete_id}/fitness",
                params={"oldest": oldest.isoformat(), "newest": newest.isoformat()},
            )
            r.raise_for_status()
            raw = r.json()

        metrics = []
        for item in raw:
            try:
                ctl = item.get("ctl") or 0.0
                atl = item.get("atl") or 0.0
                metrics.append(
                    FitnessMetrics(
                        date=date.fromisoformat(item["date"]),
                        ctl=ctl,
                        atl=atl,
                        tsb=ctl - atl,
                        ctl_run=item.get("run_ctl"),
                        atl_run=item.get("run_atl"),
                        ctl_ride=item.get("ride_ctl"),
                        atl_ride=item.get("ride_atl"),
                        ctl_swim=item.get("swim_ctl"),
                        atl_swim=item.get("swim_atl"),
                        ramprate=item.get("rampRate"),
                    )
                )
            except Exception as e:
                logger.warning(f"Skipping fitness record: {e}")
        return metrics

    async def get_wellness(
        self, oldest: date = None, newest: date = None
    ) -> list[WellnessData]:
        if oldest is None:
            oldest = date.today() - timedelta(days=90)
        if newest is None:
            newest = date.today()

        async with self._client() as client:
            r = await client.get(
                f"{BASE_URL}/athlete/{self.athlete_id}/wellness",
                params={"oldest": oldest.isoformat(), "newest": newest.isoformat()},
            )
            r.raise_for_status()
            raw = r.json()

        result = []
        for item in raw:
            try:
                result.append(
                    WellnessData(
                        date=date.fromisoformat(item["id"]),
                        hrv=item.get("hrv"),
                        rhr=item.get("restingHR"),
                        sleep_secs=item.get("sleepSecs"),
                        sleep_quality=item.get("sleepQuality"),
                        fatigue=item.get("fatigue"),
                        mood=item.get("mood"),
                        motivation=item.get("motivation"),
                        soreness=item.get("soreness"),
                        weight=item.get("weight"),
                        kcal_intake=item.get("kcalConsumed"),
                        notes=item.get("notes"),
                    )
                )
            except Exception as e:
                logger.warning(f"Skipping wellness record: {e}")
        return result

    async def get_activities(
        self, oldest: date = None, newest: date = None
    ) -> list[CompletedActivity]:
        if oldest is None:
            oldest = date.today() - timedelta(days=90)
        if newest is None:
            newest = date.today()

        async with self._client() as client:
            r = await client.get(
                f"{BASE_URL}/athlete/{self.athlete_id}/activities",
                params={
                    "oldest": oldest.isoformat(),
                    "newest": newest.isoformat(),
                },
            )
            r.raise_for_status()
            raw = r.json()

        activities = []
        for item in raw:
            try:
                activities.append(
                    CompletedActivity(
                        id=str(item.get("id", "")),
                        date=date.fromisoformat(item["start_date_local"][:10]),
                        name=item.get("name", ""),
                        sport_type=item.get("type", ""),
                        distance=item.get("distance"),
                        moving_time=item.get("moving_time"),
                        elapsed_time=item.get("elapsed_time"),
                        total_elevation_gain=item.get("total_elevation_gain"),
                        average_speed=item.get("average_speed"),
                        average_heartrate=item.get("average_heartrate"),
                        max_heartrate=item.get("max_heartrate"),
                        average_watts=item.get("average_watts"),
                        normalized_power=item.get("weighted_average_watts"),
                        tss=item.get("icu_training_load"),
                        if_score=item.get("icu_intensity"),
                        training_load=item.get("icu_training_load"),
                        suffer_score=item.get("suffer_score"),
                        calories=item.get("calories"),
                        perceived_exertion=item.get("perceived_exertion"),
                        description=item.get("description"),
                    )
                )
            except Exception as e:
                logger.warning(f"Skipping activity: {e}")
        return activities

    async def get_power_curves(
        self, sport_type: str = "Ride", start: date = None
    ) -> list[PowerCurve]:
        if start is None:
            start = date.today() - timedelta(days=90)

        async with self._client() as client:
            r = await client.get(
                f"{BASE_URL}/athlete/{self.athlete_id}/power_curves",
                params={"start": start.isoformat(), "type": sport_type},
            )
            r.raise_for_status()
            raw = r.json()

        curves = []
        for item in raw:
            try:
                values = {}
                secs = item.get("secs", [])
                watts = item.get("watts", [])
                for s, w in zip(secs, watts):
                    values[str(s)] = w
                curves.append(
                    PowerCurve(
                        date=date.fromisoformat(item["start_date"][:10]),
                        sport_type=sport_type,
                        values=values,
                    )
                )
            except Exception as e:
                logger.warning(f"Skipping power curve: {e}")
        return curves

    async def get_planned_events(
        self, oldest: date = None, newest: date = None
    ) -> list[dict]:
        if oldest is None:
            oldest = date.today()
        if newest is None:
            newest = date.today() + timedelta(days=90)

        async with self._client() as client:
            r = await client.get(
                f"{BASE_URL}/athlete/{self.athlete_id}/events",
                params={"oldest": oldest.isoformat(), "newest": newest.isoformat()},
            )
            r.raise_for_status()
            return r.json()

    async def create_event(self, event: dict) -> dict:
        async with self._client() as client:
            r = await client.post(
                f"{BASE_URL}/athlete/{self.athlete_id}/events",
                json=event,
            )
            r.raise_for_status()
            return r.json()

    async def delete_event(self, event_id: int) -> None:
        async with self._client() as client:
            r = await client.delete(
                f"{BASE_URL}/athlete/{self.athlete_id}/events/{event_id}"
            )
            r.raise_for_status()
