/* ===== 放在网站上给人真的用时：行程写进网址，提醒写进手机日历 ===== */
const INWX=/MicroMessenger/i.test(navigator.userAgent),IOS=/iP(hone|ad|od)/.test(navigator.userAgent)||/Mac/.test(navigator.platform||'')&&navigator.maxTouchPoints>1;
const tag=t=>`#t=${[t.to,t.a,t.b,t.k,t.f.replace(':','')].join('.')}`,link=t=>location.origin+location.pathname+tag(t),noTag=()=>history.replaceState(null,'',location.pathname+location.search);
/* 没动过的示例行程不算自己的，有了真行程就收起来 */
const dropDemo=()=>{if(!SS.demo?.hit)TRIPS=TRIPS.filter(t=>t.id!='demo')};
/* 点开别人发来的链接，或从微信换到浏览器：这一趟直接建好、打开。网址是外面来的，每一项都先核对 */
function fromLink(){const m=location.hash.match(/^#t=([a-z]+)\.(\d{4}-\d\d-\d\d)\.(\d{4}-\d\d-\d\d)\.(work|fun)\.([01]\d|2[0-3])([0-5]\d)(\.cal)?$/);if(!location.hash.startsWith('#t='))return;noTag();if(!m)return;
 const[,to,a,b,k,H,M,c]=m,f=H+':'+M,day=s=>{try{return dd(s,0)==s}catch{return false}};if(!ORDER.includes(to)||!day(a)||!day(b)||b<a||dn(a,b)>60)return;
 if(b<NOW0)return setTimeout(()=>toast(`去${CITIES[to].n}这趟已经回来了`,2800),300);
 let t=TRIPS.find(t=>t.to==to&&t.a==a&&(t.id!='demo'||SS.demo?.hit));
 if(!t){dropDemo();t={id:'t'+Date.now(),to,a,b,k,f};TRIPS.push(t)}else if(t.id!='demo')Object.assign(t,{b,k,f});
 U.seen=true;if(!U.cities.includes(to))U.cities.push(to);closeFs();save();openTrip(t.id);if(c)calW()}
/* 还没到点的提醒，和它们的准确时刻。返程那条按当地时间 */
const rems=()=>Object.keys(STG).filter(k=>S.rem[k]&&(SIM||remAt(k)>nowH())),remT=k=>new Date(dz(NOW0)+Math.round((remAt(k)-8)*60)*6e4);
/* 日历文件：每条提醒一件，到点就响。一行最多 75 个字节，中文不能从中间切开 */
const ics=ks=>{const N=new TextEncoder,c=CT().n,A=all(),nm=a=>a.map(i=>i.n).join('、'),z=s=>s.replace(/[\\;,]/g,'\\$&').replace(/\n/g,'\\n'),u=d=>d.toISOString().replace(/[-:]|\.\d+/g,''),
  W={prep:[`去${c}还有 3 天，先把要办的办好`,TODO.map(t=>t[1]).join('；')],night:[`今晚装箱，明天去${c}`,`必带：${nm(A.filter(i=>i.must))}`],door:[`${nt(h24(leaveAt(TR)))} 出门去${c}，装最后几样`,nm(A.filter(i=>i.t=='door'))],back:['退房前看四个地方','插座、浴室、衣柜、保险柜']},L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//aichuxing//1.6//ZH','CALSCALE:GREGORIAN','METHOD:PUBLISH'];
 for(const k of ks){const d=remT(k),[s,x]=W[k];L.push('BEGIN:VEVENT',`UID:${TR.to}-${TR.a}-${k}@aichuxing`,`DTSTAMP:${u(new Date)}`,`DTSTART:${u(d)}`,`DTEND:${u(new Date(+d+9e5))}`,`SUMMARY:${z(s)}`,`DESCRIPTION:${z(x+'\n'+link(TR))}`,`URL:${link(TR)}`,'TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY',`DESCRIPTION:${z(s)}`,'TRIGGER:-PT0M','END:VALARM','END:VEVENT')}
 return[...L,'END:VCALENDAR'].map(s=>{let o='',n=0;for(const h of s){const w=N.encode(h).length;if(n+w>74){o+='\r\n ';n=1}o+=h;n+=w}return o}).join('\r\n')+'\r\n'};
/* 微信里存不了日历文件，换到浏览器去做，行程写在网址里跟着过去 */
function calW(){const ks=rems();if(!ks.length)return toast('这趟的提醒都过去了');if(INWX)history.replaceState(null,'',tag(TR)+'.cal');
 ov(`<h2>写进手机日历</h2>${XB}<p>${INWX?'微信里写不进日历。点右上角的 ···，选「在浏览器打开」，这趟行程会跟着过去，到那边点一下就写好。':'写进去以后，关掉网页也会准时响。'}</p><ul class="memo b">${ks.map(k=>`<li><span class="num">${sl(STG[k].ds)} ${T(k)}</span><b>${STG[k].n}${k=='back'&&OFF?'（当地时间）':''}</b></li>`).join('')}</ul><button class="wide" data-act="${INWX?'cpb':'calgo'}">${INWX?'复制链接，去浏览器粘贴':'写进日历'}</button>`,'sheet',{label:'写进手机日历',end:()=>INWX&&noTag()})}
const calGo=()=>{const a=document.createElement('a'),s=ics(rems());a.href=IOS?'data:text/calendar;charset=utf-8,'+encodeURIComponent(s):URL.createObjectURL(new Blob([s],{type:'text/calendar'}));a.download=`去${CT().n}的提醒.ics`;document.body.append(a);a.click();a.remove();snd.ok();pop();toast('点开刚存下的日历文件，加进去就好了',3600)};
function shareW(){ov(`<h2>发给 TA</h2>${XB}<p>TA 点开链接，这趟和清单就都建好了。</p><div class="msg"><div><b>你的${CT().n}行李已经上传送带</b><p>${md(TR.a)} ${nt(TR.f)} ${goW(TR)}</p></div><div class="pv">${MK}</div></div><p class="nb">演示版只带行程和预设清单，你改过的还带不过去。</p><button class="wide" data-act="cps">复制链接，发微信</button>`,'sheet',{label:'发给 TA'})}
if(WEB){$('.pn.sd p').textContent='TA 在微信里点开，这趟和清单就都有了。';$('.pn.sd .pp').remove();$('.pn.sd').classList.add('one');$('#calb').insertAdjacentHTML('beforebegin','<p class="clh">网页关掉就叫不了你，写进手机日历才会响。</p>');addEventListener('hashchange',fromLink)}
