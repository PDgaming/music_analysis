from __future__ import annotations

from mpd import MPDClient


class MPDData:
    def __init__(self, host: str = "localhost", port: int = 6600) -> None:
        self.host = host
        self.port = port
        self.client = MPDClient()

    def connect(self) -> None:
        self.client.connect(self.host, self.port)

    def get_library(self) -> list[dict]:
        library = self.client.listallinfo()
        songs = []
        for song in library:
            if not isinstance(song, dict) or "file" not in song:
                continue
            songs.append(
                {
                    "title": song.get("title"),
                    "artist": song.get("artist"),
                    "album": song.get("album"),
                    "genre": song.get("genre"),
                    "file": song.get("file"),
                }
            )
        return songs

    def disconnect(self) -> None:
        try:
            self.client.close()
        finally:
            try:
                self.client.disconnect()
            except Exception:
                pass

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.disconnect()
