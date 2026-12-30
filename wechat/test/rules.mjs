// 小程序的规则和网页版逐项比：清单、几点出门、几点叫、要办的、时差。先在 aichuxing 根目录开 python3 -m http.server 8000
import {chromium} from 'playwright'
import {loadRules} from './load.mjs'
let ok = 0, no = 0
export const ck = (n, c, x = '') => { c ? ok++ : (no++, console.log('✗', n, String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 500))) }
if (process.argv[1] === new URL(import.meta.url).pathname) {
  const NOW = Date.UTC(2026, 11, 30, 4, 0), R = loadRules({}, {now: NOW})
  // 时差：每座城市，每一天，和浏览器自带的时区表比
  const zones = [...new Set(Object.values(R.CITIES).map(c => c.tz).filter(Boolean))]; let bad = [], n = 0
  for (const z of zones) { const k = Object.keys(R.CITIES).find(k => R.CITIES[k].tz === z), f = new Intl.DateTimeFormat('en-US', {timeZone: z, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric'})
    for (let d = Date.UTC(2025, 11, 25, 12); d < Date.UTC(2031, 11, 31); d += 864e5) { const o = {}; for (const p of f.formatToParts(d)) o[p.type] = +p.value; const want = (Date.UTC(o.year, o.month - 1, o.day, o.hour, o.minute) - d) / 36e5 - 8, got = R.off(k, new Date(d).toISOString().slice(0, 10)); n++; if (want !== got) bad.push([z, new Date(d).toISOString(), want, got]) } }
  ck(`时差：${zones.length} 个时区，${n} 天`, !bad.length, bad.slice(0, 4))
  // 随机的行程，两边都算一遍
  let x = 20261230; const rnd = n => (x = (x * 1103515245 + 12345) & 0x7fffffff) % n, pad = n => String(n).padStart(2, '0'), ks = [...R.ORDER, ...R.LITE], T = []
  for (let i = 0; i < 1500; i++) { const to = ks[rnd(ks.length)], W = R.waysOf(to), a = `2027-${pad(1 + rnd(12))}-${pad(1 + rnd(28))}`, d = rnd(4) ? rnd(12) : 0, b = R.dd(a, d), t = {id: 'q' + i, to, a, b, k: rnd(2) ? 'work' : 'fun', f: pad(rnd(24)) + ':' + pad(rnd(60)), v: W[rnd(W.length)]}; if (rnd(2)) t.g = pad(rnd(24)) + ':' + pad(rnd(60)); T.push(t) }
  const H = [{}, {t: -4, w: 1, x: 1}, {t: 4, w: -1, n: '20:15', c: 90, r: 75, e: 150, i: 200, z: 25, s: 50, b: '07:10', p: '5/19:30'}]
  const my = [{i: 'headset', n: '耳机', g: 'headset', m: 0, b: '', w: '', q: 1, on: 'wfn', z: 0, p: '', c: ''}, {i: 'gift', n: '小礼物', g: 'gift', m: 1, b: 'case', w: '', q: 2, on: 'w', z: 0, p: '', c: ''}]
  const calc = `([T,H,my])=>H.map((h,j)=>{U.hb=h;U.my=j?my:[];return T.map(t=>{t=JSON.parse(JSON.stringify(t));pin(t,1);const o=[kit(t),stgOf(t),leaveAt(t),backAt(t),todoOf(t),off(t.to,t.a),t.w];TRIPS.push(t);o.push(within(t,()=>[all().map(i=>[i.id,i.bag,i.must,i.q,i.t,i.w]),SPOT,calTx(),Object.keys(STG).map(k=>REM(k)),hd(),lefT(),when(t),['pack','case'].map(b=>all().filter(i=>i.bag==b).map(i=>pos(i.id)))]));TRIPS.pop();delete SS[t.id];delete KT[t.id];return JSON.stringify(o)})})`
  const A = new Function('R', `with(R){return(${calc})}`)(R)([T, H, my])
  const br = await chromium.launch(process.env.CHROMIUM ? {executablePath: process.env.CHROMIUM} : {}), c = await br.newContext({timezoneId: 'Asia/Shanghai', serviceWorkers: 'block'}), g = await c.newPage(); await g.route(/open-meteo|weather/, r => r.abort()); await g.clock.setFixedTime(NOW); await g.goto(process.env.URL0 || 'http://127.0.0.1:8000/'); await g.waitForTimeout(500)
  const B = await g.evaluate(`(${calc})(${JSON.stringify([T, H, my])})`); let same = 0; const df = []
  A.forEach((L, j) => L.forEach((s, i) => s === B[j][i] ? same++ : df.push([T[i], s, B[j][i]])))
  ck(`规则：${T.length} 趟、三种习惯，和网页版一样 ${same}/${T.length * H.length}`, !df.length, df[0] && (() => { const [t, a, b] = df[0]; let i = 0; while (a[i] === b[i]) i++; return JSON.stringify(t) + '\n小程序 ' + a.slice(Math.max(0, i - 80), i + 160) + '\n网页   ' + b.slice(Math.max(0, i - 80), i + 160) })())
  // 转发的内容：小程序写的，网页读得出；网页写的，小程序读得出
  const L1 = await g.evaluate(`(()=>{const t=pin({id:'t5',to:'london',a:'2027-03-10',b:'2027-03-14',k:'work',f:'13:05',v:'p',g:'20:40'});TRIPS.push(t);C.own.push({id:'o9',n:'泳镜',s:'泳镜',w:'这趟加的',bag:'case',t:'night',img:'goggle',must:true});C.note.passport='在床头第二个抽屉';C.must.umbrella=true;C.no.pillow='a';save();openTrip('t5');return shareL().url})()`)
  const q = R.rdTag('#' + L1.split('#')[1]), X = q && R.okX(q.J); ck('网页发来的，小程序读得出', q?.to === 'london' && q.f === '13:05' && q.g === '20:40' && X.x.own.some(o => o.n === '泳镜' && o.bag === 'case') && X.x.note.passport === '在床头第二个抽屉' && X.x.no.pillow === 1, [q, X])
  const back = R.zip2({u: 'abc', o: [['o9', '泳镜', 'case', 'night', 'goggle', 1, 2]], p: {passport: '在床头'}}); ck('小程序写的，网页读得出', await g.evaluate(s => JSON.stringify(unz(s)), back) === JSON.stringify(R.unz(back)))
  await br.close(); console.log(`规则：${ok} 项通过，${no} 项没过`); process.exit(no ? 1 : 0)
}
