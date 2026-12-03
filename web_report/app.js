(function () {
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
  const esc = (s) => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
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
          <div class="share-bar"><div class="share-fill" style="width:${((item.share || 0) / max) * 100}%"></div></div>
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
    { label: 'Peak hour', value: p.busiest_hour ? `${String(p.busiest_hour.hour).padStart(2, '0')}:00` : 'No data', detail: p.busiest_hour ? fmtDuration(p.busiest_hour.duration_seconds) : '—' },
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
    const tick = hour % 6 === 0 ? String(hour).padStart(2, '0') : '';
    return `<div class="hour-col" title="${String(hour).padStart(2, '0')}:00 — ${fmtDuration(sec)}">
      <div class="hour-bar-wrap"><div class="hour-bar" style="height:${height}%"></div></div>
      <div class="hour-tick">${tick}</div>
    </div>`;
  }).join('');

  const weekdays = p.weekday_seconds || [];
  const maxWd = Math.max(...weekdays.map(d => d.duration_seconds || 0), 1);
  document.getElementById('weekday-chart').innerHTML = weekdays.map(d => `
    <div class="week-row">
      <div class="week-name">${esc(d.weekday.slice(0, 3))}</div>
      <div class="week-track"><div class="week-fill" style="width:${((d.duration_seconds || 0) / maxWd) * 100}%"></div></div>
      <div class="week-val">${fmtDuration(d.duration_seconds || 0)}</div>
    </div>
  `).join('');

  const generated = new Date(data.generated_at).toLocaleString();
  document.getElementById('footer').innerHTML = `<span>Data quality: ${fmtNum(q.matched_events)} matched / ${fmtNum(q.events_fetched)} fetched · ${fmtNum(q.unmatched_events)} unmatched</span><span>Generated ${esc(generated)}</span>`;
})();
