const {R, BAR, page, ds, tip, ask} = require('../../lib/ui.js')

Page(page({
  data: {sb: BAR.sb, L: [], w: null, one: false, look: null, busy: false},
  onLoad(q) { this.id = q.id; this.done = {} },
  onShow() { const t = R.TRIPS.find(t => t.id === this.id); if (!t) return wx.switchTab({url: '/pages/home/home'}); R.use(t) },

  draw() {
    const t = R.TR, S = R.S; if (!t || t.id !== this.id) return
    const n = R.nxK(), left = R.rems(), old = R.calOld(), need = R.needCal(), now = R.nowH(), W = R.calTx()
    this.setData({
      sub: `去${R.CT().n}，${t.a === t.b ? R.md(t.a) : `${R.sl(t.a)} 到 ${R.sl(t.b)}`}`, demo: R.isD(t), left: left.length, old, cal: !!t.cal && !old,
      say: R.isD(t) ? '这是示例，不会真的写进日历。建一趟自己的再来写。' : !left.length ? '这趟的提醒都过去了。' : old ? '改过时间了，手机日历里还是旧的。重新写一次，再去日历里把旧的几条删掉。' : t.cal ? '已经写进手机日历，到点自己响。' : '写进手机日历才会响，不开小程序也叫得到你。', need,
      L: Object.keys(R.STG).map(k => { const s = R.STG[k], past = R.remAt(k) <= now; return {k, t: R.T(k), d: `${R.sl(s.ds)} ${s.w}`, n: s.n, x: R.REM(k)[0] + (R.isB(k) && R.OFF ? '（当地时间）' : ''), on: !!S.rem[k], nx: k === n && !!S.rem[k], past, w: !!this.done[k], a: W[k] && W[k][0], b: W[k] && W[k][1]} })
    })
    if (this.data.w) this.whl(this.data.w.k)
  },
  sw(e) { const k = ds(e).k, S = R.S; S.rem[k] = !S.rem[k]; R.snd.soft(); R.save(); this.draw() },
  /* 只改这一趟的 */
  whl(k) { const s = R.STG[k], v = R.T(k); this.setData({w: {k, t: `${s.n}，几点叫`, v, c: [[`原来的 ${s.at}`, s.at]], x: `只改去${R.CT().n}这一趟，${s.d}${s.w} ${R.nt(v)} 叫你`}}) },
  tm(e) { const k = ds(e).k; R.snd.soft(); this.whl(k) },
  wset(e) { if (!this.data.w) return; const k = this.data.w.k, v = e.detail.v; if (v === R.STG[k].at) delete R.S.tm[k]; else R.S.tm[k] = v; delete this.done[k]; R.hit(); R.save(); this.draw() },
  wend() { this.setData({w: null}) },
  lookx(e) { const x = this.data.L.find(x => x.k === ds(e).k); R.snd.soft(); this.setData({look: x}) },
  nolook() { this.setData({look: null}) },
  hb() { R.snd.soft(); getApp().globalData.mt = 'hb'; wx.switchTab({url: '/pages/mine/mine'}) },

  /* ===== 写进手机日历：一条一条写，写完才算数 ===== */
  one(k) {
    const [a, b] = R.calTx()[k], s = Math.round(+R.remT(k) / 1000)
    return new Promise((ok, no) => wx.addPhoneCalendar({title: a, startTime: s, endTime: String(s + 900), description: b || '', success: ok, fail: no}))
  },
  async write(only) {
    if (this.busy) return; const t = R.TR, ks = only ? [only] : R.rems().filter(k => !this.done[k]); if (R.isD(t)) return tip('示例不会真的写进日历，建一趟自己的再来'); if (!ks.length) return tip('这趟的提醒都过去了')
    this.busy = true; this.setData({busy: true}); let n = 0, err = null
    for (const k of ks) { try { await this.one(k); this.done[k] = 1; n++ } catch (e) { err = e; break } }
    this.busy = false; this.setData({busy: false})
    const rest = R.rems().filter(k => !this.done[k])
    if (!rest.length) { const old = R.calOld(); t.cs = (t.cs || 0) + 1; t.cal = R.calNow(); R.lg('cal', t); R.save(); this.done = {}; R.snd.ok(); this.setData({one: false}); this.draw(); return tip(old ? '新的写好了，记得去日历里把旧的几条删掉' : `${ks.length > 1 ? ks.length + ' 条都' : ''}写好了，到点自己响`, 2800) }
    this.draw(); if (!err) return this.setData({one: true})
    const m = String(err.errMsg || err)
    if (/cancel/.test(m)) return tip(n ? `写好了 ${n} 条，还有 ${rest.length} 条` : '没有写')
    if (/privacy/.test(m)) return tip('小程序后台还没登记要用日历，登记过了才写得进去', 3200)
    if (/auth|authorize|scope/.test(m)) { if (await ask('要先打开日历权限', '微信没有拿到写日历的权限。点「去打开」，把「添加到日历」打开，回来再写一次。', '去打开')) wx.openSetting({}); return }
    if (/system|permission|denied/.test(m)) return void ask('手机没让微信写日历', '到手机的设置里找到微信，把「日历」打开，回来再写一次。iPhone 上选「完全访问」。', '知道了')
    /* 有的手机一次只让写一条：换成一条一条点 */
    this.setData({one: true}); tip(n ? `写好了 ${n} 条，剩下的一条一条点一下` : '这台手机要一条一条写，点每条后面的「写进去」', 2800)
  },
  all() { this.write() },
  each(e) { this.write(ds(e).k) }
}))
