// 在网上看的那一份：和检查用的是同一个样子，多接上几样，让人能真的点着用。
// 存的东西留在浏览器里（名字前面加 mini-，不碰网页版的）；弹窗、菜单、转发都画出来；写日历这种做不到的，说清楚
(() => {
  const PRE = 'mini-', LS = (() => { try { localStorage.setItem(PRE + 't', '1'); localStorage.removeItem(PRE + 't'); return localStorage } catch (e) { const m = {}; return {getItem: k => k in m ? m[k] : null, setItem: (k, v) => { m[k] = v }, removeItem: k => { delete m[k] }} } })()
  self.SEED = new Proxy({}, {has: (_, k) => LS.getItem(PRE + k) != null, get: (_, k) => typeof k === 'string' ? LS.getItem(PRE + k) ?? undefined : undefined, set: (_, k, v) => { LS.setItem(PRE + k, v); return true }, deleteProperty: (_, k) => { LS.removeItem(PRE + k); return true }})
  self.SIMSB = self !== top ? 47 : 8   // 电脑上套着手机框，留出状态栏；手机上浏览器自己有

  /* 鼠标当手指用：电脑上也能滑、能拖 */
  if (matchMedia('(hover:hover) and (pointer:fine)').matches) {
    /* 要是 Event 的下一层，组件框架才会把 touches 带上 */
    class Finger extends Event {}
    let on = null; const fire = (type, m, t) => { const e = new Finger(type, {bubbles: true, cancelable: true}), p = {identifier: 1, clientX: m.clientX, clientY: m.clientY, pageX: m.pageX, pageY: m.pageY, target: t}; e.changedTouches = [p]; e.touches = type === 'touchend' ? [] : [p]; t.dispatchEvent(e) }
    addEventListener('mousedown', m => { if (m.button) return; on = m.target; fire('touchstart', m, on) }, true)
    addEventListener('mousemove', m => { if (on) { if (!m.buttons) { fire('touchend', m, on); on = null } else fire('touchmove', m, on) } }, true)
    addEventListener('mouseup', m => { if (on) { fire('touchend', m, on); on = null } }, true)
    addEventListener('dragstart', e => e.preventDefault(), true)
  }

  /* 弹窗和菜单，照微信的样子 */
  const lay = document.createElement('div'); lay.id = 'lay'; document.body.append(lay)
  const el = (c, t, f) => { const e = document.createElement('div'); e.className = c.replace(/\w+/g, 'vw_$&');   // 前面加 vw_，不和页面里的名字撞
     if (t != null) e.textContent = t; if (f) e.onclick = f; return e }
  const show = (...L) => { lay.replaceChildren(...L); lay.className = 'vw_on' }, hide = () => { lay.className = ''; lay.replaceChildren() }
  const box = (t, c, a, b) => new Promise(r => { const m = el('md'), k = el('mb'), end = v => () => { hide(); r(v) }; m.append(el('mt', t), el('mc', c)); if (b) k.append(el('mx', b, end(false))); k.append(el('my', a, end(true))); m.append(k); show(m) })
  const menu = L => new Promise(r => { const s = el('as'), g = el('ag'), end = v => () => { hide(); r(v) }; L.forEach((t, i) => g.append(el('ai', t, end(i)))); s.append(g, el('ai ac', '取消', end(null))); show(el('am', '', end(null)), s) })
  const say = (o, x) => { o && o.success && o.success(x); o && o.complete && o.complete(x); return Promise.resolve(x) }, no = (o, x) => { o && o.fail && o.fail(x); o && o.complete && o.complete(x); return o && (o.fail || o.complete) ? Promise.resolve() : Promise.reject(x) }

  self.VIEW = () => {
    const wx = self.wx; let cal = 0
    Object.assign(wx, {
      showModal: o => box(o.title || '', o.content || '', o.confirmText || '确定', o.showCancel === false ? '' : o.cancelText || '取消').then(y => say(o, {confirm: y, cancel: !y})),
      showActionSheet: o => menu(o.itemList).then(i => i == null ? no(o, {errMsg: 'showActionSheet:fail cancel'}) : say(o, {tapIndex: i})),
      /* 浏览器写不了手机日历：说一声，再当它写好了，好接着往下看 */
      addPhoneCalendar: async o => { if (!cal) { cal = await box('这一步到微信里才是真的', '小程序会在这里把提醒写进手机日历，到点自己响。浏览器里做不到，先当它写好了。', '接着看', '不写了') ? 1 : 0; setTimeout(() => cal = 0, 4000) } return cal ? say(o, {errMsg: 'ok'}) : no(o, {errMsg: 'addPhoneCalendar:fail cancel'}) },
      setClipboardData: o => { self.clip = o.data; try { navigator.clipboard && navigator.clipboard.writeText(o.data).catch(() => {}) } catch (e) {} wx.showToast({title: '内容已复制', icon: 'success'}); return say(o, {}) },
      getClipboardData: async o => { let s = ''; try { s = await navigator.clipboard.readText() } catch (e) {} return say(o, {data: s || self.clip || prompt('把复制的链接粘贴到这里') || ''}) },
      request: o => { fetch(o.url, {credentials: 'omit'}).then(r => r.json().then(d => say(o, {statusCode: r.status, data: d}))).catch(e => no(o, {errMsg: String(e)})) },
      vibrateShort: o => { try { navigator.vibrate && navigator.vibrate(o && o.type === 'heavy' ? 24 : 10) } catch (e) {} return say(o, {}) }
    })
    /* 转发：把别人收到的卡片画出来，点开就是对方看到的样子 */
    const card = r => { const c = el('sc'), i = document.createElement('img'), base = self.PKGBASE; i.src = base + (r.imageUrl || '').replace(/^\//, ''); c.append(el('sn', '爱出行'), el('st', r.title), i, el('sf', '小程序')); const s = el('md sh'); s.append(el('mt', '转发出去的卡片长这样'), c); const k = el('mb'); k.append(el('mx', '关掉', hide), el('my', '看 TA 点开的样子', () => { hide(); const q = {}; (r.path.split('?')[1] || '').split('&').forEach(x => { const [a, b] = x.split('='); if (a) q[a] = decodeURIComponent(b || '') }); if (q.t) { self.app().globalData.tag = ''; self.asTA = 1; const R = self.req('lib/rules'), me = R.U.me; R.U.me = 'ta000'; self.nav.reLaunch(r.path); setTimeout(() => { R.U.me = me }, 60) } else self.nav.reLaunch(r.path) })); s.append(k); show(s) }
    const sh = self.share; self.share = o => { const r = sh(o); if (r) card(r); return r }
    const cap = document.getElementById('cap'), L = el('c1'), Q = el('c2'); cap.append(L, Q)
    L.onclick = () => menu(['转发给朋友', '重新进入小程序']).then(i => { if (i === 0) { if (self.page().onShareAppMessage) self.share({from: 'menu'}) } else if (i === 1) location.reload() })
    Q.onclick = () => box('在浏览器里看的样子', '写进日历、转发、震动，要到微信里才是真的。存的东西只在这个浏览器里，和网页版不相干。', '知道了')
    document.addEventListener('click', e => { const b = e.target.closest('wx-button'); if (b && /不好用/.test(b.textContent)) wx.showToast({title: '微信自己的反馈页，上架以后才有', icon: 'none'}) })
    /* 手机上往回滑、按返回键，就是小程序里的返回 */
    const to = wx.navigateTo, back = wx.navigateBack; let skip = 0
    wx.navigateTo = o => { const n = self.pages.length, r = to(o); if (self.pages.length > n) history.pushState(1, ''); return r }
    wx.navigateBack = o => { const n = self.pages.length, r = back(o); if (self.pages.length < n && history.state) { skip++; history.back() } return r }
    addEventListener('popstate', () => { if (skip) return void skip--; if (lay.className) { hide(); return history.pushState(1, '') } if (self.pages.length > 1) self.nav.navigateBack() })
    const q = Object.fromEntries(new URLSearchParams(location.search)); self.launch('pages/home/home', q.t ? {t: q.t} : {})
    addEventListener('visibilitychange', () => document.hidden ? self.bg() : self.fg())
  }
})()
