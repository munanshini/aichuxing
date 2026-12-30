// 我常带的、出门要做的：记一次，以后每建一趟都照着来
const {R, BAR, page, ds, tip, strip} = require('../../lib/ui.js'), cfg = require('../../config.js')
const IM = n => `/pack/i/${n}.png`, KIND = [['w', '出差'], ['f', '旅行']], WHERE = ['玄关', '书桌', '床头', '衣柜', '卫生间', '平常背的包']
/* 附近短途第一版还没有，记着原来的，不动它 */
const onS = on => on.includes('w') && on.includes('f') ? '' : on.includes('w') ? '出差' : on.includes('f') ? '旅行' : '先不带'

Page(page({
  data: {sb: BAR.sb, tab: 'my', e: null, d: null, typing: cfg.typing, KIND, WHERE},
  onLoad(q) { this.name = ''; this.setData({tab: q.t === 'do' ? 'do' : 'my'}) },
  onUnload() { R.save() },
  tabTo(e) { const t = ds(e).t; if (t === this.data.tab) return; R.snd.soft(); this.setData({tab: t}) },

  draw() {
    const U = R.U, on = i => U.my.some(m => m.i === i), own = R.CF.own.filter((o, k, a) => !on(o.id) && !U.my.some(m => m.n === o.n) && a.findIndex(x => x.n === o.n) === k)
    const pic = i => IM(R.CAT[i] && R.CAT[i].img || i)
    this.setData({
      L: U.my.map(m => ({i: m.i, n: m.n, im: IM(m.g), m: !!m.m, s: onS(m.on)})), say: U.my.length ? this.inT(t => R.within(t, () => R.myOf(t).some(m => R.BASE[m.i] && !R.off0(m.i)))) || '建行程的时候，自动放进清单。' : '出门总要带、又总怕忘的，加在这里。建行程的时候，自动放进清单。',
      G: [['在清单里加过的', own.map(o => ({i: o.id, n: o.n, im: IM(o.img)}))], ...R.MYL.map(([h, I]) => [h, I.filter(i => !on(i)).map(i => ({i, n: R.myN(i), im: pic(i)}))])].filter(g => g[1].length).map(([h, c]) => ({h, c})),
      D: U.do.map(d => ({i: d.i, n: d.n, w: R.DOW.find(x => x[0] === d.w)[1], s: onS(d.on)})), S: R.DOS.filter(x => !U.do.some(d => d.n === x[0])).map(([n, w]) => ({n, w}))
    })
    if (this.data.e) this.er(this.data.e.i)
  },
  /* 放进了哪几趟 */
  inT(f) { return strip(R.inT(f)) },

  /* 必带还是推荐，点「必」就换 */
  must(e) { const m = R.U.my.find(m => m.i === ds(e).i); m.m = m.m ? 0 : 1; R.myClr(m.i, 'must'); if (m.m) R.snd.lock(); else R.snd.soft(); R.myCh(); this.draw(); tip(m.m ? `${m.n}是必带了，没装好不放行` : `${m.n}改成推荐了`, 1600) },
  add(e) {
    const i = ds(e).i, o = R.CF.own.find(o => o.id === i)
    if (!R.myAdd(o ? R.myNew(i, o.n, o.img, {m: o.must ? 1 : 0, b: o.bag, w: o.t}) : R.myNew(i, R.myN(i), R.CAT[i] && R.CAT[i].img || i))) return
    R.snd.put(R.U.my.length % 9); this.draw()
  },
  nameI(e) { this.name = e.detail.value.trim() },
  async nameOk() {
    const n = this.name; if (!n) return; const g = R.myG(n), k = R.myK0(n); if (g === 'lighter') return tip(`${n}随身、托运都不行，留在家里`, 2600)
    if (R.U.my.some(m => m.n === n || m.i === k)) return tip(`${n}已经有了`); if (!k && !await getApp().safe(n)) return
    if (!R.myAdd(k ? R.myNew(k, R.myN(k), R.CAT[k] && R.CAT[k].img || k) : R.myNew('y' + Date.now().toString(36), n, g))) return
    this.name = ''; this.setData({nv: ''}); R.snd.ok(); this.draw(); tip(`${n}加好了`)
  },

  /* ===== 改一样 ===== */
  open(e) { R.snd.soft(); this.er(ds(e).i) },
  er(i) { const m = R.U.my.find(m => m.i === i); if (!m) return this.setData({e: null}); const d = R.CAT[i] || {bag: (R.LIB.find(l => l[0] === i) || [])[2] || 'pack', t: 'night'}, s = this.inT(t => R.myOn(m, t) && R.within(t, () => !R.off0(i))); this.setData({e: {i, n: m.n, im: IM(m.g), m: !!m.m, w: m.on.includes('w'), f: m.on.includes('f'), b: m.b || d.bag, t: m.w || d.t || 'night', q: m.q, z: !!m.z, p: m.p || '', x: s || (m.on ? '以后建行程，自动放进清单' : '先不往清单里放'), bad: m.g === 'power' && m.b === 'case'}, B: R.BAG0}) },
  set(f) { const m = R.U.my.find(m => m.i === this.data.e.i); if (!m) return; f(m); R.snd.soft(); R.myCh(); this.draw() },
  on(e) { const k = ds(e).v; this.set(m => m.on = ['w', 'f', 'n'].filter(x => x === k ? !m.on.includes(x) : m.on.includes(x)).join('')) },
  em(e) { this.set(m => { m.m = +ds(e).v; R.myClr(m.i, 'must') }) },
  eb(e) { this.set(m => { m.b = ds(e).v; R.myClr(m.i, 'bag') }) },
  et(e) { this.set(m => { m.w = ds(e).v; R.myClr(m.i, 't') }) },
  eq(e) { this.set(m => m.q = R.clamp(m.q + +ds(e).v, 1, 20)) },
  ez(e) { this.set(m => m.z = +ds(e).v) },
  ep(e) { const v = ds(e).v; this.set(m => m.p = m.p === v ? '' : v) },
  async epI(e) { const v = e.detail.value.trim(); if (!this.data.e || v === this.data.e.p || v && !await getApp().safe(v)) return; this.set(m => m.p = v) },
  del() { const r = R.myDel(this.data.e.i); this.setData({e: null}); if (r) { R.snd.soft(); this.draw(); tip(`${r[1].n}不常带了`) } },
  noe() { this.setData({e: null}) },

  /* ===== 出门要做的 ===== */
  doQ(e) { const {n, w} = ds(e); if (!R.doAdd({i: 'd' + Date.now().toString(36), n, w, on: 'wfn', c: R.tsN()})) return; R.snd.ok(); this.draw() },
  doO(e) { const o = R.U.do.find(d => d.i === ds(e).i); this.o = o ? {...o, old: 1} : {i: 'd' + Date.now().toString(36), n: '', w: 'd', on: 'wfn', c: R.tsN()}; R.snd.soft(); this.dr() },
  dr() { const o = this.o; this.setData({d: {...o, wf: o.on.includes('w'), ff: o.on.includes('f'), x: o.w === 'd' ? '出门安检的最后，问你一遍做了没有。' : '排进行程的「要办的」，和订单、证件一起提醒。'}}) },
  dn(e) { this.o.n = e.detail.value.trim() },
  dw(e) { this.o.w = ds(e).v; R.snd.soft(); this.dr() },
  don(e) { const k = ds(e).v, o = this.o, v = ['w', 'f', 'n'].filter(x => x === k ? !o.on.includes(x) : o.on.includes(x)).join(''); if (!/[wf]/.test(v)) return tip('至少留一种行程'); o.on = v; R.snd.soft(); this.dr() },
  async dok() { const {old, ...d} = this.o; if (!d.n) return tip('先写要做什么'); const k = R.U.do.findIndex(x => x.i === d.i), was = k >= 0 ? R.U.do[k].n : ''; if (d.n !== was && !R.DOS.some(x => x[0] === d.n) && !await getApp().safe(d.n)) return; if (old && k >= 0) { R.U.do[k] = d; R.myCh() } else if (!R.doAdd(d)) return; R.snd.ok(); this.setData({d: null}); this.draw() },
  dx() { const k = R.U.do.findIndex(x => x.i === this.o.i), d = R.U.do.splice(k, 1)[0]; R.myCh(); R.snd.soft(); this.setData({d: null}); this.draw(); tip(`${d.n}删掉了`) },
  nod() { this.setData({d: null}) }
}))
