// 取天气。网站每隔几小时存一份所有城市的，这里整份拿来，再给小程序。
// 小程序只能连备过案的网址，存天气的网站没备案，所以由云函数去拿。不收任何参数以外的东西，也不记谁来拿过
const SITES = (process.env.WEATHER_FROM || 'https://zhangnanai.com/words/vibe-coding/aichuxing-next/,https://munanshini.github.io/aichuxing/').split(',')
const FILE = {city: 'weather.json', more: 'weather-more.json'}
const KEEP = 10 * 60 * 1000   // 十分钟内再来要，直接给上次那份
const had = {}

const get = u => new Promise((ok, no) => {
  const q = (u.startsWith('http:') ? require('http') : require('https')).get(u, {headers: {'user-agent': 'aichuxing-wechat'}}, r => {
    if (r.statusCode !== 200) { r.resume(); return no(Error(u + ' ' + r.statusCode)) }
    const b = []; r.on('data', c => b.push(c)); r.on('end', () => { try { const d = JSON.parse(Buffer.concat(b).toString('utf8')); d && d.at ? ok(d) : no(Error('不是天气')) } catch (e) { no(e) } })
  })
  q.setTimeout(6000, () => q.destroy(Error('等太久')))
  q.on('error', no)
})

exports.main = async e => {
  const k = e && FILE[e.k] ? e.k : 'city', h = had[k]
  if (h && Date.now() - h.t < KEEP) return h.d
  for (const s of SITES) {
    try { const d = await get(s + FILE[k]); had[k] = {t: Date.now(), d}; return d } catch (err) { console.error(String(err)) }
  }
  if (h) return h.d   // 两边都拿不到，先用旧的；小程序会看时间，太旧的它自己不用
  throw Error('天气没拿到')
}
