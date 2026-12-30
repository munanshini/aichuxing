// 每一页最上面那一条：退回、标题、一行小字。右边给微信的胶囊按钮让出地方
const {BAR} = require('../../lib/ui.js')
Component({
  options: {multipleSlots: true},
  properties: {title: String, sub: String, dark: Boolean, solid: Boolean, home: Boolean},
  data: {b: BAR, only: false},
  lifetimes: {attached() { this.setData({only: getCurrentPages().length < 2}) }},
  methods: {back() { if (getCurrentPages().length > 1) wx.navigateBack(); else wx.switchTab({url: '/pages/home/home'}) }}
})
