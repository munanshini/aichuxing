// 滚轮选时间。值有三种写法：21:00 是几点，数字是多少分钟，3/20:00 是提前几天、几点
// 滚轮停稳就算数，发一个 change；常用的几个写在 chips 里，点一下转过去
const {R} = require('../../lib/ui.js')
Component({
  properties: {
    show: Boolean, title: String, img: String, value: null, look: null,   // look：还没定的时候，滚轮先停在哪
    opt: Object, chips: Array, fx: String, lb: String, note: String, tabs: Array, tab: String
  },
  data: {cols: [], idx: []},
  observers: {'show,value,look,opt'(s, v, l, o) { if (s) this.put(v === '' || v == null ? l : v, o || {}) }},
  methods: {
    put(v, o) {
      if (v == null || v === '') return
      const k = R.pkC(v, o), i = k.to(v); this.k = k
      const sig = k.cols.map(c => c.v.length + '' + c.v[0]).join()
      if (sig !== this.sig) {   // 先把格子摆好，再转到那一格：一起给的话，微信的滚轮会停在第一格
        this.sig = sig; this.setData({cols: k.cols.map(c => c.v.map(x => c.u && !c.c ? `${x} ${c.u}` : String(x)))}, () => this.setData({idx: i}))
      } else if (i.join() !== this.data.idx.join()) this.setData({idx: i})
    },
    chg(e) {
      if (!this.data.show) return   // 收起来以后，滚轮才停稳的，不算
      const i = e.detail.value.map(x => x || 0); if (i.join() === this.data.idx.join()) return
      R.snd.lit(2); const v = this.k.of(i); this.data.idx = i; this.setData({idx: this.k.to(v)})
      if (v !== this.data.value) this.triggerEvent('change', {v})
    },
    chip(e) { const v = this.data.chips[e.currentTarget.dataset.i][1]; if (v === this.data.value) return R.snd.soft(); R.snd.ok(); this.triggerEvent('change', {v}) },
    tabTo(e) { const t = e.currentTarget.dataset.t; if (t !== this.data.tab) { R.snd.soft(); this.triggerEvent('tab', {t}) } },
    close() { this.sig = ''; this.triggerEvent('close') }
  }
})
