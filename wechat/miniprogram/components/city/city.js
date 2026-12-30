// 搜城市：建一趟、加常去的、换住的地方，用的是同一页。中文、拼音、首字母、省份和国家都认
const {R, tip} = require('../../lib/ui.js'), cfg = require('../../config.js')
Component({
  properties: {show: Boolean, home: Boolean, title: String, has: Array},   // home：挑住的城市，只摆国内和港澳；has：已经选上的
  data: {q: '', L: [], G: [], n: 0, own: false, cu: null},
  observers: {show(v) { if (v) { this.setData({q: '', cu: null}); this.run('') } }, has() { if (this.data.show && !this.data.cu) this.run(this.data.q.trim()) }},
  methods: {
    close() { this.triggerEvent('close') },
    inp(e) { this.data.q = e.detail.value; this.run(e.detail.value.trim()) },
    x(k) { const c = R.CITIES[k]; if (this.data.home) return c.c === c.n ? '' : c.c; return R.ORDER.includes(k) ? (c.c === c.n || c.dom === 'cn' ? '' : c.c) : c.cu ? '自己写的' : c.c },
    run(q) {
      const me = R.hmK(), f = L => L.filter(k => k && R.CITIES[k] && k !== me).map(k => ({k, n: R.CITIES[k].n, on: (this.data.has || []).includes(k)})), h = this.data.home
      if (!q) {
        const cn = [...new Set(['beijing', 'shanghai', 'c4401', 'c4403', 'c3301', 'chengdu', ...R.HOTC, 'sanya', 'harbin'])]
        return this.setData({q, L: [], n: 0, own: false, G: h ? [{h: '国内', c: f(cn)}, {h: '港澳', c: f(['hongkong', ...R.LITE.filter(k => R.CITIES[k].dom === 'hk')])}] : [{h: '自己写过的', c: f(Object.keys(R.U.cu))}, {h: '国内', c: f(cn)}, {h: '港澳和国外', c: f([...new Set(['hongkong', 'tokyo', 'bangkok', 'singapore', 'seoul', ...R.HOTW])])}].filter(g => g.c.length)})
      }
      const L = R.srchC(q, h)
      this.setData({q, n: L.length, G: [], own: cfg.typing && !h && !L.some(k => R.CITIES[k].n === q), L: L.slice(0, 40).map(k => ({k, n: R.CITIES[k].n, x: !h && k === me ? '你住在这' : this.x(k), me: !h && k === me, on: (this.data.has || []).includes(k)}))})
    },
    go() { const L = this.data.L; if (L.length === 1 || L[0] && L[0].n === this.data.q.trim()) this.pick(L[0].k) },
    tap(e) { this.pick(e.currentTarget.dataset.k) },
    pick(k) { if (!this.data.home && k === R.hmK()) return tip('你就住在这'); R.snd.ok(); this.triggerEvent('pick', {k}) },
    /* 自己写一座：名字、国内国外、那边多冷；国外的多问一句时差 */
    mk() { R.snd.soft(); const q = this.data.q.trim(); this.setData({cu: {n: /^[a-z\s]+$/i.test(q) ? '' : q.slice(0, 12), g: 'cn', z: 'mild', o: 0, t: '一样'}, Z: Object.entries(R.ZNS).map(([k, [n,,, x]]) => ({k, n, x}))}) },
    cn(e) { this.data.cu.n = e.detail.value.trim() },
    cg(e) { this.setData({'cu.g': e.currentTarget.dataset.v, 'cu.o': 0, 'cu.t': '一样'}); R.snd.soft() },
    cz(e) { this.setData({'cu.z': e.currentTarget.dataset.v}); R.snd.soft() },
    co(e) { const o = R.clamp(this.data.cu.o + +e.currentTarget.dataset.v, -20, 6); this.setData({'cu.o': o, 'cu.t': o ? `${o < 0 ? '慢' : '快'} ${Math.abs(o)} 小时` : '一样'}); R.snd.soft() },
    async cok() {
      const u = this.data.cu; if (!u.n) return tip('先写个名字')
      if (!await getApp().safe(u.n)) return
      const h = R.srchC(u.n).find(k => R.CITIES[k].n === u.n && !R.CITIES[k].cu), k = h || R.addU(u.n, u.z, u.g, u.g ? 0 : u.o); R.save()
      if (h) tip(`${u.n}本来就认得，按真的天气配`); this.pick(k)
    }
  }
})
