const {R, BAR, cover, thumb, photo, strip, seg, page, ds, tip, ask} = require('../../lib/ui.js')
const TB = BAR.sb + BAR.w * 120 / 750
/* 习惯这一栏的小图标 */
const IC = {p: 'prep', n: 'night', r: 'map', e: 'clock', c: 'door', b: 'back', t: 'clear', w: 'body', x: 'case'}

Page(page({
  data: {tb: TB, tab: 'trip', c: '', top: 0, w: null, op: null, his: null, un: null, go: false},
  onLoad() { this.more = 60 },
  onShow() { const b = this.getTabBar && this.getTabBar(); if (b) b.setData({sel: 1}); const g = getApp().globalData; if (g.mt) { this.setData({tab: g.mt}); g.mt = '' } R.arcAll() },

  draw() {
    const now = R.ownT(), past = R.pastT(), all = [...now, ...past], days = past.reduce((s, t) => s + R.dyN(t), 0), h = BAR.top + 150 * BAR.w / 375, cv = [...all.map(t => t.to), ...R.U.cities, 'shenzhen'].find(k => photo(k).f !== 'sky') || 'shenzhen'
    this.setData({cv: cover(cv, BAR.w, h), ch: h, stat: [[new Set(past.map(t => t.to)).size, '去过的城市'], [days, '在外的天数'], [now.length, '还没走的']]})
    const f = this['d_' + this.data.tab]; if (f) f.call(this, now, past)
  },
  tabTo(e) { const t = ds(e).t; if (t === this.data.tab) return; R.snd.soft(); this.data.tab = t; this.setData({tab: t}); this.draw() },
  set() { R.snd.soft(); wx.navigateTo({url: '/pages/set/set'}) },

  /* ===== 行程：先分出差、旅行，再分还没去和去过的 ===== */
  d_trip(now, past) {
    const c = this.data.c, f = L => L.filter(t => !t.near && (!c || (t.k === 'work' ? 'w' : 'f') === c)), all = [...now, ...past], n = k => all.filter(t => !t.near && (!k || (t.k === 'work' ? 'w' : 'f') === k)).length, P = f(past)
    const card = (t, old) => ({id: t.id, n: R.CITIES[t.to].n, d: R.yrD(t), k: t.k === 'work' ? '出差' : '旅行', ...thumb(t.to, 13), x: old ? '' : R.when(t), l: old ? t.rc && t.rc.it.length ? `带了 ${t.rc.it.length} 样` : '' : strip(R.within(t, () => R.lefT()[0]))})
    const top = {}; P.forEach(t => top[t.to] = (top[t.to] || 0) + 1); const m = Object.keys(top).sort((a, b) => top[b] - top[a])[0]
    this.setData({CH: [['', '全部'], ['w', '出差'], ['f', '旅行']].map(([k, l]) => ({k, l, n: n(k)})), N: f(now).map(t => card(t)), P: P.map(t => card(t, 1)), sum: c && P.length ? `${c === 'w' ? '出差' : '旅行'}去过 ${P.length} 次，一共 ${P.reduce((s, t) => s + R.dyN(t), 0)} 天${top[m] > 1 ? `，去得最多的是${R.CITIES[m].n}` : ''}` : ''})
  },
  kind(e) { this.data.c = ds(e).k; R.snd.soft(); this.setData({c: this.data.c}); this.draw() },
  add() { if (!this.data.c) return this.goO(); R.snd.soft(); wx.navigateTo({url: '/pack/new/new?k=' + (this.data.c === 'w' ? 'work' : 'fun')}) },
  goO() { R.snd.soft(); this.setData({go: true}) },
  nogo() { this.setData({go: false}) },
  open(e) { const id = ds(e).id, t = R.TRIPS.find(t => t.id === id); if (!t) return; R.snd.soft(); if (R.endT(t)) return this.hisO(t); wx.navigateTo({url: '/pack/trip/trip?id=' + id}) },
  /* 走完的一趟：哪几天、带了哪些，没用上的点一下，下次先不带 */
  hisO(t) {
    const w = BAR.w - 64 * BAR.w / 750, h = 300 * BAR.w / 750, un = t.rc && t.rc.un || {}, n = R.dyN(t)
    this.setData({his: {id: t.id, n: R.CITIES[t.to].n, d: `${R.yrD(t)}，${t.k === 'work' ? '出差' : '旅行'}${n > 1 ? ` ${n} 天` : ''}${t.w ? `，${R.rng(t.w[1], t.w[0])}` : ''}`, ...cover(t.to, w, h), h, it: (t.rc && t.rc.it || []).map(([i,, n, m]) => ({i, n, m: !!m, u: !!un[i]}))}})
  },
  hisU(e) { const t = R.TRIPS.find(t => t.id === this.data.his.id), i = ds(e).i, x = t.rc.it.find(x => x[0] === i); if (x[3]) return tip(`${x[2]}是必带的，每趟都带`); const u = t.rc.un = t.rc.un || {}; if (u[i]) { delete u[i]; delete R.U.un[i] } else u[i] = R.U.un[i] = 1; R.save(); R.snd.soft(); this.hisO(t); tip(u[i] ? `记下了，下次出差、旅行先不带${x[2]}` : `${x[2]}下次还带`) },
  again() { const t = R.TRIPS.find(t => t.id === this.data.his.id); this.nohis(); wx.navigateTo({url: `/pack/new/new?to=${t.to}&k=${t.k}`}) },
  async hisX() { const t = R.TRIPS.find(t => t.id === this.data.his.id); if (!await ask('删掉这一趟？', `去${R.CITIES[t.to].n}的这趟和带了什么，都会删掉，找不回来。`, '删掉', '留着')) return; R.TRIPS = R.TRIPS.filter(x => x !== t); R.lg('hdel', t); R.save(); R.snd.soft(); this.nohis(); this.draw() },
  nohis() { this.setData({his: null}) },

  /* ===== 习惯：设了就真的改清单和提醒，没设过的按平常的来 ===== */
  d_hb() {
    const U = R.U, L = n => n.length > 3 ? `${n.slice(0, 2).join('、')}等 ${n.length} 样` : n.join('、'), row = h => ({k: h.k, q: h.q, i: IC[h.k] || 'clock', a: R.hbA(h).split('</span>').map(strip).filter(Boolean), on: R.hbC(h)}), u = R.unL()
    this.setData({my: L(U.my.map(m => m.n)) || '去挑几样', doo: L(U.do.map(d => d.n)).replace(/样$/, '件') || '去记几件', H: [0, 1].map(g => ({h: R.HBG[g], L: R.HBD.filter(h => h.g === g).map(row)})), uN: u.length ? `${u.length} 样，下次先不带` : '还没有', hbn: R.HBD.filter(h => h.g < 2 && R.hbC(h)).length})
    if (this.data.w) this.whl(this.data.w.k0, this.data.w.k); if (this.data.op) this.opt(this.data.op.k)
  },
  goMy() { R.snd.soft(); wx.navigateTo({url: '/pack/my/my'}) },
  goDo() { R.snd.soft(); wx.navigateTo({url: '/pack/my/my?t=do'}) },
  hb(e) { const k = ds(e).k, h = R.HBD.find(h => h.k === k); R.snd.soft(); if (h.tp) this.whl(k, k); else this.opt(k) },
  /* 几点、多久用滚轮。机场和车站、国内国外和高铁，一张里分开设 */
  whl(k0, k) { const h = R.HBD.find(h => h.k === k0), d = R.HBD.find(h => h.k === k), v = R.hb(k); this.o1 = this.o1 || {}; this.setData({w: {k0, k, t: h.q, v: v === 0 ? 0 : v, look: 60, o: this.o1[k] = this.o1[k] || {h: d.h || h.h, lo: d.lo}, c: d.c, x: R.hbFx(k) + '。' + R.calN(), n: h.x || '', tabs: h.tb || [], lb: R.ownT().length ? '改完是这样' : '比如这样'}}) },
  wtab(e) { this.whl(this.data.w.k0, e.detail.t) },
  wset(e) { if (!this.data.w) return; R.setHb(this.data.w.k, e.detail.v); this.draw() },
  wend() { this.setData({w: null}) },
  opt(k) { const h = R.HBD.find(h => h.k === k), v = R.hb(k); this.setData({op: {k, q: h.q, L: h.o.map(([a, n, x]) => ({v: a, n, x, on: a === v})), x: R.hbFx(k) + '。' + R.calN(), lb: R.ownT().length ? '改完是这样' : '比如这样'}}) },
  opv(e) { const o = this.data.op, v = o.L[ds(e).i].v; if (R.hb(o.k) === v) return R.snd.soft(); R.setHb(o.k, v); R.snd.ok(); this.draw() },
  noop() { this.setData({op: null}) },
  async hbz() { if (!await ask('都改回平常？', '几点叫、衣服和箱子这些回到没改过的样子。常带的和出门要做的不动。', '改回平常')) return; for (const h of R.HBD) if (h.g !== 2) delete R.U.hb[h.k]; R.lg('set', 0, {x: '习惯都改回平常了'}); R.reTR(); R.save(); R.snd.ok(); this.draw() },
  uns() { R.snd.soft(); this.setData({un: R.unL().map(R.unO).map(i => ({i: i.id, n: i.n}))}) },
  unb(e) { delete R.U.un[ds(e).i]; R.reTR(); R.save(); R.snd.ok(); const L = R.unL().map(R.unO).map(i => ({i: i.id, n: i.n})); this.setData({un: L.length ? L : null}); this.draw() },
  noun() { this.setData({un: null}) },

  /* ===== 记录：按天分开，新的在上面。取消的行程能放回来 ===== */
  d_log() {
    const U = R.U, L = U.lg.map((e, i) => ({e, i, s: R.lgS(e)})).filter(x => x.s), o = []; let d = ''
    for (const {e, i, s} of L.slice(0, this.more)) { const D = e.a.slice(0, 10); if (D !== d) { d = D; o.push({k: 'd' + D, d: D === R.NOW0 ? '今天' : D === R.dd(R.NOW0, -1) ? '昨天' : `${D.slice(0, 4) !== R.NOW0.slice(0, 4) ? D.slice(0, 4) + ' 年 ' : ''}${R.md(D)}`}) } const t = R.TRIPS.find(t => t.id === e.i); o.push({k: i + e.a, i, s, t: R.nt(e.a.slice(11)), ic: R.I[R.LGI[e.k]] ? R.LGI[e.k] : 'ok', b: !!(e.t && e.t.b >= R.NOW0 && !t), id: t ? t.id : ''}) }
    this.setData({G: o, gm: L.length > this.more, off: !!U.nl})
  },
  morel() { this.more += 80; this.draw() },
  lgo(e) { const id = ds(e).id; if (id) this.open(e) },
  lgb(e) { const x = R.U.lg[ds(e).i], t = x && x.t; if (!t) return; if (R.TRIPS.some(q => q.id === t.id || q.to === t.to && q.a === t.a)) return tip('这趟已经在行程里了'); R.TRIPS.push(t); if (x.s) R.SS[t.id] = x.s; delete x.t; delete x.s; R.lg('undo', t); R.save(); R.snd.ok(); tip('放回来了'); this.draw() },
  async lgc() { if (!await ask('清空记录？', '只清掉做过什么，行程、清单和习惯都不动。', '清空')) return; R.U.lg = []; R.save(); R.snd.soft(); this.draw() },
  lgon() { R.U.nl = 0; R.save(); R.snd.ok(); this.draw() },

  onShareAppMessage() { return {title: '出门前，该带的都带上', path: '/pages/home/home', imageUrl: '/img/bg.jpg'} }
}))
