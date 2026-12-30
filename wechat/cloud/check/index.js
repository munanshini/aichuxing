// 用户自己打的字，存下来以前先过微信的内容安全检查。查完就完，不记内容，也不记是谁
const cloud = require('wx-server-sdk')
cloud.init({env: cloud.DYNAMIC_CURRENT_ENV})

exports.main = async e => {
  const text = String((e && e.text) || '').trim().slice(0, 200)
  if (!text) return {ok: true}
  const {OPENID} = cloud.getWXContext()
  try {
    /* scene 2：会被别人看到的短句子 */
    const r = await cloud.openapi.security.msgSecCheck({content: text, version: 2, scene: 2, openid: OPENID})
    const s = r && r.result && r.result.suggest
    return {ok: s === 'pass'}   // review（拿不准）和 risky（有问题）都不收
  } catch (err) {
    if (err && err.errCode === 87014) return {ok: false}
    console.error('没查成', err && err.errCode, err && err.errMsg)
    return {ok: null, code: err && err.errCode}
  }
}
