import fs from 'node:fs'
import vm from 'node:vm'
const HERE = new URL('..', import.meta.url).pathname
/* 装载规则：像安卓微信那样，没有 Intl，也没有网页的任何东西 */
export function loadRules(store = {}, extra = {}) {
  const ctx = {module: {exports: {}}, console, setTimeout, clearTimeout, Promise, AbortController, wx: {getStorageSync: k => k in store ? store[k] : '', setStorageSync: (k, v) => { store[k] = v }, removeStorageSync: k => { delete store[k] }, vibrateShort() {}, createWebAudioContext() { throw Error('没有声音') }, ...extra}}
  vm.createContext(ctx); vm.runInContext('delete globalThis.Intl;delete globalThis.WebAssembly', ctx)
  if (extra.now) vm.runInContext(`{const D=Date,t=${extra.now};globalThis.Date=class extends D{constructor(...a){a.length?super(...a):super(t)}static now(){return t}}}`, ctx)
  vm.runInContext(fs.readFileSync(HERE + 'miniprogram/lib/rules.js', 'utf8'), ctx, {filename: 'rules.js'}); return ctx.module.exports
}
