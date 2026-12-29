/* 没网也能用。build.py 会把文件清单填进来，放到网页旁边。
   - 网页本身：有网就取最新的，3 秒没取到先用存着的那份，后台接着取；换了版本就告诉页面一声，不理它，下次打开也是新的
   - 图片和字体：每个文件带着内容的指纹。指纹没变就用存着的，变了就重新下载，下好了才删旧的
   - 只存首页要用的、常去城市的和短途要用的，别的照旧从网上取 */
const F = __FILES__, SHELL = __SHELL__, C = 'aichuxing-16', B = new URL('./', self.location).pathname, WAIT = 3000
const key = f => f + '?h=' + F[f], rel = u => new URL(u).pathname.replace(B, ''), hashed = r => rel(r.url) + new URL(r.url).search
const sha = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].slice(0, 5).map(x => x.toString(16).padStart(2, '0')).join('')
const isPage = r => r.ok && !r.redirected && /html/.test(r.headers.get('content-type') || '')
/* 取一个文件存好。指纹对不上（多半是中间缓存还没换新），换个网址再取一次 */
async function keep (c, f) {
  if (!F[f] || await c.match(key(f))) return !!F[f]
  for (const u of [f, key(f)]) {
    try {
      const r = await fetch(u, { cache: 'no-cache' }); if (!r.ok) continue
      const b = await r.arrayBuffer(); if (await sha(b) !== F[f]) continue
      await c.put(key(f), new Response(b, { headers: { 'content-type': r.headers.get('content-type') || 'application/octet-stream' } })); return true
    } catch {}
  }
  return false
}
async function many (c, L) { const q = [...new Set(L)]; let ok = true; await Promise.all([1, 2, 3, 4].map(async () => { while (q.length) if (!await keep(c, q.shift())) ok = false })); return ok }
const wanted = async c => { try { return await (await c.match('want')).json() } catch { return [] } }
/* 不要了的、已经换新的旧文件，清掉；新的还没下好，旧的先留着 */
async function tidy (c) {
  const need = new Set([...SHELL, ...await wanted(c)])
  for (const r of await c.keys()) {
    const f = rel(r.url); if (f === 'index' || f === 'want') continue
    if (!need.has(f) || hashed(r) !== key(f) && await c.match(key(f))) await c.delete(r)
  }
}
async function page (c) { const r = await fetch('./', { cache: 'no-cache' }); if (!isPage(r)) throw Error('page'); await c.put('index', r) }
self.addEventListener('install', e => e.waitUntil((async () => { const c = await caches.open(C); if (!await many(c, SHELL)) throw Error('shell'); await page(c); await self.skipWaiting() })()))
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('aichuxing-') && k !== C) await caches.delete(k)
  await self.clients.claim(); const c = await caches.open(C); await many(c, await wanted(c)); await tidy(c)
})()))
self.addEventListener('message', e => {
  const w = e.data && e.data.want; if (!Array.isArray(w)) return
  e.waitUntil((async () => {
    let ok = false
    try { const c = await caches.open(C), L = w.filter(f => F[f]); await c.put('want', new Response(JSON.stringify(L))); ok = await many(c, [...SHELL, ...L]); if (!await c.match('index')) await page(c); await tidy(c) } catch { ok = false }
    e.ports[0] && e.ports[0].postMessage({ ok })
  })())
})
/* 先拿出了存着的旧网页，后台取到的又换了版本：告诉开着的页面。等一会儿再说，页面这时候可能还没打开好 */
const ver = t => (t.match(/name="ver" content="(\w+)"/) || [])[1]
async function tell (a, b) {
  const v = ver(b); if (!v || v === ver(a)) return
  await new Promise(y => setTimeout(y, 1200)); for (const w of await self.clients.matchAll({ type: 'window', includeUncontrolled: true })) w.postMessage({ fresh: v })
}
async function nav (e) {
  const c = await caches.open(C), old = await c.match('index'), was = old && old.clone(); let late = 0
  const net = fetch(e.request.url, { cache: 'no-cache' }).then(async r => {
    if (!isPage(r)) return r
    const b = r.clone(); await c.put('index', r.clone()); if (late) await tell(await was.text(), await b.text()).catch(() => {}); return r
  })
  if (!old) return net.then(r => r.redirected ? fetch(e.request) : r)
  e.waitUntil(net.catch(() => {}))
  return Promise.race([net.then(r => isPage(r) ? r : old), new Promise(y => setTimeout(() => { late = 1; y(old) }, WAIT))]).catch(() => old)
}
async function asset (e, f) {
  const c = await caches.open(C), hit = await c.match(key(f)); if (hit) return hit
  try { const r = await fetch(e.request); if (r.ok) return r; return await c.match(f, { ignoreSearch: true }) || r } catch (x) { const o = await c.match(f, { ignoreSearch: true }); if (o) return o; throw x }
}
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== self.location.origin || !u.pathname.startsWith(B)) return
  const f = u.pathname.slice(B.length)
  if (e.request.mode === 'navigate') { if (f === '' || f === 'index.html') e.respondWith(nav(e)) } else if (F[f]) e.respondWith(asset(e, f))
})
