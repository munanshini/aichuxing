const {R, BAR, thumb, page, ds, tip, ask} = require('../../lib/ui.js')

/* 上次去这座城市是出差还是旅行，没去过就看最近建的那一趟 */
const kd0 = to => { const L = R.TRIPS.filter(t => !t.near && !R.isD(t)), p = L.filter(t => t.to === to).pop() || L.slice().sort((a, b) => +a.id.slice(1) - +b.id.slice(1)).pop(); return p ? p.k : '' }

Page(page({
  data: {hi: false, old: false, C: [], cal: [], ways: [], w: null, find: false, open: false, my: [], ft: 0},

  onLoad(q) {
    const o = q.id && R.TRIPS.find(t => t.id === q.id), U = R.U, me = R.hmK()
    /* 先替他选好：去哪、最后一趟之后的那个周一，三天 */
    this.nt = o ? {...o, v: R.wayOf(o), nm: R.nmOf(o), nm0: R.nmOf(o)} : R.farN(R.okTo(q.to) && q.to !== me ? q.to : U.cities.find(k => k !== me && !R.TRIPS.some(t => t.to === k)) || U.cities.find(k => k !== me) || (me === 'shanghai' ? 'beijing' : 'shanghai'), ['work', 'fun'].includes(q.k) ? q.k : kd0(R.okTo(q.to) ? q.to : '') || 'work')
    if (!o) this.nt.nm = {...this.nt.nm0 = R.nmNew(this.nt)}
    /* 直接点城市进来的，还不知道是出差还是旅行：两样配的清单不一样，先问，不替他猜 */
    this.ask = !o && !['work', 'fun'].includes(q.k) && !kd0(R.okTo(q.to) ? q.to : '')
    this.x = []; this.pick = 0
    /* 日历一次摆五周，从选好那天的前一周摆起 */
    this.w0 = Math.max(0, Math.floor((R.dn(R.NOW0, this.nt.a) + (new Date(R.dz(R.NOW0)).getUTCDay() + 6) % 7) / 7) - 1)
    R.NT = this.nt; R.getWx()
    this.setData({old: !!o, title: o ? '改行程' : '建一趟', sb: BAR.sb, find: !!q.find})
  },
  onUnload() { R.NT = null },

  draw() { this.row(); this.date(); this.time(); this.mine() },
  /* 一排窗：正选着的、刚搜到的、常去的，再是内地、港澳、国外。住的那座不摆 */
  row() {
    const n = this.nt, me = R.hmK(), L = [...new Set([n.to, ...this.x, ...R.U.cities, ...R.ordL(1)])].filter(k => R.CITIES[k] && (k === n.to || k !== me))
    this.setData({C: L.map(k => ({k, n: R.CITIES[k].n, on: k === n.to, ...thumb(k, 13)}))})
  },
  date() {
    const n = this.nt, s0 = R.dd(R.NOW0, this.w0 * 7 - (new Date(R.dz(R.NOW0)).getUTCDay() + 6) % 7), s1 = R.dd(s0, 34), N = R.dn(n.a, n.b) + 1, m0 = +s0.slice(5, 7), m1 = +s1.slice(5, 7)
    this.setData({
      mon: `${s0.slice(0, 4) !== R.NOW0.slice(0, 4) ? s0.slice(0, 4) + ' 年 ' : ''}${m0 === m1 ? m0 : m0 + ' 月到 ' + m1} 月`, w0: this.w0,
      cal: Array.from({length: 35}, (_, i) => { const s = R.dd(s0, i), d = +s.slice(8), a = s === n.a, b = s === n.b; return {s, d, m: d === 1 || !i ? +s.slice(5, 7) + ' 月' : '', off: s <= R.NOW0, c: `${a ? 'a ' : ''}${b ? 'b ' : ''}${s > n.a && s < n.b ? 'mid' : ''}`} }),
      dt: `${R.sl(n.a)} ${R.wk(n.a)}${N > 1 ? ` 到 ${R.sl(n.b)}` : ''}`, ds: `${N > 1 ? N + ' 天' : '当天来回'}${this.pick ? '，再点一下选回来那天' : ''}`, k: this.ask ? '' : n.k
    })
    this.time()
  },
  /* 几点走、几点得出门、几点叫，当场算给他看 */
  time() {
    const n = this.nt, W = R.waysOf(n.to), d = Math.round(R.dstH(n.to) / 10) * 10, g = R.WAY[n.v].go, l = R.leaveAt(n), S = R.stgOf(n), s = S.door, b = R.backAt(n), r = S.ret || S.back
    const bad = b != null && R.isDay(n) && R.hh(n.g) <= R.hh(n.f) + .5
    this.setData({
      ways: W.length > 1 ? W.map(v => ({v, n: R.wayN(v, n.to)})) : [], v: n.v, km: d ? `离${R.hmN()} ${d} 公里` : '',
      fT: n.v === 'c' ? '几点出发' : '几点' + g, f: n.f, fx: `${l < 0 ? '前一天 ' : ''}${R.nt(R.h24(l))} ${n.v === 'c' ? '动身' : '得出门'}，${l >= 0 && R.callAt(n) < 0 ? '前一晚 ' : ''}${R.nt(s.at)} 叫你`,
      gT: '返程几点' + g, g: n.g || '', gx: b == null ? `没定先空着，当天 ${R.nt(S.back.at)} 叫你` : bad ? '比去的时候还早，再看一眼' : `${b < 0 ? '前一天 ' : ''}${R.nt(R.h24(b))} 得动身，${R.nt(r.at)} 叫你`, bad
    })
    if (this.data.w) this.whl(this.data.w.k)
  },
  mine() {
    const n = this.nt, U = R.U, L = R.myOf(n), nm = n.nm || {}, c = L.filter(m => !nm[m.i]).length
    this.setData({my: L.map(m => ({i: m.i, n: m.n, g: m.g, on: !nm[m.i], w: nm[m.i] && n.nm0 && n.nm0[m.i] && !this.data.old ? '上次没用上' : ''})), myN: U.my.length, myT: !U.my.length ? '去挑几样' : !L.length ? '没有这类要带的' : c === L.length ? `${c} 样，都放进清单` : c ? `${c} 样放进清单` : '这趟都不带'})
  },

  to(k) { this.nt.to = k; this.nt.v = R.wayDef(k); R.NT = this.nt; if (R.isLite(k)) R.getWx() },
  city(e) { const k = ds(e).k; if (k === this.nt.to) return; this.to(k); R.snd.soft(); this.setData({C: this.data.C.map(c => ({...c, on: c.k === k}))}); this.time() },
  search() { R.snd.soft(); this.setData({find: true}) },
  nofind() { this.setData({find: false}) },
  found(e) { const k = e.detail.k; this.x = [k, ...this.x.filter(x => x !== k)]; this.to(k); this.setData({find: false, left: 0}); this.row(); this.time() },
  /* 点一下是出发那天，再点一下是回来那天；只点一下就是当天来回 */
  day(e) { const s = ds(e).s, n = this.nt; if (s <= R.NOW0) return; if (this.pick && s >= n.a) { n.b = s; this.pick = 0 } else { n.a = n.b = s; this.pick = 1 } R.snd.soft(); this.date() },
  turn(e) { const w = Math.min(100, Math.max(0, this.w0 + 4 * ds(e).v)); if (w === this.w0) return; this.w0 = w; R.snd.soft(); this.date() },
  kind(e) { this.nt.k = ds(e).v; this.ask = 0; R.snd.soft(); this.date(); this.mine() },
  way(e) { this.nt.v = ds(e).v; R.snd.soft(); this.time() },

  whl(k) {
    const n = this.nt, o = {one: 1}
    this.setData({w: k === 'f' ? {k, t: this.data.fT, v: n.f, look: n.f, o: this.o1 = this.o1 || o, c: [], x: this.data.fx, n: ''} : {k, t: this.data.gT, v: n.g || '', look: this.g0, o: this.o1 = this.o1 || o, c: [['还没定', '']], x: this.data.gx, n: '按当地时间。提前多久到、路上多久，照去的时候估。'}})
  },
  goT() { R.snd.soft(); this.data.w = {k: 'f'}; this.time() },
  /* 返程几点走：点开先摆一个常见的点，没定就点「还没定」 */
  backT() { R.snd.soft(); const n = this.nt; if (!n.g) n.g = R.isDay(n) ? R.h24(R.clamp(R.hh(n.f) + 8, 18, 22)) : '18:00'; this.g0 = n.g; this.data.w = {k: 'g'}; this.time() },
  wset(e) { if (!this.data.w) return; const v = e.detail.v; if (this.data.w.k === 'f') this.nt.f = v; else if (v) this.nt.g = v; else delete this.nt.g; this.time() },
  wend() { this.setData({w: null}) },

  myo() { if (!this.data.myN) return wx.navigateTo({url: '/pack/my/my'}); R.snd.soft(); this.setData({open: !this.data.open}) },
  mypk(e) { const n = this.nt, i = ds(e).i; n.nm = {...n.nm}; if (n.nm[i]) delete n.nm[i]; else n.nm[i] = 1; R.snd.soft(); this.mine() },

  ok() {
    const n = this.nt, {to, a, b, k, f, v, g} = n, g1 = getApp().globalData
    if (this.ask) { R.snd.soft(); this.setData({hi: !this.data.hi}); wx.pageScrollTo({selector: '#kd', offsetTop: -BAR.h * .4, duration: 200}); return tip('先选出差还是旅行，两样要带的不一样') }
    if (this.data.old) {
      const o = R.TRIPS.find(t => t.id === n.id); if (!o) return this.back()
      const ch = o.to !== to, cw = o.a !== a || o.b !== b || ch
      Object.assign(o, {to, a, b, k, f, v, g}); if (!g) delete o.g
      R.nmTo(o, n.nm, n.nm0); delete o.l; if (ch) { delete o.x; delete R.SS[o.id] } if (cw) R.pin(o); if (R.SS[o.id]) Object.assign(R.SS[o.id], {al: [], wno: {}})
      R.wxSync(); R.lg('edit', o); R.save(); R.snd.ok(); g1.cur = o.id
      tip(R.within(o, R.calOld) ? '改好了。手机日历里还是旧时间，去「到点叫你」重新写一次' : '改好了，清单跟着换了', 2600)
      return setTimeout(() => this.back(), 0)
    }
    const t = R.pin({id: R.newId(), to, a, b, k, f, v, ...(g ? {g} : {})}); R.nmTo(t, n.nm, n.nm0)
    if (Object.keys(R.U.un).length) t.un = {...R.U.un}
    R.dropDemo(); R.TRIPS.push(t); if (!R.U.cities.includes(to)) R.U.cities.push(to); if (!R.U.go.includes(k)) R.U.go.push(k); R.U.seen = true; R.lg('new', t); R.save(); R.snd.ok(); g1.cur = t.id; g1.fresh = t.id
    wx.redirectTo({url: '/pack/trip/trip?id=' + t.id})
  },
  async del() {
    const o = R.TRIPS.find(t => t.id === this.nt.id); if (!o) return this.back()
    const n = R.within(o, () => R.CT().n)
    if (!await ask(`取消去${n}这一趟？`, `清单和装到哪一步都会收走。${o.cal ? '写进手机日历的提醒，要自己去日历里删。' : ''}`, '取消行程', '留着')) return
    const s = R.SS[o.id]; R.TRIPS = R.TRIPS.filter(x => x !== o); delete R.SS[o.id]; delete R.KT[o.id]; R.lg('drop', o, {t: o, s: s ? {...s, set: 0} : 0}); R.TR = null; const q = R.first1(); if (q) R.use(q); R.save(); R.snd.soft()
    wx.switchTab({url: '/pages/home/home'}); tip(`${n}这趟取消了，「我的」记录里能放回来`, 2600)
  }
}))
