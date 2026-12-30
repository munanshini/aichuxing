// 图标和数字字体做成样式：小程序的样式里不能引用本地图片和字体，只能写进去。改了 source/js/03-data.js 里的图标，跑一次 npm run build
import fs from 'node:fs'
import {loadRules} from '../test/load.mjs'
const R = loadRules(), OUT = new URL('../miniprogram/styles/', import.meta.url).pathname; fs.mkdirSync(OUT, {recursive: true})
const enc = s => s.replace(/"/g, "'").replace(/#/g, '%23').replace(/</g, '%3C').replace(/>/g, '%3E')
const svg = (d, x = '') => `url("data:image/svg+xml,${enc(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" ${x}>${d}</svg>`)}")`
let s = '/* 自动生成，不要手改：npm run build */\n.ic{display:inline-block;flex:none;width:40rpx;height:40rpx;background-color:currentColor;-webkit-mask:center/100% 100% no-repeat}\n'
for (const k in R.I) s += `.i-${k}{-webkit-mask-image:${svg(R.I[k])}}\n`
const mk = R.MK.replace(' class="mk"', ' xmlns="http://www.w3.org/2000/svg"').replace(' aria-hidden="true"', '')
s += `.mk{display:block;flex:none;width:48rpx;height:48rpx;background:url("data:image/svg+xml,${enc(mk)}") center/100% 100% no-repeat}\n`
s += `.mkb{background-image:url("data:image/svg+xml,${enc(mk.replace('#5FE0FF', '#03C8FF').replace('#fff', '#0065F5'))}")}\n`
fs.writeFileSync(OUT + 'icon.wxss', s)
const f = fs.readFileSync(new URL('../../barlow.woff2', import.meta.url)).toString('base64')
fs.writeFileSync(OUT + 'num.wxss', `/* 自动生成：数字用的字体 Barlow */\n@font-face{font-family:"AX Num";src:url("data:font/woff2;base64,${f}") format("woff2")}\n`)
console.log('icon.wxss', (s.length / 1024).toFixed(0) + ' KB，num.wxss', (f.length / 1024).toFixed(0) + ' KB')
