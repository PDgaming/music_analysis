from aw_data import AW_Data
from mpd_data import MPD_Data
from collections import defaultdict


BUCKET_ID = "aw-watcher-music_archlinux"


class MusicRecap:
    def __init__(self):
        self.awClient = AW_Data(BUCKET_ID)
        self.mpdClient = MPD_Data()
        self.mpdClient.connect()

        self.awEvents = []
        self.songs = []

        self.songs_lookup = {}

    def collect_data(self):
        self.awEvents = self.awClient.get_events()
        self.songs = self.mpdClient.get_library()

    def match_tracks(self):
        for song in self.songs:
            title = song.get("title")
            artist = song.get("artist")

            if title and artist:
                key = " ".join(f"{title} - {artist}".casefold().split())
                self.songs_lookup[key] = song

        for event in self.awEvents:
            key = " ".join(event.get("title", "").casefold().split())

            song = self.songs_lookup.get(key)

            if song:
                event["artist"] = song.get("artist")
                event["album"] = song.get("album")
                event["genre"] = song.get("genre")
                event["file"] = song.get("file")

    def aggregate(self, fields):
        stats = defaultdict(lambda: {"duration": 0, "plays": 0})

        for event in self.awEvents:
            key = tuple(event.get(field) for field in fields)

            if any(not value for value in key):
                continue

            stats[key]["duration"] += event["duration"].total_seconds()
            stats[key]["plays"] += 1

        return stats

    def get_top(self, fields, limit=10):
        stats = self.aggregate(fields)

        return sorted(
            stats.items(), key=lambda item: item[1]["duration"], reverse=True
        )[:limit]

    def generate_report(self, stats):
        for index, (key, data) in enumerate(stats, start=1):
            print(
                f"{index}. {' - '.join(key)} | "
                f"{data['duration'] / 3600:.2f} hours | "
                f"{data['plays']} events"
            )

    def main(self):
        self.collect_data()
        self.match_tracks()

        top_songs = self.get_top(["title", "artist"], limit=10)

        self.generate_report(top_songs)


if __name__ == "__main__":
    music_recap = MusicRecap()
    music_recap.main()
