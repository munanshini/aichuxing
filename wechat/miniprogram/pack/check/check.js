// 出门安检：必带的少一样就拦，推荐的只问一次，最后摸口袋。全过了，回到行程那一页起飞
const {R, BAR, page, ds} = require('../../lib/ui.js')
const wait = ms => new Promise(r => setTimeout(r, ms)), IM = (n, g) => `/pack/i/${n}${g ? '-' + (g === 2 ? 1 : 0) : ''}.png`

Page(page({
  data: {sb: BAR.sb, st: '', sh: '', s: 0, ms: 0, ask: null, rec: null, dos: null, body: null},
  onLoad(q) {
    this.id = q.id; const t = R.TRIPS.find(t => t.id === q.id); if (!t) return wx.switchTab({url: '/pages/home/home'})
    R.use(t); if (!['night', 'door'].includes(R.S.k)) R.S.k = 'door'
    const h = Math.min(BAR.w * .72 / .861, BAR.h - BAR.top - BAR.sb - 330)   // 箱子最多放多大
    this.alive = 1; this.setData({bh: Math.max(200, h), bw: Math.max(200, h) * .861}); this.run()
  },
  onUnload() { this.alive = 0; if (R.S) R.save() },

  bag(b) {
    const W = R.DIM[b][0], p = n => (n * 100).toFixed(2) + '%'
    return R.all().filter(i => i.bag === b).map(i => { const [x, y, r] = R.pos(i.id), f = R.PB(b).f, [w, h] = R.SZ[i.img], a = (r ? h : w) * f, c = (r ? w : h) * f, o = R.on(i.id); return {i: i.id, x: (x + a) / W, s: `left:${p(x / W)};top:${p(y / 404)};width:${p(a / W)};height:${p(c / 404)}`, z: r ? `width:${p(w / h)};height:${p(h / w)};transform:translate(-50%,-50%) rotate(-90deg)` : '', im: IM(i.img, o ? 0 : i.must ? 2 : 1)} })
  },
  /* 问一句，点了才往下走 */
  q(x) { return new Promise(r => { this.res = r; this.setData({ask: x}) }) },
  yes() { const r = this.res; this.res = null; if (!r) return; this.setData({ask: null, rec: null, dos: null}); r() },

  async run() {
    const S = R.S, on = R.on, L = []
    for (const [b, n] of R.BAGS.slice(0, -1)) {
      let s = 0; const first = b === R.BAGS[0][0], draw = x => this.setData({slots: this.bag(b), ...x})
      draw({st: 'scan', b, sh: (first ? '先看' : '再看') + n, s: 0, ms: 0, lamp: '', hot: '', mv: 'in', w: b === 'pack' ? this.data.bw * .8966 : this.data.bw})
      await wait(480); if (!this.alive) return; this.setData({mv: ''})
      const to = async t => { const ms = Math.max(160, Math.round(Math.abs(t - s) * 15)); s = t; this.setData({s: t, ms}); await wait(ms + 40) }
      const X = this.bag(b), bad = R.all().filter(i => i.bag === b && (!on(i.id) && i.must || on(i.id) && R.bad(i))).map(i => [X.find(x => x.i === i.id).x * 100, i]).sort((a, c) => a[0] - c[0])
      for (const [x, i] of bad) {
        await to(Math.min(97, x + 1.5)); if (!this.alive) return
        R.snd.bad(); this.setData({lamp: 'r', hot: i.id}); const w = on(i.id) ? R.bad(i) : ''
        await this.q(w ? {im: IM(i.img), h: `${i.n}不能放这儿`, p: w, b: '挪到随身包'} : {im: IM(i.img, 2), must: 1, h: `${i.n}还没装`, p: i.note ? `小纸条：${i.note}` : (i.w || '自己加的') + '。', b: '装上了'}); if (!this.alive) return
        R.hit(); if (w) { R.ux('bag', i.id); R.C.bag[i.id] = 'pack' } else { S.st[i.id] = 1; R.lg('put', R.TR, {x: [i.id]}) } R.save(); R.snd.put(4); draw({lamp: '', hot: ''}); await wait(280); if (!this.alive) return
      }
      L.push(...R.all().filter(i => i.bag === b && !on(i.id) && !i.must))
      await to(100); if (!this.alive) return; R.snd.ok(); this.setData({lamp: 'g'}); await wait(520); if (!this.alive) return; this.setData({mv: 'go'}); await wait(340); if (!this.alive) return
    }
    if (L.length) {   // 推荐的只问一次：点掉不想带的，剩下的算装上了
      this.pick = {}; L.forEach(i => this.pick[i.id] = 1); this.R0 = L
      this.setData({st: 'mid', sh: '必带的都过了', rec: L.map(i => ({i: i.id, n: i.s, im: IM(i.img), on: true})), rn: L.length, rl: L.length}); await new Promise(r => { this.res = r }); if (!this.alive) return
      L.forEach(i => { if (this.pick[i.id]) S.st[i.id] = 1; else S.no[i.id] = 1 }); R.hit(); R.save(); R.snd.put(5)
    }
    if (R.todoLeft()) {
      const t = R.TODO.filter(t => !S.todo[t[0]]); this.setData({st: 'mid', sh: '还有要办的'})
      await this.q({h: `要办的还有 ${t.length} 件`, p: t.map(x => x[1]).join('；') + '。', b: '都办好了'}); if (!this.alive) return; t.forEach(x => S.todo[x[0]] = true); R.hit(); R.save(); R.snd.ok()
    }
    const D = R.doOf(R.TR, 'd'); if (D.length) {   // 自己定的「出门前一刻」，一件一件看
      this.setData({st: 'mid', sh: '走之前再看一眼', dos: D.map(d => ({n: d.n, on: false}))}); await new Promise(r => { this.res = r }); if (!this.alive) return; R.snd.ok()
    }
    const B = R.all().filter(i => i.bag === 'body'), c = {idcard: '伸', phone: '手', keys: '要', wallet: '钱'}, mn = B.length === 4 && B.every(i => c[i.id])
    if (B.length) {
      this.B = B; this.bd = () => B.map(i => ({i: i.id, n: i.n, c: mn ? c[i.id] : '', on: on(i.id), note: on(i.id) ? '' : i.note, im: IM(i.img)}))
      this.setData({st: 'body', sh: mn ? '最后摸一下口袋：伸、手、要、钱' : '最后摸一下口袋', body: this.bd()})
      if (B.some(i => !on(i.id))) await new Promise(r => { this.fin = r }); else await wait(500); if (!this.alive) return
    }
    S.pass = S.fin = S.mdone = true; S.lid = true; S.tab = R.MB(); S.sel = null; R.hit(); R.save()
    getApp().globalData.fly = this.id
    const P = getCurrentPages(); if (P.length > 1) wx.navigateBack(); else wx.redirectTo({url: '/pack/trip/trip?id=' + this.id})
  },
  recT(e) { const i = ds(e).i; if (this.pick[i]) delete this.pick[i]; else this.pick[i] = 1; R.snd.soft(); this.setData({rec: this.data.rec.map(x => ({...x, on: !!this.pick[x.i]})), rn: Object.keys(this.pick).length}) },
  doT(e) { const k = ds(e).k, d = this.data.dos.map((x, j) => j === k ? {...x, on: !x.on} : x); if (d[k].on) R.snd.put(3); else R.snd.soft(); this.setData({dos: d}) },
  bodyT(e) {
    const i = ds(e).i, S = R.S; if (R.on(i)) { delete S.st[i]; R.snd.soft() } else S.st[i] = 1
    const n = this.B.filter(x => R.on(x.id)).length; if (R.on(i)) R.snd.tick(n); R.hit(); R.save(); this.setData({body: this.bd()})
    if (n === this.B.length && this.fin) { const f = this.fin; this.fin = null; setTimeout(f, 460) }
  }
}))
