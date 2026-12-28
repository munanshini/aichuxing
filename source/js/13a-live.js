/* ===== 实时天气：打开时取一次 15 座城市的预报，存在手机里，3 小时内不重复看。取不到就用往年同期 ===== */
const LIVE=WEB&&!SIM&&self===top,WXK='aichuxing-wx',WXDAYS=10,HR=36e5;
const WMO=n=>n<=1?'clear':n==2?'partly':n<=48?'cloudy':n>=71&&n<=77||n==85||n==86?'snow':'rain';
/* 每一天是 [高, 低, 降水%, 天气, 毫米]。WE 是上一次有没有取成 */
let LW={at:0,d:{}},WE=0;if(LIVE)try{const o=JSON.parse(localStorage.getItem(WXK));if(o?.at>0&&o.d&&typeof o.d=='object')LW=o}catch{}
/* 过去的日子留着当时的预报；往后的，超过两天没更新就不算数了 */
const wxAge=()=>{const a=Date.now()-LW.at;return a<0?1/0:a},liveOf=(k,s)=>{const x=LW.d[k]?.[s];if(x&&(s<NOW0||wxAge()<48*HR&&dn(NOW0,s)<WXDAYS))return x};
/* 接口的返回一项一项核对，不对的那天就当没有 */
function wxRead(j){const L=Array.isArray(j)?j:[j],d={};if(L.length!=ORDER.length)throw Error('n');
 ORDER.forEach((k,n)=>{const q=L[n]?.daily,o={},old=LW.d[k]||{};for(const s in old)if(s<NOW0&&s>=dd(NOW0,-14))o[s]=old[s];
  q?.time?.forEach((s,i)=>{const h=q.temperature_2m_max?.[i],l=q.temperature_2m_min?.[i],p=q.precipitation_probability_max?.[i],m=q.precipitation_sum?.[i],c=q.weather_code?.[i];if(!/^\d{4}-\d\d-\d\d$/.test(s)||![h,l,c].every(Number.isFinite))return;const mm=Number.isFinite(m)?Math.round(m*10)/10:0;/* 零下的「雨」按雪算；算出来几乎没有雨量的，不当有雨，概率再高也不催人带伞 */
  const dry=Number.isFinite(m)&&mm<.2,H=Math.round(h),P0=Number.isFinite(p)?clamp(Math.round(p),0,100):mm>=1?60:10,w=WMO(c);o[s]=[H,Math.round(l),dry?Math.min(P0,30):P0,w=='rain'||w=='snow'?dry?'cloudy':H<=0?'snow':w:w,mm]});d[k]=o});
 if(!ORDER.some(k=>d[k][NOW0]||d[k][dd(NOW0,1)]))throw Error('d');return d}
/* 先读网站自己存的那份（每 6 小时取一次，国内也连得上），没有或者太旧，再直接找 Open-Meteo；它也没取到，两天内的旧的先用着。
   LW.at 是预报取到的时间，LW.ck 是这台手机上次去看有没有新的 */
const WXS='https://zhangnanai.com/words/vibe-coding/aichuxing-next/weather.json',wxQ=()=>{const f=i=>ORDER.map(k=>CITIES[k].ll[i]).join(',');return`https://api.open-meteo.com/v1/forecast?latitude=${f(0)}&longitude=${f(1)}&timezone=${ORDER.map(k=>encodeURIComponent(CITIES[k].tz)).join(',')}&forecast_days=${WXDAYS}&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,weather_code`};
async function wxGet(u,ms){const A=new AbortController,tm=setTimeout(()=>A.abort(),ms);try{const r=await fetch(u,{signal:A.signal,credentials:'omit',referrerPolicy:'no-referrer',cache:'no-cache'});if(!r.ok)throw Error(r.status);return await r.json()}finally{clearTimeout(tm)}}
async function wxSite(){try{const j=await wxGet(WXS,8e3),at=j?.at;if(!Number.isFinite(at)||at>Date.now()+6e5||Date.now()-at>48*HR||j.order?.join()!=ORDER.join())return null;return{at:Math.min(at,Date.now()),d:wxRead(j.data)}}catch{return null}}
let wxOn=0,wxTry=0;async function getWx(){if(!LIVE||wxOn)return;const c=Date.now()-(LW.ck||LW.at);if(LW.at&&c>=0&&c<3*HR)return wxShow();if(Date.now()-wxTry<3e5&&WE)return;wxOn=1;wxTry=Date.now();
 try{let n=await wxSite();if(!n||Date.now()-n.at>12*HR)try{n={at:Date.now(),d:wxRead(await wxGet(wxQ(),12e3))}}catch(e){if(!n)throw e}
  LW=n.at>LW.at||wxAge()==1/0?{...n,ck:Date.now()}:{...LW,ck:Date.now()};WE=0;try{localStorage.setItem(WXK,JSON.stringify(LW))}catch{}}catch{WE=1}finally{wxOn=0}wxShow()}
/* 有了新预报：先看清单要不要变，再把正在看的那一页更新一下。手指正按着、或者开着弹层，就先不动画面 */
function wxShow(){wxSync();rWxd();if(OV.length||SW||$('.fs',P))return;if(V=='trip'&&TR)rAll();else if(V=='home'){const x=$('#cds')?.scrollLeft;rHome();if(x)$('#cds').scrollLeft=x}}
const wxAt=()=>{const d=new Date(LW.at+288e5).toISOString();return`${+d.slice(5,7)}月${+d.slice(8,10)}日 ${d.slice(11,16)}`};
/* 天气是哪来的：一定写清是预报，还是估的 */
const wxSrc=(k,S0)=>{const f=SIM||S0.at(-1)<NOW0?S0:S0.filter(s=>s>=NOW0),q=clim(k,f),by=`<a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> 的预报（CC BY 4.0），${SIM?md(SNAP.at):wxAt()} 更新`;return q.n==f.length?by+'。':q.n?by+'。'+(f.slice(0,5).every(s=>wx(k,s).live)?md(f.find(s=>!wx(k,s).live))+'起':'浅色的那几天')+'还没有预报，按往年同期估的。':LIVE&&WE?'没连上天气服务，先按往年同期估的。':'按往年同期估的'+(dn(NOW0,f[0])>=WXDAYS?'，离出发 10 天内换成预报。':'。')};
const wxD=(k,S0)=>{const q=clim(k,S0),c=CITIES[k];return`<summary><b>天气和穿着</b><span>${deg(q.lo)} 到 ${deg(q.hi)}</span></summary><div class="wxs">${wxRow(k,S0)}</div><p>${WEB?wxSrc(k,S0):q.live?'':'按往年同期估的，出发前三天换成预报。'}${c.wear}。</p>`};
const rWxd=()=>$$('.wxd',P).forEach(e=>e.innerHTML=wxD(e.dataset.c,e.dataset.s.split(',')));
/* ===== 天气突变：和配清单时的天气比，多出来的走临时广播，用户可以不要；原来有的一样都不拿掉 ===== */
/* 清单里「为什么带」那句跟着新预报走；预报说用不上了，也只是说一声 */
const fresher=(t,b)=>{if(!LIVE||!t.w||t.id=='demo'||t.b<NOW0)return b;const q=clim(t.to,span(t));if(!q.n)return b;const m=kit(t,q);for(const i in b)if(m[i])b[i].w=m[i].w;else if(!b[i].must)b[i].w='预报变了，可能用不上，带不带你定';return b};
function wxSync(){if(!LIVE||!LW.at)return;const cur=TR;for(const t of TRIPS){if(t.id=='demo'||t.b<NOW0)continue;const q=clim(t.to,span(t));if(!q.n)continue;within(t,()=>{
 /* 还没动过手、当时又没有预报的，直接按预报重新配 */
 if(!S.hit&&!t.x&&q.n>(t.w?.[3]||0)){pin(t);S.al=[];return}
 const m=kit(t,q),I=all().map(i=>i.img);S.al=stgNow(t)=='back'?[]:Object.keys(m).filter(i=>!raw(i)&&!I.includes(m[i].img||i)&&!C.no[i]&&!S.wno[i])})}
 if(cur&&TRIPS.includes(cur))use(cur)}
const AL=()=>{if(!LIVE||!S.al?.length||S.k!='night'&&S.k!='door')return[];const m=kit(TR,clim(TR.to,span(TR)));return S.al.filter(i=>m[i]).map(i=>({...m[i],id:i,img:m[i].img||i}))};
const HOTS=['tee','shorts','dress','swim','sandals','hat','sunscreen','glasses'];
/* 是哪一天、下多少、冷热差几度 */
function alW(id){const D=span(TR).filter(s=>s>=NOW0).map(s=>({s,...wx(TR.to,s)})).filter(w=>w.live),top=f=>D.reduce((a,b)=>f(b)>f(a)?b:a),day=w=>`${+w.s.slice(8)} 日`;if(!D.length)return'预报变了';
 if(id=='umbrella'){const w=top(w=>w.pop*100+w.mm);return`预报 ${day(w)}${w.w=='snow'?'有雪':'有雨'}，降水概率 ${w.pop}%${w.mm>=.5?`，约 ${Math.round(w.mm)||1} 毫米`:''}`}
 if(HOTS.includes(id)){const w=top(w=>w.hi),n=w.hi-TR.w[0];return`预报 ${day(w)}最高 ${deg(w.hi)}${n>0?`，比配清单时高 ${n} 度`:''}`}
 const w=top(w=>-w.lo),n=TR.w[1]-w.lo;return`预报 ${day(w)}${low(w.lo)}${n>0?`，比配清单时低 ${n} 度`:''}`}
function alH(){const L=AL(),i=L[0],no='<button data-act="alr" data-v="0">不用</button>';if(L.length<3)return card(i,`<p class="ty">临时广播</p><h3>${i.n}申请登箱</h3>`,`<p>${alW(i.id)}</p>`,go('alr','让它上','data-v="1"')+no,{g:1});
 return full(`临时广播：${L.length} 样申请登箱`,`${alW(L.some(i=>HOTS.includes(i.id))?'hat':'coat')}。${L.slice(0,4).map(i=>i.s||i.n).join('、')}${L.length>4?'等':''}。`,go('alr','都加进清单','data-v="1"')+no)}
function alr(b){const L=AL(),one=L.length<3,X=one?L.slice(0,1):L,yes=+b.dataset.v;hit();S.sel=null;for(const i of X){S.al=S.al.filter(x=>x!=i.id);if(yes){unNo(i.id);S.own.push({...i,w:alW(i.id)})}else S.wno[i.id]=1}
 if(!yes){snd.soft();rBelt(1);cur();return toast(one?`${X[0].n}不带，这趟不再问了`:'都不带，这趟不再问了')}
 S.pass=S.fin=false;const i=X[0],r=$('#belt .tray img')?.getBoundingClientRect();if(i.bag!='body')S.tab=i.bag;S.lid=false;rMon();if(one)put(i.id,r);else{snd.ok();rBelt(1);rCount();toast(`${X.length} 样加进清单了，接着装`)}}
/* ===== 记住习惯：没用上的，下一趟默认不带 ===== */
function memo(){hit();if(WEB&&TR.id=='demo')return;/* 短途按目的记：这次爬山没用上的，下次爬山不带，不影响出差 */if(TR.near){for(const i of all())if(!i.must&&i.bag!='body'&&S.un[i.id])C.no[i.id]='a';return save()}for(const i of all()){if(i.must||i.bag=='body')continue;const keep=BASE[i.id]||C.own.some(o=>o.id==i.id);if(keep&&S.un[i.id])U.un[i.id]=1;else delete U.un[i.id]}save()}
/* ===== 写进日历以后又改了时间：提醒重写 ===== */
const calNow=()=>Object.fromEntries(Object.keys(STG).filter(k=>S.rem[k]).map(k=>[k,STG[k].ds+' '+T(k)]));
const calOld=()=>{if(!TR?.cal)return false;const n=calNow(),t=NOW0+' '+hm(nowH());return Object.keys(STG).some(k=>(n[k]||'')!=(TR.cal[k]||'')&&(n[k]&&remAt(k)>nowH()||TR.cal[k]>t))};
function rCalo(){const e=$('#clh');if(!e)return;const o=calOld();e.className='clh'+(o?' old':'');e.textContent=o?'改过时间了，手机日历里还是旧的。重新写一次，再去日历里把旧的几条删掉。':'网页关掉就叫不了你，写进手机日历才会响。';$('#calb').innerHTML=ic(I.cal)+(o?'重新写进手机日历':'写进手机日历')}
