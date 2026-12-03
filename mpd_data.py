from mpd import MPDClient


class MPD_Data:
    def __init__(self):
        self.client = MPDClient()

    def connect(self):
        self.client.connect("localhost", 6600)

    def get_library(self):
        library = self.client.listallinfo()
        songs = []
        for song in library:
            if "file" in song:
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

    def disconnect(self):
        self.client.disconnect()
