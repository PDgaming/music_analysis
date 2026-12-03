from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import re


UNKNOWN = "Unknown"
FEAT_PATTERN = re.compile(
    r"\s*[\(\[]?(?:feat\.?|ft\.?|featuring)\s+[^\)\]]+[\)\]]?",
    re.IGNORECASE,
)
SUFFIX_PATTERN = re.compile(
    r"\s*[\(\[][^)\]]*(?:remaster(?:ed)?|live|demo|edit|version|mix|mono|stereo|official|lyric|audio|music video|hd|4k|creditless)[^)\]]*[\)\]]",
    re.IGNORECASE,
)
SEPARATORS = re.compile(r"\s+-\s+|\s+[–—]\s+|\s+\|\s+")


def _clean(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, list):
        value = value[0] if value else None
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def normalize_text(value: object) -> str:
    text = _clean(value)
    if not text:
        return ""
    text = text.casefold()
    text = FEAT_PATTERN.sub("", text)
    text = SUFFIX_PATTERN.sub("", text)
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def track_key(title: object, artist: object) -> str:
    return f"{normalize_text(title)}::{normalize_text(artist)}"


@dataclass
class MatchResult:
    matched: list[dict] = field(default_factory=list)
    unmatched: list[dict] = field(default_factory=list)


def _filename_title_artist(file_path: object) -> tuple[str | None, str | None]:
    name = _clean(file_path)
    if not name:
        return None, None
    stem = Path(name).stem
    stem = re.sub(r"\[[^\]]*\]", " ", stem)
    stem = re.sub(r"\s+", " ", stem).strip(" -_")
    parts = [p.strip() for p in SEPARATORS.split(stem, maxsplit=1) if p.strip()]
    if len(parts) == 2:
        return parts[0], parts[1]
    return stem or None, None


def _song_identity(song: dict) -> dict:
    title = _clean(song.get("title"))
    artist = _clean(song.get("artist"))
    file_title, file_artist = _filename_title_artist(song.get("file"))
    return {
        **song,
        "title": title or file_title,
        "artist": artist or file_artist,
        "album": _clean(song.get("album")),
        "genre": _clean(song.get("genre")),
    }


def build_library_index(library: list[dict]) -> dict:
    by_track: dict[str, dict] = {}
    title_buckets: dict[str, list[dict]] = defaultdict(list)
    for song in library:
        ident = _song_identity(song)
        title = ident.get("title")
        artist = ident.get("artist")
        if not title:
            continue
        norm_title = normalize_text(title)
        norm_artist = normalize_text(artist)
        if norm_title and norm_artist:
            key = f"{norm_title}::{norm_artist}"
            by_track.setdefault(key, ident)
        if norm_title:
            title_buckets[norm_title].append(ident)
    by_title = {
        title: songs[0]
        for title, songs in title_buckets.items()
        if len({normalize_text(s.get("artist")) for s in songs}) == 1
    }
    return {"by_track": by_track, "by_title": by_title}


def _extract_title_artist(event: dict) -> tuple[str | None, str | None]:
    data = event.get("raw") or {}
    raw_title = _clean(data.get("title")) or _clean(event.get("title"))
    artist = _clean(data.get("artist")) or _clean(data.get("album_artist"))
    if not raw_title:
        return None, artist

    if artist:
        return raw_title, artist

    parts = [p.strip() for p in SEPARATORS.split(raw_title, maxsplit=1) if p.strip()]
    if len(parts) == 2:
        song, artist_from_title = parts
        return song, artist_from_title

    return raw_title, artist


def match_events(events: list[dict], library_index: dict) -> MatchResult:
    result = MatchResult()
    by_track = library_index.get("by_track", {})
    by_title = library_index.get("by_title", {})
    for event in events:
        title, artist = _extract_title_artist(event)
        candidates = []
        if title or artist:
            candidates.append((title, artist))
            if title and artist:
                candidates.append((artist, title))  # handle artist-title vs title-artist

        song = None
        for cand_title, cand_artist in candidates:
            key = track_key(cand_title, cand_artist)
            song = by_track.get(key)
            if song:
                title, artist = cand_title, cand_artist
                break

        if not song:
            for cand_title, _ in candidates:
                norm_title = normalize_text(cand_title)
                if norm_title and norm_title in by_title:
                    song = by_title[norm_title]
                    title = cand_title
                    artist = _clean(song.get("artist")) or artist
                    break

        enriched = {
            **event,
            "title": title or _clean(event.get("title")) or UNKNOWN,
            "artist": artist or UNKNOWN,
            "album": UNKNOWN,
            "genre": UNKNOWN,
            "file": None,
            "matched": bool(song),
        }
        if song:
            enriched["title"] = _clean(song.get("title")) or enriched["title"]
            enriched["artist"] = _clean(song.get("artist")) or enriched["artist"]
            enriched["album"] = _clean(song.get("album")) or UNKNOWN
            enriched["genre"] = _clean(song.get("genre")) or UNKNOWN
            enriched["file"] = song.get("file")
            result.matched.append(enriched)
        else:
            result.unmatched.append(enriched)
    return result


def _duration_seconds(event: dict) -> float:
    value = event.get("duration_seconds", 0)
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def aggregate(events: list[dict], fields: list[str], min_play_seconds: float = 0) -> list[dict]:
    stats: dict[tuple, dict] = defaultdict(
        lambda: {"duration_seconds": 0.0, "plays": 0}
    )
    for event in events:
        duration = _duration_seconds(event)
        if duration < min_play_seconds:
            continue
        key = tuple(_clean(event.get(field)) or UNKNOWN for field in fields)
        if any(value == UNKNOWN for value in key):
            continue
        stats[key]["duration_seconds"] += duration
        stats[key]["plays"] += 1

    rows = [
        {"key": key, **value}
        for key, value in stats.items()
    ]
    rows.sort(key=lambda row: (-row["duration_seconds"], -row["plays"], row["key"]))
    return rows


def _to_local(timestamp: datetime, tzinfo) -> datetime:
    if timestamp.tzinfo is None:
        return timestamp.replace(tzinfo=tzinfo)
    return timestamp.astimezone(tzinfo)


def compute_recap(
    match_result: MatchResult,
    tzinfo,
    min_play_seconds: float = 0,
    top_n: int = 10,
) -> dict:
    events = [e for e in match_result.matched if _duration_seconds(e) >= min_play_seconds]
    all_considered = match_result.matched + match_result.unmatched

    total_seconds = sum(_duration_seconds(e) for e in events)
    play_count = len(events)
    unique_tracks = len({track_key(e.get("title"), e.get("artist")) for e in events})
    unique_artists = len({normalize_text(e.get("artist")) for e in events if normalize_text(e.get("artist"))})
    unique_albums = len({normalize_text(e.get("album")) for e in events if normalize_text(e.get("album"))})
    unique_genres = len({normalize_text(e.get("genre")) for e in events if normalize_text(e.get("genre"))})

    day_totals: Counter[str] = Counter()
    hour_totals: Counter[int] = Counter()
    weekday_totals: Counter[str] = Counter()
    active_days: set[str] = set()

    for event in events:
        ts = event.get("timestamp")
        if not isinstance(ts, datetime):
            continue
        local = _to_local(ts, tzinfo)
        day = local.strftime("%Y-%m-%d")
        active_days.add(day)
        day_totals[day] += _duration_seconds(event)
        hour_totals[local.hour] += _duration_seconds(event)
        weekday_totals[local.strftime("%A")] += _duration_seconds(event)

    busiest_day = None
    if day_totals:
        day, seconds = day_totals.most_common(1)[0]
        busiest_day = {"day": day, "duration_seconds": seconds}

    busiest_hour = None
    if hour_totals:
        hour, seconds = hour_totals.most_common(1)[0]
        busiest_hour = {"hour": hour, "duration_seconds": seconds}

    busiest_weekday = None
    if weekday_totals:
        weekday, seconds = weekday_totals.most_common(1)[0]
        busiest_weekday = {"weekday": weekday, "duration_seconds": seconds}

    sorted_days = sorted(active_days)
    longest_streak = 0
    current_streak = 0
    previous = None
    for day_str in sorted_days:
        day_dt = datetime.strptime(day_str, "%Y-%m-%d").date()
        if previous and (day_dt - previous).days == 1:
            current_streak += 1
        else:
            current_streak = 1
        longest_streak = max(longest_streak, current_streak)
        previous = day_dt

    avg_daily_seconds = total_seconds / len(active_days) if active_days else 0.0

    unmatched_titles = Counter(
        (_clean(e.get("title")) or UNKNOWN)
        for e in match_result.unmatched
    )

    def top(fields: list[str]) -> list[dict]:
        rows = aggregate(events, fields, min_play_seconds=0)[:top_n]
        for row in rows:
            row["share"] = (row["duration_seconds"] / total_seconds) if total_seconds else 0.0
        return rows

    return {
        "headline": {
            "total_seconds": total_seconds,
            "play_count": play_count,
            "unique_tracks": unique_tracks,
            "unique_artists": unique_artists,
            "unique_albums": unique_albums,
            "unique_genres": unique_genres,
            "active_days": len(active_days),
            "avg_daily_seconds": avg_daily_seconds,
        },
        "top_songs": top(["title", "artist"]),
        "top_artists": top(["artist"]),
        "top_albums": top(["album", "artist"]),
        "top_genres": top(["genre"]),
        "patterns": {
            "busiest_day": busiest_day,
            "busiest_hour": busiest_hour,
            "busiest_weekday": busiest_weekday,
            "longest_streak_days": longest_streak,
            "hourly_seconds": [hour_totals.get(h, 0.0) for h in range(24)],
            "weekday_seconds": [
                {"weekday": day, "duration_seconds": weekday_totals.get(day, 0.0)}
                for day in [
                    "Monday",
                    "Tuesday",
                    "Wednesday",
                    "Thursday",
                    "Friday",
                    "Saturday",
                    "Sunday",
                ]
            ],
            "daily_seconds": [
                {"day": day, "duration_seconds": day_totals[day]}
                for day in sorted(day_totals)
            ],
        },
        "quality": {
            "events_fetched": len(all_considered),
            "matched_events": len(match_result.matched),
            "unmatched_events": len(match_result.unmatched),
            "match_rate": (len(match_result.matched) / len(all_considered)) if all_considered else 0.0,
            "top_unmatched_titles": unmatched_titles.most_common(5),
        },
    }
