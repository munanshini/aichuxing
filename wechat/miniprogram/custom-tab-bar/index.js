const {BAR} = require('../lib/ui.js')
Component({
  data: {sel: 0, sb: BAR.sb},
  methods: {
    go(e) { const i = +e.currentTarget.dataset.i; if (i === this.data.sel) return; wx.switchTab({url: i ? '/pages/mine/mine' : '/pages/home/home'}) },
    hub() { wx.vibrateShort({type: 'light'}); wx.navigateTo({url: '/pack/new/new'}) }
  }
})
