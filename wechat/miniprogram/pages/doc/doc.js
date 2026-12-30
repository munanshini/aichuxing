const {BAR, page} = require('../../lib/ui.js'), text = require('./text.js')
Page(page({
  data: {sb: BAR.sb},
  onLoad(q) { const d = text[q.k] || text.yinsi; this.setData({t: d.t, d: d.d, L: d.L.map(([h, ...p]) => ({h, p}))}) },
  onShareAppMessage() { return {title: '出门前，该带的都带上', path: '/pages/home/home', imageUrl: '/img/bg.jpg'} }
}))
