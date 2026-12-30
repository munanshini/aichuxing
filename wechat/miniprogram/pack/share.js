// 转发给别人的卡片：行程和清单都在路径里，对方点开就能收下。上面那句话跟着走到哪一步换
const {R, photo} = require('../lib/ui.js'), cfg = require('../config.js')

/* 打字没开的时候，从网页版搬来的、自己起的名字和写的句子只留给自己看，不带出去：没有过内容检查的字不能发给别人 */
const KNOWN = () => new Set([...R.LIB.map(l => l[1]), ...Object.keys(R.CAT).map(k => R.CAT[k].n), ...Object.keys(R.BASE).filter(k => !R.U.my.some(m => m.i === k)).map(k => R.BASE[k].n)])
const PRE = ['玄关', '书桌', '床头', '衣柜', '卫生间', '平常背的包']
function clean(j) {
  const ok = KNOWN(), out = {}
  if (j.o) { j.o = j.o.filter(a => { const y = !a[1] || ok.has(a[1]); if (!y) out[a[0]] = 1; return y }); if (!j.o.length) delete j.o }
  if (j.p) { for (const k in j.p) if (out[k] || !PRE.includes(j.p[k])) delete j.p[k]; if (!Object.keys(j.p).length) delete j.p }
  delete j.d
  return j
}

module.exports = k => {
  const t = R.TR, n = R.CT().n, d = t.a === t.b ? R.sl(t.a) : `${R.sl(t.a)} 到 ${R.sl(t.b)}`, c = R.cnt(), typed = cfg.typing
  if (!typed && R.CITIES[t.to].cu) return {title: '出门前，该带的都带上', path: '/pages/home/home', imageUrl: '/img/bg.jpg'}
  const own = new Set((t.todo || []).map(x => x[0])), pre = new Set(R.DOS.map(x => x[0]))
  const todo = R.TODO.filter(x => !R.S.todo[x[0]] && (typed || !own.has(x[0]) && (!/^hd/.test(x[0]) || pre.has(x[1])))).map(x => x[1]).slice(0, 2)
  const say = {peace: `都带齐了，出发去${n}`, back: `四处都看过了，从${n}回来`, help: todo.length ? `帮我办一下：${todo.join('、')}` : `${d} 去${n}的清单`, list: `${d} 去${n}，要带的 ${c.t} 样都理好了`}[k] || `${d} 去${n}的清单`
  /* 路径太长微信会截断，从最不要紧的丢起 */
  const j = typed ? R.shareX(t) : clean(R.shareX(t)), b = R.link(t).split('.L')[0].split('#t=')[1] + '.L'; let z = R.zip2(j)
  while (b.length + z.length > 960 && R.cutX(j)) z = R.zip2(j)
  return {title: say, path: '/pages/home/home?t=' + encodeURIComponent(b + z), imageUrl: `/img/c/${photo(t.to).f}.jpg`}
}
