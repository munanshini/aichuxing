/* ===== 小工具 ===== */
let V='';/* 现在在哪一页 */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt()+';'),wait=t=>new Promise(r=>setTimeout(r,t)),clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t;
const RED=matchMedia('(prefers-reduced-motion: reduce)'),still=()=>RED.matches;
const P=$('.phone'),APP=$('.app');
const src=(n,g)=>`s/${n}${g?'-'+(g===2?1:0):''}.webp`,mk=(n,g,x='')=>`<img src="${src(n,g)}" alt="" draggable="false" ${x}>`;
/* 放在自己网站的栏目下面时，返回栏目的地址 */
const LAB=$('meta[name=lab]')?.content||'',WEB=!!LAB,PT=WEB?'现在只是体验流程，':'原型';
/* 今天和现在几点，都按深圳时间。网址带 ?d=2026-12-26 就定在那一天，四个时间点各用自己的钟点，方便演示和测试 */
const PROTO=$('meta[name=sim]')?.content||'',SIM=(new URLSearchParams(location.search).get('d')||PROTO).match(/^20\d\d-\d\d-\d\d$/)?.[0]||'',szNow=()=>new Date(Date.now()+288e5).toISOString(),NOW0=SIM||szNow().slice(0,10),nowH=()=>{const s=szNow();return+s.slice(11,13)+s.slice(14,16)/60};
/* ===== 存在这台手机上的：C 我的清单（跟着人走），U 登录和常去城市，TRIPS 行程 ===== */
const C0=()=>({must:{},no:{},bag:{},t:{},n:{},note:{},own:[]}),U0=()=>({in:'',seen:false,cities:[],hotel:{},snd:true,va:false,vo:false,un:{},st:{},me:'',sc:[],nc:{},go:[],big:0,/* 习惯、操作记录、名字介绍头像封面 */hb:{},my:[],do:[],lg:[],nl:0,nm:'',bio:'',av:0,cv:'',/* 自己写的城市；主屏幕那条提过几次 */cu:{},hsn:0}),/* 示例行程上的小纸条 */DN={passport:'在床头第二个抽屉',pills:'药给你分好了，在玄关柜上'},DEMO={id:'demo',to:'dubai',a:dd(NOW0,PROTO?9:1),b:dd(NOW0,PROTO?13:5),k:'work',f:'14:20',l:'19:20',g:'16:10'},/* 短途的示例：下一个周六，去住的城市附近那个目的的头一处。没有整理好的去处就不摆 */DEMN=(k='hike')=>{const c=scn(k),to=plOf(c)[0],p=NPL[to],n=(6-new Date(dz(NOW0)).getUTCDay()+7)%7,a=dd(NOW0,n<2?n+7:n);return p&&{id:'near0',near:1,s:k,to,hc:hcK(),a,b:p.two?dd(a,1):a,k:'near',f:p.leave,q:c.ask?.[3]||'1'}},DEMOS=()=>PROTO?[DEMN(),{...DEMO}]:[{...DEMO}];
let C=C0(),CF=C,U=U0(),TRIPS=DEMOS();
const VERN='1.13',KEY=PROTO?'aichuxing-1.8p':'aichuxing-1.6';
/* 装到哪了也一起存，关掉再打开还在。按固定日期演示时不存进度 */
const save=()=>{try{const q={};if(!SIM)for(const t of TRIPS){const s=SS[t.id];if(s&&(s.hit||Object.keys(s.tm).length||Object.values(s.rem).some(v=>!v)))q[t.id]={...s,set:0}}localStorage.setItem(KEY,JSON.stringify({C:CF,U,TRIPS,...(SIM?{}:{P:q})}))}catch{}oflSync()};
const load=()=>{try{const d=JSON.parse(localStorage.getItem(KEY));if(d?.C){C=CF={...C0(),...d.C};U={...U0(),...d.U};for(const k in U.cu)regU(k);regH(U.hc);U.cities=U.cities.filter(k=>CITIES[k]);myOld();TRIPS=d.TRIPS.filter(t=>t.to||t.near).map(regN).filter(t=>CITIES[t.to]);tidy();
  /* 以前建的行程没记过天气，当时看到的是往年同期 */
  for(const t of TRIPS)if(t.id!='demo'&&(!t.w||t.near&&!t.nw))pin(t,1);
  /* 示例行程永远是明天出发，过期了就挪到下一天 */
  for(const t of TRIPS)if(t.id=='demo'&&t.l&&t.a<=NOW0){t.a=DEMO.a;t.b=DEMO.b;delete d.P?.demo}else if(t.id=='near0'&&t.a<=NOW0){const n=DEMN(t.s);if(n)Object.assign(t,{a:n.a,b:n.b,w:0,nw:0});delete d.P?.near0}TRIPS.forEach(t=>t.near&&!t.nw&&pin(t));
  if(!SIM)for(const t of TRIPS){const s=d.P?.[t.id];if(s?.st){const k=stgNow(t);SS[t.id]={...fresh(k),...s,...at0(k,s)}}}return}
 const o=JSON.parse(localStorage.getItem('aichuxing-1.5-list'));if(o?.own){C=CF={...C0(),must:o.must||{},bag:o.bag||{},n:o.n||{},note:o.note||C0().note,own:o.own.filter(x=>!x.tmp)};for(const k in o.no||{})if(o.no[k]=='a')C.no[k]='a';tidy()}}catch{}},
 /* 以前示例纸条写进了每个人的清单，原样没改过的收掉 */
 tidy=()=>{for(const k in DN)if(C.note[k]==DN[k])delete C.note[k]};
/* 换到某个时间点时，画面从头摆；装了什么不动 */
const at0=(k,s)=>({k,sel:null,n:0,run:0,last:0,ph:0,lid:!!s.pass&&(k=='night'||k=='door'),tab:k=='prep'?'todo':'case'}),syncK=()=>{if(!SIM)for(const t of TRIPS){const s=SS[t.id],k=s&&stgNow(t);if(s&&s.k!=k){Object.assign(s,at0(k,s));s.set=0}}};
/* ===== 当前这一趟：TR 行程，BASE 预设清单，STG 四个时间点，S 进度 ===== */
let TR,BASE={},TODO=[],STG,SPOT,ZN='mild',OFF=0,S;const SS={},KT={};
/* 真实日期走到了哪一步：3 天前、前一晚、出门前、返程 */
const stgNow=t=>{const s=stgOf(t),D=s.door.ds,N=s.night.ds;if(NOW0>D||NOW0==t.a&&nowH()>hh(t.f))return'back';if(NOW0==D&&(D!=N||nowH()>=s.door.h-2))return'door';return NOW0>=N?'night':'prep'},k0=t=>SIM?t.id=='demo'||t.near?'night':'prep':stgNow(t);
/* 短途的清单按目的分开记：这次爬山改过的，下次爬山还是这样，不影响出差的箱子 */
const cOf=t=>t.near?U.nc[t.s]=Object.assign(C0(),U.nc[t.s]):CF;
function use(t){regN(t);BAGS=bagsOf(t);BN=t.near?BNN:BN0;C=cOf(t);const n=[t.id,t.to,t.a,t.b,t.k,t.f,t.g,t.v,U.hc,t.w,t.s,t.q,t.go,t.len,t.two,U.scv,t.nw?.d,LW.at,LN.at,LX.at,JSON.stringify([U.hb,U.my,t.nm])].join(),k=KT[t.id]?.n==n?KT[t.id]:KT[t.id]={n,b:fresher(t,kit(t)),z:zoneOf(qOf(t)),s:stgOf(t),o:off(t.to,t.a)};TR=t;BASE=k.b;ZN=k.z;STG=k.s;OFF=k.o;SPOT=t.near?nspot(t,BASE):isDay(t)?spotD(t,BASE):spotOf(BASE);TODO=[...todoOf(t),...doOf(t,'p').map(d=>['h'+d.i,d.n,'你的习惯',d.n]),...(t.todo||[])];S=SS[t.id]||=fresh(k0(t));if(S.tab!='todo'&&!BAGS.some(b=>b[0]==S.tab))S.tab=BAGS[0][0];for(const k in STG)S.rem[k]??=1;if(!S.hit&&!S.set){S.set=1;preset()}}
/* 走完没有：回来那天过了才算，按那边的日子。伦敦、纽约比家里晚，家里已经第二天了，那边还在回来那天 */
const endT=t=>t.b<NOW0&&(SIM||t.near||t.b<dd(NOW0,Math.floor((nowH()+Math.min(0,off(t.to,t.b)))/24)));
const newId=()=>{let n=Date.now();while(TRIPS.some(t=>t.id=='t'+n)||SS['t'+n])n++;return't'+n};
/* 临时换到另一趟算点东西，再换回来 */
const within=(t,f)=>{const o=[TR,BASE,ZN,STG,OFF,SPOT,TODO,S,BAGS,BN,C];use(t);try{return f()}finally{if(o[0])[TR,BASE,ZN,STG,OFF,SPOT,TODO,S,BAGS,BN,C]=o}};
const CT=()=>CITIES[TR.to];
/* 此刻家里几点：返程那天的钟点是当地的，要换算回来 */
const szh=()=>SIM?STG[S.k].h-(S.k=='back'?OFF:0):nowH();
/* TR.x 是对方在链接里理好的：加的、去掉的、改的和小纸条，只管这一趟。自己再改，就以自己的为准 */
const XT=(k,id)=>TR.x?.[k]?.[id],ux=(k,id)=>{if(TR.x?.[k])delete TR.x[k][id]},moved=id=>XT('bag',id)||C.bag[id],/* 当天来回没有箱子，本来放箱子里的都进随身包 */bagK=b=>b=='case'&&!BAGS.some(x=>x[0]==b)?'pack':b;
const raw=id=>BASE[id]||C.own.find(o=>o.id==id)||S.own.find(o=>o.id==id)||TR.x?.own.find(o=>o.id==id),mustOf=id=>XT('must',id)??C.must[id]??!!raw(id)?.must;
const item=id=>{const o=raw(id),q=S.q[id]||XT('q',id)||o.q||1,n=C.n[id]||o.n;return{id,n,s:C.n[id]||o.s||n,q,u:o.u||'',qt:o.u?`${q} ${o.u}`:q>1?`× ${q}`:'',w:(S.k=='door'&&o.d)||o.w||'',img:o.img||id,own:!BASE[id],bag:bagK(moved(id)||o.bag),t:S.late[id]?'door':XT('t',id)||C.t[id]||o.t,must:mustOf(id),my:o.my,note:XT('note',id)??C.note[id]??o.p??(TR.id=='demo'&&DN[id]||'')}};
/* TR.un：上次没用上的，这趟先不带；必带的不受影响 */
const off0=i=>C.no[i]||S.no[i]||XT('no',i)||TR.nm?.[i]||TR.un?.[i]&&!mustOf(i),unNo=i=>{delete C.no[i];delete S.no[i];ux('no',i);delete U.un[i];if(TR.un)delete TR.un[i];if(TR.nm)delete TR.nm[i]},ids=()=>[...new Set([...Object.keys(BASE),...[C.own,S.own,TR.x?.own||[]].flat().map(o=>o.id)])],all=()=>ids().filter(i=>!off0(i)).map(item),gone=()=>ids().filter(off0).map(item),on=id=>!!S.st[id];
const bad=i=>!TR.near&&wayOf(TR)=='p'&&i.img=='power'&&i.bag=='case'?'充电宝不能托运，只能随身带':'';
/* 进度：动过手以后，四个时间点看到的是同一份进度；没动过手，就先摆一个示例 */
const fresh=k=>({k,st:{},todo:{},no:{},own:[],late:{},q:{},pos:{},tab:k=='prep'?'todo':BAGS[0][0],lid:false,sel:null,umb:2,n:0,run:0,last:0,spot:{},ph:0,un:{},pass:false,mdone:false,fin:false,hit:0,al:[],wno:{},rem:{prep:1,night:1,door:1,back:1,ret:1},tm:{}});
function preset(){const k=S.k,D=isD(TR);S.st={};S.todo={};if(!SIM&&!D){S.umb=2;S.pass=S.fin=S.mdone=false;return}TODO.forEach((t,i)=>S.todo[t[0]]=k=='prep'?D&&i<2:k=='night'?i<TODO.length-1:true);
 if(k=='night'&&D)for(const i of TR.near?['trash','masks','whistle','towel','sunscreen']:['scarf','sunscreen','sneaker','under','pen','cards'])if(BASE[i]||!TR.near)S.st[i]=1;if(k=='door')for(const i of all())if(i.t=='night'&&i.id!=(BASE.glasses?'glasses':'masks'))S.st[i.id]=1;if(k=='back')for(const i of all())S.st[i.id]=1;S.umb=D&&!TR.near&&k=='night'&&!BASE.umbrella?0:2;S.pass=S.fin=S.mdone=false}
const hit=()=>S.hit=1;
const cnt=()=>{const a=all(),m=a.filter(i=>i.must),r=a.filter(i=>!i.must),f=x=>x.filter(i=>on(i.id)).length;return{t:a.length,in:f(a),mt:m.length,mi:f(m),rt:r.length,ri:f(r),late:a.filter(i=>!on(i.id)&&i.t=='door').length}};
/* 装的顺序：正在看的包先来，再是箱子、随身包；每个包里必带的先来 */
function queue(){if(S.k=='prep'||S.k=='back')return[];return all().filter(i=>!on(i.id)&&i.bag!='body'&&(S.k=='door'||i.t=='night')).map((i,k)=>[(i.bag==S.tab?-200:i.bag=='case'?0:100)+(i.must?0:50)+(S.k=='door'&&i.t=='night'?-40:0)+k/100,i]).sort((a,b)=>a[0]-b[0]).map(x=>x[1])}
const now=()=>S.sel?item(S.sel):S.umb==1||AL().length||VD()?null:queue()[0];
const todoLeft=()=>TODO.filter(t=>!S.todo[t[0]]).length;
/* 这一刻进度条该显示什么 */
const wing=()=>{const c=cnt();return S.k=='prep'?[['t',TODO.length,TODO.length-todoLeft()]]:S.k!='back'?[['m',c.mt,c.mi],['r',c.rt,c.ri]]:onWay()?[['r',c.mt,c.mi],['r',c.rt,c.ri]]:[['t',4,Object.keys(S.spot).length]]},WL=()=>S.k=='back'&&onWay()?['已带','样']:({prep:['已办','件'],back:['已看','处']}[S.k]||['已带','样']);
const prog=()=>{const G=wing(),t=G.reduce((s,g)=>s+g[1],0),d=G.reduce((s,g)=>s+g[2],0);return{G,t,d,p:t?d/t:0}};
/* ===== 物品在包里的位置：预设的用排好的，自己加的找最空的地方 ===== */
/* 常带的里自己起名字的那些，图可能重样，位置另外找 */const cuI=i=>i.my&&!has(CAT,i.id);const PB0=b=>b=='case'?POS.case[ZN]:POS.pack,/* 有没有排好的位置 */fxP=i=>{const p=PB0(i.bag)?.p[i.img];return p&&!moved(i.id)&&!cuI(i)&&(!i.own||i.id==i.img&&!BASE[i.id])?p:0},
 /* 自己加的多了，排好的空隙塞不下、叠在一起了，整个包就重新摆一遍，和短途的背包同一套摆法 */TGT={},tight=b=>{/* 当天来回的东西和平常不一样，整个包都重新摆 */if(isDay(TR))return true;const L=all().filter(i=>i.bag==b&&DIM[b]),X=L.filter(i=>!fxP(i));if(!X.length)return false;const k=b+ZN+L.map(i=>i.id+i.img+(fxP(i)?1:0)).join();if(TGT[b]?.k==k)return TGT[b].v;const[,,x0,y0,w,h]=DIM[b],f=PB0(b).f,R=L.filter(fxP).map(i=>{const[x,y,r]=fxP(i),z=SZ[i.img];return[x,y,(r?z[1]:z[0])*f,(r?z[0]:z[1])*f]});let v=false;
  for(const i of X){const a=SZ[i.img][0]*f,c=SZ[i.img][1]*f;let B=1e9,q;for(const[A,C]of[[a,c],[c,a]])for(let y=y0;y<=y0+h-C;y+=5)for(let x=x0;x<=x0+w-A;x+=5){let s=0;for(const r of R){const ox=Math.min(x+A,r[0]+r[2])-Math.max(x,r[0]),oy=Math.min(y+C,r[1]+r[3])-Math.max(y,r[1]);if(ox>0&&oy>0)s+=ox*oy}if(s<B-1){B=s;q=[x,y,A,C]}}if(B>a*c*.22){v=true;break}R.push(q)}TGT[b]={k,v};return v},
 PB=b=>TR.near||tight(b)?npack(b):PB0(b);
function pos(id){const i=item(id);if(TR.near||tight(i.bag))return npack(i.bag).p[id]||[60,100,0];const p=fxP(i);if(p)return p;return S.pos[id+i.bag]||=place(i)}
function place(i){const[W,H,X,Y,w,h]=DIM[i.bag],f=PB(i.bag).f,a=SZ[i.img][0]*f,b=SZ[i.img][1]*f,R=all().filter(o=>o.id!=i.id&&o.bag==i.bag&&(fxP(o)||S.pos[o.id+o.bag])).map(o=>{const[x,y,r]=pos(o.id),z=SZ[o.img];return[x,y,(r?z[1]:z[0])*f,(r?z[0]:z[1])*f]});let B=1e9,q=[X,Y,0];
 for(const t of[0,1]){const c=t?b:a,d=t?a:b;for(let y=Y;y<=Y+h-d;y+=5)for(let x=X;x<=X+w-c;x+=5){let s=0;for(const r of R){const ox=Math.min(x+c,r[0]+r[2])-Math.max(x,r[0]),oy=Math.min(y+d,r[1]+r[3])-Math.max(y,r[1]);if(ox>0&&oy>0)s+=ox*oy}if(s<B-1){B=s;q=[x,y,t]}}}return q}
/* ===== 声音和震动 ===== */
let AC;const ac=()=>{AC??=new(self.AudioContext||webkitAudioContext)();if(AC.state=='suspended')AC.resume();return AC};
const tone=(f,t=.06,v=.05,w=0,k='sine')=>{if(!U.snd)return;try{const a=ac(),o=a.createOscillator(),g=a.createGain(),n=a.currentTime+w;o.type=k;o.frequency.value=f;g.gain.setValueAtTime(0,n);g.gain.linearRampToValueAtTime(v,n+.008);g.gain.exponentialRampToValueAtTime(.0001,n+t);o.connect(g).connect(a.destination);o.start(n);o.stop(n+t+.03)}catch{}};
const noise=(t,f0,f1,v,w=0)=>{if(!U.snd)return;try{const a=ac(),n=a.currentTime+w,L=a.sampleRate*t|0,b=a.createBuffer(1,L,a.sampleRate),d=b.getChannelData(0);for(let i=0;i<L;i++)d[i]=Math.random()*2-1;const s=a.createBufferSource(),q=a.createBiquadFilter(),g=a.createGain();s.buffer=b;q.type='lowpass';q.frequency.setValueAtTime(f0,n);q.frequency.exponentialRampToValueAtTime(f1,n+t*.7);g.gain.setValueAtTime(.0001,n);g.gain.linearRampToValueAtTime(v,n+t*.55);g.gain.linearRampToValueAtTime(.0001,n+t);s.connect(q).connect(g).connect(a.destination);s.start(n)}catch{}};
/* 安卓用震动接口；苹果手机没有，借系统开关自带的轻震 */
const TAP=$('#tap'),buzz=p=>{try{if(navigator.vibrate)navigator.vibrate(p);else if(!still())TAP.click()}catch{}};
const PENTA=[523,587,659,784,880,1047,1175,1319,1568];
const snd={put:(k=0)=>{tone(170,.09,.16,0,'triangle');tone(PENTA[Math.min(k,8)],.09,.045,.05);buzz(10)},lit:k=>tone(PENTA[Math.min(k,8)]*2,.12,.028),ok:()=>{tone(1180,.1,.06);tone(1570,.14,.05,.09)},bad:()=>{tone(210,.16,.05,0,'square');tone(180,.22,.05,.2,'square');buzz([30,60,30])},tick:i=>{tone(620+i*130,.09,.06);buzz(12)},soft:()=>{tone(740,.05,.035);buzz(8)},chime:()=>[659,784,988,784].forEach((f,i)=>tone(f,.8,.07,i*.26)),stamp:()=>{tone(95,.2,.3,0,'triangle');tone(1570,.3,.05,.16);buzz(24)},lock:()=>{tone(130,.12,.24,0,'triangle');tone(900,.04,.07,.05,'square');buzz([14,40,22])},up:()=>[523,659,784,1047].forEach((f,i)=>tone(f,.22,.055,i*.08))};
/* ===== 提示条、飞行 ===== */
let tt;const toast=(s,t=2200)=>{const e=$('.toast');e.textContent=s;e.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>e.classList.remove('on'),t)};
/* 手机外框可能被整体缩放，先换算成外框里的坐标 */
const loc=r=>{const p=P.getBoundingClientRect(),Z=p.width/P.offsetWidth||1;return{left:(r.left-p.left)/Z-P.clientLeft,top:(r.top-p.top)/Z-P.clientTop,width:r.width/Z,height:r.height/Z}};
function fly(img,a,b,rot,end){if(still()||!a||!b)return end();[a,b]=[loc(a),loc(b)];const g=new Image;g.src=src(img);g.className='fly';g.style.cssText=`left:${a.left}px;top:${a.top}px;width:${a.width}px;height:${a.height}px`;P.append(g);const dx=b.left+b.width/2-a.left-a.width/2,dy=b.top+b.height/2-a.top-a.height/2,s=rot?b.height/a.width:b.width/a.width;
 g.animate([{transform:'none'},{transform:`translate(${dx*.45}px,${dy*.72-30}px) scale(${(1+s)/2*1.18}) rotate(${rot?-45:-8}deg)`,offset:.55,easing:'ease-in'},{transform:`translate(${dx}px,${dy}px) scale(${s}) rotate(${rot?-90:0}deg)`}],{duration:290,easing:'ease-out'}).onfinish=()=>{g.remove();end()}}
/* 一粒光从箱子飞上飞机，点亮对应的那扇窗 */
function spark(a,el,end){if(still()||!a||!el||APP.scrollTop>70)return end();const A=loc(a),B=loc(el.getBoundingClientRect()),d=document.createElement('i');d.className='sprk';P.append(d);const x0=A.left+A.width/2,y0=A.top+A.height/2,x1=B.left+B.width/2,y1=B.top+B.height/2,K=[];for(let k=0;k<=10;k++){const t=k/10,e=t*t*(3-2*t),cx=(x0+x1)/2+(x1>x0?-40:40),cy=Math.min(y0,y1)+(Math.abs(y0-y1))*.3;K.push({transform:`translate(${(1-e)*(1-e)*x0+2*(1-e)*e*cx+e*e*x1}px,${(1-e)*(1-e)*y0+2*(1-e)*e*cy+e*e*y1}px) scale(${1.25-.55*e})`})}d.animate(K,{duration:360}).onfinish=()=>{d.remove();end()}}
/* 彩带：用在小成就上 */
function pops(x,y,n=22,sp=1){if(still())return;const c=['#0065F5','#03C8FF','#FFD24A','#FF8A3C','#fff','#7BE4FF'];for(let k=0;k<n;k++){const e=document.createElement('i');e.className='pop'+(k%3?'':' o');e.style.cssText=`left:${x}px;top:${y}px;background:${c[k%6]}`;P.append(e);const a=Math.random()*6.283,v=(46+Math.random()*78)*sp,dx=Math.cos(a)*v,dy=Math.sin(a)*v-34*sp;e.animate([{transform:'translate(-50%,-50%) scale(.3)',opacity:1},{transform:`translate(${dx*.8}px,${dy*.8}px) rotate(${a*120}deg) scale(1)`,opacity:1,offset:.45,easing:'ease-in'},{transform:`translate(${dx}px,${dy+92}px) rotate(${a*300}deg) scale(.7)`,opacity:0}],{duration:760+Math.random()*420,easing:'cubic-bezier(.1,.8,.4,1)'}).onfinish=()=>e.remove()}}
/* ===== 浮层：可以叠着开，底部弹出的能往下拖着关 ===== */
const OV=[],XB='<button class="x" data-act="close" aria-label="关闭">'+ic(I.x)+'</button>';
function ov(h,c='sheet',o={}){voStop(1);vsStop();undoX();$('.toast').classList.remove('on');const d=document.createElement('div');d.className='ov '+c;d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');if(o.label)d.setAttribute('aria-label',o.label);d.tabIndex=-1;d.innerHTML=c=='sheet'?`<div class="sh"><i class="grab"></i>${h}</div>`:h;P.append(d);OV.push({d,back:document.activeElement,end:o.end});inert();d.focus({preventScroll:true});if(c=='sheet')drag(d);return d}
const inert=()=>{$$('.view,.dock',P).forEach(e=>e.inert=OV.length>0);OV.forEach((o,k)=>o.d.inert=k<OV.length-1)};
function pop(fast){const o=OV.pop();if(!o)return;vsStop();o.end?.();inert();o.back?.focus?.({preventScroll:true});const s=$('.sh',o.d);if(fast||still()||!s)o.d.remove();else{o.d.style.pointerEvents='none';o.d.animate([{backgroundColor:getComputedStyle(o.d).backgroundColor},{backgroundColor:'rgba(4,20,52,0)'}],{duration:200,fill:'forwards'});s.animate([{transform:s.style.transform||'none'},{transform:'translateY(105%)'}],{duration:210,easing:'cubic-bezier(.4,0,1,.8)',fill:'forwards'}).onfinish=()=>o.d.remove()}}
const popAll=()=>{while(OV.length)pop(true)};
function drag(d){const s=$('.sh',d);let y0,y=0,t0;const up=()=>{if(y0==null)return;const v=y/(performance.now()-t0);y0=null;s.style.transition='';if(y>110||v>.55&&y>30){pop();return}s.style.transform='';y=0};
 s.addEventListener('pointerdown',e=>{if(e.target.closest('input,button,a,.whl,[data-act]')||s.scrollTop>2&&!e.target.closest('.grab,h2,.lh'))return;y0=e.clientY;t0=performance.now();y=0});
 s.addEventListener('pointermove',e=>{if(y0==null)return;y=Math.max(0,e.clientY-y0);if(y>6){s.style.transition='none';s.style.transform=`translateY(${y}px)`;try{s.setPointerCapture(e.pointerId)}catch{}}});s.addEventListener('pointerup',up);s.addEventListener('pointercancel',up)}
