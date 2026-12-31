// 从头用到尾：建一趟、装箱、安检、返程、写日历、转发、搬家、打字检查、天气变了、隔天再开
import {open, build, ck, sum, KEY} from './lib.mjs'
import * as D from './data.mjs'
import {loadRules} from './load.mjs'
build(); const S = await open(), only = process.argv.slice(2), id = 't1767000000001', R0 = loadRules()
const T = async (n, f) => { if (only.length && !only.some(o => n.includes(o))) return; let g; const P = []; const page = async p => (g = await S.page(p), P.push(g), g); try { await f(page) } catch (e) { ck(n + ' 走不下去了', false, String(e.stack || e)) } for (const g of P) { const er = g.er.filter(x => !/passive/.test(x)); ck(n + ' 没报错', !er.length, er); await g.c.close() } }
/* 帮手：点一下、读规则里的值、等到什么出现 */
const tap = (g, s, k = 0) => g.evaluate(([s, k]) => { const p = [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop(), e = p.querySelectorAll(s)[k]; if (!e) throw Error('没有 ' + s + ' 第 ' + k); e.scrollIntoView({block: 'center'}); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2] }, [s, k]).then(([x, y]) => g.touchscreen.tap(x, y)).then(() => g.waitForTimeout(140))
const by = (g, s, t) => g.evaluate(([s, t]) => { const p = [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop(), k = [...p.querySelectorAll(s)].findIndex(e => e.innerText.replace(/\s+/g, '').includes(t)); if (k < 0) throw Error('没有写着「' + t + '」的 ' + s + '：' + [...p.querySelectorAll(s)].map(e => e.innerText.replace(/\s+/g, '')).join('|').slice(0, 300)); return k }, [s, t]).then(k => tap(g, s, k))
const body = g => g.evaluate(() => [...document.querySelectorAll('.simpage')].filter(e => e.style.display !== 'none').pop().innerText.replace(/\s+/g, ''))
const V = (g, js) => g.evaluate(js => { const R = req('lib/rules'); return eval(js) }, js)
const at = g => V(g, 'pages[pages.length-1].p'), tips = g => V(g, "calls.filter(c=>c[0]==='提示').map(c=>c[1])"), asks = g => V(g, "calls.filter(c=>c[0]==='弹窗').map(c=>c[1])"), disk = g => V(g, `JSON.parse(JSON.parse(store['${KEY}']))`)
const packAll = async g => { for (let i = 0; i < 60; i++) { const a = await V(g, "(()=>{const B=page().data.B;const p=B.t==='card'&&(B.a||[]).find(x=>x.a==='put');if(p)page().put(p.v);return p?1:B.t})()"); if (a !== 1) return a; await g.waitForTimeout(380) } }
const wk = [D.trip(id, 'shanghai', '2026-12-31', '2027-01-02', 'work', {f: '14:20', v: 'p', g: '18:30'})]

await T('第一次来', async page => {
  const g = await page({data: undefined}); ck('第一次来，首页说清楚干什么用', (await body(g)).includes('该带的都带上'), (await body(g)).slice(0, 200)); await by(g, '.go', '开始'); await g.waitForTimeout(400)
  ck('点开始，先问去干嘛', await at(g) === 'pages/home/home' && (await g.T('[class*="gs_g"]')).join().includes('旅行'), await g.T('[class*="gs_g"]')); await by(g, '[class*="gs_g"] [class*="gl_t"]', '旅行'); await g.waitForTimeout(400)
  ck('选了旅行，去建一趟，目的选好了', await at(g) === 'pack/new/new' && await V(g, 'page().data.k') === 'fun', [await at(g), await V(g, 'page().data.k')]); await by(g, '.wide', '建好'); await g.waitForTimeout(700)
  ck('建好了，直接到这一趟', await at(g) === 'pack/trip/trip', await at(g)); ck('说了清单照什么配的', (await tips(g)).some(t => /建好了，按/.test(t)), await tips(g)); const d = await disk(g); ck('存下来了', d.TRIPS.filter(t => t.id !== 'demo').length === 1, d.TRIPS)
  await V(g, 'page().back()'); await g.waitForTimeout(300); ck('回到首页，看得到这一趟', (await body(g)).includes(R0.CITIES[d.TRIPS.find(t => t.id !== 'demo').to].n), (await body(g)).slice(0, 200))
})

await T('先选目的', async page => {
  /* 首页上选出差、旅行，配出来的清单不一样 */
  const n = {}; for (const [k, w] of [['work', '出差'], ['fun', '旅行']]) { const g = await page({data: D.data([])}); await by(g, '.gw [class*="gl_t"]', w); await g.waitForTimeout(400); ck(`首页点${w}，到建一趟`, await at(g) === 'pack/new/new' && await V(g, 'page().nt.k') === k, await V(g, 'page().nt.k')); await V(g, 'page().ok()'); await g.waitForTimeout(600); n[k] = await V(g, 'R.all().map(i=>i.id).join()'); ck(`${w}记成常用的`, (await disk(g)).U.go.includes(k), (await disk(g)).U.go) }
  ck('出差带电脑和名片，旅行不带', /laptop/.test(n.work) && /cards/.test(n.work) && !/laptop/.test(n.fun) && !/cards/.test(n.fun), n)
  /* 直接点城市：不知道是出差还是旅行，先问 */
  const g = await page({data: D.data([])}); await V(g, "page().city({currentTarget:{dataset:{k:'tokyo'}}})"); await g.waitForTimeout(400); ck('直接点城市，目的空着等他选', await V(g, 'page().data.k') === '' && (await body(g)).includes('先选出差还是旅行'), await V(g, 'page().data.k')); await V(g, 'page().ok()'); await g.waitForTimeout(200); ck('没选就建，不建，说一声', await at(g) === 'pack/new/new' && (await tips(g)).some(t => /先选出差还是旅行/.test(t)), await tips(g)); await by(g, '#kd>view', '旅行'); ck('选了就能建', (await body(g)).includes('建好，看清单')); await V(g, 'page().ok()'); await g.waitForTimeout(500); ck('建的是旅行', (await disk(g)).TRIPS.find(t => t.to === 'tokyo').k === 'fun')
  const h = await page({data: await disk(g)}); await V(h, "page().city({currentTarget:{dataset:{k:'tokyo'}}})"); await h.waitForTimeout(400); ck('去过的城市，照上次的目的', await V(h, 'page().data.k') === 'fun')
  /* 底下中间的加号、我的里面建一趟，也先问 */
  const p = await page({data: D.data([])}); await tap(p, '.simpage [class*="tb_hub"]'); await p.waitForTimeout(400); ck('中间的加号，先问去干嘛', await V(p, 'page().data.go') === true && await at(p) === 'pages/home/home'); await V(p, 'page().nogo()'); await V(p, "wx.switchTab({url:'/pages/mine/mine'})"); await p.waitForTimeout(300); await by(p, '.wide', '建一趟'); await p.waitForTimeout(400); ck('我的里面建一趟，也先问', await V(p, 'page().data.go') === true); await by(p, '[class*="gs_g"] [class*="gl_t"]', '出差'); await p.waitForTimeout(400); ck('选了就走', await at(p) === 'pack/new/new' && await V(p, 'page().nt.k') === 'work')
})

await T('建一趟', async page => {
  const g = await page({at: 'pack/new/new', q: {k: 'work'}, data: D.data([])}); await V(g, 'page().search()'); await g.waitForTimeout(400); await g.fill('.simpage input', 'hangzhou'); await g.waitForTimeout(200); await tap(g, '.simpage [class*="ct_l"]'); await g.waitForTimeout(400)
  ck('搜拼音，选到杭州', await V(g, "R.CITIES[page().nt.to].n") === '杭州', await V(g, 'page().nt.to'))
  await V(g, 'page().turn({currentTarget:{dataset:{v:1}}});page().turn({currentTarget:{dataset:{v:1}}})'); const c = await V(g, "page().data.cal.map(c=>c.s)"); ck('往后翻，过年的日子选得到', c.includes('2027-02-06') || c[0] > '2027-01-20', c); const a = c[10], b = c[14]
  await V(g, `page().day({currentTarget:{dataset:{s:'${a}'}}})`); ck('点一天，就是当天来回', (await V(g, 'page().data.ds')).includes('当天来回')); await V(g, `page().day({currentTarget:{dataset:{s:'${b}'}}})`); ck('再点一天，是哪几天', await V(g, 'page().nt.a+page().nt.b') === a + b)
  await V(g, 'page().goT()'); await g.waitForTimeout(400); await V(g, "page().wset({detail:{v:'07:35'}})"); ck('改几点走，当场说几点出门', /07:35|7:35/.test(await V(g, 'page().data.f')) && /得出门/.test(await V(g, 'page().data.fx')), await V(g, 'page().data.fx')); await V(g, 'page().wend()')
  await V(g, 'page().backT()'); await g.waitForTimeout(300); await V(g, "page().wset({detail:{v:'20:10'}})"); await V(g, 'page().wend()'); await V(g, 'page().ok()'); await g.waitForTimeout(500); const t = (await disk(g)).TRIPS.find(t => t.id !== 'demo'); ck('都记对了', t && t.a === a && t.b === b && t.f === '07:35' && t.g === '20:10', t)
  /* 当天来回，回来比去还早：说一声 */
  const h = await page({at: 'pack/new/new', q: {k: 'work'}, data: D.data([])}); await V(h, "page().day({currentTarget:{dataset:{s:page().data.cal.find(c=>!c.off).s}}});page().nt.f='12:00';page().nt.g='09:00';page().time()"); ck('回来比去早，会提醒', await V(h, 'page().data.bad') === true && /再看一眼/.test(await V(h, 'page().data.gx')))
  ck('过去的日子点不了', await V(h, "(()=>{const s=page().data.cal[0].s,a=page().nt.a;page().day({currentTarget:{dataset:{s}}});return page().data.cal[0].off&&page().nt.a===a})()"))
})

await T('装箱', async page => {
  const o = {at: 'pack/trip/trip', q: {id}, now: '2026-12-30T21:20:00+08:00'}, g = await page({...o, data: D.data(wk)}); ck('晚上打开，停在前一晚', await V(g, 'R.S.k') === 'night'); const n0 = await V(g, 'R.cnt().t')
  await by(g, '.belt .go', '装进去'); await g.waitForTimeout(700); ck('点一下，装好一样', await V(g, 'R.cnt().in') === 1); const x = await V(g, 'page().data.B.id'); await V(g, "page().act({currentTarget:{dataset:{a:'late',v:page().data.B.id}}})"); ck('明早再装，就先跳过', await V(g, 'page().data.B.id') !== x)
  ck('装完停下来', await packAll(g) === 'zip', await V(g, 'page().data.B')); await g.waitForTimeout(300); ck('窗户亮的数对得上', await V(g, "page().data.p.w.reduce((s,x)=>s+x.on.filter(Boolean).length,0)===R.cnt().in")); ck('一样没少', await V(g, 'R.cnt().t') === n0)
  await V(g, 'page().ztap()'); await g.waitForTimeout(500); ck('拉上拉链，箱子合上', await V(g, 'R.S.lid') === true && /去睡吧/.test(await V(g, 'page().data.B.h')))
  /* 关掉再开，装到哪了还在 */
  const d = await disk(g), k = await V(g, 'R.cnt().in'), h = await page({...o, now: '2026-12-31T10:25:00+08:00', data: d}); ck('第二天早上打开，自己翻到出门前', await V(h, 'R.S.k') === 'door', await V(h, 'R.S.k')); ck('昨晚装的都还在', await V(h, 'R.cnt().in') === k, [k, await V(h, 'R.cnt().in')])
  ck('出门前也装完', await packAll(h) !== 1); ck('接着是过安检', /过安检/.test(JSON.stringify(await V(h, 'page().data.B.a')) || '') || await V(h, "R.all().filter(i=>i.bag==='body'&&!R.on(i.id)).length") > 0, await V(h, 'page().data.B'))
})

await T('卡片左右滑', async page => {
  const g = await page({at: 'pack/trip/trip', q: {id, k: 'night'}, data: D.data(wk)}), c = await g.context().newCDPSession(g)
  const sw = async dx => { const b = await (await g.$('.simpage .bc')).boundingBox(), x = b.x + b.width / 2, y = b.y + 40; await c.send('Input.dispatchTouchEvent', {type: 'touchStart', touchPoints: [{x, y}]}); for (let i = 1; i <= 8; i++) { await c.send('Input.dispatchTouchEvent', {type: 'touchMove', touchPoints: [{x: x + dx * i / 8, y}]}); await g.waitForTimeout(16) } await c.send('Input.dispatchTouchEvent', {type: 'touchEnd', touchPoints: []}); await g.waitForTimeout(700) }
  const a = await V(g, 'page().data.B.id'); await sw(150); ck('往右滑，装进去', await V(g, `R.on('${a}')`) === true || await V(g, `!!R.on('${a}')`)); const b = await V(g, 'page().data.B'); await sw(-150); ck('往左滑，这次不带（必带的是明早再装）', await V(g, b.must ? `!!R.S.late['${b.id}']` : `R.gone().some(i=>i.id==='${b.id}')`), b); const d = await V(g, 'page().data.B.id'); await sw(30); ck('滑一点点，不算', await V(g, `!R.on('${d}')`) && await V(g, 'page().data.B.id') === d)
})

await T('安检', async page => {
  const g = await page({at: 'pack/trip/trip', q: {id}, now: '2026-12-31T10:40:00+08:00', data: D.data(wk, {my: D.my(), do: D.dos()})}); await V(g, "wx.navigateTo({url:'/pack/check/check?id='+page().id})"); const seen = new Set()
  for (let i = 0; i < 240; i++) {
    await g.waitForTimeout(120); if (await at(g) !== 'pack/check/check') break
    const s = await V(g, "(()=>{const d=page().data;return{h:d.ask&&d.ask.h,must:d.ask&&d.ask.must,rec:!!d.rec,dos:d.dos&&d.dos.map(x=>x.n),body:d.st==='body'&&d.body&&d.body.filter(b=>!b.on).map(b=>b.i)}})()")
    if (s.h) { seen.add(s.must ? 'must' : s.h.slice(0, 3)); await V(g, 'page().yes()') } else if (s.rec) { seen.add('rec'); await V(g, "page().recT({currentTarget:{dataset:{i:page().data.rec[0].i}}})"); await V(g, 'page().yes()') } else if (s.dos) { seen.add('dos:' + s.dos); await V(g, 'page().yes()') } else if (s.body && s.body.length) { seen.add('body'); await V(g, `page().bodyT({currentTarget:{dataset:{i:'${s.body[0]}'}}})`) }
  }
  ck('必带没装的，一样一样拦', seen.has('must'), [...seen]); ck('推荐的只问一次', seen.has('rec'), [...seen]); ck('要办的没办，问一句', seen.has('要办的'), [...seen]); ck('自己定的「出门前一刻」也问', [...seen].some(x => /^dos:/.test(x) && x.includes('关燃气')), [...seen]); ck('最后摸口袋', seen.has('body'), [...seen])
  await g.waitForTimeout(2300); ck('过完回到这一趟', await at(g) === 'pack/trip/trip'); ck('放行，飞机起飞', await V(g, 'R.S.pass') === true && (await body(g)).replace(/\s/g, '').includes('都备齐了，出发'), (await body(g)).slice(0, 200)); ck('点掉的那样，这趟不带了', await V(g, 'R.gone().length') >= 1)
})

await T('返程', async page => {
  const g = await page({at: 'pack/trip/trip', q: {id}, now: '2027-01-02T11:00:00+08:00', data: D.data(wk)}); ck('回来那天打开，翻到返程', await V(g, 'R.S.k') === 'back', await V(g, 'R.S.k')); for (let i = 0; i < 4; i++) await by(g, '.belt .go', '都拿了'); ck('四处都看过', await V(g, 'Object.keys(R.S.spot).length') === 4)
  await by(g, '.belt .go', '顺手记'); await tap(g, '.simpage .pick>view'); const i = await V(g, "Object.keys(R.S.un).find(k=>R.S.un[k])"); await by(g, '.belt .go', '记住了'); ck('没用上的记住了', (await disk(g)).U.un[i] === 1, [i, (await disk(g)).U.un])
  const h = await page({at: 'pack/new/new', q: {to: 'shanghai'}, now: '2027-01-05T11:00:00+08:00', data: await disk(g)}); await V(h, 'page().ok()'); await h.waitForTimeout(600); ck('下一趟先不放进清单', await V(h, `!!(R.TR.un&&R.TR.un['${i}'])&&!R.all().some(x=>x.id==='${i}')`), i)
})

await T('写日历', async page => {
  const o = {at: 'pack/bell/bell', q: {id}, data: D.data(wk)}, g = await page(o), W = async g => (await V(g, "calls.filter(c=>c[0]==='写日历').map(c=>c[1])"))
  const L = await V(g, 'R.rems().map(k=>[k,+R.remT(k)/1000,R.calTx()[k][0]])'); await by(g, '.wide', '写进手机日历'); await g.waitForTimeout(400); const w = await W(g)
  ck('还没到点的几条，都写进去了', w.length === L.length && L.length >= 3, [w.length, L.length]); ck('时间和标题对得上', w.every((x, i) => x.startTime === Math.round(L[i][1]) && x.title === L[i][2] && x.title.length && typeof x.endTime === 'string'), w[0]); ck('记着写过了', await V(g, '!!R.TR.cal') === true); ck('再改时间，会说日历里是旧的', await V(g, "(()=>{page().data.w={k:'night'};page().wset({detail:{v:'19:05'}});page().wend();return page().data.old})()") === true, await V(g, 'page().data.say'))
  const f = await page(o); await f.evaluate("self.nc=0;self.calFail=()=>++self.nc===2?'can only be invoked by user TAP gesture':0"); await by(f, '.wide', '写进手机日历'); await f.waitForTimeout(300); ck('有的手机一次只让写一条：换成一条一条点', await V(f, 'page().data.one') === true && (await f.T('.wr')).length === L.length - 1, await f.T('.wr')); while ((await f.T('.wr')).length) await tap(f, '.simpage .wr'); ck('一条一条写完，也算写好', await V(f, '!!R.TR.cal') === true)
  const a = await page(o); await a.evaluate("self.calFail=()=>'auth deny'"); await by(a, '.wide', '写进手机日历'); await a.waitForTimeout(300); ck('没给权限：说清楚，带他去打开', (await asks(a)).some(x => /日历权限/.test(x[0])) && await V(a, "calls.some(c=>c[0]==='去设置')"), await asks(a)); ck('没写成，就不说写好了', !await V(a, 'R.TR.cal'))
  const c = await page(o); await c.evaluate("self.calFail=()=>'cancel'"); await by(c, '.wide', '写进手机日历'); await c.waitForTimeout(200); ck('自己点了取消，不当写好', !await V(c, 'R.TR.cal') && (await tips(c)).includes('没有写'), await tips(c))
  const p = await page(o); await p.evaluate("self.calFail=()=>'api scope is not declared in the privacy agreement'"); await by(p, '.wide', '写进手机日历'); await p.waitForTimeout(200); ck('后台没登记：不赖用户', (await tips(p)).some(t => /后台/.test(t)), await tips(p))
  const s = await page({...o, q: {id: 'demo'}, data: D.data([{...R0.DEMO}])}); await by(s, '.wide', '写进手机日历'); ck('示例不会真写', !(await W(s)).length)
})

await T('转发', async page => {
  const mine = {my: [...D.my(), {i: 'y1', n: '自己起的名字', g: 'pouch', m: 0, b: '', w: '', q: 1, on: 'wfn', z: 0, p: '', c: ''}]}, t = JSON.parse(JSON.stringify(wk)); t[0].x = {own: [], no: {}, bag: {}, t: {}, must: {}, q: {}, note: {laptop: '书桌', charger: '我自己写的一句话'}}
  for (const typing of [false, true]) {
    const g = await page({at: 'pack/trip/trip', q: {id, k: 'night'}, data: D.data(t, mine), set: {CFG: {typing}}}), s = await g.evaluate("self.share({from:'button',target:{dataset:{v:'list'}}})"); ck('转发的路径不太长', s.path.length < 1024 && /^\/pages\/home\/home\?t=/.test(s.path), s.path.length); ck('标题说得清', /上海/.test(s.title), s.title)
    const h = await page({q: {t: decodeURIComponent(s.path.split('?t=')[1])}, data: D.data([], {me: 'zzzzz', cities: []})}); await h.waitForTimeout(500); ck('对方点开，先看到是哪一趟', (await body(h)).includes('TA发来一趟')); await by(h, '.wide', '收下'); await h.waitForTimeout(500); const x = (await disk(h)).TRIPS.find(t => t.id !== 'demo')
    ck('收下来，日子时间都对', x && x.a === '2026-12-31' && x.f === '14:20' && x.g === '18:30', x); ck(typing ? '打字开着，自己起的名字带过去' : '打字没开，自己起的名字和写的句子不带出去', JSON.stringify(x).includes('自己起的名字') === typing && JSON.stringify(x).includes('我自己写的一句话') === typing && JSON.stringify(x).includes('书桌'), x)
    const y = await page({q: {t: decodeURIComponent(s.path.split('?t=')[1])}, data: D.data(t, mine)}); await y.waitForTimeout(500); ck('自己点自己发的，直接打开那一趟', await at(y) === 'pack/trip/trip', await at(y))
  }
  const e = await page({q: {t: 'shanghai.2026-11-01.2026-11-03.work.1000'}, data: D.data([])}); await e.waitForTimeout(300); ck('已经回来的那趟，说一声', (await tips(e)).some(t => /已经回来/.test(t)), await tips(e))
  const b = await page({q: {t: 'shanghai.2026-12-31.2027-01-02.work.1000.Labc'}, data: D.data([])}); await b.waitForTimeout(300); ck('没带全的卡片，说一声', (await tips(b)).some(t => /没带全/.test(t)) || await V(b, '!!page().data.got'), await tips(b))
})

await T('习惯', async page => {
  const g = await page({at: 'pages/mine/mine', data: D.data(wk)}); await by(g, '.tabs>view', '习惯'); await by(g, '.row', '前一晚几点叫我'); await g.waitForTimeout(500); await V(g, "page().wset({detail:{v:'22:15'}})"); ck('改完当场说这趟几点叫', /22:15/.test(await V(g, 'page().data.w.x')), await V(g, 'page().data.w.x')); await V(g, 'page().wend()'); await g.waitForTimeout(450); ck('提醒真的跟着改', await V(g, "R.within(R.TRIPS[0],()=>R.STG.night.at)") === '22:15'); ck('改过的看得出来', (await g.T('.ra.set')).join().includes('22:15'))
  await by(g, '.lk', '都改回平常'); await g.waitForTimeout(200); ck('能改回平常', await V(g, "R.within(R.TRIPS[0],()=>R.STG.night.at)") !== '22:15'); await by(g, '.tabs>view', '记录'); ck('记录里有', (await g.T('.lt')).some(x => /习惯/.test(x)), await g.T('.lt'))
})

await T('我常带的', async page => {
  const g = await page({at: 'pack/my/my', data: D.data(wk)}); await by(g, '.lb>view', '相机'); ck('加一样，进了还没走的那趟', await V(g, "R.within(R.TRIPS[0],()=>R.all().some(i=>i.id==='camera'))")); await tap(g, '.simpage .bi'); ck('点「必」，那趟里也是必带', await V(g, "R.within(R.TRIPS[0],()=>R.item('camera').must)") === true)
  await tap(g, '.simpage .bd'); await g.waitForTimeout(400); await V(g, "page().ep({currentTarget:{dataset:{v:'书桌'}}})"); ck('平时放哪，变成那趟的小纸条', await V(g, "R.within(R.TRIPS[0],()=>R.item('camera').note)") === '书桌'); await by(g, '.wide', '不常带了'); await g.waitForTimeout(200); ck('不常带了，就拿掉', !await V(g, "R.within(R.TRIPS[0],()=>R.all().some(i=>i.id==='camera'))"))
  await by(g, '.seg>view', '出门要做的'); await by(g, '.qs>view', '关窗'); ck('要做的事记下来', (await disk(g)).U.do.length === 1)
})

await T('记录里放回来', async page => {
  const g = await page({data: D.data(wk)}); await V(g, "self.pick=()=>1;page().dots()"); await g.waitForTimeout(300); ck('取消一趟，先问一句', (await asks(g)).some(x => /取消去上海/.test(x[0])), await asks(g)); ck('没了', !(await disk(g)).TRIPS.some(t => t.id === id))
  await V(g, "wx.switchTab({url:'/pages/mine/mine'})"); await g.waitForTimeout(300); await by(g, '.tabs>view', '记录'); await tap(g, '.simpage .lb'); ck('在记录里放回来', (await disk(g)).TRIPS.some(t => t.id === id))
})

await T('搬家', async page => {
  /* 网页版那边的数据：带着附近短途和自己定的目的 */
  const near = {id: 't1767000000005', near: 1, to: 'wutong', s: 'hike', a: '2027-01-03', b: '2027-01-03', k: 'near', f: '08:00', go: 60, len: 5, two: 0}, old = D.data([...D.three(), D.trip('t1760000000001', 'shanghai', '2026-11-03', '2026-11-05')], {my: D.my(), do: D.dos(), hb: {n: '21:30'}, nm: '小张'})
  const a = await page({at: 'pages/set/set', data: old}); await V(a, 'page().outO();page().copy()'); const u = await a.evaluate('self.clip'); ck('搬家的链接，网页版也认得', /^https:\/\/zhangnanai\.com\/.*#m=/.test(u), u && u.slice(0, 80))
  const g = await page({at: 'pages/set/set', data: D.data([D.trip('t1767000000009', 'chengdu', '2027-03-01', '2027-03-03')], {me: 'zzzzz', cities: []})}); await V(g, 'page().innO()'); await g.waitForTimeout(400); await g.evaluate(u => { self.clip = '搬家用 ' + u + ' 只发给自己' }, u); await by(g, '.wide', '粘贴'); ck('先说搬来了什么', /3 趟行程/.test(await V(g, 'page().data.inn.a')), await V(g, 'page().data.inn')); await by(g, '.wide', '搬过来'); await g.waitForTimeout(1000); const d = await disk(g)
  ck('都搬过来了，原来的还在', d.TRIPS.filter(t => t.b >= '2026-12-30' && t.id !== 'demo').length === 4 && d.TRIPS.some(t => t.a === '2026-11-03'), d.TRIPS.map(t => t.to)); ck('常带的、要做的、习惯也在', d.U.my.length === 3 && d.U.do.length === 2 && d.U.hb.n === '21:30', d.U)
  for (const [s, w] of [['随便一段话', /不是搬家链接|复制的不是/], [u.slice(0, -20), /没带全/], ['https://zhangnanai.com/x/#t=shanghai.2026-12-31.2027-01-02.work.1000', /一趟行程的链接/]]) { const h = await page({at: 'pages/set/set', data: D.data([], {me: 'zzzzz'})}); await h.evaluate(s => { self.clip = s }, s); await V(h, 'page().paste()'); await h.waitForTimeout(100); ck('复制错了，说清是哪一种', (await tips(h)).some(t => w.test(t)), await tips(h)) }
  const s = await page({at: 'pages/set/set', data: old}); await s.evaluate(u => { self.clip = u }, u); await V(s, 'page().paste()'); await s.waitForTimeout(100); ck('同一台手机，不重复搬', (await tips(s)).some(t => /原来那台/.test(t)), await tips(s))
  /* 带着附近短途的链接：不搬短途，说一声 */
  const L = await V(a, `(()=>{const j=R.unz(R.mvL().url.split('#m=')[1]);j.T.push([R.ntag?{s:'hike',p:'wutong',a:'2027-01-03',f:'0800'}:0,0,0,0,0,{},0]);return R.zip2(j)})()`); const n = await page({at: 'pages/set/set', data: D.data([], {me: 'zzzzz'})}); await n.evaluate(z => { self.clip = 'https://zhangnanai.com/#m=' + z }, L); await V(n, 'page().paste()'); await n.waitForTimeout(100); ck('短途那趟先不搬', await V(n, "!!page().data.inn&&page().data.inn.ok===1&&!R.MVJ.T.some(x=>x[0].near)"), await V(n, 'page().data.inn'))
})

await T('设置', async page => {
  const g = await page({at: 'pages/set/set', data: D.data(wk)}); await V(g, 'page().goHome()'); await g.waitForTimeout(300); await g.fill('.simpage input', '杭州'); await g.waitForTimeout(200); await tap(g, '.simpage [class*="ct_l"]'); await g.waitForTimeout(300); ck('换了住的地方', await V(g, 'R.hmN()') === '杭州' && (await g.T('.ra'))[0] === '杭州', await g.T('.ra')); ck('出门时间跟着换', await V(g, "R.leaveAt(R.TRIPS[0])") >= 0)
  await V(g, 'page().goCity()'); await g.waitForTimeout(300); await V(g, "page().pick({detail:{k:'chengdu'}})"); ck('加一座常去的', (await disk(g)).U.cities.includes('chengdu')); await V(g, "page().pick({detail:{k:'chengdu'}})"); ck('再点一下去掉', !(await disk(g)).U.cities.includes('chengdu')); await V(g, 'page().nofind()')
  await V(g, 'page().wipe()'); await g.waitForTimeout(500); const d = await disk(g); ck('全部清空', !d.TRIPS.filter(t => t.id !== 'demo').length && !d.U.my.length && await at(g) === 'pages/home/home', [d.TRIPS, await at(g)]); await V(g, "wx.navigateTo({url:'/pack/new/new?k=work'})"); await g.waitForTimeout(300); await V(g, 'page().ok()'); await g.waitForTimeout(500); ck('清空以后照样能建', (await disk(g)).TRIPS.length >= 1 && await at(g) === 'pack/trip/trip')
})

await T('打字', async page => {
  const set = {CFG: {typing: true, env: 'test-1'}}, fn = r => `self.cloudFn=(n,d)=>{(self.CK=self.CK||[]).push([n,d]);return n==='check'?${r}:null}`
  const g = await page({at: 'pack/my/my', data: D.data(wk), set, init: fn("{ok:!/坏/.test(d.text)}")}); await g.fill('.simpage .ad input', '小猪暖手宝'); await by(g, '.wide', '加'); await g.waitForTimeout(300); ck('自己起的名字，查过才存', (await disk(g)).U.my.some(m => m.n === '小猪暖手宝') && (await g.evaluate('self.CK')).some(c => c[0] === 'check' && c[1].text === '小猪暖手宝'), await g.evaluate('self.CK'))
  await g.fill('.simpage .ad input', '坏东西'); await by(g, '.wide', '加'); await g.waitForTimeout(300); ck('没过的不存，说一声', !(await disk(g)).U.my.some(m => /坏/.test(m.n)) && (await tips(g)).some(t => /换个说法/.test(t)), await tips(g))
  await g.fill('.simpage .ad input', '充电宝'); await by(g, '.wide', '加'); await g.waitForTimeout(200); ck('本来就认得的，不用查', (await disk(g)).U.my.some(m => m.n === '充电宝') && !(await g.evaluate('self.CK')).some(c => c[1].text === '充电宝'))
  const n = await page({at: 'pack/my/my', data: D.data(wk), set, init: fn('null')}); await n.fill('.simpage .ad input', '小猪暖手宝'); await by(n, '.wide', '加'); await n.waitForTimeout(300); ck('没网查不了，先不存', !(await disk(n)).U.my.length && (await tips(n)).some(t => /没连上网/.test(t)), await tips(n))
  const c = await page({at: 'pack/new/new', q: {k: 'fun'}, data: D.data([]), set, init: fn('{ok:true}')}); await V(c, 'page().search()'); await c.waitForTimeout(400); await c.fill('.simpage input', '外婆家'); await c.waitForTimeout(200); await tap(c, '.simpage [class*="ct_o"]'); await c.waitForTimeout(200); await by(c, '.wide', '就去这'); await c.waitForTimeout(400); ck('自己写一座城市', await V(c, 'R.CITIES[page().nt.to].n') === '外婆家'); await V(c, 'page().ok()'); await c.waitForTimeout(500); ck('照样配出清单', await V(c, 'R.cnt().t') > 8)
  const w = await page({at: 'pack/trip/trip', q: {id, k: 'prep'}, data: D.data(wk), set, init: fn('{ok:true}')}); await V(w, 'page().addT()'); await w.waitForTimeout(400); await w.fill('.simpage input', '给猫找寄养'); await V(w, 'page().addOk()'); await w.waitForTimeout(300); ck('自己加一件要办的', (await disk(w)).TRIPS[0].todo.some(x => x[1] === '给猫找寄养'))
  const l = await page({at: 'pack/list/list', q: {id, m: 'edit'}, data: D.data(wk), set, init: fn('{ok:true}')}); await V(l, 'page().addo()'); await l.waitForTimeout(400); await l.fill('.simpage input', '自拍杆子'); await V(l, 'page().adOk()'); await l.waitForTimeout(300); ck('清单里自己加一样', await V(l, "R.all().some(i=>i.n==='自拍杆子')"))
  /* 没开的时候，一个输入框都没有（搜城市除外） */
  for (const [at, q] of [['pack/my/my', {}], ['pack/trip/trip', {id, k: 'prep'}], ['pack/list/list', {id, m: 'edit'}]]) { const o = await page({at, q, data: D.data(wk)}); if (at.includes('list')) { await V(o, 'page().addo()'); await o.waitForTimeout(300) } ck('打字没开，没有输入框 ' + at, !(await o.$$('.simpage input')).length) }
})

await T('天气', async page => {
  const days = Array.from({length: 16}, (_, i) => R0.dd('2026-12-30', i)), wx = k => ({daily: {time: days, temperature_2m_max: days.map(() => k === 'shanghai' ? 3 : 20), temperature_2m_min: days.map(() => k === 'shanghai' ? -3 : 12), precipitation_probability_max: days.map(() => k === 'shanghai' ? 95 : 5), precipitation_sum: days.map(() => k === 'shanghai' ? 12 : 0), weather_code: days.map(() => k === 'shanghai' ? 63 : 1)}}), order = ['newcity', ...R0.ORDER].reverse(), W = {at: Date.parse('2026-12-30T08:00:00+08:00'), order, data: order.map(wx)}
  const t = [D.trip(id, 'shanghai', '2026-12-31', '2027-01-02', 'work', {f: '14:20', v: 'p', w: [20, 12, 10, 0]})], set = {CFG: {env: 'test-1'}}
  const g = await page({at: 'pack/trip/trip', q: {id, k: 'night'}, data: D.data(t), set}); await V(g, "page().put(page().data.B.a[0].v)"); await g.waitForTimeout(700); await g.evaluate(W => { self.cloudFn = (n, d) => n === 'weather' && d.k === 'city' ? W : null }, W); await g.evaluate('bg()'); await g.clock.fastForward(6 * 60e3); await g.evaluate('fg()'); await g.waitForTimeout(700)
  ck('走云函数取天气', await V(g, "calls.some(c=>c[0]==='云函数'&&c[1][0]==='weather')")); ck('网站多了城市、换了顺序，也对得上', await V(g, "R.wx('shanghai','2026-12-31').hi") === 3, await V(g, "R.wx('shanghai','2026-12-31')")); ck('装到一半预报变了，问一句', await V(g, 'page().data.B.ty') === '临时广播', await V(g, 'page().data.B')); const n = await V(g, 'R.cnt().t'); await by(g, '.belt .go', '让它上'); ck('点了就加进清单', await V(g, 'R.cnt().t') > n)
  const o = await page({at: 'pack/trip/trip', q: {id}, data: D.data(t), set: {ENVV: 'release'}}); ck('没开云开发：按往年同期，照样能用', await V(o, 'R.cnt().t') > 8 && !await V(o, "calls.some(c=>c[0]==='请求')")); await V(o, 'page().tzo()'); await o.waitForTimeout(400); ck('写明是往年同期', /往年|同期|平常/.test((await o.T('[class*="st_sh"]')).join('')), await o.T('[class*="st_sh"]'))
})

await T('隔天再开', async page => {
  const g = await page({at: 'pack/trip/trip', q: {id}, now: '2026-12-30T22:00:00+08:00', data: D.data(wk)}); ck('晚上是前一晚', await V(g, 'R.S.k') === 'night'); await g.evaluate('bg()'); await g.clock.fastForward(12.5 * 36e5); await g.evaluate('fg()'); await g.waitForTimeout(300); ck('放了一夜，早上切回来，是出门前', await V(g, 'R.S.k') === 'door' && await V(g, 'R.NOW0') === '2026-12-31', [await V(g, 'R.S.k'), await V(g, 'R.NOW0')])
})

await S.close(); process.exit(sum('从头用到尾') ? 1 : 0)
