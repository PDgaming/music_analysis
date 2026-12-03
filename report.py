from __future__ import annotations

from datetime import timedelta


def format_duration(seconds: float) -> str:
    seconds = max(0, int(seconds))
    td = timedelta(seconds=seconds)
    total_hours = td.days * 24 + td.seconds // 3600
    minutes = (td.seconds % 3600) // 60
    if total_hours > 0:
        return f"{total_hours}h {minutes:02d}m"
    secs = td.seconds % 60
    return f"{minutes}m {secs:02d}s"


def _format_share(share: float) -> str:
    return f"{share * 100:.1f}%"


def _render_table(headers: list[str], rows: list[list[str]]) -> str:
    if not rows:
        return "  No data"
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    line = "  " + "  ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    sep = "  " + "  ".join("-" * widths[i] for i in range(len(headers)))
    body = [
        "  " + "  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row))
        for row in rows
    ]
    return "\n".join([line, sep, *body])


def _ranking_rows(items: list[dict], key_labels: list[str]) -> list[list[str]]:
    rows = []
    for idx, item in enumerate(items, start=1):
        label = " - ".join(str(item["key"][i]) for i in range(len(key_labels)))
        rows.append(
            [
                str(idx),
                label,
                format_duration(item["duration_seconds"]),
                str(item["plays"]),
                _format_share(item.get("share", 0.0)),
            ]
        )
    return rows


class ReportRenderer:
    def render(self, recap: dict, time_range) -> str:
        h = recap["headline"]
        q = recap["quality"]
        p = recap["patterns"]

        lines: list[str] = []
        lines.append("Music Recap")
        lines.append("=" * 11)
        lines.append(f"Period: {time_range.label}")
        if time_range.start or time_range.end:
            start = time_range.start.date().isoformat() if time_range.start else "..."
            end = time_range.end.date().isoformat() if time_range.end else "..."
            lines.append(f"Window: {start} to {end}")
        lines.append("")

        lines.append("Headline")
        lines.append("-" * 8)
        lines.append(f"Listening time : {format_duration(h['total_seconds'])}")
        lines.append(f"Play events    : {h['play_count']}")
        lines.append(f"Unique tracks  : {h['unique_tracks']}")
        lines.append(f"Unique artists : {h['unique_artists']}")
        lines.append(f"Unique albums  : {h['unique_albums']}")
        lines.append(f"Unique genres  : {h['unique_genres']}")
        lines.append(f"Active days    : {h['active_days']}")
        lines.append(f"Avg / day      : {format_duration(h['avg_daily_seconds'])}")
        lines.append("")

        def section(title: str, items: list[dict], labels: list[str]):
            lines.append(title)
            lines.append("-" * len(title))
            rows = _ranking_rows(items, labels)
            lines.append(_render_table(["#", "Name", "Time", "Plays", "Share"], rows))
            lines.append("")

        section("Top Songs", recap["top_songs"], ["title", "artist"])
        section("Top Artists", recap["top_artists"], ["artist"])
        section("Top Albums", recap["top_albums"], ["album", "artist"])
        section("Top Genres", recap["top_genres"], ["genre"])

        lines.append("Listening Patterns")
        lines.append("-" * 18)
        if p["busiest_day"]:
            lines.append(
                f"Busiest day    : {p['busiest_day']['day']} ({format_duration(p['busiest_day']['duration_seconds'])})"
            )
        else:
            lines.append("Busiest day    : No data")
        if p["busiest_hour"]:
            hour = p["busiest_hour"]["hour"]
            lines.append(
                f"Busiest hour   : {hour:02d}:00 ({format_duration(p['busiest_hour']['duration_seconds'])})"
            )
        else:
            lines.append("Busiest hour   : No data")
        if p["busiest_weekday"]:
            lines.append(
                f"Busiest weekday: {p['busiest_weekday']['weekday']} ({format_duration(p['busiest_weekday']['duration_seconds'])})"
            )
        else:
            lines.append("Busiest weekday: No data")
        lines.append(f"Longest streak : {p['longest_streak_days']} day(s)")
        lines.append("")

        lines.append("Data Quality")
        lines.append("-" * 12)
        lines.append(f"Events fetched : {q['events_fetched']}")
        lines.append(f"Matched events : {q['matched_events']}")
        lines.append(f"Unmatched      : {q['unmatched_events']}")
        lines.append(f"Match rate     : {q['match_rate'] * 100:.1f}%")
        if q["top_unmatched_titles"]:
            lines.append("Top unmatched  :")
            for title, count in q["top_unmatched_titles"]:
                lines.append(f"  - {title} ({count})")
        else:
            lines.append("Top unmatched  : None")

        return "\n".join(lines)
