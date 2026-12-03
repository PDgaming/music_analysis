from __future__ import annotations

from analytics import build_library_index, compute_recap, match_events
from aw_data import AWData
from config import (
    BUCKET_ID,
    END_DATE,
    GENERATE_WEB_REPORT,
    MIN_PLAY_SECONDS,
    MPD_HOST,
    MPD_PORT,
    PERIOD,
    START_DATE,
    TOP_N,
    TZ,
    WEB_REPORT_DIR,
    resolve_time_range,
)
from mpd_data import MPDData
from report import ReportRenderer
from web_report import WebReportRenderer


class MusicRecap:
    def __init__(self) -> None:
        self.aw_client = AWData(BUCKET_ID)
        self.mpd_client = MPDData(MPD_HOST, MPD_PORT)
        self.renderer = ReportRenderer()

    def run(self) -> str:
        time_range = resolve_time_range(PERIOD, START_DATE, END_DATE, TZ)
        from config import _resolve_tz

        tzinfo = _resolve_tz(TZ)
        events = self.aw_client.get_events(start=time_range.start, end=time_range.end)

        with self.mpd_client as mpd:
            library = mpd.get_library()

        library_index = build_library_index(library)
        match_result = match_events(events, library_index)
        recap = compute_recap(
            match_result,
            tzinfo=tzinfo,
            min_play_seconds=MIN_PLAY_SECONDS,
            top_n=TOP_N,
        )
        if GENERATE_WEB_REPORT:
            web_path = WebReportRenderer(WEB_REPORT_DIR).render(recap, time_range)
            print(f"Web report: {web_path}")
        return self.renderer.render(recap, time_range)


def main() -> None:
    recap = MusicRecap()
    print(recap.run())


if __name__ == "__main__":
    main()
