// 检查用的公共部分：开一个装着小程序的浏览器，定好时间、放好数据
import {chromium} from 'playwright'
import {build} from './sim/build.mjs'
export const KEY = 'aichuxing-1.6'
let ok = 0, no = 0
export const ck = (n, c, x = '') => { c ? ok++ : (no++, console.log('✗', n, String(typeof x === 'string' ? x : JSON.stringify(x) ?? '').slice(0, 400))) }
export const sum = n => { console.log(`${n}：${ok} 项通过，${no} 项没过`); return no }
export async function open(o = {}) {
  const b = await chromium.launch(process.env.CHROMIUM ? {executablePath: process.env.CHROMIUM} : {})
  return {b, close: () => b.close(), page: async (p = {}) => {
    const c = await b.newContext({viewport: {width: p.w || 390, height: p.h || 844}, deviceScaleFactor: p.dpr || 2, hasTouch: true, isMobile: true, timezoneId: 'Asia/Shanghai', locale: 'zh-CN', serviceWorkers: 'block'}), g = await c.newPage()
    const t = p.now || '2026-12-30T10:00:00+08:00'; await g.clock.install({time: new Date(t)}); await g.clock.resume()
    const seed = {}; if (p.data) seed[KEY] = JSON.stringify(JSON.stringify(p.data)); for (const k in p.seed || {}) seed[k] = JSON.stringify(p.seed[k])
    await g.addInitScript(([s, x]) => { self.SEED = s; Object.assign(self, x) }, [seed, p.set || {}])
    if (p.init) await g.addInitScript(p.init)
    g.er = []; g.on('pageerror', e => g.er.push(String(e.stack || e))); g.on('console', m => m.type() === 'error' && g.er.push(m.text()))
    await g.goto(process.env.SIMURL || 'http://127.0.0.1:8000/wechat/.shots/sim.html'); await g.waitForFunction('self.ready', null, {timeout: 8000}).catch(() => { throw Error('小程序没跑起来：\n' + g.er.join('\n').slice(0, 1500)) })
    await g.evaluate(([a, q]) => self.launch(a, q), [p.at || 'pages/home/home', p.q || {}]); await g.waitForTimeout(p.wait || 400)
    g.T = s => g.evaluate(s => { const p = [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop(); return [...p.querySelectorAll(s)].map(e => e.innerText.trim()) }, s)
    g.c = c; return g
  }}
}
export {build}
