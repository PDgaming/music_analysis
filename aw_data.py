from __future__ import annotations

from datetime import datetime

from aw_client import ActivityWatchClient


class AWData:
    def __init__(self, bucket_id: str, client_name: str = "music-recap") -> None:
        self.client = ActivityWatchClient(client_name)
        self.bucket_id = bucket_id

    def get_events(
        self, start: datetime | None = None, end: datetime | None = None
    ) -> list[dict]:
        events = self.client.get_events(
            self.bucket_id, limit=-1, start=start, end=end
        )
        normalized = []
        for event in events:
            data = event.get("data", {}) if hasattr(event, "get") else event.data
            duration = event["duration"] if hasattr(event, "__getitem__") else event.duration
            timestamp = event["timestamp"] if hasattr(event, "__getitem__") else event.timestamp
            title = data.get("title") if isinstance(data, dict) else None
            if not title:
                continue
            seconds = (
                duration.total_seconds()
                if hasattr(duration, "total_seconds")
                else float(duration)
            )
            if seconds <= 0:
                continue
            normalized.append(
                {
                    "title": str(title),
                    "duration_seconds": seconds,
                    "timestamp": timestamp,
                    "raw": data if isinstance(data, dict) else {},
                }
            )
        return normalized
