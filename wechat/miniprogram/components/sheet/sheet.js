// 从底下升起来的弹层。show 一变就开合；往下拖、点外面、点叉都能关
const {BAR} = require('../../lib/ui.js')
Component({
  options: {multipleSlots: true},
  properties: {show: Boolean, title: String, tall: Boolean, foot: Boolean},
  data: {sb: BAR.sb, max: BAR.h - BAR.st - 26, up: false, in: false, dy: 0},
  observers: {
    show(v) {
      clearTimeout(this.t)
      if (v) { this.setData({in: true, dy: 0}); this.t = setTimeout(() => this.setData({up: true}), 30) } else if (this.data.in) { this.setData({up: false, dy: 0}); this.t = setTimeout(() => this.setData({in: false}), 260) }
    }
  },
  methods: {
    close() { this.triggerEvent('close') },
    none() {},
    ts(e) { this.y0 = e.touches[0].clientY; this.t0 = Date.now() },
    tm(e) { if (this.y0 == null) return; const y = Math.max(0, e.touches[0].clientY - this.y0); if (y > 4) this.setData({dy: y}) },
    te() { const y = this.data.dy, v = y / (Date.now() - this.t0 || 1); this.y0 = null; if (y > 110 || v > .55 && y > 30) this.close(); else if (y) this.setData({dy: 0}) }
  }
})
