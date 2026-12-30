// 整轮检查：npm test。只跑一组：node test/flow.mjs 装箱；看某一种屏幕：node test/pages.mjs 390
// 页面的检查要在项目根目录开一个本地网址：python3 -m http.server 8000
import {spawn} from 'node:child_process'
const HERE = new URL('.', import.meta.url).pathname, G = process.argv.slice(2).length ? process.argv.slice(2) : ['files', 'rules', 'cloud', 'flow', 'pages']
let bad = 0
for (const n of G) { const t = Date.now(), c = await new Promise(r => spawn(process.execPath, [HERE + n + '.mjs'], {stdio: 'inherit'}).on('close', r)); console.log(`  ${n} ${c ? '有没过的' : '全过'}，${Math.round((Date.now() - t) / 1000)} 秒\n`); if (c) bad++ }
process.exit(bad ? 1 : 0)
