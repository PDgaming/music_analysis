from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path


class WebReportRenderer:
    def __init__(self, output_dir: str = "web_report") -> None:
        self.output_dir = Path(output_dir)

    def render(self, recap: dict, time_range) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "generated_at": datetime.now().astimezone().isoformat(),
            "period": {
                "label": time_range.label,
                "start": time_range.start.date().isoformat() if time_range.start else None,
                "end": time_range.end.date().isoformat() if time_range.end else None,
            },
            "recap": recap,
        }
        data_js = "window.RECAP_DATA = " + json.dumps(payload, ensure_ascii=False, default=str) + ";\n"
        (self.output_dir / "data.js").write_text(data_js, encoding="utf-8")
        (self.output_dir / "index.html").write_text(self._html(), encoding="utf-8")
        (self.output_dir / "styles.css").write_text(self._css(), encoding="utf-8")
        (self.output_dir / "app.js").write_text(self._js(), encoding="utf-8")
        return self.output_dir / "index.html"

    def _html(self) -> str:
        return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Music Recap</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;500;600;700;800&family=Fraunces:opsz,wght@9..144,500;9..144,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <div class="noise"></div>
  <div class="glow glow-a"></div>
  <div class="glow glow-b"></div>
  <main class="shell">
    <header class="hero reveal">
      <div class="hero-top">
        <p class="kicker">Private Listening File</p>
        <p class="window" id="window"></p>
      </div>
      <h1><span class="hero-line">Your</span><span class="hero-line italic">Music Recap</span></h1>
      <div class="hero-bottom">
        <p class="period" id="period"></p>
        <p class="dek">Built from ActivityWatch listening events and your MPD library.</p>
      </div>
    </header>

    <section class="card headline reveal" style="--delay:0.05s">
      <div class="card-head">
        <div>
          <p class="kicker">01 / Overview</p>
          <h2>Headline</h2>
        </div>
        <div class="match-badge" id="match-badge"></div>
      </div>
      <div class="headline-grid" id="headline-grid"></div>
    </section>

    <section class="grid-two">
      <article class="card reveal" style="--delay:0.1s">
        <div class="card-head">
          <div><p class="kicker">02 / Tracks</p><h2>Top Songs</h2></div>
          <span class="card-note">by listening time</span>
        </div>
        <div class="rank-list" id="songs-list"></div>
      </article>

      <article class="card reveal" style="--delay:0.15s">
        <div class="card-head">
          <div><p class="kicker">03 / Creators</p><h2>Top Artists</h2></div>
          <span class="card-note">by listening time</span>
        </div>
        <div class="rank-list" id="artists-list"></div>
      </article>
    </section>

    <section class="grid-two">
      <article class="card reveal" style="--delay:0.2s">
        <div class="card-head">
          <div><p class="kicker">04 / Collections</p><h2>Top Albums</h2></div>
          <span class="card-note">by listening time</span>
        </div>
        <div class="rank-list" id="albums-list"></div>
      </article>

      <article class="card pattern-card reveal" style="--delay:0.25s">
        <div class="card-head">
          <div><p class="kicker">05 / Rhythm</p><h2>Listening Pattern</h2></div>
          <span class="card-note">when you hit play</span>
        </div>
        <div class="pattern-grid" id="pattern-grid"></div>
        <div class="chart">
          <div class="chart-label"><span>Hour of day</span><span class="muted">local time</span></div>
          <div class="hour-chart" id="hour-chart"></div>
        </div>
        <div class="chart">
          <div class="chart-label"><span>Weekday</span><span class="muted">total time</span></div>
          <div class="weekday-chart" id="weekday-chart"></div>
        </div>
      </article>
    </section>

    <footer class="footer reveal" style="--delay:0.3s" id="footer"></footer>
  </main>
  <script src="data.js"></script>
  <script src="app.js"></script>
</body>
</html>
"""

    def _css(self) -> str:
        return """ :root {
  --bg: #12110f;
  --bg-elev: #1b1916;
  --panel: rgba(255, 250, 242, 0.04);
  --panel-strong: rgba(255, 250, 242, 0.08);
  --line: rgba(255, 245, 225, 0.11);
  --text: #f5efe4;
  --muted: #b8ad9f;
  --dim: #8a8075;
  --lime: #d7ff3f;
  --coral: #ff7a59;
  --cyan: #8fd3c8;
  --shadow: 0 30px 80px rgba(0,0,0,0.45);
}
*, *::before, *::after { box-sizing: border-box; }
html { background: var(--bg); }
body {
  margin: 0;
  min-height: 100vh;
  color: var(--text);
  font-family: "Bricolage Grotesque", sans-serif;
  background:
    radial-gradient(ellipse 70% 55% at 50% -10%, rgba(215,255,63,0.12), transparent 55%),
    radial-gradient(ellipse 45% 40% at 100% 0%, rgba(255,122,89,0.12), transparent 50%),
    linear-gradient(180deg, #181613 0%, var(--bg) 45%, #0e0d0b 100%);
  overflow-x: hidden;
}
.noise {
  position: fixed; inset: 0; pointer-events: none; opacity: 0.035; mix-blend-mode: overlay;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}
.glow { position: fixed; border-radius: 50%; filter: blur(90px); pointer-events: none; opacity: 0.5; }
.glow-a { width: 30rem; height: 30rem; top: -12rem; right: 10%; background: rgba(215,255,63,0.12); }
.glow-b { width: 24rem; height: 24rem; bottom: 5%; left: -8rem; background: rgba(143,211,200,0.08); }
.shell { width: min(1240px, calc(100% - 2rem)); margin: 0 auto; padding: 2.5rem 0 4rem; position: relative; }
.hero { padding: 1.5rem 0 2.75rem; border-bottom: 1px solid var(--line); margin-bottom: 1.5rem; }
.hero-top, .hero-bottom { display: flex; justify-content: space-between; gap: 1rem; align-items: baseline; }
.hero-bottom { margin-top: 1.5rem; align-items: end; }
.kicker { margin: 0; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.22em; text-transform: uppercase; color: var(--lime); }
.window, .dek, .muted, .card-note { color: var(--muted); margin: 0; }
.window { font-size: 0.85rem; letter-spacing: 0.03em; }
h1 { margin: 1.25rem 0 0; font-size: clamp(4rem, 11vw, 9rem); line-height: 0.88; letter-spacing: -0.045em; font-weight: 800; }
.hero-line { display: block; }
.hero-line.italic { font-family: "Fraunces", serif; font-style: italic; font-weight: 500; color: #fff8eb; margin-left: 0.08em; }
.period { margin: 0; font-size: clamp(1.25rem, 2.5vw, 2rem); font-weight: 600; letter-spacing: -0.02em; }
.dek { max-width: 26rem; font-size: 0.95rem; line-height: 1.5; text-align: right; }
.card {
  background: linear-gradient(180deg, rgba(255,250,242,0.06), transparent 30%), var(--panel);
  border: 1px solid var(--line);
  border-radius: 1.75rem;
  padding: 1.5rem;
  box-shadow: var(--shadow);
  backdrop-filter: blur(10px);
}
.card-head { display: flex; justify-content: space-between; gap: 1rem; align-items: end; margin-bottom: 1.5rem; }
.card-head h2 { margin: 0.35rem 0 0; font-size: clamp(1.8rem, 3vw, 2.8rem); line-height: 1; letter-spacing: -0.04em; font-weight: 700; }
.card-note { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.12em; padding-bottom: 0.25rem; }
.headline { margin-bottom: 1.25rem; }
.match-badge {
  font-size: 0.75rem; color: var(--bg); background: var(--lime); padding: 0.55rem 0.9rem;
  border-radius: 999px; font-weight: 700; letter-spacing: 0.03em; white-space: nowrap;
}
.headline-grid { display: grid; grid-template-columns: 1.4fr repeat(3, 1fr); gap: 1rem; }
.stat {
  padding: 1.25rem; border-radius: 1.25rem; background: rgba(0,0,0,0.18);
  border: 1px solid rgba(255,245,225,0.05); position: relative; overflow: hidden;
}
.stat::after { content: ""; position: absolute; inset: auto -20% -60% auto; width: 8rem; height: 8rem; border-radius: 50%; background: radial-gradient(circle, rgba(215,255,63,0.18), transparent 70%); }
.stat.primary { background: linear-gradient(145deg, rgba(215,255,63,0.16), rgba(0,0,0,0.12)); }
.stat-label { font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.14em; color: var(--muted); margin-bottom: 0.75rem; position: relative; }
.stat-value { font-size: clamp(2rem, 4vw, 3.5rem); line-height: 0.95; font-weight: 800; letter-spacing: -0.04em; position: relative; }
.stat.primary .stat-value { font-size: clamp(2.6rem, 5vw, 4.5rem); color: var(--lime); }
.stat-detail { margin-top: 0.7rem; color: var(--muted); font-size: 0.85rem; position: relative; }
.grid-two { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.25rem; margin-bottom: 1.25rem; }
.rank-list { display: flex; flex-direction: column; gap: 0.65rem; }
.rank-item {
  display: grid; grid-template-columns: auto 1fr auto; gap: 1rem; align-items: center;
  padding: 0.9rem 0; border-bottom: 1px solid rgba(255,245,225,0.07);
}
.rank-item:last-child { border-bottom: 0; padding-bottom: 0; }
.rank-num {
  width: 2.5rem; height: 2.5rem; border-radius: 0.8rem; display: grid; place-items: center;
  font-weight: 800; font-size: 0.9rem; color: #17150f; background: #efe4ce;
}
.rank-item:nth-child(1) .rank-num { background: var(--lime); }
.rank-item:nth-child(2) .rank-num { background: var(--cyan); }
.rank-item:nth-child(3) .rank-num { background: var(--coral); color: #1a100d; }
.rank-main { min-width: 0; }
.rank-name { font-size: 1rem; font-weight: 600; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rank-sub { font-size: 0.83rem; color: var(--muted); margin-top: 0.25rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rank-meta { text-align: right; padding-left: 0.5rem; }
.rank-time { font-weight: 700; font-size: 0.95rem; font-variant-numeric: tabular-nums; }
.rank-share { font-size: 0.75rem; color: var(--muted); margin-top: 0.25rem; font-variant-numeric: tabular-nums; }
.share-bar { margin-top: 0.55rem; height: 3px; background: rgba(255,245,225,0.08); border-radius: 999px; overflow: hidden; }
.share-fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--lime), rgba(215,255,63,0.4)); }
.pattern-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 0.75rem; margin-bottom: 1.5rem; }
.pattern-item { padding: 1rem; border-radius: 1rem; background: rgba(0,0,0,0.16); border: 1px solid rgba(255,245,225,0.05); }
.pattern-label { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.14em; color: var(--muted); }
.pattern-value { margin-top: 0.45rem; font-size: 1.35rem; font-weight: 700; letter-spacing: -0.02em; }
.pattern-detail { margin-top: 0.25rem; font-size: 0.78rem; color: var(--muted); }
.chart { margin-top: 1.25rem; }
.chart-label { display: flex; justify-content: space-between; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.14em; color: var(--muted); margin-bottom: 0.7rem; }
.hour-chart { display: grid; grid-template-columns: repeat(24, 1fr); gap: 0.3rem; height: 9rem; align-items: end; }
.hour-col { display: flex; flex-direction: column; align-items: center; gap: 0.45rem; min-width: 0; height: 100%; }
.hour-bar-wrap { flex: 1; width: 100%; display: flex; align-items: end; background: rgba(255,245,225,0.04); border-radius: 3px; overflow: hidden; }
.hour-bar { width: 100%; min-height: 2px; background: linear-gradient(180deg, var(--lime), #8ea825); border-radius: 3px; transition: height .6s cubic-bezier(.2,.8,.2,1); }
.hour-col:nth-child(n+19) .hour-bar, .hour-col:nth-child(-n+5) .hour-bar { background: linear-gradient(180deg, var(--cyan), #5d9690); }
.hour-tick { font-size: 0.58rem; color: var(--dim); height: 0.7rem; }
.weekday-chart { display: flex; flex-direction: column; gap: 0.7rem; }
.week-row { display: grid; grid-template-columns: 2.5rem 1fr 4.2rem; gap: 0.75rem; align-items: center; }
.week-name { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); }
.week-track { height: 0.55rem; background: rgba(255,245,225,0.06); border-radius: 999px; overflow: hidden; }
.week-fill { height: 100%; width: 0; border-radius: 999px; background: linear-gradient(90deg, var(--coral), #ffb199); transition: width .7s cubic-bezier(.2,.8,.2,1); }
.week-val { text-align: right; font-size: 0.75rem; color: var(--muted); font-variant-numeric: tabular-nums; }
.footer { padding: 1.5rem 0 0; color: var(--dim); font-size: 0.78rem; display: flex; justify-content: space-between; gap: 1rem; border-top: 1px solid var(--line); }
.empty { padding: 2rem 1rem; text-align: center; color: var(--muted); border: 1px dashed rgba(255,245,225,0.12); border-radius: 1rem; }
.reveal { opacity: 0; transform: translateY(18px); animation: rise .7s cubic-bezier(.2,.7,.2,1) forwards; animation-delay: var(--delay, 0s); }
@keyframes rise { to { opacity: 1; transform: translateY(0); } }
@media (max-width: 980px) {
  .headline-grid { grid-template-columns: repeat(2, 1fr); }
  .grid-two { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .shell { width: min(100% - 1rem, 1240px); padding-top: 1.25rem; padding-bottom: 2.5rem; }
  .hero { padding: 1rem 0 2rem; margin-bottom: 1rem; }
  .hero-top, .hero-bottom, .card-head, .footer { flex-direction: column; align-items: flex-start; }
  h1 { font-size: clamp(3rem, 16vw, 5.2rem); }
  .dek { text-align: left; max-width: none; font-size: 0.9rem; }
  .period { font-size: 1.35rem; }
  .headline-grid, .pattern-grid { grid-template-columns: 1fr; }
  .card { padding: 1.1rem; border-radius: 1.25rem; }
  .card-head { margin-bottom: 1.1rem; }
  .card-head h2 { font-size: 2rem; }
  .match-badge { white-space: normal; }
  .stat { padding: 1rem; }
  .stat-value { font-size: 2.2rem; }
  .stat.primary .stat-value { font-size: 2.8rem; }
  .rank-item { grid-template-columns: 2.2rem minmax(0,1fr); gap: 0.75rem; padding: 0.8rem 0; }
  .rank-num { width: 2.2rem; height: 2.2rem; border-radius: 0.7rem; font-size: 0.82rem; }
  .rank-name, .rank-sub { white-space: normal; overflow: visible; text-overflow: unset; overflow-wrap: anywhere; }
  .rank-meta { grid-column: 2; text-align: left; padding-left: 0; display: flex; flex-wrap: wrap; gap: 0.2rem 0.6rem; align-items: baseline; }
  .rank-share { margin-top: 0; }
  .pattern-value { font-size: 1.2rem; overflow-wrap: anywhere; }
  .chart { margin-top: 1rem; }
  .hour-chart { gap: 2px; height: 7.5rem; }
  .hour-bar-wrap { border-radius: 2px; }
  .hour-tick { font-size: 0.52rem; }
  .week-row { grid-template-columns: 2.3rem 1fr 3.6rem; gap: 0.5rem; }
  .week-val { font-size: 0.72rem; }
  .footer { gap: 0.35rem; font-size: 0.74rem; }
}
@media (max-width: 420px) {
  .shell { width: calc(100% - 0.75rem); }
  h1 { font-size: 3.1rem; }
  .card { padding: 1rem; }
  .stat-value { font-size: 2rem; }
  .stat.primary .stat-value { font-size: 2.45rem; }
  .rank-item { grid-template-columns: 2rem minmax(0,1fr); }
  .rank-num { width: 2rem; height: 2rem; }
  .week-row { grid-template-columns: 2rem 1fr 3.3rem; }
  .hour-tick { display: none; }
  .hour-col:nth-child(6n+1) .hour-tick { display: block; }
}
@media (prefers-reduced-motion: reduce) {
  .reveal { animation: none; opacity: 1; transform: none; }
  .hour-bar, .week-fill { transition: none; }
}
"""

    def _js(self) -> str:
        return """(function () {
  const data = window.RECAP_DATA;
  if (!data) return;
  const recap = data.recap;
  const period = data.period;
  const q = recap.quality;
  const h = recap.headline;
  const p = recap.patterns;

  const fmtDuration = (seconds) => {
    seconds = Math.max(0, Math.floor(seconds || 0));
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    if (hrs > 0) return `${hrs}h ${String(mins).padStart(2, '0')}m`;
    const secs = seconds % 60;
    return `${mins}m ${String(secs).padStart(2, '0')}s`;
  };
  const fmtNum = (n) => new Intl.NumberFormat().format(n || 0);
  const pct = (s) => `${((s || 0) * 100).toFixed(1)}%`;
  const esc = (s) => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const maxShare = (items) => Math.max(...(items || []).map(i => i.share || 0), 0.0001);

  document.getElementById('period').textContent = period.label || 'all time';
  const w = period.start || period.end ? `${period.start || '...'} to ${period.end || '...'}` : 'all time';
  document.getElementById('window').textContent = w;
  document.getElementById('match-badge').textContent = `${pct(q.match_rate)} matched`;

  const stats = [
    { label: 'Listening time', value: fmtDuration(h.total_seconds), detail: `${fmtNum(h.play_count)} plays recorded`, primary: true },
    { label: 'Tracks played', value: fmtNum(h.unique_tracks), detail: `${fmtNum(h.unique_artists)} artists` },
    { label: 'Active days', value: fmtNum(h.active_days), detail: `${fmtDuration(h.avg_daily_seconds)} avg / day` },
    { label: 'Albums explored', value: fmtNum(h.unique_albums), detail: `${fmtNum(h.unique_genres)} genres` },
  ];
  document.getElementById('headline-grid').innerHTML = stats.map(s => `
    <div class="stat ${s.primary ? 'primary' : ''}">
      <div class="stat-label">${s.label}</div>
      <div class="stat-value">${esc(s.value)}</div>
      <div class="stat-detail">${esc(s.detail)}</div>
    </div>
  `).join('');

  function renderRanks(id, items, nameFn, subFn) {
    const el = document.getElementById(id);
    if (!items || !items.length) { el.innerHTML = '<div class="empty">No listening data for this period.</div>'; return; }
    const max = maxShare(items);
    el.innerHTML = items.map((item, i) => `
      <div class="rank-item">
        <div class="rank-num">${i + 1}</div>
        <div class="rank-main">
          <div class="rank-name" title="${esc(nameFn(item))}">${esc(nameFn(item))}</div>
          <div class="rank-sub" title="${esc(subFn(item))}">${esc(subFn(item))}</div>
          <div class="share-bar"><div class="share-fill" style="width:${((item.share||0)/max)*100}%"></div></div>
        </div>
        <div class="rank-meta">
          <div class="rank-time">${fmtDuration(item.duration_seconds)}</div>
          <div class="rank-share">${fmtNum(item.plays)} plays · ${pct(item.share)}</div>
        </div>
      </div>
    `).join('');
  }

  renderRanks('songs-list', recap.top_songs, i => i.key[0], i => i.key[1] || 'Unknown artist');
  renderRanks('artists-list', recap.top_artists, i => i.key[0], i => `${fmtNum(i.plays)} plays in this period`);
  renderRanks('albums-list', recap.top_albums, i => i.key[0], i => i.key[1] || 'Unknown artist');

  const patternItems = [
    { label: 'Busiest day', value: p.busiest_day ? p.busiest_day.day : 'No data', detail: p.busiest_day ? fmtDuration(p.busiest_day.duration_seconds) : '—' },
    { label: 'Peak hour', value: p.busiest_hour ? `${String(p.busiest_hour.hour).padStart(2,'0')}:00` : 'No data', detail: p.busiest_hour ? fmtDuration(p.busiest_hour.duration_seconds) : '—' },
    { label: 'Top weekday', value: p.busiest_weekday ? p.busiest_weekday.weekday : 'No data', detail: p.busiest_weekday ? fmtDuration(p.busiest_weekday.duration_seconds) : '—' },
    { label: 'Longest streak', value: `${fmtNum(p.longest_streak_days || 0)} days`, detail: 'consecutive listening days' },
  ];
  document.getElementById('pattern-grid').innerHTML = patternItems.map(i => `
    <div class="pattern-item">
      <div class="pattern-label">${i.label}</div>
      <div class="pattern-value">${esc(i.value)}</div>
      <div class="pattern-detail">${esc(i.detail)}</div>
    </div>
  `).join('');

  const hours = p.hourly_seconds || Array(24).fill(0);
  const maxHour = Math.max(...hours, 1);
  document.getElementById('hour-chart').innerHTML = hours.map((sec, hour) => {
    const height = Math.max(3, (sec / maxHour) * 100);
    const tick = hour % 6 === 0 ? String(hour).padStart(2,'0') : '';
    return `<div class="hour-col" title="${String(hour).padStart(2,'0')}:00 — ${fmtDuration(sec)}">
      <div class="hour-bar-wrap"><div class="hour-bar" style="height:${height}%"></div></div>
      <div class="hour-tick">${tick}</div>
    </div>`;
  }).join('');

  const weekdays = p.weekday_seconds || [];
  const maxWd = Math.max(...weekdays.map(d => d.duration_seconds || 0), 1);
  document.getElementById('weekday-chart').innerHTML = weekdays.map(d => `
    <div class="week-row">
      <div class="week-name">${esc(d.weekday.slice(0,3))}</div>
      <div class="week-track"><div class="week-fill" style="width:${((d.duration_seconds||0)/maxWd)*100}%"></div></div>
      <div class="week-val">${fmtDuration(d.duration_seconds || 0)}</div>
    </div>
  `).join('');

  const generated = new Date(data.generated_at).toLocaleString();
  document.getElementById('footer').innerHTML = `<span>Data quality: ${fmtNum(q.matched_events)} matched / ${fmtNum(q.events_fetched)} fetched · ${fmtNum(q.unmatched_events)} unmatched</span><span>Generated ${esc(generated)}</span>`;
})();
"""