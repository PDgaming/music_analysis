# music-analysis

Local CLI music recap built from ActivityWatch `aw-watcher-mpd`/music bucket events and MPD library metadata.

## Setup

```bash
uv sync
# or
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
```

## Configure

Edit top-of-file variables in `config.py`:

- `BUCKET_ID` - ActivityWatch bucket ID.
- `MPD_HOST`, `MPD_PORT` - MPD connection.
- `PERIOD` - `all`, `7d`, `30d`, `90d`, `this-month`, `this-year`, `last-year`, or any `Nd`.
- `START_DATE`, `END_DATE` - `YYYY-MM-DD` or `None`; override `PERIOD` bounds. `END_DATE` is inclusive end-of-day.
- `TZ` - `local` or an IANA timezone name.
- `TOP_N`, `MIN_PLAY_SECONDS` - report/analytics tuning.

## Run

```bash
uv run python main.py
```

The report includes headline stats, top songs/artists/albums/genres, listening patterns, and data-quality/match diagnostics.
