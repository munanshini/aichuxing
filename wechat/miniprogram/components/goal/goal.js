// 去干嘛：一个目的一格，点一下去建。row 是首页有行程时的那一排，图在上、字在下
const {goNew} = require('../../lib/ui.js')
Component({
  properties: {list: Array, row: Boolean},
  methods: {go(e) { const k = e.currentTarget.dataset.k; this.triggerEvent('go', {k}); goNew(k) }}
})
