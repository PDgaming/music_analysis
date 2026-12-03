from aw_client import ActivityWatchClient
from aw_transform import merge_events_by_keys, sort_by_duration


class AW_Data:
    def __init__(self, bucket_id) -> None:
        self.client = ActivityWatchClient("music-recap")
        self.bucket_id = bucket_id
        self.events = []

    def get_events(self):
        self.events = self.client.get_events(self.bucket_id, limit=-1)

        return [
            {
                "title": event["data"]["title"],
                "duration": event["duration"],
                "timestamp": event["timestamp"],
            }
            for event in self.events
        ]
