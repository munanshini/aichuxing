// 不用跑起来就能看的：每个包多大、页面和组件齐不齐、图在不在、有没有微信不认的写法
import fs from 'node:fs'
import path from 'node:path'
import {spawnSync} from 'node:child_process'
import {ck, sum} from './lib.mjs'
const HERE = new URL('..', import.meta.url).pathname, M = HERE + 'miniprogram/', all = d => fs.readdirSync(d, {withFileTypes: true}).flatMap(e => e.isDirectory() ? all(d + e.name + '/') : [d + e.name]), F = all(M), rel = f => f.slice(M.length), read = f => fs.readFileSync(f, 'utf8'), has = f => fs.existsSync(M + f)
const app = JSON.parse(read(M + 'app.json')), subs = app.subPackages.map(s => s.root + '/'), kb = L => Math.round(L.reduce((s, f) => s + fs.statSync(f).size, 0) / 1024)

/* 每个包不能超过 2 MB（2048 KB）。留 200 KB 的余地 */
const main = F.filter(f => !subs.some(s => rel(f).startsWith(s))), S = subs.map(s => [s, F.filter(f => rel(f).startsWith(s))])
console.log(`主包 ${kb(main)} KB，${S.map(([s, L]) => `${s.slice(0, -1)} ${kb(L)} KB`).join('，')}`)
ck('主包不超过 1848 KB', kb(main) <= 1848, kb(main)); for (const [s, L] of S) ck(s + ' 不超过 1848 KB', kb(L) <= 1848, kb(L))
for (const f of F) if (/\.(png|jpg|mp3)$/.test(f)) ck(rel(f) + ' 单张不超过 200 KB', fs.statSync(f).size <= 200 * 1024, fs.statSync(f).size)
ck('没有微信传不上去的文件', !F.some(f => /\.(webp|woff2?|ttf|otf|md|map|ts|py)$/.test(f)), F.filter(f => /\.(webp|woff2?|ttf|otf|md|map|ts|py)$/.test(f)).map(rel))

/* 页面、组件四样文件都在；组件写对了路径 */
const pages = [...app.pages, ...app.subPackages.flatMap(s => s.pages.map(p => s.root + '/' + p))]
for (const p of pages) for (const x of ['js', 'json', 'wxml', 'wxss']) ck(`${p}.${x} 在`, has(`${p}.${x}`))
for (const p of app.tabBar.list) ck('底部菜单的页面在主包：' + p.pagePath, app.pages.includes(p.pagePath))
const J = F.filter(f => f.endsWith('.json') && has(rel(f).replace(/json$/, 'wxml')))
for (const f of J) {
  const c = JSON.parse(read(f)), w = read(f.replace(/json$/, 'wxml')), tags = new Set([...w.matchAll(/<([a-z][\w-]*)/g)].map(m => m[1])), use = c.usingComponents || {}
  for (const [k, v] of Object.entries(use)) { const p = v[0] === '/' ? v.slice(1) : path.posix.join(path.posix.dirname(rel(f)), v); ck(`${rel(f)} 的 ${k} 找得到`, has(p + '.js') && JSON.parse(read(M + p + '.json')).component === true, p); ck(`${rel(f)} 的 ${k} 用上了`, tags.has(k)); ck(`${rel(f)} 用的 ${k} 不在别的分包里`, !subs.some(s => p.startsWith(s) && !rel(f).startsWith(s)), p) }
  for (const t of tags) ck(`${rel(f)} 里的 <${t}> 认得`, t in use || /^(view|text|image|button|input|textarea|swiper|swiper-item|scroll-view|picker-view|picker-view-column|block|slot|wxs|template|import|include)$/.test(t), t)
  /* 事件写成 bind:tap，点了要有人接 */
  const js = read(f.replace(/json$/, 'js')), base = 'back none'.split(' ')
  ck(`${rel(f)} 事件都写成带冒号的`, !/\s(bind|catch)(tap|input|change|close|touch\w+|scroll)=/.test(w))
  for (const m of w.matchAll(/(?:bind|catch):?[\w]+="([^"]+)"/g)) for (const n of m[1].includes('{{') ? [...m[1].matchAll(/'(\w+)'/g)].map(x => x[1]) : [m[1]]) ck(`${rel(f)} 点了「${n}」有人接`, base.includes(n) || new RegExp(`(^|[\\s{,])(async )?${n}\\s*(\\(|:|=)`, 'm').test(js), n)
}

/* 写死的图都在；主包不用分包里的图 */
for (const f of F.filter(f => /\.(js|wxml|wxss)$/.test(f) && !f.endsWith('lib/rules.js'))) for (const m of read(f).matchAll(/["'`(](\/(?:img|pack)\/[\w\/.-]+\.(?:png|jpg))/g)) ck(`${rel(f)} 用的 ${m[1]} 在`, has(m[1].slice(1)), m[1])
for (const f of F.filter(f => f.endsWith('.wxss'))) ck(rel(f) + ' 没有本地的背景图', ![...read(f).matchAll(/url\(([^)]{0,40})/g)].some(m => !/^["']?data:/.test(m[1])))
/* 网页才有的东西，不能出现在页面代码里 */
for (const f of F.filter(f => f.endsWith('.js') && !f.endsWith('lib/rules.js'))) ck(rel(f) + ' 没有网页才有的写法', !/\b(document|window|navigator|localStorage|location|fetch|Intl|alert)\b\s*[.(]/.test(read(f).replace(/\/\*[\s\S]*?\*\/|\/\/.*$/gm, '')))
/* 物品的图：三种样子都在（彩色、灰的、必带的橙色） */
const {loadRules} = await import('./load.mjs'), R = loadRules(), im = new Set([...Object.keys(R.CAT).map(k => R.CAT[k].img || k), ...R.LIB.map(l => l[0]), ...R.MYL.flatMap(x => x[1]).map(k => R.CAT[k] && R.CAT[k].img || k)])
for (const i of im) ck(`物品 ${i} 的图齐`, ['', '-0', '-1'].every(x => has(`pack/i/${i}${x}.png`)), i)
for (const k of Object.keys(R.BG)) { const s = (R.BG[k] || []).find(x => x && x[0].slice(0, 2) === 'c/'); if (s) ck(`${k} 的照片在`, has(`img/c/${s[0].slice(2)}.jpg`) && has(`img/t/${s[0].slice(2)}.jpg`), s[0]) }
/* 有微信自己的编译器就再过一遍（npm 上的 miniprogram-compiler，把 wcc、wcsc 的运行办法写在 WCC、WCSC 里） */
for (const [v, x] of [['WCC', '.wxml'], ['WCSC', '.wxss']]) if (process.env[v]) { const [c, ...a] = process.env[v].split(' '), r = spawnSync(c, [...a, ...(x === '.wxml' ? ['-d'] : ['-lc']), ...F.filter(f => f.endsWith(x)).map(f => './' + rel(f)), '-o', '/dev/null'], {cwd: M, encoding: 'utf8'}); const e = (r.stderr + r.stdout).split('\n').filter(l => l && !/ld\.so/.test(l)); ck('微信的编译器认得所有 ' + x, r.status === 0 && !e.length, e.slice(0, 4)) }
process.exit(sum('文件') ? 1 : 0)
