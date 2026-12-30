const {R, tip} = require('./lib/ui.js')
const cfg = require('./config.js')

App({
  globalData: {},

  onLaunch() {
    R.load()
    R.HOOK.toast = (s, ms) => tip(s, ms)
    R.HOOK.changed = () => { for (const p of getCurrentPages().slice(-1)) if (p.draw && !p.busy) p.draw() }
    R.HOOK.weather = k => this.weather(k)
    if (cfg.env && wx.cloud) wx.cloud.init({env: cfg.env, traceUser: false})
    /* 小程序发了新版：下次打开才会换，这里提一句，愿意就马上换 */
    const u = wx.getUpdateManager && wx.getUpdateManager()
    if (u) u.onUpdateReady(() => wx.showModal({title: '有新版本', content: '装好的进度都在，换上新的再继续。', confirmText: '马上换', cancelText: '等一下', confirmColor: '#0052C9', success: r => r.confirm && u.applyUpdate()}))
  },

  onHide() { this.at = Date.now(); R.save() },
  onShow(o) {
    /* 换了一天，或者隔了好一会儿才回来，每一趟都对一下走到哪一步了 */
    if (R.tick() || !(Date.now() - this.at < 18e5)) R.syncK()
    /* 从别人转发的卡片进来，带着一趟行程 */
    const t = o && o.query && o.query.t
    if (t && t !== this.seen) { this.seen = t; this.globalData.tag = t }
    R.getWx()
  },

  /* 取天气。正式的走云函数：小程序只能连备过案的网址，存天气的网站没备案，由云函数去取。
     没开云开发时，开发者工具里可以直接从网站取（要勾上「不校验合法域名」）；都取不到，清单按往年同期配 */
  weather(k) {
    if (k === 'near') return Promise.reject(Error('用不上'))
    if (cfg.env && wx.cloud) return wx.cloud.callFunction({name: 'weather', data: {k}}).then(r => { if (!r.result || !r.result.at) throw Error('空的'); return r.result })
    let env = 'release'
    try { env = wx.getAccountInfoSync().miniProgram.envVersion } catch (e) {}
    if (env !== 'develop' || !cfg.devWeather) return Promise.reject(Error('还没开云开发'))
    return new Promise((ok, no) => wx.request({url: cfg.devWeather + (k === 'more' ? 'weather-more.json' : 'weather.json'), timeout: 8000, success: r => r.statusCode === 200 ? ok(r.data) : no(Error(r.statusCode)), fail: no}))
  },

  /* 自己打的字，存下来以前先过微信的内容安全检查。过了才返回 true；没过、没查成都不存，并且说清是哪一种 */
  async safe(s) {
    s = String(s || '').trim()
    if (!s || this.passed && this.passed[s]) return true
    if (!cfg.typing || !cfg.env || !wx.cloud) { tip('打字还没开，先从现成的里挑'); return false }
    let r = null
    wx.showLoading({title: '存一下', mask: true})
    try { r = (await wx.cloud.callFunction({name: 'check', data: {text: s}})).result } catch (e) {}
    wx.hideLoading()
    if (r && r.ok) { (this.passed = this.passed || {})[s] = 1; return true }
    tip(r && r.ok === false ? '这几个字存不了，换个说法' : '没连上网，等一下再存', 2600)
    return false
  }
})
