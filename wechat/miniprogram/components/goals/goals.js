// 「这次去干嘛」：底下中间的加号、首页的「全部」、我的里面建一趟，都从这里开始
const {goals} = require('../../lib/ui.js')
Component({
  properties: {show: Boolean},
  data: {L: []},
  observers: {show(v) { if (v) this.setData({L: goals()}) }},
  methods: {close() { this.triggerEvent('close') }}
})
