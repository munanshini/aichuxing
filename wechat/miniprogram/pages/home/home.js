const {R, BAR, seg, cover, thumb, wrap24, goals, plane, page, ds, tip, ask} = require('../../lib/ui.js')
const TB = BAR.sb + BAR.w * 120 / 750, H = BAR.h - TB   // 底部菜单以上有多高

Page(page({
  data: {tb: TB, L: [], k: 0, W: [], own: false, topH: 0, more: null, got: null, G: [], go: false},

  onLoad(q) { if (q && q.t) getApp().globalData.tag = q.t },
  onShow() {
    const b = this.getTabBar && this.getTabBar(); if (b) b.setData({sel: 0})
    const g = getApp().globalData, t = g.tag; g.tag = ''
    if (t) this.recv(t)
  },

  draw() {
    const T = R.ownT(), own = T.length > 0, h = R.nowH(), topH = Math.round(Math.min(Math.max(H - (own ? 214 : 262) * BAR.w / 390, 330), 680))
    const box = {w: BAR.w, h: topH - 81 * BAR.w / 375}
    const L = own ? T.map(t => this.trip(t, h, box)) : this.recs(h, box)
    let k = L.findIndex(x => x.id === getApp().globalData.cur); if (k < 0) k = 0
    /* 常去的城市；一座都还没有的时候，先摆几座大家常去的 */
    const mine = R.U.cities.length > 0, W = (mine ? R.U.cities : R.ordL(1).filter(c => c !== R.hmK()).slice(0, 10)).map(c => { const o = R.off(c, R.NOW0), q = wrap24(h + o); return {k: c, n: R.CITIES[c].n, ...thumb(c, q), h: R.hm(q), s: o ? `${o < 0 ? '慢' : '快'} ${Math.abs(o)} 小时` : '没有时差'} })
    this.setData({L, k, own, W, topH, G: goals(), demo: !own && !R.TRIPS.some(t => !R.isD(t)), mine})
  },
  /* 自己建的一趟：离出发多久、哪几天、装到哪了、接着做什么 */
  trip(t, h0, b) {
    return R.within(t, () => {
      const {G} = R.prog(), days = R.dn(t.a, t.b) + 1, l = R.lefT(), h = wrap24(h0 + R.OFF)
      return {id: t.id, em: R.when(t), n: R.CT().n, x: `${t.a === t.b ? R.md(t.a) : `${R.sl(t.a)} 到 ${R.sl(t.b)}`}，${t.k === 'work' ? '出差' : '旅行'}${days > 1 ? ` ${days} 天` : '，当天来回'}`, ...cover(t.to, b.w, b.h), nt: (R.dark(h) * .4).toFixed(2), p: plane(G, t), l: seg(l[0]), b: l[1], big: [...R.CT().n].length > 5}
    })
  },
  /* 还没有行程：常去的城市里推荐两座，点一下日子和清单都有了；一座都没有，就从头开始 */
  recs(h, b) {
    const L = R.U.cities.filter(k => R.CITIES[k] && k !== R.hmK()).slice(0, 3).map(to => {
      const p = R.TRIPS.filter(t => t.to === to && !R.isD(t)).pop(), t = {id: 'tmp0', ...R.farN(to, p ? p.k : 'work'), un: {...R.U.un}}, n = R.within(t, () => R.cnt().t), c = R.CITIES[to], q = R.clim(to, [1, 2, 3, 4, 5].map(i => R.dd(R.NOW0, i)))
      delete R.SS.tmp0; delete R.KT.tmp0
      return {id: 'far:' + to, to, kd: p ? p.k : '', em: '推荐，常去的城市', n: c.n, x: `${q.live ? '这几天' : '往年这时候'} ${R.rng(q.lo, q.hi)}`, ...cover(to, b.w, b.h), nt: 0, p: plane([['r', n, 0]], t), l: seg(`要带<u>${n}</u>样`), b: '建一趟', big: [...c.n].length > 5}
    })
    if (L.length) return L
    return [{id: 'none', none: 1, n: '出门前，\n该带的都带上', x: '先说去干嘛、哪天，清单马上给你。\n三天前、前一晚、出门前，各叫你一次。', src: '/img/bg.jpg', st: `width:${b.w}px;height:${b.h}px;left:0;top:0`, nt: 0, l: seg('不用登录'), b: '开始'}]
  },

  slide(e) { const k = e.detail.current, x = this.data.L[k]; this.setData({k}); if (x) getApp().globalData.cur = x.id },
  open() {
    const x = this.data.L[this.data.k]; if (!x) return; if (x.none) return this.goO(); R.snd.soft()
    wx.navigateTo({url: this.data.own ? `/pack/trip/trip?id=${x.id}` : `/pack/new/new?to=${x.to}${x.kd ? '&k=' + x.kd : ''}`})
  },
  goO() { R.snd.soft(); this.setData({go: true}) },
  nogo() { this.setData({go: false}) },
  demo() { if (!R.TRIPS.some(t => t.id === 'demo')) R.TRIPS.push({...R.DEMO}); wx.navigateTo({url: '/pack/trip/trip?id=demo'}) },
  city(e) { R.snd.soft(); wx.navigateTo({url: '/pack/new/new?to=' + ds(e).k}) },
  add() { R.snd.soft(); wx.navigateTo({url: this.data.mine ? '/pages/set/set?go=city' : '/pack/new/new?find=1'}) },

  /* 右上角「···」：改日期，或者取消这一趟 */
  dots() {
    const x = this.data.L[this.data.k]; if (!x) return; R.snd.soft()
    wx.showActionSheet({itemList: ['改行程', '取消这一趟'], itemColor: '#041E2D', success: async r => {
      if (!r.tapIndex) return wx.navigateTo({url: '/pack/new/new?id=' + x.id})
      const t = R.TRIPS.find(t => t.id === x.id); if (!t) return
      if (await ask(`取消去${x.n}这一趟？`, `清单和装到哪一步都会收走。${t.cal ? '写进手机日历的提醒，要自己去日历里删。' : ''}`, '取消行程', '留着')) this.drop(t)
    }, fail() {}})
  },
  drop(t) {
    const s = R.SS[t.id], n = R.within(t, () => R.CT().n)
    R.TRIPS = R.TRIPS.filter(x => x !== t); delete R.SS[t.id]; delete R.KT[t.id]
    R.lg('drop', t, {t, s: s ? {...s, set: 0} : 0}); R.TR = null; const q = R.first1(); if (q) R.use(q)
    R.save(); R.snd.soft(); tip(`${n}这趟取消了，「我的」记录里能放回来`, 2600); this.draw()
  },

  /* 别人转发来的一趟：先给他看一眼，点了才收下 */
  recv(tag) {
    const q = R.rdTag('#t=' + tag)
    if (!q || q.cut) return tip('这张卡片没带全，让 TA 再发一次', 3000)
    if (q.b < R.NOW0) return tip(`去${R.CITIES[q.to].n}这趟已经回来了`, 2800)
    const X = q.L ? R.okX(q.J) : null, c = R.CITIES[q.to], n = R.dn(q.a, q.b) + 1, w = BAR.w - 64 * BAR.w / 750
    if (X && X.u && X.u === R.U.me) { const t = R.TRIPS.find(t => t.to === q.to && t.a === q.a); if (t) return wx.navigateTo({url: '/pack/trip/trip?id=' + t.id}) }
    const o = X ? [X.x.own.length && `加了 ${X.x.own.length} 样`, Object.keys(X.x.no).length && `去掉 ${Object.keys(X.x.no).length} 样`, Object.keys(X.x.note).length && `夹了 ${Object.keys(X.x.note).length} 张小纸条`].filter(Boolean) : []
    this.q = q
    this.setData({got: {n: c.n, d: `${R.sl(q.a)} ${R.wk(q.a)}${n > 1 ? ` 到 ${R.sl(q.b)}，${n} 天` : '，当天来回'}`, f: `${q.f} ${R.WAY[q.v].go}${q.g ? `，返程 ${q.g}` : ''}`, o: o.length ? `TA 理过清单：${o.join('，')}` : '清单按那几天的天气配好', ...cover(q.to, w, 300 * BAR.w / 750), ih: 300 * BAR.w / 750}})
  },
  nogot() { this.setData({got: null}); this.q = null },
  take() {
    const [t] = R.putTag(this.q); R.save(); R.snd.ok(); this.nogot(); getApp().globalData.cur = t.id
    wx.navigateTo({url: '/pack/trip/trip?id=' + t.id})
  },

  onShareAppMessage() { return {title: '出门前，该带的都带上', path: '/pages/home/home', imageUrl: '/img/bg.jpg'} }
}))
