// 把网页版的规则和数据拼成小程序用的一个文件：miniprogram/lib/rules.js。
// 规则只有 source/js 这一份来源，改了那边，在这里跑一次 npm run build 就同步过来。
// 做法：从下面 ROOTS 点名的开始，用到谁就带上谁；画网页的那些（STUB）换成 build/head.js 里小程序自己的写法。
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import * as acorn from 'acorn'
import esbuild from 'esbuild'
import {ROOTS, STUB, WHOLE, EMPTY} from './roots.mjs'
import {tzTable} from './tz.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url)), SRC = path.join(HERE, '../../source/js'), OUT = path.join(HERE, '../miniprogram/lib/rules.js')
const SKIP = /^(14-main|14b-proto|13c-offline|13h-home|12-map)/   // 网页的事件和断网存图，小程序用不上
const files = fs.readdirSync(SRC).filter(f => f.endsWith('.js') && !SKIP.test(f)).sort()

/* 一个文件最外层的每一条，拆成一个一个名字 */
const units = [], byName = new Map()
const patNames = p => !p ? [] : p.type === 'Identifier' ? [p.name] : p.type === 'ObjectPattern' ? p.properties.flatMap(q => patNames(q.value || q.argument)) : p.type === 'ArrayPattern' ? p.elements.flatMap(patNames) : p.type === 'AssignmentPattern' ? patNames(p.left) : p.type === 'RestElement' ? patNames(p.argument) : []
for (const f of files) {
  const s = fs.readFileSync(path.join(SRC, f), 'utf8'), t = acorn.parse(s, {ecmaVersion: 2023})
  const add = (names, node, code, kind) => { const u = {f, names, node, code, kind, i: units.length}; units.push(u); for (const n of names) { if (byName.has(n)) throw Error(`${f}：${n} 定义了两次`); byName.set(n, u) } }
  for (const n of t.body) {
    if (n.type === 'FunctionDeclaration' || n.type === 'ClassDeclaration') add([n.id.name], n, s.slice(n.start, n.end), 'fn')
    else if (n.type === 'VariableDeclaration') for (const d of n.declarations) { const N = patNames(d.id), e = N.length === 1 && EMPTY.has(N[0]); add(N, e ? {type: 'Literal'} : d, e ? `${n.kind} ${N[0]}={}` : `${n.kind} ${s.slice(d.start, d.end)}`, n.kind) }
    else add([], n, s.slice(n.start, n.end), 'run')
  }
}

/* 一条里用到了哪些最外层的名字：按作用域找，里面自己声明的同名变量不算 */
function free(root) {
  const out = new Set(), scopes = []
  const has = n => scopes.some(s => s.has(n))
  const hoist = (n, s) => {   // var 和函数名，提到函数最前面
    if (!n || typeof n !== 'object') return
    if (Array.isArray(n)) return n.forEach(x => hoist(x, s))
    if (n.type === 'VariableDeclaration' && n.kind === 'var') n.declarations.forEach(d => patNames(d.id).forEach(x => s.add(x)))
    if (/Function|Class/.test(n.type)) return
    for (const k in n) if (k !== 'type' && typeof n[k] === 'object') hoist(n[k], s)
  }
  const block = L => { const s = new Set(); for (const n of L) { if (n.type === 'VariableDeclaration' && n.kind !== 'var') n.declarations.forEach(d => patNames(d.id).forEach(x => s.add(x))); if (/^(Function|Class)Declaration$/.test(n.type)) s.add(n.id.name) } return s }
  const pat = p => {   // 解构里的默认值也会用到别的名字
    if (!p) return
    if (p.type === 'AssignmentPattern') { pat(p.left); go(p.right) } else if (p.type === 'ObjectPattern') p.properties.forEach(q => { if (q.computed) go(q.key); pat(q.value || q.argument) }); else if (p.type === 'ArrayPattern') p.elements.forEach(pat); else if (p.type === 'RestElement') pat(p.argument); else if (p.type !== 'Identifier') go(p)
  }
  const go = n => {
    if (!n || typeof n !== 'object') return
    if (Array.isArray(n)) return n.forEach(go)
    switch (n.type) {
      case 'Identifier': if (!has(n.name)) out.add(n.name); return
      case 'MemberExpression': go(n.object); if (n.computed) go(n.property); return
      case 'Property': if (n.computed) go(n.key); go(n.value); return
      case 'VariableDeclarator': pat(n.id); go(n.init); return
      case 'FunctionDeclaration': case 'FunctionExpression': case 'ArrowFunctionExpression': {
        const s = new Set(n.params.flatMap(patNames)); if (n.id && n.type === 'FunctionExpression') s.add(n.id.name); if (n.type !== 'ArrowFunctionExpression') s.add('arguments'); hoist(n.body, s); scopes.push(s); n.params.forEach(pat); go(n.body); scopes.pop(); return }
      case 'BlockStatement': case 'StaticBlock': scopes.push(block(n.body)); go(n.body); scopes.pop(); return
      case 'ForStatement': case 'ForInStatement': case 'ForOfStatement': { const d = n.init || n.left; scopes.push(d?.type === 'VariableDeclaration' ? block([d]) : new Set()); for (const k of ['init', 'left', 'right', 'test', 'update', 'body']) go(n[k]); scopes.pop(); return }
      case 'CatchClause': scopes.push(new Set(patNames(n.param))); go(n.body); scopes.pop(); return
      case 'LabeledStatement': go(n.body); return
      case 'BreakStatement': case 'ContinueStatement': return
    }
    for (const k in n) if (k !== 'type' && k !== 'start' && k !== 'end' && typeof n[k] === 'object') go(n[k])
  }
  go(root); return out
}
const uses = u => u.uses ||= free(u.node)

/* 从点名的开始，用到谁带上谁 */
const take = new Set(), missing = new Set(), why = new Map(), todo = []
const need = (n, by) => { if (STUB.has(n)) return; const u = byName.get(n); if (!u) { missing.add(n); if (!why.has(n)) why.set(n, by); return } if (!take.has(u)) { take.add(u); u.by = by; todo.push(u) } }
for (const u of units) if (WHOLE.test(u.f) && !(u.names.length && u.names.every(n => STUB.has(n)))) { take.add(u); u.by = u.f; todo.push(u) }
ROOTS.forEach(n => need(n, '点名'))
while (todo.length) { const u = todo.pop(); for (const n of uses(u)) need(n, u.names[0] || u.f) }
/* 最外层直接执行的（登记城市、补别名）：用到的都带上了，才带上 */
for (const u of units) if (u.kind === 'run' && !take.has(u) && !WHOLE.test(u.f) && [...uses(u)].every(n => byName.has(n) ? take.has(byName.get(n)) : STUB.has(n) || GLOBAL(n))) take.add(u)
function GLOBAL(n) { return n in globalThis || /^(undefined|NaN|Infinity|wx|self|window)$/.test(n) }

const list = [...take].sort((a, b) => a.i - b.i), names = list.flatMap(u => u.names)
const WEBONLY = /^(document|window|navigator|location|performance|requestAnimationFrame|cancelAnimationFrame|getComputedStyle|innerWidth|innerHeight|devicePixelRatio|Image|Audio|AudioContext|webkitAudioContext|OfflineAudioContext|matchMedia|history|speechSynthesis|SpeechSynthesisUtterance|addEventListener|removeEventListener|URLSearchParams|CSS|Path2D|TextEncoder|TextDecoder|CompressionStream|btoa|atob|crypto|fetch|localStorage|indexedDB|caches|CanvasRenderingContext2D|setTimeout|clearTimeout|Intl)$/
if (process.argv.includes('-v')) {
  console.log('带上', names.length, '个名字'); const web = {}
  for (const u of list) for (const n of uses(u)) if (!byName.has(n) && !STUB.has(n) && WEBONLY.test(n)) (web[n] ||= []).push(u.names[0] || u.f + ' 直接执行')
  console.log('还用到网页才有的：', web); const by = {}; for (const u of list) if (!WHOLE.test(u.f)) (by[u.f] ||= []).push(u.names.join('/') + '←' + u.by); for (const f in by) console.log(f, by[f].join('  '))
}
const bad = [...missing].filter(n => !GLOBAL(n) && !WEBONLY.test(n)); if (bad.length) throw Error('不认识的名字：' + bad.map(n => n + '←' + why.get(n)).join('，'))
for (const n of ROOTS) if (!byName.has(n) && !STUB.has(n)) throw Error('没有这个：' + n)

/* 所有城市用到的时区 */
const zones = [...new Set(files.flatMap(f => [...fs.readFileSync(path.join(SRC, f), 'utf8').matchAll(/\b(?:Africa|America|Antarctica|Asia|Atlantic|Australia|Europe|Indian|Pacific)\/[A-Za-z_\/]+/g)].map(m => m[0])))].sort()
const head = fs.readFileSync(path.join(HERE, 'head.js'), 'utf8').replace('/*TZT*/{}', JSON.stringify(tzTable(zones)))
const heads = acorn.parse(head, {ecmaVersion: 2023}).body.flatMap(n => n.type === 'VariableDeclaration' ? n.declarations.flatMap(d => patNames(d.id).map(x => [x, n.kind])) : n.id ? [[n.id.name, 'fn']] : [])
const all = [...new Set([...names, ...heads.map(h => h[0]).filter(n => !/^(AP|B64|none|TZT|AC0)$/.test(n))])]
const lets = new Set([...list.filter(u => u.kind === 'let' || u.kind === 'var').flatMap(u => u.names), ...heads.filter(h => h[1] === 'let').map(h => h[0])])
const tail = `\n/* 给页面用的。带 set 的，页面能换掉它的值 */\nObject.defineProperties(module.exports,{${all.map(n => `${JSON.stringify(n)}:{enumerable:true,get:()=>${n}${lets.has(n) ? `,set:v=>{${n}=v}` : ''}}`).join(',')}});\n`
/* 包在一个函数里：微信把每个文件外面再套一层，localStorage、location 这些名字已经占了，最外层不能再用 */
const code = 'const WX = wx;\n(function () {\n' + head + '\n' + list.map(u => u.code + (u.kind === 'fn' ? '' : ';')).join('\n') + tail + '})();\n'
const r = esbuild.transformSync(code, {target: 'es2018', charset: 'utf8', minifySyntax: false, minifyWhitespace: true, legalComments: 'none'})
fs.mkdirSync(path.dirname(OUT), {recursive: true})
fs.writeFileSync(OUT, '/* 自动生成，不要手改：改 source/js，再在 wechat 里跑 npm run build */\n' + r.code)
console.log('rules.js', (fs.statSync(OUT).size / 1024).toFixed(0) + ' KB，' + all.length + ' 个名字')
