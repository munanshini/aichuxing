// 检查和截图用的几份数据
const C0 = () => ({must: {}, no: {}, bag: {}, t: {}, n: {}, note: {}, own: []})
export const user = (x = {}) => ({in: '', seen: true, cities: ['shanghai', 'c3301', 'tokyo', 'london'], hotel: {}, snd: false, un: {}, st: {}, me: 'abcde', sc: [], nc: {}, go: [], hb: {}, my: [], do: [], lg: [], nl: 0, nm: '', cu: {}, ...x})
export const trip = (id, to, a, b, k = 'work', x = {}) => ({id, to, a, b, k, f: '10:00', v: 'p', ...x})
export const data = (TRIPS = [], u = {}, c = {}) => ({C: {...C0(), ...c}, U: user(u), TRIPS})
/* 三趟：明天出发的上海，过年去东京，当天来回的广州 */
export const three = () => [trip('t1767000000001', 'shanghai', '2026-12-31', '2027-01-02', 'work', {f: '14:20', v: 'p', g: '18:30'}), trip('t1767000000002', 'c4401', '2027-01-05', '2027-01-05', 'work', {f: '09:12', v: 'r', g: '19:30'}), trip('t1767000000003', 'tokyo', '2027-02-06', '2027-02-11', 'fun', {f: '08:35', v: 'p'})]
export const my = () => [{i: 'headset', n: '耳机', g: 'headset', m: 1, b: '', w: '', q: 1, on: 'wfn', z: 0, p: '玄关抽屉', c: ''}, {i: 'camera', n: '相机', g: 'camera', m: 0, b: '', w: '', q: 1, on: 'f', z: 0, p: '', c: ''}, {i: 'pills', n: '常用药', g: 'pills', m: 0, b: '', w: '', q: 1, on: 'wf', z: 1, p: '', c: ''}]
export const dos = () => [{i: 'd1', n: '关燃气', w: 'd', on: 'wfn', c: ''}, {i: 'd2', n: '浇花', w: 'p', on: 'wf', c: ''}]
