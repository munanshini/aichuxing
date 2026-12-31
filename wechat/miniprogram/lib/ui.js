// 每一页都用得到的：屏幕尺寸、照片怎么摆、一句话里的数字怎么单独放大
const R = require('./rules.js')

const W = wx.getWindowInfo()
let M = null
try { M = wx.getMenuButtonBoundingClientRect() } catch (e) {}
if (!M || !M.width) M = {top: (W.statusBarHeight || 20) + 4, height: 32, left: W.windowWidth - 94, width: 87}   // 个别手机刚打开时量不到
const st = W.statusBarHeight || 20, nh = Math.max(40, (M.top - st) * 2 + M.height)
/* st 状态栏高，nh 导航那一条的高，top 两个加起来，cap 右边给胶囊按钮留多宽，sb 底下横条的高 */
const BAR = {st, nh, top: st + nh, cap: W.windowWidth - M.left + 8, w: W.windowWidth, h: W.windowHeight, sb: W.safeArea ? Math.max(0, W.screenHeight - W.safeArea.bottom) : 0}
const px = n => n * W.windowWidth / 375   // 设计稿按 375 宽算的

/* 规则里的一句话，数字包在 <u> 里：拆成一段一段，数字那段单独放大 */
const strip = s => s.replace(/<[^>]+>/g, '')
const seg = h => String(h).split(/(<u[^>]*>[\s\S]*?<\/u>)/).filter(Boolean).map(s => { const m = s.match(/^<u([^>]*)>([\s\S]*)<\/u>$/); return m ? {n: 1, t: strip(m[2])} : {t: strip(s)} })

/* 一座城市的照片：没有自己的，窗外就是云 */
const photo = k => { const s = (R.BG[k] || []).find(x => x && x[0].slice(0, 2) === 'c/'); return s ? {f: s[0].slice(2), x: s[1], y: s[2], n: s[3]} : {f: 'sky', x: .5, y: .5} }
const SZP = {sky: [900, 900], hongkong: [900, 503]}
/* 照片铺满一块地方，地标不被裁掉 */
const cover = (k, w, h) => { const p = photo(k), z = SZP[p.f] || [900, 600], r = Math.max(w / z[0], h / z[1]), a = z[0] * r, b = z[1] * r; return {src: `/img/c/${p.f}.jpg`, st: `width:${a.toFixed(1)}px;height:${b.toFixed(1)}px;left:${((w - a) * p.x).toFixed(1)}px;top:${((h - b) * p.y).toFixed(1)}px`} }
/* 舷窗里的小图，夜里盖一层深蓝 */
const thumb = (k, h) => { const p = photo(k); return {src: `/img/t/${p.f}.jpg`, nt: p.n || h == null ? 0 : +(R.dark(h) * .62).toFixed(2)} }
const wrap24 = h => (h % 24 + 24) % 24

/* 去干嘛：一个目的一格。附近的几个还没搬过来，先摆出差和旅行 */
const goals = () => R.scAll().map(k => [k, R.scn(k)]).filter(([, c]) => c.far).map(([k, c]) => ({k, n: c.n, s: c.d, x: '去外地', v: '', src: `/img/t/${c.im.slice(2)}.jpg`}))
const goNew = (k, to) => { R.snd.soft(); wx.navigateTo({url: `/pack/new/new?k=${k}${to ? '&to=' + to : ''}`}) }

/* 飞机上的两排窗：必带一段、推荐一段，装好一样亮一扇 */
const plane = (G, t) => ({im: `/img/${R.wy(t).im}.png`, few: G.length < 2, w: G.map(([k, n, d]) => ({c: k, f: n || .01, on: Array.from({length: n}, (_, i) => i < d)}))})

/* 所有页面共用的开头：把尺寸放进去，回到前台时对一次日子 */
function page(o) {
  const show = o.onShow
  o.data = Object.assign({bar: BAR}, o.data)
  o.onShow = function () { R.tick(); if (show) show.call(this); if (this.draw) this.draw() }
  o.back = o.back || function () { if (getCurrentPages().length > 1) wx.navigateBack(); else wx.switchTab({url: '/pages/home/home'}) }
  o.none = function () {}
  return o
}
const sheet = {close(k) { return function () { this.setData({[k]: null}) } }}
/* 列表里点了第几个、是哪个 */
const ds = e => e.currentTarget.dataset
/* 问一句，点确定才做 */
const ask = (title, content, ok = '好', no = '算了') => new Promise(r => wx.showModal({title, content, confirmText: ok, cancelText: no, confirmColor: '#0052C9', cancelColor: '#566678', success: x => r(!!x.confirm), fail: () => r(false)}))
const tip = (s, ms = 2000) => wx.showToast({title: s, icon: 'none', duration: ms})
/* 出错了也别白屏：记一笔，提示一句 */
module.exports = {R, BAR, px, seg, strip, photo, cover, thumb, wrap24, goals, goNew, plane, page, sheet, ds, ask, tip}
