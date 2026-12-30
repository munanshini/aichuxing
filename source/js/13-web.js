/* ===== 放在网站上给人真的用时：行程写进网址，提醒写进手机日历 ===== */
const INWX=/MicroMessenger/i.test(navigator.userAgent),IOS=/iP(hone|ad|od)/.test(navigator.userAgent)||/Mac/.test(navigator.platform||'')&&navigator.maxTouchPoints>1;
const wayX=t=>wayOf(t)==(CITIES[t.to]?.dom=='hk'?'c':'p')?'':'.'+wayOf(t),tag=t=>t.near?'#n='+zip2(ntag(t)):`#t=${[CITIES[t.to]?.cu?'x':t.to,t.a,t.b,t.k,t.f.replace(':','')].join('.')}${wayX(t)}${t.g?'.g'+t.g.replace(':',''):''}`+(CITIES[t.to]?.cu?'.L'+zip2({e:cuP(t.to)}):''),/* 怎么去：和没写时的一样就不写，以前的链接也认得；填了返程几点走的，后面多一段 .g1830 *//* 原型自己的网址别人打不开，卡片上的链接和二维码指到正式版 */HOMEU=PROTO?'https://zhangnanai.com/words/vibe-coding/aichuxing-next/':location.origin+location.pathname,link=t=>HOMEU+tag(t),noTag=()=>history.replaceState(null,'',location.pathname+location.search);
/* 示例行程不算自己的，有了真行程就收起来 */
const dropDemo=()=>{TRIPS=TRIPS.filter(t=>!isD(t))};
/* 链接里的一趟读出来。网址是外面来的，每一项都先核对，对不上就是空的。小程序的转发卡片也用它 */
function rdTag(h){const m=h.match(/^#t=([a-z0-9]+)\.(\d{4}-\d\d-\d\d)\.(\d{4}-\d\d-\d\d)\.(work|fun)\.([01]\d|2[0-3])([0-5]\d)(?:\.([prc]))?(?:\.g([01]\d|2[0-3])([0-5]\d))?(?:\.L([\w-]*))?(\.cal)?$/);if(!m)return null;
 const[,to0,a,b,k,H,M,v0,G,GM,L,c]=m,J=L==null?null:unz(L),to=to0=='x'?okTo(J?.e):okTo(to0),day=s=>{try{return dd(s,0)==s}catch{return false}};if(to0=='x'&&!to)return{cut:1};if(!to||!day(a)||!day(b)||b<a||dn(a,b)>60)return null;
 return{to,a,b,k,f:H+':'+M,g:G?G+':'+GM:'',v:v0&&waysOf(to).includes(v0)?v0:CITIES[to].dom=='hk'?'c':'p',J,L:L!=null,c:!!c}}
/* 照读出来的建好这一趟；同一趟已经有了，就只更新。返回 [这一趟, 对方理好的清单, 是不是自己发的] */
function putTag(q){const{to,a,b,k,f,v,g,J}=q;let t=TRIPS.find(t=>t.to==to&&t.a==a&&(t.id!='demo'||SS.demo?.hit));
 if(!t){dropDemo();t={id:newId(),to,a,b,k,f,v,...(g?{g}:{})};TRIPS.push(t);lg('link',t)}else if(t.id!='demo')Object.assign(t,{b,k,f,v,...(g?{g}:{})});
 const X=q.L?okX(J):null,mine=X&&X.u&&X.u==U.me;if(X&&!mine){t.x=X.x;if(X.w)t.w=X.w;t.todo=[...(t.todo||[]).filter(d=>d[0][0]!='x'),...X.d];if(SS[t.id])Object.assign(SS[t.id],{al:[],wno:{},pass:false,fin:false})}if(!t.w)pin(t);wxSync();U.seen=true;if(!U.cities.includes(to))U.cities.push(to);return[t,X,mine]}
/* 点开别人发来的链接，或从微信换到浏览器：这一趟直接建好、打开 */
function fromLink(){if(hsIn())return'm';if(location.hash.startsWith('#m='))return mvIn();if(location.hash.startsWith('#n='))return nearIn();if(!location.hash.startsWith('#t='))return;const q=rdTag(location.hash);noTag();if(!q)return;
 if(q.cut)return void setTimeout(()=>toast('链接没带全，让 TA 再发一次',4200),300);if(q.b<NOW0)return setTimeout(()=>toast(`去${CITIES[q.to].n}这趟已经回来了`,2800),300);
 const[t,X,mine]=putTag(q);closeFs();if(q.c&&q.L)calIn(t,q.J);save();openTrip(t.id);if(q.c)calW();else if(q.L&&!X)toast('链接没带全，只建好了行程，让 TA 再发一次',4200);else if(X&&!mine&&X.any)toast('TA 理好的清单一起到了',2800)}
/* 还没到点的提醒，和它们的准确时刻。返程那条按当地时间 */
const rems=()=>Object.keys(STG).filter(k=>S.rem[k]&&(SIM||remAt(k)>nowH())),remT=k=>new Date(dz(NOW0)+Math.round((remAt(k)-8)*60)*6e4);
/* 写进日历的每一条：标题和说明 */
const calTx=()=>{const c=CT().n,A=all(),nm=a=>a.map(i=>i.n).join('、');return TR.near?nics():{prep:[`去${c}还有 ${hb('p').split('/')[0]} 天，先把要办的办好`,TODO.map(t=>t[1]).join('；')],night:[`${isDay(TR)?'今晚把包装好':'今晚装箱'}，明天去${c}`,`必带：${nm(A.filter(i=>i.must))}`],door:[`${nt(h24(leaveAt(TR)))} 出门去${c}，装最后几样`,nm(A.filter(i=>i.t=='door'))+doTx('\n')],back:[REM('back')[0],isDay(TR)?SPOT.map(s=>s[0]).join('、'):'插座、浴室、衣柜、保险柜'],ret:TR.g&&REM('ret')}};
/* 日历文件：每条提醒一件，到点就响。一行最多 75 个字节，中文不能从中间切开 */
const ics=ks=>{const N=new TextEncoder,z=s=>s.replace(/[\\;,]/g,'\\$&').replace(/\n/g,'\\n'),u=d=>d.toISOString().replace(/[-:]|\.\d+/g,''),
  W=calTx(),L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//aichuxing//1.13//ZH','CALSCALE:GREGORIAN','METHOD:PUBLISH'];
 for(const k of ks){const d=remT(k),[s,x]=W[k];L.push('BEGIN:VEVENT',`UID:${TR.id}-${k}@aichuxing`,`SEQUENCE:${TR.cs||0}`,`DTSTAMP:${u(new Date)}`,`DTSTART:${u(d)}`,`DTEND:${u(new Date(+d+9e5))}`,`SUMMARY:${z(s)}`,`DESCRIPTION:${z(x+'\n'+link(TR))}`,`URL:${link(TR)}`,'TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY',`DESCRIPTION:${z(s)}`,'TRIGGER:-PT0M','END:VALARM','END:VEVENT')}
 return[...L,'END:VCALENDAR'].map(s=>{let o='',n=0;for(const h of s){const w=N.encode(h).length;if(n+w>74){o+='\r\n ';n=1}o+=h;n+=w}return o}).join('\r\n')+'\r\n'};
/* 微信里存不了日历文件，换到浏览器去做，行程写在网址里跟着过去 */
function calW(){const ks=rems();if(!ks.length)return toast('这趟的提醒都过去了');if(INWX)history.replaceState(null,'',calTag());
 ov(`<h2>写进手机日历</h2>${XB}<p>${INWX?'微信里写不进日历。点右上角的 ···，选「在浏览器打开」，这趟行程会跟着过去，到那边点一下就写好。':'写进去以后，关掉网页也会准时响。'}${calOld()?'之前写过的那几条时间是旧的，写完记得去日历里删掉。':''}</p><ul class="memo b">${ks.map(k=>`<li><span class="num">${sl(STG[k].ds)} ${T(k)}</span><b>${esc(STG[k].n)}${isB(k)&&OFF?'（当地时间）':''}</b></li>`).join('')}</ul><button class="wide" data-act="${INWX?'cpb':'calgo'}">${INWX?'复制链接，去浏览器粘贴':'写进日历'}</button>${HSA&&IOS?'<button class="lk3 calx" data-act="cpx">点了没反应？复制链接，去 Safari 里写</button>':''}`,'sheet',{label:'写进手机日历',end:()=>INWX&&noTag()})}
const calGo=()=>{TR.cs=(TR.cs||0)+1;const a=document.createElement('a'),s=ics(rems());TR.cal=calNow();lg('cal',TR);save();a.href=IOS?'data:text/calendar;charset=utf-8,'+encodeURIComponent(s):URL.createObjectURL(new Blob([s],{type:'text/calendar'}));a.download=`去${CT().n}的提醒.ics`;document.body.append(a);a.click();a.remove();snd.ok();pop();rBoard();toast('点开刚存下的日历文件，加进去就好了',3600)};
if(WEB){addEventListener('hashchange',fromLink)}
