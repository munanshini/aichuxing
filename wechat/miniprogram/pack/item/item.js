// 改一样东西：要不要带、放哪、什么时候装、带几件、小纸条。箱子那一页和清单那一页都用它，改的是当前这一趟
const {R, tip} = require('../../lib/ui.js'), cfg = require('../../config.js')
/* 不能打字的时候，小纸条从这几句里挑 */
const WHERE = ['玄关', '书桌', '床头', '衣柜', '卫生间', '平常背的包']
Component({
  properties: {id: String},
  data: {i: null, open: false, typing: cfg.typing, WHERE},
  observers: {id(v) { if (v && R.TR && R.raw(v)) { this.k = v; this.setData({open: true}); this.put() } else if (this.data.open) this.setData({open: false}) }},
  methods: {
    put() {
      const i = R.item(this.k), demo = R.isD(R.TR), my = R.U.my.some(m => m.i === i.id), w = R.bad(i)
      this.setData({i: {...i, k: R.off0(i.id) ? 'no' : i.must ? 'must' : 'rec', u: i.u || '件', why: i.w || '自己加的', bad: w, my, keep: !demo && !my && !['phone', 'keys', 'idcard', 'wallet'].includes(i.id)}, B: R.BAGS, own: !!i.own})
    },
    fin() { R.hit(); R.save(); this.put(); this.triggerEvent('change') },
    kind(e) {
      const v = e.currentTarget.dataset.v, id = this.k; if (v === this.data.i.k) return
      if (v === 'no') { R.C.no[id] = 'a'; delete R.S.st[id]; if (!R.isD(R.TR)) R.lg('no', 0, {x: [R.item(id).n]}); R.snd.soft() } else { R.unNo(id); R.setMust(id, v === 'must'); R.S.pass = R.S.fin = false }
      this.fin()
    },
    bag(e) { const id = this.k, v = e.currentTarget.dataset.v; R.ux('bag', id); R.C.bag[id] = v; if (R.raw(id).bag === v) delete R.C.bag[id]; R.S.pos = {}; R.snd.soft(); this.fin() },
    when(e) { const id = this.k; R.ux('t', id); delete R.S.late[id]; R.C.t[id] = e.currentTarget.dataset.v; R.snd.soft(); this.fin() },
    qty(e) { const i = R.item(this.k); R.S.q[i.id] = R.clamp(i.q + +e.currentTarget.dataset.v, 1, 99); R.snd.soft(); this.fin() },
    note(e) { const v = e.currentTarget.dataset.v; this.setNote(v === this.data.i.note ? '' : v); R.snd.soft(); this.fin() },
    async typed(e) { const v = e.detail.value.trim(); if (v === this.data.i.note || v && !await getApp().safe(v)) return this.put(); this.setNote(v); this.fin() },
    setNote(v) { const id = this.k; R.ux('note', id); if (v) R.C.note[id] = v; else delete R.C.note[id]; if (!v && R.raw(id).p) R.C.note[id] = '' },
    async name(e) { const v = e.detail.value.trim(), o = R.raw(this.k); if (!v || !o || v === o.n || !await getApp().safe(v)) return this.put(); o.n = o.s = v; this.fin() },
    /* 以后每趟都带：记进「我常带的」 */
    keep() {
      const id = this.k, i = R.item(id), o = R.raw(id)
      if (!R.myAdd(R.myNew(id, i.n, i.img, {m: i.must ? 1 : 0, b: i.bag, w: i.t, q: i.q, p: i.note || '', z: R.MYZ.has(id) ? 1 : 0}))) return
      R.snd.ok(); tip(`${o ? i.n : ''}加进「我常带的」了，以后建行程都有`, 2400); this.fin()
    },
    del() {
      const id = this.k, n = R.item(id).n; R.C.own = R.C.own.filter(o => o.id !== id); R.S.own = R.S.own.filter(o => o.id !== id); if (R.TR.x) R.TR.x.own = R.TR.x.own.filter(o => o.id !== id)
      delete R.S.st[id]; if (R.S.sel === id) R.S.sel = null; R.hit(); R.save(); R.snd.soft(); this.triggerEvent('change'); this.triggerEvent('close'); tip(`${n}删掉了`)
    },
    close() { this.triggerEvent('close') }
  }
})
