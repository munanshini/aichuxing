// 设置：住在哪、常去的城市、声音和记录、换手机、两份说明
const {R, BAR, page, ds, tip, ask} = require('../../lib/ui.js')

Page(page({
  data: {sb: BAR.sb, find: '', none0: [], out: null, inn: null},
  onLoad(q) { if (q.go === 'city') this.setData({find: 'city'}) },

  draw() {
    const U = R.U; let v = ''; try { v = wx.getAccountInfoSync().miniProgram.version } catch (e) {}
    this.setData({home: R.hmN(), C: U.cities.map(k => ({k, n: R.CITIES[k].n})), has: U.cities.slice(), snd: !!U.snd, rec: !U.nl, ver: v ? '版本 ' + v : '开发版'})
  },

  goHome() { R.snd.soft(); this.setData({find: 'home'}) },
  goCity() { R.snd.soft(); this.setData({find: 'city'}) },
  nofind() { this.setData({find: ''}) },
  /* 换了住的地方，出发地、几点出门、远近都跟着换 */
  pick(e) {
    const U = R.U, c = e.detail.k
    if (this.data.find === 'home') {
      const k = R.toH(c); R.regH(k); const n = R.HOME[k][0]
      if (k !== R.hcK()) R.lg('home', 0, {x: n})
      U.hc = k; R.save(); R.getWx(); this.setData({find: ''}); this.draw(); return tip(`换成${n}了，以后从这里出发`, 2400)
    }
    if (U.cities.includes(c)) U.cities = U.cities.filter(x => x !== c); else U.cities.push(c)
    R.save(); R.getWx(); this.draw()
  },
  rm(e) { const k = ds(e).k; R.U.cities = R.U.cities.filter(x => x !== k); R.save(); R.snd.soft(); this.draw() },

  sndT() { R.U.snd = !R.U.snd; R.save(); R.snd.ok(); this.draw() },
  recT() { R.U.nl = R.U.nl ? 0 : 1; R.save(); R.snd.soft(); this.draw(); tip(R.U.nl ? '不再记了，之前的还在' : '打开了，从现在开始记') },

  /* ===== 换手机：内容都在一条链接里，不经过我们。网页版和小程序认的是同一种 ===== */
  outO() {
    const m = R.mvL(), n = R.ownT().length, L = [n && `${n} 趟行程和装到哪了`, m.his && `去过的 ${m.his} 趟`, '清单', '常带的和要做的', '习惯', '常去的城市'].filter(Boolean)
    this.u = m.url; R.snd.soft()
    this.setData({out: {a: L.join('、'), b: [m.hl && `太长了，最早去过的 ${m.hl} 趟带不过去。`, m.lost && `太长了，最后 ${m.lost} 趟带不过去。`, m.cut && `有 ${m.cut} 趟只带行程，装到哪了带不过去。`].filter(Boolean).join('')}})
  },
  copy() { wx.setClipboardData({data: this.u, success: () => { R.snd.ok(); this.setData({out: null}) }, fail: () => tip('没复制上，再点一次')}) },
  noout() { this.setData({out: null}) },

  innO() { R.snd.soft(); this.setData({inn: {}}) },
  noinn() { this.setData({inn: null}) },
  paste() {
    wx.getClipboardData({success: r => this.read(String(r.data || '')), fail: () => tip('没拿到复制的内容，再点一次')})
  },
  read(s) {
    const m = s.match(/#m=([\w-]+)/), j = m && R.unz(m[1])
    if (!m) return tip(/#[tn]=/.test(s) ? '这是一趟行程的链接，不是搬家的' : '复制的不是搬家链接，回到原来那边再复制一次', 3000)
    if (!j) return tip('链接没带全，回到原来那边再复制一次', 3000)
    if (j.u && j.u === R.U.me) return tip('这就是原来那台手机', 2600)
    /* 附近短途第一版还没有，先不搬 */
    const M = R.mvPre(j), near = M.T.filter(x => x[0].near).length + M.H.filter(t => t.near).length
    M.T = M.T.filter(x => !x[0].near); M.H = M.H.filter(t => !t.near)
    this.setData({inn: {ok: 1, a: [M.T.length && `${M.T.length} 趟行程：${M.T.map(x => R.CITIES[x[0].to].n).join('、')}`, M.H.length && `去过的 ${M.H.length} 趟`, '清单、常带的东西、习惯、常去的城市'].filter(Boolean).join('；'), near}}); R.snd.soft()
  },
  move() { R.mvDo(); this.setData({inn: null}); getApp().globalData.cur = ''; setTimeout(() => wx.switchTab({url: '/pages/home/home'}), 700) },

  doc(e) { R.snd.soft(); wx.navigateTo({url: '/pages/doc/doc?k=' + ds(e).k}) },
  async wipe() {
    const n = R.ownT().length
    if (!await ask('全部清空？', `这台手机上的${n ? ` ${n} 趟行程、` : '行程、'}清单、习惯和记录都会清掉，找不回来。写进手机日历的，要自己去日历里删。`, '清空', '留着')) return
    R.C = R.CF = R.C0(); R.U = R.U0(); R.TRIPS = []; R.TR = null
    for (const k in R.SS) delete R.SS[k]; for (const k in R.KT) delete R.KT[k]
    R.save(); getApp().globalData.cur = ''; wx.switchTab({url: '/pages/home/home'}); tip('清空了')
  }
}))
