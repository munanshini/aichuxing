// 两个云函数，在电脑上跑一遍：天气从一个本地网址拿，内容检查用假的微信接口
import http from 'node:http'
import Module, {createRequire} from 'node:module'
import {ck, sum} from './lib.mjs'
const require = createRequire(import.meta.url), HERE = new URL('..', import.meta.url).pathname, CE = console.error; console.error = () => {}
/* 天气 */
let mode = 'ok', n = 0; const srv = http.createServer((q, r) => { n++; if (mode === 'down' || mode === 'first' && q.url.startsWith('/a/')) { r.statusCode = 503; return r.end('x') } if (mode === 'junk') return r.end('<html>'); r.end(JSON.stringify({at: 123, f: q.url})) }); await new Promise(r => srv.listen(0, '127.0.0.1', r)); const at = `http://127.0.0.1:${srv.address().port}`
process.env.WEATHER_FROM = `${at}/a/,${at}/b/`; const load = () => { delete require.cache[require.resolve(HERE + 'cloud/weather/index.js')]; return require(HERE + 'cloud/weather/index.js').main }
let w = load(); ck('拿到所有城市的', (await w({k: 'city'})).f === '/a/weather.json'); ck('更多城市的是另一份', (await w({k: 'more'})).f === '/a/weather-more.json'); const m = n; await w({k: 'city'}); ck('十分钟内不再去拿', n === m); ck('不认识的参数，当成平常那份', (await w({k: '../../x'})).f === '/a/weather.json' && (await w(undefined)).at === 123)
mode = 'first'; w = load(); ck('第一个网址连不上，换第二个', (await w({k: 'city'})).f === '/b/weather.json'); mode = 'down'; w = load(); ck('都连不上，说没拿到', await w({k: 'city'}).then(() => false, () => true)); mode = 'junk'; w = load(); ck('拿到的不是天气，不当真', await w({k: 'city'}).then(() => false, () => true)); srv.close()
/* 内容检查 */
let ans = {result: {suggest: 'pass'}}, got = null; const fake = {init() {}, DYNAMIC_CURRENT_ENV: 1, getWXContext: () => ({OPENID: 'o1'}), openapi: {security: {msgSecCheck: async a => { got = a; if (ans instanceof Error || ans.errCode) throw ans; return ans }}}}, old = Module._load; Module._load = (r, ...a) => r === 'wx-server-sdk' ? fake : old(r, ...a)
const c = require(HERE + 'cloud/check/index.js').main; ck('没问题的，放行', (await c({text: ' 小猪 '})).ok === true && got.content === '小猪' && got.version === 2 && got.openid === 'o1' && got.scene === 2, got); ans = {result: {suggest: 'risky'}}; ck('有问题的，不收', (await c({text: 'x'})).ok === false); ans = {result: {suggest: 'review'}}; ck('拿不准的，也不收', (await c({text: 'x'})).ok === false); ans = {errCode: 87014}; ck('老接口报的违规，不收', (await c({text: 'x'})).ok === false); ans = {errCode: -501001}; ck('接口坏了，不说有问题，也不放行', (await c({text: 'x'})).ok === null); got = null; ck('空的不用查', (await c({text: '  '})).ok === true && !got)
console.error = CE; process.exit(sum('云函数') ? 1 : 0)
