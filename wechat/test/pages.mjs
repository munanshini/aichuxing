// 每一页、每一张弹层，在 6 种手机上看：有没有东西跑出屏幕、字被切掉、按钮太小、被底下的条盖住、图没找到、报错
import {open, build, ck, sum} from './lib.mjs'
import * as D from './data.mjs'
const SIZES = [[320, 568], [360, 640], [375, 667], [390, 844], [412, 915], [430, 932]]
const one = 't1767000000001'
const past = () => [D.trip('t1760000000001', 'shanghai', '2026-11-03', '2026-11-05', 'work', {rc: {it: [['laptop', 'laptop', '电脑', 1], ['blazer', 'blazer', '西装外套', 0], ['headset', 'headset', '耳机', 0]], un: {blazer: 1}}, w: [20, 12, 30, 3]}), D.trip('t1760000000003', 'london', '2026-05-01', '2026-05-07', 'fun', {rc: {it: [], un: {}}})]
const lg = [{a: '2026-12-30T09:10', k: 'put', i: one, n: '上海', x: ['laptop', 'charger']}, {a: '2026-12-30T08:50', k: 'drop', i: 't9', n: '成都', t: D.trip('t9', 'chengdu', '2027-01-20', '2027-01-22')}, {a: '2026-12-29T20:02', k: 'hb', h: 'n', x: '前一晚 21:30 叫我'}]
const full = () => D.data([...D.three(), ...past()], {my: D.my(), do: D.dos(), hb: {n: '21:30'}, un: {blazer: 1}, lg})
/* 名字、页面、参数、开页以后再做什么 */
const V = [
  ['首页', 'pages/home/home', {}, full], ['首页，第一次来', 'pages/home/home', {}, () => D.data([], {cities: [], seen: false})], ['首页，没有行程', 'pages/home/home', {}, () => D.data([])],
  ['首页，去干嘛', 'pages/home/home', {}, full, 'page().goO()'], ['建一趟', 'pack/new/new', {}, full], ['建一趟，还没选目的', 'pack/new/new', {to: 'tokyo'}, () => D.data([])], ['建一趟，搜城市', 'pack/new/new', {}, full, 'page().search()'], ['建一趟，几点起飞', 'pack/new/new', {}, full, 'page().goT()'], ['建一趟，返程', 'pack/new/new', {}, full, 'page().backT()'], ['改行程', 'pack/new/new', {id: one}, full],
  ['三天前', 'pack/trip/trip', {id: one, k: 'prep'}, full], ['前一晚', 'pack/trip/trip', {id: one, k: 'night'}, full], ['前一晚，随身包', 'pack/trip/trip', {id: one, k: 'night'}, full, 'page().toTab({currentTarget:{dataset:{i:1}}})'], ['前一晚，摸口袋', 'pack/trip/trip', {id: one, k: 'night'}, full, 'page().toTab({currentTarget:{dataset:{i:2}}})'],
  ['出门前', 'pack/trip/trip', {id: one, k: 'door'}, full], ['返程', 'pack/trip/trip', {id: one, k: 'back'}, full], ['更多', 'pack/trip/trip', {id: one}, full, 'page().moreo()'], ['两地天气', 'pack/trip/trip', {id: 't1767000000003'}, full, 'page().tzo()'], ['改一样', 'pack/trip/trip', {id: one, k: 'night'}, full, "page().setData({edit:'laptop'})"], ['全备齐', 'pack/trip/trip', {id: one, k: 'night'}, full, "app().globalData.fly='" + one + "';page().onShow()", 2800],
  ['清单，打勾', 'pack/list/list', {id: one, m: 'tick'}, full], ['清单，改', 'pack/list/list', {id: one, m: 'edit'}, full], ['到点叫你', 'pack/bell/bell', {id: one}, full], ['到点叫你，改时间', 'pack/bell/bell', {id: one}, full, "page().tm({currentTarget:{dataset:{k:'night'}}})"],
  ['安检', 'pack/check/check', {id: one}, full, '', 2600], ['我常带的', 'pack/my/my', {}, full], ['我常带的，空的', 'pack/my/my', {}, () => D.data([])], ['我常带的，改', 'pack/my/my', {}, full, "page().open({currentTarget:{dataset:{i:'headset'}}})"], ['出门要做的', 'pack/my/my', {t: 'do'}, full], ['出门要做的，改', 'pack/my/my', {t: 'do'}, full, "page().doO({currentTarget:{dataset:{i:'d1'}}})"],
  ['我的，行程', 'pages/mine/mine', {}, full], ['我的，走完的一趟', 'pages/mine/mine', {}, full, "page().open({currentTarget:{dataset:{id:'t1760000000001'}}})"], ['我的，习惯', 'pages/mine/mine', {}, full, "page().tabTo({currentTarget:{dataset:{t:'hb'}}})"], ['我的，选时间', 'pages/mine/mine', {}, full, "page().tabTo({currentTarget:{dataset:{t:'hb'}}});page().hb({currentTarget:{dataset:{k:'e'}}})"], ['我的，选一个', 'pages/mine/mine', {}, full, "page().tabTo({currentTarget:{dataset:{t:'hb'}}});page().hb({currentTarget:{dataset:{k:'t'}}})"], ['我的，记录', 'pages/mine/mine', {}, full, "page().tabTo({currentTarget:{dataset:{t:'log'}}})"], ['我的，空的', 'pages/mine/mine', {}, () => D.data([], {cities: []})],
  ['设置', 'pages/set/set', {}, full], ['设置，搬走', 'pages/set/set', {}, full, 'page().outO()'], ['设置，搬来', 'pages/set/set', {}, full, 'page().innO()'], ['隐私说明', 'pages/doc/doc', {k: 'yinsi'}, full], ['用户协议', 'pages/doc/doc', {k: 'xieyi'}, full]
]
/* 在页面里量 */
const look = () => {
  const W = innerWidth, H = innerHeight, P = [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop(), out = [], small = [], tiny = [], cut = [], lost = []
  const vis = e => { const s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > .05 }
  const inx = e => { for (let p = e.parentElement; p && p !== P; p = p.parentElement) { const o = getComputedStyle(p); if (/hidden|auto|scroll/.test(o.overflowX)) return true } return false }
  const nm = e => (e.innerText || e.getAttribute('src') || e.className || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 24) + ' <' + String(e.className).slice(0, 24) + '>'
  for (const e of P.querySelectorAll('*')) {
    const r = e.getBoundingClientRect(); if (!r.width || !r.height || !vis(e)) continue
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())
    if ((r.right > W + 1.5 || r.left < -1.5) && !inx(e) && own) out.push(nm(e))
    if (own) {
      const s = getComputedStyle(e), f = parseFloat(s.fontSize); if (f < W * 22 / 750 - .2) tiny.push(nm(e) + ' ' + f)
      if (e.scrollWidth > e.clientWidth + 2 && s.overflowX === 'hidden' && s.textOverflow === 'ellipsis' && e.clientWidth) cut.push(nm(e)); else if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth && s.display !== 'inline') cut.push(nm(e) + ' 撑破')
      if (e.scrollHeight > e.clientHeight + 6 && s.overflowY === 'hidden' && e.clientHeight) cut.push(nm(e) + ' 高')
    }
    const role = e.getAttribute('aria-role') || (e.tagName === 'BUTTON' && 'button'); if (role && /button|tab|switch|checkbox|radio/.test(role) && !e.closest('[class*="custom-tab"]') && !e.closest('[class*="pl_"]') && !e.closest('.slot')) {   // 箱子里画的东西大小按真的来，点不准可以点下面的卡片
      if (Math.min(r.width, r.height) < W * 56 / 750) small.push(nm(e) + ` ${r.width.toFixed(0)}×${r.height.toFixed(0)}`) }
    if (e.tagName === 'IMG' && !e.naturalWidth && e.complete) lost.push(e.src)
  }
  /* 滚到底以后，最后一行有没有被底下固定的条盖住 */
  let hid = ''; const fx = [...P.querySelectorAll('*')].filter(e => { const s = getComputedStyle(e), r = e.getBoundingClientRect(); return s.position === 'fixed' && r.width > W * .8 && r.bottom > H - 4 && r.top > H * .5 && r.height && vis(e) }), top = Math.min(H, ...fx.map(e => e.getBoundingClientRect().top))
  if (top < H && !P.querySelector('.st_ov,[class*="pt_o"]')) { P.scrollTop = 99999; const L = [...P.querySelectorAll('*')].filter(e => { if (fx.some(f => f.contains(e)) || !vis(e) || !['aria-role'].some(a => e.getAttribute(a))) return false; const r = e.getBoundingClientRect(); return r.height && r.width && r.right > 0 && r.left < W }); const b = L.filter(e => e.getBoundingClientRect().bottom > top + 6 && e.getBoundingClientRect().top < H); if (b.length) hid = nm(b[0]); P.scrollTop = 0 }
  return {out: [...new Set(out)].slice(0, 4), small: [...new Set(small)].slice(0, 4), tiny: [...new Set(tiny)].slice(0, 4), cut: [...new Set(cut)].slice(0, 5), lost: [...new Set(lost)].slice(0, 3), hid}
}
build(); const S = await open(), only = process.argv.slice(2)
for (const [w, h] of SIZES) for (const [n, at, q, d, js, ms] of V) {
  if (only.length && !only.some(o => n.includes(o) || o === String(w))) continue
  const g = await S.page({w, h, dpr: 1, at, q, data: d()}); if (js) { await g.evaluate(js); await g.waitForTimeout(ms || 520) } else if (ms) await g.waitForTimeout(ms)
  const r = await g.evaluate(look), t = `${n} ${w}×${h}`, er = g.er.filter(x => !/passive/.test(x))
  ck(t + ' 没有东西跑出屏幕', !r.out.length, r.out); ck(t + ' 按钮够大', !r.small.length, r.small); ck(t + ' 字不太小', !r.tiny.length, r.tiny); ck(t + ' 字没被切掉', !r.cut.length, r.cut); ck(t + ' 图都在', !r.lost.length, r.lost); ck(t + ' 底下的条没盖住东西', !r.hid, r.hid); ck(t + ' 没报错', !er.length, er)
  await g.c.close()
}
await S.close(); process.exit(sum('每一页的样子') ? 1 : 0)
