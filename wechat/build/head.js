/* ===== 小程序这一头 =====
   网页才有的东西（存东西、声音、震动、提示、取数据），在这里换成微信的写法；下面的规则是从网页版 source/js 原样搬来的。
   WX 就是微信的 wx：规则里查天气的函数也叫 wx，所以在外面先换了个名字 */
const HOOK = {toast: null, changed: null, weather: null}   // app.js 里接上：提示条、天气变了刷新、从哪取天气
const localStorage = {
  getItem: k => { try { const v = WX.getStorageSync(k); return v === '' || v == null ? null : v } catch (e) { return null } },
  setItem: (k, v) => WX.setStorageSync(k, v),
  removeItem: k => WX.removeStorageSync(k)
}
/* 转发的内容要转成网址能用的字符，小程序里没有现成的，自己写一份 */
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
const btoa = s => { let o = ''; for (let i = 0; i < s.length; i += 3) { const a = s.charCodeAt(i), b = s.charCodeAt(i + 1), c = s.charCodeAt(i + 2); o += B64[a >> 2] + B64[(a & 3) << 4 | b >> 4] + (b !== b ? '=' : B64[(b & 15) << 2 | c >> 6]) + (c !== c ? '=' : B64[c & 63]) } return o }
const atob = s => { let o = '', v = 0, n = 0; for (const c of s.replace(/=+$/, '')) { const k = B64.indexOf(c); if (k < 0) throw Error('atob'); v = v << 6 | k; n += 6; if (n >= 8) { n -= 8; o += String.fromCharCode(v >> n & 255) } } return o }
/* 老一点的手机上没有的几个小工具 */
const AP = Array.prototype
if (!AP.at) Object.defineProperty(AP, 'at', {value(i) { return this[i < 0 ? this.length + i : i] }, configurable: true, writable: true})
if (!AP.findLastIndex) Object.defineProperty(AP, 'findLastIndex', {value(f) { for (let i = this.length; i--;) if (f(this[i], i, this)) return i; return -1 }, configurable: true, writable: true})
if (!AP.flatMap) Object.defineProperty(AP, 'flatMap', {value(f) { return [].concat(...this.map(f)) }, configurable: true, writable: true})
if (!AP.flat) Object.defineProperty(AP, 'flat', {value() { return [].concat(...this) }, configurable: true, writable: true})
if (!Object.fromEntries) Object.fromEntries = L => { const o = {}; for (const [k, v] of L) o[k] = v; return o }

/* 发给还没装小程序的人，用网页版的链接 */
const location = {origin: 'https://zhangnanai.com', pathname: '/words/vibe-coding/aichuxing-next/', search: '', hash: ''}
/* 网页的壳，这边都没有 */
const $ = () => null, $$ = () => [], P = {}, APP = {}, OV = [], SW = null, LAB = '', WEB = true, PT = '', PROTO = '', SIM = '', LIVE = true, INWX = true, IOS = false, HSA = false
const none = () => {}, still = () => false, oflSync = none, pop = none, popAll = none, show = none, home = none, rHome = none, rAll = none, rMon = none, rBelt = none, rBar = none, voStop = none, vsStop = none, inert = none, undoX = none, stuck = () => '', oflT = () => '', esc = s => String(s)
const toast = (s, t) => HOOK.toast && HOOK.toast(s, t)
/* 今天和现在几点，都按家里（北京时间）算。小程序会在后台放很久，回来的时候用 tick() 对一次日子 */
const szNow = () => new Date(Date.now() + 288e5).toISOString(), nowH = () => { const s = szNow(); return +s.slice(11, 13) + s.slice(14, 16) / 60 }
let NOW0 = szNow().slice(0, 10)
const tick = () => { const d = szNow().slice(0, 10), c = d !== NOW0; NOW0 = d; return c }

/* 目的地比家里快几小时，按那一天的夏令时算。网页用浏览器自带的时区表，安卓微信里没有，这里自己带一份（build/tz.mjs 生成，管到 2031 年底） */
const TZT = /*TZT*/{}, OFM = {}
/* 自己写的城市，时区写成 Etc/GMT-9 这样，正负和平常反着 */
const tzH = (z, ms) => { const g = /^Etc\/GMT(?:([+-])(\d+))?$/.exec(z); if (g) return g[2] ? (g[1] === '-' ? 1 : -1) * g[2] : 0; const L = TZT[z]; if (!L) throw Error('没有这个时区：' + z); const h = ms / 36e5; let o = L[0]; for (let i = 1; i < L.length; i += 2) { if (h < L[i]) break; o = L[i + 1] } return o / 60 }
const off = (k, s) => { const q = k + s; return q in OFM ? OFM[q] : OFM[q] = tzH(CITIES[k].tz, Date.parse(s + 'T12:00:00Z')) - 8 }

/* 声音用微信的音频，震动用微信的震动 */
let AC0
/* 网页里 a.connect(b) 会把 b 还回来，好一路连下去；微信不一定，这里补上 */
const acFix = c => { for (const k of ['createOscillator', 'createGain', 'createBufferSource', 'createBiquadFilter']) { const f = c[k]; if (f) try { c[k] = function () { const n = f.apply(c, arguments), g = n.connect; n.connect = function (d) { g.apply(n, arguments); return d }; return n } } catch (e) {} } return c }
const ac = () => AC0 = AC0 || acFix(WX.createWebAudioContext())
const buzz = p => { try { WX.vibrateShort({type: Array.isArray(p) ? 'heavy' : p > 11 ? 'medium' : 'light', fail: none}) } catch (e) {} }
/* 取天气：app.js 接上云函数；没接上就当没取到，清单按往年同期配 */
/* 网站以后加了城市，顺序会变；按名字对回来，没更新的小程序也照样有天气 */
const wxMap = j => j && Array.isArray(j.order) && Array.isArray(j.data) && j.order.join() !== ORDER.join() ? {...j, order: ORDER, data: ORDER.map(k => j.data[j.order.indexOf(k)] || {})} : j
async function wxGet(u) { if (!HOOK.weather || /open-meteo/.test(u)) throw Error('off'); const more = /weather-more/.test(u), j = await HOOK.weather(more ? 'more' : /weather-near/.test(u) ? 'near' : 'city'); return more ? j : wxMap(j) }
const wxShow = () => { wxSync(); if (HOOK.changed) HOOK.changed() }
const needM = () => [...new Set([...TRIPS.filter(t => t.b >= NOW0 && !isD(t)).map(t => t.near ? hcOf(t) : t.to), ...U.cities, hcK(), NT && NT.to])].filter(k => LITE.includes(k))
