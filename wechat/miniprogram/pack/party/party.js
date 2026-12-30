// 都备齐了：飞机（高铁、大巴）从云里开出来，背后是要去的那座城市，登机牌盖上「放行」
const {R, BAR, cover, plane} = require('../../lib/ui.js')
/* 轮子底在图里多高的地方 */
const RY = {p: 0, r: .2778 * .95, c: .2778 * .95}
const CF = ['#FFD24A', '#03C8FF', '#ffffff', '#FF8A3C', '#7BE4FF', '#FF7D86']
Component({
  properties: {show: Boolean},
  data: {on: false, b: BAR, d: null, conf: []},
  observers: {show(v) { if (v) this.go(); else if (this.data.on) this.setData({on: false}) }},
  lifetimes: {detached() { this.off() }},
  methods: {
    off() { (this.t || []).forEach(clearTimeout); this.t = [] },
    go() {
      const t = R.TR, S = R.S, c = R.cnt(), way = R.wayOf(t), night = S.k === 'night'
      if (S.pass && !S.lf) { S.lf = 1; R.lg('fly', t); R.save() }
      let n = 77; const rnd = () => (n = n * 16807 % 2147483647) / 2147483647
      const p = plane(R.prog().G, t); p.w.forEach(g => g.on = g.on.map(() => true))
      this.setData({on: true, d: {
        night, air: way === 'p', road: way === 'c', rl: Math.round(BAR.h * .36 + BAR.w * .94 * RY[way]), ...cover(t.to, BAR.w, BAR.h * .46), h: BAR.h * .46, p, t: [...(night ? '今晚就全备齐了！' : '都备齐了，出发！')],
        a: R.hmN(), a1: R.stC(R.hmK(), way), z: R.CT().n, z1: R.stC(t.to, way), n1: `${c.in}/${c.t}`, n2: `${c.mi}/${c.mt}`, n3: `${R.TODO.length - R.todoLeft()}/${R.TODO.length}`
      }, conf: Array.from({length: 36}, (_, i) => ({s: `left:${(rnd() * 100).toFixed(1)}%;background:${CF[i % 6]};width:${(8 + rnd() * 10).toFixed(0)}rpx;height:${(10 + rnd() * 14).toFixed(0)}rpx;border-radius:${i % 3 ? 2 : 50}%;animation-delay:${(.9 + rnd() * 1.6).toFixed(2)}s;animation-duration:${(2.4 + rnd() * 1.8).toFixed(2)}s`}))})
      this.off(); const s = (ms, f) => this.t.push(setTimeout(f, ms))
      R.PENTA.slice(0, 8).forEach((f, k) => R.tone(f, .13, .045, k * .07))
      s(700, () => { [523, 659, 784, 1047, 1319].forEach((f, k) => R.tone(f, .5, .07, k * .09)); R.buzz([20]) }); s(1950, () => R.snd.stamp())
    },
    close() { this.off(); this.triggerEvent('close') },
    home() { this.close(); wx.switchTab({url: '/pages/home/home'}) },
    none() {}
  }
})
