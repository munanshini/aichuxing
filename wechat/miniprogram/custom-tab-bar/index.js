const {BAR} = require('../lib/ui.js')
Component({
  data: {sel: 0, sb: BAR.sb},
  methods: {
    go(e) { const i = +e.currentTarget.dataset.i; if (i === this.data.sel) return; wx.switchTab({url: i ? '/pages/mine/mine' : '/pages/home/home'}) },
    /* 先问去干嘛，弹层在这一页里 */
    hub() { wx.vibrateShort({type: 'light'}); const p = getCurrentPages().pop(); if (p && p.goO) p.goO(); else wx.navigateTo({url: '/pack/new/new'}) }
  }
})
