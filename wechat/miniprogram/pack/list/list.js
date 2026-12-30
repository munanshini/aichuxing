const {R, BAR, page, ds, tip, ask} = require('../../lib/ui.js'), cfg = require('../../config.js')
const IM = (n, g) => `/pack/i/${n}${g ? '-' + (g === 2 ? 1 : 0) : ''}.png`

Page(page({
  data: {sb: BAR.sb, m: 'tick', edit: '', add: null, typing: cfg.typing},
  onLoad(q) { this.id = q.id; this.setData({m: q.m === 'edit' ? 'edit' : 'tick'}) },
  onShow() { const t = R.TRIPS.find(t => t.id === this.id); if (!t) return wx.switchTab({url: '/pages/home/home'}); R.use(t) },
  onUnload() { R.save() },

  draw() {
    const t = R.TR; if (!t || t.id !== this.id) return; const k = R.kinds(), S = R.S, on = R.on, n = a => a.filter(i => on(i.id)).length, edit = this.data.m === 'edit', H = {must: '必带', rec: '推荐', no: '不带的'}
    const one = (i, g) => ({i: i.id, n: edit ? i.s : i.n, im: IM(i.img, edit ? g === 'no' ? 1 : 0 : g === 'no' ? 1 : on(i.id) ? 0 : i.must ? 2 : 1), e: i.img === 'pouch' ? i.s.slice(0, 3) : '', on: on(i.id), s: g === 'no' ? t.un && t.un[i.id] ? '上次没用上' : '' : edit ? R.BN[i.bag] + (i.q > 1 ? ` × ${i.q}` : '') : `${R.BN[i.bag]}${i.qt ? '，' + i.qt : ''}${!on(i.id) && i.t === 'door' && S.k === 'night' ? `，${R.MW()}再装` : ''}${i.my ? '，常带' : ''}`})
    this.setData({title: `去${R.CT().n}的清单`, sub: `已带 ${R.cnt().in} / ${R.cnt().t} 样`, G: ['must', 'rec', 'no'].filter(g => k[g].length || edit && g === 'must').map(g => ({g, h: H[g], t: k[g].length ? R.TIP[g] : '还没有选，点亮几个「必」', x: g === 'no' || edit ? k[g].length : `${n(k[g])}/${k[g].length}`, L: k[g].map(i => one(i, g))}))})
  },
  mode(e) { const m = ds(e).m; if (m === this.data.m) return; R.snd.soft(); this.data.m = m; this.setData({m}); this.draw(); wx.pageScrollTo({scrollTop: 0, duration: 0}) },

  /* 勾一勾：装好、拿出来 */
  tick(e) {
    const id = ds(e).i, S = R.S, i = R.item(id); R.hit()
    if (R.on(id)) { delete S.st[id]; R.lgOut(R.TR, id); S.pass = S.fin = S.mdone = false; R.snd.soft() } else {
      S.st[id] = 1; R.lg('put', R.TR, {x: [id]}); R.snd.put(R.cnt().in % 9); const w = R.bad(i); if (w) { R.snd.bad(); tip(w, 2600) }
      const c = R.cnt(); if (c.mi === c.mt) S.mdone = true; if (!w && c.in === c.t && !R.todoLeft() && !S.fin && (S.k === 'night' || S.k === 'door')) { S.fin = S.pass = S.lid = true; S.tab = R.MB(); getApp().globalData.fly = this.id; R.save(); this.draw(); return setTimeout(() => this.back(), 500) }
    }
    R.save(); this.draw()
  },
  putBack(e) { R.unNo(ds(e).i); R.hit(); R.S.pass = R.S.fin = false; R.save(); R.snd.soft(); this.draw() },
  must(e) { const id = ds(e).i, v = !R.item(id).must, n = R.item(id).n; R.setMust(id, v); R.hit(); this.draw(); tip(v ? `${n}是必带了，没装好不放行` : `${n}改成推荐了`, 1600) },
  open(e) { this.setData({edit: ds(e).i}) },
  noedit() { this.setData({edit: ''}) },
  redraw() { this.draw() },

  /* ===== 加一样：点图就行；能打字的时候，也可以自己写名字 ===== */
  addo() { R.snd.soft(); this.A = {n: '', img: 'pouch', bag: R.BAGS.some(b => b[0] === R.S.tab) ? R.S.tab : R.BAGS[0][0], must: 0, tb: 0}; this.adr() },
  adr() {
    const A = this.A, inC = new Set(R.all().map(i => i.img)), has = new Set(R.all().map(i => i.id)), lt = A.img === 'lighter'
    this.setData({add: {...A, im: IM(A.img, A.n ? 0 : 1), w: lt ? `${A.n}随身、托运都不行，留在家里` : A.n ? '' : cfg.typing ? '打着字，图会自己换；不想打字，从下面挑' : '从下面挑一样', lt, B: R.BAGS, ok: !!A.n && !lt, L: R.LIB.filter(l => !inC.has(l[0])).map(l => ({i: l[0], n: l[1], im: IM(l[0]), on: l[0] === A.img && !!A.n})), my: R.U.my.filter(m => !has.has(m.i)).map(m => ({i: m.i, n: m.n, im: IM(m.g)}))}})
  },
  lib(e) { const l = R.LIB.find(l => l[0] === ds(e).i), A = this.A; A.n = l[1]; A.img = l[0]; if (!A.tb) A.bag = R.bagK(l[2]); R.snd.soft(); this.adr() },
  adN(e) { const A = this.A, v = e.detail.value.trim(); A.n = v; A.img = v ? R.guess(v) : 'pouch'; const l = R.LIB.find(l => l[0] === A.img); if (l && !A.tb) A.bag = R.bagK(l[2]); this.adr() },
  adM(e) { this.A.must = +ds(e).v; R.snd.soft(); this.adr() },
  adB(e) { this.A.bag = ds(e).v; this.A.tb = 1; R.snd.soft(); this.adr() },
  noadd() { this.setData({add: null}) },
  /* 「我常带的」里，这趟还没有的，点一下就放进来 */
  myIn(e) {
    const i = ds(e).i, m = R.U.my.find(m => m.i === i), S = R.S; if (!m) return; if (R.ids().includes(i)) R.unNo(i)
    if (!R.BASE[i]) { const d = R.CAT[i] || {u: ''}, l = R.LIB.find(l => l[0] === i), b = m.b || d.bag || l && l[2] || 'pack'; S.own = S.own.filter(o => o.id !== i); S.own.push({id: i, n: m.n, s: m.n, u: d.u || '', q: m.q, img: m.g, bag: R.BAGS.some(x => x[0] === b) ? b : 'pack', t: m.w || 'night', must: !!m.m, w: '你常带的'}) }
    R.hit(); S.pass = S.fin = S.mdone = false; R.save(); this.noadd(); R.snd.ok(); tip(`${m.n}放进来了`); this.draw()
  },
  async adOk() {
    const A = this.A; if (!A || !A.n || A.img === 'lighter') return; if (!R.LIB.some(l => l[1] === A.n) && !await getApp().safe(A.n)) return
    const o = {id: 'o' + Date.now().toString(36), n: A.n, s: A.n, w: A.must ? '每趟都带' : '这趟加的', bag: A.bag, t: 'night', img: A.img, must: !!A.must}
    R.C.own.push(o); if (!R.isD(R.TR)) R.lg('add', 0, {x: [o.n]}); R.hit(); R.S.pass = R.S.fin = false; if (A.must) R.S.mdone = false; R.save(); this.noadd(); R.snd.ok(); tip(R.bad(R.item(o.id)) || `${o.n}加进${A.must ? '必带' : '推荐'}了`); this.draw()
  },
  /* 恢复成预设：加的、改的、小纸条都收掉，装没装过的还在 */
  async reset() {
    if (!await ask('恢复成预设的清单？', '自己加的、改过的和小纸条都会收掉，别的行程也跟着变。', '恢复', '算了')) return
    const t = R.TR, S = R.S; R.C = R.CF = R.C0(); for (const k of ['x', 'un', 'nm']) delete t[k]; Object.assign(S, {no: {}, own: [], late: {}, q: {}, pos: {}, sel: null}); R.KT[t.id] = 0; R.use(t); for (const k in S.st) if (!R.BASE[k]) delete S.st[k]
    R.lg('reset', t); R.save(); R.snd.soft(); this.draw(); tip('恢复成预设了')
  },
  onShareAppMessage() { R.use(R.TRIPS.find(t => t.id === this.id)); return require('../share.js')('list') }
}))
