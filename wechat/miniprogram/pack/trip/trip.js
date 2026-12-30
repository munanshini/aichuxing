const {R, BAR, seg, strip, cover, wrap24, plane, page, ds, tip} = require('../../lib/ui.js')
const cfg = require('../../config.js'), share = require('../share.js')
const K = 750 / BAR.w   // 1px 等于几 rpx
const TABS = [['prep', '3 天前'], ['night', '前一晚'], ['door', '出门前'], ['back', '返程']]
const IM = (n, g) => `/pack/i/${n}${g ? '-' + (g === 2 ? 1 : 0) : ''}.png`

Page(page({
  data: {ok: false, typing: cfg.typing, sb: BAR.sb, tab: 0, fly: null, band: false, more: null, tz: null, edit: '', fin: false, dx: 0, zx: 0, add: ''},

  onLoad(q) { this.id = q.id; this.k0 = q.k },
  t() { return R.TRIPS.find(t => t.id === this.id) },
  onShow() {
    if (this.id === 'demo' && !this.t()) R.TRIPS.push({...R.DEMO})   // 从转发或者搜索直接进来看示例的
    const t = this.t(); if (!t) return wx.switchTab({url: '/pages/home/home'})
    if (!this.k0 && !this.seen) R.syncK()   // 头一次打开，停在这会儿该做的那一步；从清单、安检回来的，不动
    this.seen = 1; R.use(t); if (!R.isD(t)) getApp().globalData.cur = t.id
    if (this.k0 && this.k0 !== R.S.k) this.stage(this.k0); this.k0 = ''
    const g = getApp().globalData
    if (g.fresh === t.id) {   // 刚建好的：说一句清单是照什么配的
      g.fresh = ''; const q = R.clim(t.to, R.span(t)), un = R.gone().filter(i => t.un && t.un[i.id]).length, my = R.all().filter(i => i.my).length
      /* 提示条只显示两行，三十个字以内 */
      const a = `建好了，按${R.CITIES[t.to].cu ? `「${R.ZNS[R.CITIES[t.to].cu][0]}」` : `${R.CITIES[t.to].n} ${R.rng(q.lo, q.hi)}`}配的`, b = my ? `，常带的 ${my} 样也在里面` : un ? `，上次没用上的 ${un} 样先收着` : ''
      setTimeout(() => tip([...a + b].length > 30 ? a : a + b, 3000), 500)
    }
    if (g.fly === t.id) { g.fly = ''; setTimeout(() => this.setData({fin: true}), 260) }   // 安检刚放行
  },
  onHide() { R.save() },
  onUnload() { R.save(); clearTimeout(this.tb) },

  /* ===== 画这一页 ===== */
  draw(x) {
    const t = this.t(); if (!t) return; if (R.TR !== t) R.use(t)
    const S = R.S, {G} = R.prog(), c = R.cnt(), h = R.hd(), at = TABS.findIndex(x => x[0] === S.k), left = [R.todoLeft(), R.all().filter(i => i.t === 'night' && !R.on(i.id)).length, c.t - c.in, 4 - Object.keys(S.spot).length], n0 = S.k === 'night' || S.k === 'door' ? left[0] : 0
    const hero = BAR.top * K + 372, bx = R.clamp((BAR.h * K - (hero - 44) - 96 - (n0 ? 92 : 0) - 80 - 400 - BAR.sb * K), 340, 760), hr = wrap24(R.clk()[2])
    const d = {
      ok: true, id: t.id, demo: R.isD(t), k: S.k, gap: (BAR.h < 700 ? 396 : 376) + BAR.sb * 2, title: R.CT().n, sub: R.ttSub(), big: seg(h[0]), small: h[1], p: plane(G, t), ...this.pic(t, hero / K, hr), hero, bx,
      tabs: TABS.map((x, j) => ({k: x[0], n: j ? x[1] : R.STG.prep.t, on: j === at, ok: j <= at && !left[j], b: !j && at && at < 3 && left[0] ? left[0] : 0})), n0,
      todo: S.k === 'prep' ? R.TODO.map(x => ({i: x[0], n: x[1], s: x[2], on: !!S.todo[x[0]]})) : [], left0: left[0], B: this.belt(), cb: S.run >= 3 ? S.run : 0
    }
    if (S.k === 'night' || S.k === 'door') Object.assign(d, this.bags())
    if (S.k === 'back') { d.spots = S.ph ? [] : R.SPOT.map((s, k) => ({n: s[0], on: !!S.spot[k], cur: k === R.SPOT.findIndex((_, j) => !S.spot[j]), im: s[1].map(i => IM(R.item(i).img, S.spot[k] ? 0 : 1)), s: s[1].map(i => R.item(i).s).join('、')})); d.pick = S.ph ? R.all().filter(i => i.bag !== 'body' && !i.must && i.t === 'night').slice(0, 16).map(i => ({i: i.id, n: i.s, on: !!S.un[i.id], im: IM(i.img, S.un[i.id] ? 1 : 0)})) : [] }
    this.setData(Object.assign(d, x))
  },
  pic(t, h, hr) { const s = cover(t.to, BAR.w, h); return {src: s.src, st: s.st, nt: +(R.dark(hr) * .5).toFixed(2)} },

  /* 几个包左右滑着看，正在看的是第几个 */
  bags() {
    const S = R.S, now = R.now(), A = R.all(), mb = R.MB(), tab = Math.max(0, R.BAGS.findIndex(b => b[0] === S.tab))
    return {tab, bags: R.BAGS.map(([b, n]) => {
      const L = A.filter(i => i.bag === b), shut = b === mb && S.lid, o = {b, n, x: shut ? S.pass ? '都齐了' : '合上了' : R.bagLeft(b), shut}
      if (shut) o.lid = `/pack/i/${b}-${S.k === 'night' ? 'zz' : 'ok'}.png`
      if (b === 'body') { const c = {idcard: '伸', phone: '手', keys: '要', wallet: '钱'}; o.gate = L.map(i => ({i: i.id, n: i.n, c: c[i.id] || '', on: R.on(i.id), must: i.must, note: R.on(i.id) ? '' : i.note, im: IM(i.img, R.on(i.id) ? 0 : i.must ? 2 : 1)})); o.say = `${L.length === 4 && L.every(i => c[i.id]) ? '伸、手、要、钱，' : ''}出门前摸一遍口袋`; o.rows = Math.ceil(L.length / 2) } else if (!shut) o.slots = L.map(i => this.slot(i, now))
      return o
    })}
  },
  slot(i, now) {
    const W = R.DIM[i.bag][0], [x, y, r] = R.pos(i.id), f = R.PB(i.bag).f, [w, h] = R.SZ[i.img], a = (r ? h : w) * f, b = (r ? w : h) * f, o = R.on(i.id), late = !o && i.t === 'door' && R.S.k !== 'door', p = n => (n * 100).toFixed(2) + '%'
    return {i: i.id, n: `${i.n}${i.must ? '，必带' : ''}，${o ? '装好了' : late ? '出门前再装' : '还没装'}`, c: `${o ? 'in' : i.must ? 'must' : ''}${late ? ' late' : ''}${o && R.bad(i) ? ' bad' : ''}${now && now.id === i.id ? ' cur' : ''}`, s: `left:${p(x / W)};top:${p(y / 404)};width:${p(a / W)};height:${p(b / 404)}`, im: IM(i.img, o ? 0 : i.must ? 2 : 1), z: r ? `width:${p(w / h)};height:${p(h / w)};transform:translate(-50%,-50%) rotate(-90deg)` : '', e: o && i.img === 'pouch' ? i.s.slice(0, 3) : '', late}
  },

  /* ===== 下面那张卡片：这会儿该做的一件事 ===== */
  belt() {
    const S = R.S, c = R.cnt(), i = R.now(), N = R.nt, T = R.T, full = (h, p, ...a) => ({t: 'full', h, p, a}), b = (a, n, v, x) => ({a, n, v, x}), pk = R.MB() === 'pack', TR = R.TR
    const al = R.AL(); if (al.length && !S.sel) {   // 预报变了，多出来几样
      const z = al[0], one = al.length < 3
      return {t: 'card', ty: '临时广播', id: z.id, im: IM(z.img, 1), h: one ? `${z.n}${pk ? '也带上' : '申请登箱'}` : `${al.length} 样东西${pk ? '也带上' : '申请登箱'}`, p: one ? R.alW(z.id) : `预报变了：${al.map(x => x.s || x.n).slice(0, 4).join('、')}`, a: [b('alr', '让它上', 1), b('alr', '不用', 0)]}
    }
    if (S.pass && S.k !== 'prep' && S.k !== 'back') return full('都带齐了，路上慢点', R.isDay(TR) ? `${N(T('back'))} 再叫你，走之前看四个地方。` : `下一次叫你，是 ${R.md(TR.b)}退房前。`, b('share', '报个平安', 'peace'), b('tz', '那边的天气'), b('again', '再看一遍'))
    if (S.k === 'prep') {
      const n = R.todoLeft(), nc = R.needCal(), z = pk ? '装包' : '装箱'
      if (n) return nc ? {t: 'slim', h: `到点叫你${z}`, p: '写进手机日历，不开小程序也会响', a: [b('cal', '写进去')]} : {t: ''}
      return nc ? full('要办的都办好了', `下一次叫你，是${R.nD()} ${N(T('night'))}，开始${z}。`, b('cal', '写进手机日历'), b('stage', '看看前一晚', 'night')) : full('要办的都办好了', `下一次叫你，是${R.nD()} ${N(T('night'))}，开始${z}。`, b('stage', '看看前一晚', 'night'), b('list', '先改清单', 'edit'))
    }
    if (S.k === 'back') {
      const k = R.SPOT.findIndex((_, j) => !S.spot[j]), n = Object.keys(S.un).filter(x => S.un[x] && R.raw(x) && !R.mustOf(x))
      if (S.ph === 2) return full('记住了', (n.length ? n.map(x => R.item(x).s).join('、') + '，下次不默认带。' : '下次还按这份清单来。') + '必带的每趟都在。', b('home', '回首页'))
      if (S.ph) return full('这趟哪几样没用上？', '点一下，下次先不带。没有就直接点「记住了」。', b('mem', '记住了'))
      return k < 0 ? full('四处都看过了，回家吧', `带出来的 ${c.t} 样都在。`, b('ph', '顺手记一下'), b('share', '说一声', 'back')) : full(R.SPOT[k][0] + '看一眼', R.SPOT[k][2] + '。', b('spot', '都拿了', k))
    }
    if (i && S.sel && R.on(i.id)) { const w = R.bad(i); return {t: 'card', id: i.id, im: IM(i.img), h: i.n, must: i.must, p: w || `装好了，在${R.BN[i.bag]}里`, w: !!w, a: [w ? b('move', '挪到随身包', i.id) : b('desel', '好'), b('out', '拿出来', i.id), b('item', '改一改', i.id)]} }
    if (i) {
      const why = R.why(i), late = S.k === 'night' && i.t === 'night'
      return {t: 'card', sw: 1, more: 1, id: i.id, im: IM(i.img), h: i.n, must: i.must, u: i.note, p: `${S.k === 'door' && i.t === 'night' && !(+TR.id.slice(1) > R.dz(R.NOW0) - 288e5) ? '昨晚漏了这样。' : ''}${R.BAGS.some(x => x[0] === S.tab) && i.bag !== S.tab ? `放${R.BN[i.bag]}${why ? '，' : ''}` : ''}${why}`, l: i.must ? late ? `${R.MW()}再装` : '必带，滑不掉' : '不带', a: [b('put', '装进去', i.id), late && b('late', `${R.MW()}再装`, i.id), i.must ? b('item', '改一改', i.id) : b('no', '这次不带', i.id)].filter(Boolean)}
    }
    if (S.k === 'door') return full('最后几样也装好了', '过一遍安检再出门，不到半分钟。', b('sec', '过安检'))
    if (S.lid) return full(c.late ? '今晚装好了，去睡吧' : '都装好了，去睡吧', c.late ? `剩下 ${c.late} 样，${R.lab('door')} ${N(T('door'))} 叫你装。` : `${R.lab('door')} ${N(T('door'))} 叫你出门。`, ...(R.needCal() ? [b('cal', '写进手机日历'), b('share', '发给 TA', 'list')] : [b('share', '发给 TA', 'list')]), b('stage', '看看出门前', 'door'))
    return {t: 'zip', h: c.late ? '今晚能装的都装好了' : '都装好了', p: `${c.late ? `剩下 ${c.late} 样${R.MW()}再装。` : ''}拉上${R.BN[R.MB()]}，去睡吧。`}
  },

  /* ===== 点了什么 ===== */
  act(e) {
    const {a, v} = ds(e), S = R.S
    if (a === 'put') return this.put(v)
    if (a === 'stage') return this.stage(v)
    if (a === 'item') return this.setData({edit: v})
    if (a === 'list') return wx.navigateTo({url: `/pack/list/list?id=${this.id}&m=${v || 'tick'}`})
    if (a === 'cal') return wx.navigateTo({url: `/pack/bell/bell?id=${this.id}`})
    if (a === 'sec') return wx.navigateTo({url: `/pack/check/check?id=${this.id}`})
    if (a === 'home') return wx.switchTab({url: '/pages/home/home'})
    if (a === 'tz') return this.tzo()
    if (a === 'again') { R.snd.soft(); return this.setData({fin: true}) }
    if (a === 'late') { S.late[v] = 1; S.sel = null; R.hit(); R.snd.soft(); this.follow() }
    if (a === 'no') { const i = R.item(v); R.lg('no', R.TR, {x: [i.n]}); S.no[v] = 1; delete S.st[v]; S.sel = null; R.hit(); R.snd.soft(); tip(`${i.n}这趟不带，清单最下面还能找回来`, 2400); this.follow(); this.done() }
    if (a === 'out') { delete S.st[v]; R.lgOut(R.TR, v); S.sel = null; R.hit(); S.pass = S.fin = false; R.snd.soft() }
    if (a === 'desel') S.sel = null
    if (a === 'move') { const i = R.item(v), t = i.bag === 'case' ? 'pack' : 'case'; R.ux('bag', v); R.C.bag[v] = t; delete S.pos[v + t]; S.tab = t; S.sel = null; R.snd.put(); tip(`挪到${R.BN[t]}了`) }
    if (a === 'alr') this.alr(+v)
    if (a === 'spot') return this.spot(v)
    if (a === 'ph') S.ph = 1
    if (a === 'mem') { R.memo(); S.ph = 2; R.snd.ok() }
    R.save(); this.draw()
  },
  /* 点箱子里的一样：下面的卡片说这是什么；再点一下就装 */
  tapS(e) { const id = ds(e).i, S = R.S; if (this.moved) return; if (!R.on(id) && S.sel === id) return this.put(id); S.sel = S.sel === id ? null : id; R.snd.soft(); this.draw() },
  gate(e) {
    const id = ds(e).i, S = R.S; R.hit()
    if (R.on(id)) { delete S.st[id]; R.lgOut(R.TR, id); S.pass = S.fin = S.mdone = false; R.snd.soft() } else { S.st[id] = 1; R.lg('put', R.TR, {x: [id]}); R.snd.put(R.cnt().in % 9); this.after(R.item(id)) }
    R.save(); this.draw()
  },
  todo(e) {
    const i = ds(e).i, S = R.S; S.todo[i] = !S.todo[i]; R.hit()
    if (S.todo[i]) { R.snd.stamp(); R.lg('todo', R.TR, {x: [R.TODO.find(t => t[0] === i)[1]]}) } else { R.snd.soft(); S.pass = S.fin = false }
    if (!R.todoLeft()) { R.snd.up(); this.done() }
    R.save(); this.draw()
  },
  spot(v) { const k = v.currentTarget ? ds(v).v : v, S = R.S; if (S.spot[k]) delete S.spot[k]; else S.spot[k] = 1; R.hit(); const n = Object.keys(S.spot).length; R.snd.put(n * 2); if (n === 4) { R.lg('spot', R.TR); R.snd.up() } R.save(); this.draw() },
  unu(e) { const i = ds(e).i; R.S.un[i] = !R.S.un[i]; R.snd.soft(); this.draw() },
  alr(yes) { const S = R.S, L = R.AL(), X = L.length < 3 ? L.slice(0, 1) : L; R.hit(); S.sel = null; for (const i of X) { S.al = S.al.filter(x => x !== i.id); if (yes) { R.unNo(i.id); S.own.push({...i, w: R.alW(i.id)}) } else S.wno[i.id] = 1 } if (yes) { S.pass = S.fin = S.mdone = false; S.lid = false; R.snd.ok(); tip(X.length > 1 ? `${X.length} 样加进清单了` : `${X[0].n}加进清单了`) } else R.snd.soft() },

  /* ===== 装一样：图从卡片飞进箱子，飞机上亮一扇窗 ===== */
  put(id) {
    const S = R.S, i = R.item(id), t = Date.now(); if (this.busy) return
    if (i.bag !== 'body' && (S.tab !== i.bag || S.lid)) { S.tab = i.bag; S.lid = false }
    R.hit(); S.run = t - S.last < 2600 ? S.run + 1 : 1; S.last = t; const k = S.run - 1
    const fin = () => {
      this.busy = false; S.st[id] = 1; R.lg('put', R.TR, {x: [id]}); S.sel = null; S.n++; R.snd.put(k); setTimeout(() => R.snd.lit(k), 120)
      const w = R.bad(i); if (w) { S.sel = id; R.snd.bad(); tip(w, 2600) } else { this.after(i); this.follow() }
      R.save(); this.draw({fly: null, dx: 0, sw: ''})
    }
    this.busy = true; if (this.data.tab !== R.BAGS.findIndex(b => b[0] === S.tab)) this.draw()
    const q = wx.createSelectorQuery(); q.select('.tray').boundingClientRect(); q.select('#s-' + id).boundingClientRect()
    const to = setTimeout(fin, 700)   // 量不到位置，也照样装好
    q.exec(r => {
      const [a, b] = r || []; if (!this.busy) return; if (!a || !b || !b.width) { clearTimeout(to); return fin() }
      const m = this.slot(i).z, s = (x, y, w, h, z, o) => `left:${x}px;top:${y}px;width:${w}px;height:${h}px;transform:${z};opacity:${o}`
      this.setData({fly: {im: IM(i.img), s: s(a.left + 8, a.top + 6, a.width - 16, a.height - 12, 'none', 1)}, sw: 'gone'})
      setTimeout(() => this.setData({'fly.s': s(b.left, b.top, b.width, b.height, m ? 'rotate(-90deg)' : 'none', .9)}), 30)
      clearTimeout(to); setTimeout(fin, 310)
    })
  },
  /* 装完一样，看看有没有达成什么 */
  after(i) {
    const S = R.S, c = R.cnt()
    if (c.mi === c.mt && !S.mdone) { S.mdone = true; if (c.in < c.t) { this.setData({band: true}); R.snd.ok(); setTimeout(() => R.snd.lock(), 330); clearTimeout(this.tb); this.tb = setTimeout(() => this.setData({band: false}), 2400) } } else if (R.all().filter(x => x.bag === i.bag).every(x => R.on(x.id))) R.snd.ok()
    this.done()
  },
  done() { const S = R.S, c = R.cnt(); if (!S.fin && c.in === c.t && !R.todoLeft() && (S.k === 'night' || S.k === 'door')) { S.fin = S.pass = true; S.lid = true; S.tab = R.MB(); R.save(); setTimeout(() => this.setData({fin: true, band: false}), 480) } },
  /* 这个包装完了，过一会儿自己翻到下一样在的那个包 */
  follow() { const i = R.now(), S = R.S; if (i && !S.sel && S.tab !== i.bag && S.tab !== 'body') setTimeout(() => { const j = R.now(); if (j && !S.sel && S.tab !== j.bag && R.S === S) { S.tab = j.bag; this.draw() } }, 650) },

  swp(e) { const b = R.BAGS[e.detail.current], S = R.S; if (!b || S.tab === b[0]) return; S.tab = b[0]; S.sel = null; if (e.detail.source === 'touch') R.snd.soft(); this.draw() },
  toTab(e) { const b = R.BAGS[ds(e).i][0]; if (R.S.tab === b) return; R.S.tab = b; R.S.sel = null; R.snd.soft(); this.draw() },
  lidx() { R.S.lid = !R.S.lid; R.snd.soft(); this.draw() },
  stage(e) {
    const k = typeof e === 'string' ? e : ds(e).k, S = R.S; if (S.k === k) return; R.snd.soft()
    Object.assign(S, {k, sel: null, lid: S.pass && k !== 'prep' && k !== 'back', tab: k === 'prep' ? 'todo' : S.pass ? R.MB() : R.BAGS[0][0], n: 0, run: 0, ph: 0}); if (!S.hit) R.preset()
    this.draw({dx: 0, zx: 0, sw: ''}); wx.pageScrollTo({scrollTop: 0, duration: 0})
  },

  /* 卡片左右滑：往右装进去，往左不带（必带的滑不掉） */
  ts(e) { const b = this.data.B; if (!b.sw || this.busy) return; const t = e.touches[0]; this.o = {x: t.clientX, y: t.clientY} },
  tm(e) {
    const o = this.o, b = this.data.B; if (!o) return; const t = e.touches[0], dx = t.clientX - o.x, dy = t.clientY - o.y
    if (!o.on) { if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) return void (this.o = null); if (Math.abs(dx) < 9) return; o.on = 1 }
    const stuck = dx < 0 && b.must && R.S.k === 'door', d = Math.round(stuck ? dx * .22 : dx), hot = Math.abs(d) > 76
    if (hot !== !!o.hot) { o.hot = hot; if (hot) R.buzz(8) }
    if (d !== this.data.dx) this.setData({dx: d, hot, sw: 'drag'})
  },
  te() {
    const o = this.o, b = this.data.B, d = this.data.dx; this.o = null; if (!o || !o.on) return; this.moved = 1; setTimeout(() => this.moved = 0, 60)
    const no = d < -76 && !(b.must && R.S.k === 'door')
    if (d > 76) { this.setData({dx: 0, sw: ''}); return this.put(b.id) }
    if (no) { this.setData({dx: -BAR.w * 1.1, sw: 'out'}); return setTimeout(() => { this.setData({dx: 0, sw: ''}); this.act({currentTarget: {dataset: {a: b.must ? 'late' : 'no', v: b.id}}}) }, 160) }
    this.setData({dx: 0, sw: ''}); if (d < -14 && b.must && R.S.k === 'door') tip(`${b.h}是必带的，滑不掉`)
  },

  /* 拉链：拉到头，箱子就合上睡觉 */
  zw() { return BAR.w - (64 + 72) / K - 68 },   // 能拉多远
  zs(e) { this.z = {x: e.touches[0].clientX - this.data.zx, l: 0} },
  zm(e) { const z = this.z; if (!z) return; const x = R.clamp(e.touches[0].clientX - z.x, 0, this.zw()); if (Math.abs(x - z.l) > 9) { z.l = x; R.tone(300 + x * 2.2, .03, .05, 0, 'square'); R.buzz(4) } this.setData({zx: x, zd: true}); if (x >= this.zw() - 2) this.zend() },
  ze() { if (!this.z) return; this.z = null; if (this.data.zx > this.zw() * .6) this.zend(); else this.setData({zx: 0, zd: false}) },
  zend() { this.z = null; this.setData({zx: this.zw(), zd: false}); R.snd.lock(); setTimeout(() => { R.S.lid = true; R.S.tab = R.MB(); R.save(); this.draw({zx: 0}); [392, 330, 262].forEach((f, k) => R.tone(f, .5, .05, k * .22)) }, 240) },
  ztap() { if (!this.data.zx) this.zend() },

  /* ===== 弹层 ===== */
  moreo() {
    const t = R.TR, c = R.cnt(), o = R.OFF; R.snd.soft()
    this.setData({more: [['edit', 'pen', '改行程', `${t.a === t.b ? R.md(t.a) : `${R.sl(t.a)} 到 ${R.sl(t.b)}`}，${R.nt(t.f)} ${R.goW(t)}`], ['cal', 'bell', '到点叫你', R.nxT()], ['list', 'list', '改清单', `必带 ${c.mt} 样，推荐 ${c.rt} 样`], ['tz', 'clock', '两地时间和天气', o ? `${R.CT().n} ${R.hm(wrap24(R.nowH() + o))}，${o < 0 ? '慢' : '快'} ${Math.abs(o)} 小时` : '没有时差'], ['share', 'send', '发给 TA', '清单和小纸条一起带过去']].filter(x => x[0] !== 'edit' || !R.isD(t)).map(([a, i, n, s]) => ({a, i, n, s}))})
  },
  nomore() { this.setData({more: null}) },
  go(e) {
    const a = ds(e).a; this.nomore()
    if (a === 'edit') wx.navigateTo({url: `/pack/new/new?id=${this.id}`}); else if (a === 'tz') this.tzo(); else if (a !== 'share') this.act({currentTarget: {dataset: {a, v: a === 'list' ? 'edit' : ''}}})
  },
  /* 两地时间、那边的天气和穿着 */
  tzo() {
    const t = R.TR, D = R.duo(), [a,, b] = R.clk(), s = R.span(t), L = s[s.length - 1] < R.NOW0 ? s : s.filter(x => x >= R.NOW0), q = R.clim(t.to, s), w0 = (BAR.w - 84 / K) / 2, f = (k, h) => { const c = cover(k, w0, 110), z = wrap24(h); return {src: c.src, st: c.st, nt: +(R.dark(z) * .6).toFixed(2), h: R.hm(z), z: z < 8 || z >= 22} }
    R.snd.soft()
    this.setData({tz: {t: R.diff(), two: R.OFF ? [{n: D.a, ...f(D.ka, a)}, {n: D.b, ...f(D.kb, b)}] : [], jet: R.jet(), h: `${R.CT().n}这几天`, est: !q.n, w: R.CITIES[t.to].cu ? [] : L.slice(0, 5).map(x => { const w = R.wx(t.to, x); return {d: R.wk(x), s: R.sl(x), i: w.w, hi: w.hi, lo: w.lo, es: !w.live} }), src: strip(R.wxSrc(t.to, s)), wear: R.wearOf(t.to, s) + '。'}})
  },
  notz() { this.setData({tz: null}) },
  noedit() { this.setData({edit: ''}); this.draw() },
  redraw() { this.draw() },
  finx() { this.setData({fin: false}); this.draw() },
  addT() { this.setData({add: ' '}) }, noadd() { this.setData({add: ''}) }, addI(e) { this.nw = e.detail.value.trim() },
  /* 自己加一件要办的事 */
  async addOk() {
    const v = this.nw; if (!v || !await getApp().safe(v)) return; const id = 't' + Date.now(), x = [id, v, '自己加的', v], t = R.TR
    ;(t.todo = t.todo || []).push(x); R.TODO.push(x); R.S.todo[id] = false; R.S.pass = R.S.fin = false; R.hit(); R.save(); R.snd.ok(); this.nw = ''; this.draw({add: ''})
  },

  onShareAppMessage(e) { const k = e.from === 'button' ? e.target.dataset.v : 'list'; if (this.data.more) setTimeout(() => this.nomore(), 60); R.use(this.t()); return share(k) }
}))
