// 用到的每个时区，2026 年到 2031 年底：[开头比世界时快几分钟, 第几个小时换, 换成快几分钟, …]。小时从 1970 年算起
export function tzTable(zones, from = Date.UTC(2025, 11, 1), to = Date.UTC(2032, 0, 1)) {
  const at = (f, ms) => { const o = {}; for (const p of f.formatToParts(new Date(ms))) o[p.type] = +p.value; return Math.round((Date.UTC(o.year, o.month - 1, o.day, o.hour, o.minute) - ms) / 6e4) }
  const T = {}
  for (const z of zones) {
    const f = new Intl.DateTimeFormat('en-US', {timeZone: z, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric'})
    let o = at(f, from); const L = [o]
    for (let d = from; d < to; d += 864e5) { const n = at(f, d + 864e5); if (n === o) continue; let a = d, b = d + 864e5; while (b - a > 36e5) { const m = a + Math.floor((b - a) / 72e5) * 36e5; at(f, m) === o ? a = m : b = m } L.push(b / 36e5, n); o = n }
    T[z] = L
  }
  return T
}
