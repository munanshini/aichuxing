// 乱点：从首页开始随便点、随便滑、切到后台再回来，看会不会报错、白屏、卡住。node test/monkey.mjs 次数 种子
import {open, build, ck, sum, KEY} from './lib.mjs'
import * as D from './data.mjs'
build(); const S = await open(), N = +process.argv[2] || 250, seeds = process.argv[3] ? [+process.argv[3]] : [1, 2, 3, 4]
for (const seed of seeds) {
  let x = seed * 7919; const rnd = n => (x = (x * 1103515245 + 12345) & 0x7fffffff) % n, typing = seed % 2 === 0
  const g = await S.page({w: [390, 360, 375, 320][seed % 4], h: [844, 640, 667, 568][seed % 4], dpr: 1, now: ['2026-12-30T21:10:00+08:00', '2026-12-31T10:30:00+08:00', '2027-01-02T09:00:00+08:00', '2026-12-28T20:30:00+08:00'][seed % 4], data: D.data(D.three(), {my: D.my(), do: D.dos()}), set: {CFG: {typing, env: typing ? 'e' : ''}}, init: "self.cloudFn=(n,d)=>n==='check'?{ok:Math.random()>.3}:null;self.answer=()=>Math.random()>.35?{confirm:true}:{confirm:false,cancel:true};self.pick=o=>Math.random()>.3?Math.floor(Math.random()*o.itemList.length):null"})
  const log = []; let dead = ''
  for (let i = 0; i < N && !dead; i++) {
    const r = rnd(100)
    if (r < 3) { await g.evaluate('bg()'); await g.clock.fastForward([5e3, 7 * 60e3, 11 * 36e5][rnd(3)]); await g.evaluate('fg()'); log.push('切出去再回来') }
    else if (r < 6) { await g.evaluate(() => { if (pages.length > 1) nav.navigateBack() }); log.push('返回') }
    else {
      const t = await g.evaluate(k => {
        const P = [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop(), W = innerWidth, H = innerHeight, vis = e => { const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4 || r.right < 6 || r.left > W - 6 || r.bottom < 6 || r.top > H - 6) return false; const x = Math.min(W - 2, Math.max(2, r.left + r.width / 2)), y = Math.min(H - 2, Math.max(2, r.top + r.height / 2)), o = document.elementFromPoint(x, y); return o && (e === o || e.contains(o) || o.contains(e)) }
        const L = [...P.querySelectorAll('[aria-role],.go,.a2,.bc,.pull,button,wx-button,input,swiper-item')].filter(vis); if (!L.length) return null; const e = L[k % L.length], r = e.getBoundingClientRect(); return {x: Math.min(W - 3, Math.max(3, r.left + r.width / 2)), y: Math.min(H - 3, Math.max(3, r.top + r.height / 2)), n: (e.innerText || e.className || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 16), i: e.tagName === 'INPUT', p: pages[pages.length - 1].p}
      }, rnd(997))
      if (!t) { await g.waitForTimeout(400); if (await g.evaluate(() => !([...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop()?.innerText.trim()))) dead = '白屏'; continue }
      log.push(t.p.split('/').pop() + '「' + t.n + '」'); await g.touchscreen.tap(t.x, t.y); if (t.i) await g.keyboard.type(['杭州', 'bj', '小风扇', '护照'][rnd(4)])
      if (r > 92) { await g.evaluate(y => { const p = [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop(); p.scrollTop = y }, rnd(900)) }
    }
    await g.waitForTimeout(60 + rnd(260)); const e = g.er.filter(x => !/passive/.test(x)); if (e.length) dead = e[0]
  }
  ck(`乱点 ${N} 下，种子 ${seed}${typing ? '，能打字' : ''}`, !dead, dead.slice(0, 500) + '\n最后几步：' + log.slice(-10).join(' → ')); const d = await g.evaluate(k => { try { const o = JSON.parse(JSON.parse(store[k])); return Array.isArray(o.TRIPS) && !!o.U } catch (e) { return String(e) } }, KEY); ck('存的东西没坏 ' + seed, d === true, d); await g.c.close()
}
await S.close(); process.exit(sum('乱点') ? 1 : 0)
