
/* ===== 语音播报：每个环节都说三段——已经有什么、还差什么、还有什么要留意 ===== */
/* 声音是提前录好的短句，合在一个 voice-*.mp3 里，哪句在哪儿写在 03a-voice.js。播的时候照着清单现拼，所以微信里、断网时都能出声。
   自己打的名字没有录音，用手机自带的语音念；手机没有，就报件数，名字写在字幕上。加了新物品、新说法，要用 source/tools/voice.py 补录 */
const vk=s=>String(s).replace(/\s/g,''),VMAX=10;
/* 手机自带的中文语音。只用装在手机里的，不把名字发到网上去念 */
const zhV=()=>{try{return speechSynthesis.getVoices().find(v=>/^(zh|cmn)([-_]?(CN|Hans.*))?$/i.test(v.lang)&&v.localService!==false)}catch{}};try{speechSynthesis.getVoices()}catch{}
/* 一个词：k 哪句录音，p 后面的标点（决定停多久），t 字幕，r 念到它时画面上亮哪里（i 物品，d 要办的，s 四个地方） */
const vt=(k,p='',t=k,r='')=>({k,p,t,r}),vn=(n,u,p='')=>vt(u=='样'&&n>40&&n<50?'四十多样':n+u,p,` ${n} ${u}`);
/* 一串名字，顿号隔开，没有录音的放在最后 */
const vL=(a,p='。')=>{const A=a.filter(x=>has(VC,x.k)),B=a.filter(x=>!A.includes(x)),o=A.map(x=>vt(x.k,'、',x.t,x.r));
 if(B.length)zhV()?o.push(...B.map(x=>({...vt('','、',x.t,x.r),say:1}))):o.push(vt('自己加的'),{...vn(B.length,B[0].u),t:` ${B.length} ${B[0].u}（${B.map(x=>x.t).join('、')}）`,r:B.map(x=>x.r).join(' ')});
 if(o.length)o.at(-1).p=p;return o};
const vI=a=>a.map(i=>({k:vk(i.s||i.n),t:i.s||i.n,r:'i'+i.id,u:'样'})),vD=a=>a.map(d=>({k:vk(d[3]),t:d[3],r:'d'+d[0],u:'件'})),vB=a=>['case','pack','body'].flatMap(b=>a.filter(i=>i.bag==b)),vM=(a,m)=>vB(a.filter(i=>!!i.must==m));
const undo=()=>TODO.filter(x=>!S.todo[x[0]]);
/* 这一步要说的三段。full 是点了「已放」那一段，不管多少都一样一样念；平时超过 10 样，只念必带的 */
/* 短途的说法不一样，换成另一套录音。自己写的地方没有录音，由手机念 */
const VNR={行李前一晚再装:'东西前一晚再装',退房前请看四个地方:'走之前请看四个地方',行李正在登箱:'正在装包',最后召集:'最后看一遍',拉上箱子:'拉上背包',过一遍安检:'清点一遍'},voN=T=>T.map(x=>{const m=x.k.match(/^前往(.+)的旅客$/),y=x.k.endsWith('有')&&SPOT.some(s=>s[0]+'有'==x.k)&&x.k.slice(0,-1),k=VNR[x.k]||(m?TR.near&&'去'+m[1]:y);return k?{...x,k:vk(k),t:k}:x}),
 /* 几点几分，往早里取到 5 分钟；几度 */vH=(h,p='。')=>{const q=Math.floor(h*12+1e-6),H=(q/12|0)%24,m=q%12*5;return[vt(H+'点',m?'':p,' '+nt(hm(H+m/60))),...(m?[vt(m+'分',p,'')]:[])]},vDg=(n,p)=>[vt((n<0?'零下':'')+Math.abs(n)+'度',p,' '+dgr(n))];
/* 开头叫一声「前往某地的旅客」。没录过的城市由手机念；手机也不会念，就只说「请注意」 */
const voHi=()=>{const k=`前往${CT().n}的旅客`;return has(VC,vk(k))||zhV()?[vt(k,'，')]:[]};
function voT(full){const R=voT0(full);if(isDay(TR))return R.map(x=>({...x,t:voN(x.t)}));if(!TR.near)return R;const P=planOf(TR),w=wx(TR.to,TR.a),f=nfit(),M=R[2].t.filter(x=>!/^(没有别的了|最晚出门时间|\d+点|\d+分)$/.test(x.k));
 if(S.k=='door')M.unshift(...(P.turn?[vt('最晚出门时间','，'),...vH(P.late,'，'),vt('最晚往回走','，'),...vH(P.turn)]:[vt('出门时间','，'),...vH(hh(TR.f))]));
 if(S.k!='back'&&w.live){if(f.v>=0&&f.v<2&&f.say.length)M.unshift(vt(f.v?'这天凑合能去':'这天别去','，'),...f.say.slice(0,2).map((k,i,a)=>vt(k,i==a.length-1?'。':'，')));if(S.k=='night')M.push(vt('那天最低'),...vDg(w.lo,'，'),vt('最高'),...vDg(w.hi,'。'))}if(S.k=='night')M.push(vt('天黑时间','，'),...vH(P.ss));if(!M.length)M.push(vt('没有别的了','。'));R[2].t=M;return R.map(x=>({...x,t:voN(x.t)}))}
function voT0(full){const k=S.k,A=all(),I=[],O=[],M=[],hi=TR.near?[vt(`前往${CT().n}的旅客`,'，')]:voHi(),done=A.filter(i=>on(i.id)),left=A.filter(i=>!on(i.id)&&(k=='door'||i.t=='night'));let n=done.length,m=left.length;
 if(k=='prep'){const u=undo(),d=TODO.filter(x=>S.todo[x[0]]);n=d.length;m=u.length;
  I.push(...hi,vt('提前要办的事','，'),vn(TODO.length,'件','。'),...(!n?[vt('还没开始办','。')]:m?[vt('已经办好'),vn(n,'件','：'),...vL(vD(d))]:[vt('都办好了','：'),...vL(vD(d))]));
  O.push(...(m?[vt('还差'),vn(m,'件','：'),...vL(vD(u))]:[vt('没有要办的了','。')]));
  if(SIM||NOW0<STG.night.ds)M.push(vt('行李前一晚再装','，'),vt('不用急','。'));
  if(WEB&&!TR.cal&&rems().length)M.push(vt('提醒还没写进手机日历','，'),vt('写进去才会响','。'))}
 else if(k=='back'){const s=SPOT.map((x,j)=>[x,j]),d=s.filter(x=>S.spot[x[1]]),u=s.filter(x=>!S.spot[x[1]]),pk=A.filter(i=>i.bag=='body');n=d.length;m=u.length;
  I.push(vt('退房前请看四个地方','。'),...(!n?[vt('还没开始看','。')]:m?[vt('已经看过'),vn(n,'处','：'),...vL(d.map(([x,j])=>({k:x[0],t:x[0],r:'s'+j,u:'处'})))]:[vt('四处都看过了','。')]));
  if(m){O.push(vt('还差'),vn(m,'处','。'));for(const[x,j]of u)O.push(...(x[1].length?[vt(x[0]+'有','：',x[0]+'有','s'+j),...vL(vI(x[1].map(item))).map(v=>({...v,r:'s'+j}))]:[vt(x[0],'。',x[0],'s'+j)]))}else O.push(vt('没有落下的','。'));
  if(pk.length)M.push(vt('口袋里再摸一遍','：'),...vL(vI(pk)).map(v=>({...v,r:''})));if(!m)M.push(vt('回家吧','。'))}
 else{const nt1=k=='night',mi=vM(done,true),ri=vM(done,false),mo1=vM(left,true),ro=vM(left,false);
  I.push(...hi,vt(nt1?'行李正在登箱':'最后召集','。'));
  if(!n)I.push(vt(nt1?'一样都还没放':'一样都还没装','。'));
  else if(n==A.length)I.push(vn(n,'样','，'),vt('都带齐了',full?'：':'。'),...(full?vL(vI([...mi,...ri])):[]));
  else if(full||n<=VMAX)I.push(vt(nt1?'已经放好':'已经带上'),vn(n,'样','：'),...vL(vI([...mi,...ri])));
  else I.push(vt(nt1?'已经放好':'已经带上'),vn(n,'样','。'),...(mi.length?[vt('必带的'),vn(mi.length,'样','：'),...vL(vI(mi)),vt('推荐的'),vn(ri.length,'样','，'),vt('也都在','。')]:[]));
  if(!m)O.push(...(!nt1?[vt('没有落下的','。')]:[vt('能提前装的都装好了','。'),...(S.lid||n==A.length?[]:[vt('拉上箱子','，'),vt('早点休息','。')])]));
  else if(mo1.length&&ro.length)O.push(vt('还差'),vn(m,'样','。'),vt('必带的'),vn(mo1.length,'样','：'),...vL(vI(mo1)),vt('推荐的'),vn(ro.length,'样','：'),...vL(vI(ro)));
  else O.push(vt('还差'),vn(m,'样','，'),vt(mo1.length?'都是必带的':'都是推荐的','：'),...vL(vI(left.length==mo1.length?mo1:ro)));
  const late=nt1?vB(A.filter(i=>!on(i.id)&&i.t=='door')):[],u=undo(),w=S.umb==1?[{id:'',...CAT.umbrella}]:AL();
  if(late.length)M.push(vt('还有'),vn(late.length,'样','，'),vt(MW()+'再装','：'),...vL(vI(late)));
  if(w.length)M.push(vt('天气有变','，'),vt('还要多带'),vn(w.length,'样','：'),...vL(vI(w)).map(v=>({...v,r:''})));
  if(done.some(bad))M.push(vt('充电宝不能托运','，'),vt('要放进随身包','。'));
  if(u.length)M.push(vt('要办的还差'),vn(u.length,'件','：'),...vL(vD(u)));
  if(!nt1){/* 几点前得出门，往早里取到 5 分钟 */const l=leaveAt(TR),D=dd(TR.a,Math.floor(l/24+1e-6)),h=(l%24+24)%24,q=Math.floor(h*12+1e-6),H=q/12|0,mm=q%12*5;
   if(SIM||NOW0<D||NOW0==D&&nowH()<h)M.push(vt('最晚出门时间','，'),vt(H+'点',mm?'':'。',nt(hm(H+mm/60))),...(mm?[vt(mm+'分','。','')]:[]));else if(NOW0<TR.a||NOW0==TR.a&&nowH()<hh(TR.f))M.push(vt('该出门了','。'));
   M.push(...(S.pass?[vt('路上慢点','。')]:[vt('走之前'),vt('过一遍安检','。')]))}}
 if(!M.length)M.push(vt('没有别的了','。'));
 return[{l:{prep:'已办',night:'已放',door:'已带',back:'已看'}[k],n,t:I},{l:'还差',n:m,t:O},{l:'还有',t:M}]}
/* 「到点叫你」里试听的那几句 */
const voRN=k=>{const c=vt('去'+vk(CT().n),'，','去'+CT().n),u=undo(),d=all().filter(i=>i.t=='door'),e=d.filter(i=>i.bag!='body');return({prep:()=>[vt(wk(TR.a)),c,...(u.length?[...vL(vD(u.slice(0,2)),'，'),vt('还没办','。')]:[vt('要办的都办好了','。')])],night:()=>[vt('明天'),c,vt('先把包装好','。'),...(e.length?vL(vI(e.slice(0,2)),'，'):[vt('最后几样','，')]),vt(STG.door.mw+'再拿','。')],door:()=>[...vL(vI(d.slice(0,3)),'，'),vt('拿上就能出门','。')],turn:()=>[vt('该往回走了','。'),vt('没到山顶也往回走','，'),vt('天黑前要下到山脚','。')],back:()=>[vt('走之前请看四个地方','。'),...vL(SPOT.map(s=>({k:s[0],t:s[0],r:'',u:'处'})))],home:()=>[vt('到家了','，'),vt('报个平安','。'),vt('还有人在等你消息','。')]}[k]||(()=>[{k:'',p:'。',t:STG[k].n,r:''}]))().map(x=>({...x,r:''}))},voR=k=>{if(TR.near)return voRN(k);const t=undo(),d=all().filter(i=>i.t=='door'),hi=[...voHi(),vt('请注意','，')],c=(a,x)=>d.filter(i=>a.includes(i.id)).slice(0,x).map(i=>{const s={charger:'充电器',brush:'牙刷'}[i.id]||i.s;return{k:vk(s),t:s,r:'',u:'样'}});return{
 prep:()=>t.length?[...hi,...vL(vD(t.slice(0,2)),'，'),vt('还没办','，'),vt('今天办还来得及','。')]:[...hi,vt('要办的都办好了','，'),vt('今晚早点休息','。')],
 night:()=>{const x=c(['brush','charger'],2);return isDay(TR)?[...hi,vt('先把包装好','。'),...(x.length?vL(x,'，'):[vt('最后几样','，')]),vt(STG.door.mw+'再拿','。')]:[...hi,vt('行李现在开始登箱','。'),...(x.length?vL(x,'，'):[vt('留到最后的','，')]),vt(STG.door.mw+'再来','。')]},
 door:()=>{const x=c(['phone','charger','brush','keys','idcard'],3);return isDay(TR)?[...(x.length?vL(x,'，'):[vt('最后几样','，')]),vt('拿上就能出门','。')]:[vt('最后召集','，'),vt('最后召集','。'),...(x.length?vL(x,'，'):[vt('最后几样','，')]),vt('请马上登箱','。')]},
 /* 该动身了 */ret:()=>[...hi,vt('该出门了','。'),vt('口袋里再摸一遍','。')],
 back:()=>isDay(TR)?[vt('走之前请看四个地方','。'),...vL(SPOT.map(s=>({k:s[0],t:s[0],r:'',u:'处'}))),vt('充电器最爱留在墙上','。')]:[vt('退房前请看四个地方','。'),...vL(['插座','浴室','衣柜','保险柜'].map(k=>({k,t:k,r:''}))),vt('充电器最爱留在墙上','。')]}[k]().map(x=>({...x,r:''}))};
/* ===== 把一句句录音拼成一条声音 ===== */
let VCX;const VBUF=[],VPCM=new Map,/* 0 是人人都用的那一份，1 是短途才用的 */vFile=(n=0)=>VBUF[n]||=(async()=>{try{return await(await Promise.race([fetch(n?VFN:VF).then(r=>{if(!r.ok)throw Error(r.status);return r}),wait(12e3).then(()=>{throw Error('slow')})])).arrayBuffer()}catch(e){VBUF[n]=0;throw e}})(),vNeed=T=>[...new Set(T.filter(t=>has(VC,t.k)).map(t=>VC[t.k][3]||0))];
const vDec=b=>new Promise((y,n)=>{if(!VCX){const O=self.OfflineAudioContext||self.webkitOfflineAudioContext;for(const r of[16000,22050,44100])try{VCX=new O(1,1,r);break}catch{}VCX||=ac()}VCX.decodeAudioData(b,y,n)?.catch?.(n)});
/* 各家浏览器解出来的开头空白长短不一，按声音最集中的那一段来取 */
async function vGet(k){let x=VPCM.get(k);if(x)return x;const[o,l,ms,n0]=VC[k],a=await vDec((await vFile(n0||0)).slice(o,o+l)),d=a.getChannelData(0),R=a.sampleRate,n=Math.min(d.length,Math.round(ms*R/1000));let e=0,s=0,z=0;for(let i=0;i<n;i++)e+=d[i]*d[i];let m=e;for(let i=1;i+n<=d.length;i++){e+=d[i+n-1]**2-d[i-1]**2;if(e>m*1.0002){m=e;s=z=i}else if(e>=m*.9998&&z==i-1)z=i}
 const p=(s+z)>>1;x={p:d.slice(p,p+n),R};VPCM.set(k,x);return x}
const VG={'':.06,'、':.12,'，':.17,'：':.24,'。':.36};
async function vMix(T,ding){const L=T.filter(t=>has(VC,t.k)),X=new Map;await Promise.all([...new Set(L.map(t=>t.k))].map(async k=>X.set(k,await vGet(k))));const R=[...X.values()][0].R;let n=(ding?.66:.04)*R|0;const at=T.map(t=>{const s=n,x=X.get(t.k);n+=(x?x.p.length:0)+(VG[t.p]??.1)*R|0;return[s,s+(x?x.p.length:0)]}),o=new Float32Array(n+(R*.05|0));
 /* 开头的叮咚 */if(ding)[[0,659.3],[.19,987.8]].forEach(([w,f])=>{const s=w*R|0;for(let i=0;i<R*.6;i++)o[s+i]+=.12*Math.min(1,i/R/.005)*Math.exp(-i/R*7.5)*(Math.sin(6.28318*f*i/R)+.22*Math.sin(12.56637*f*i/R))});
 T.forEach((t,j)=>{const x=X.get(t.k);if(x)for(let i=0,s=at[j][0];i<x.p.length;i++)o[s+i]+=x.p[i]});
 const f=R/30|0,env=Float32Array.from({length:Math.ceil(o.length/f)},(_,i)=>{let e=0;for(let j=i*f;j<(i+1)*f&&j<o.length;j++)e+=o[j]*o[j];return Math.min(1,Math.sqrt(e/f)*5.5)});
 return{o,R,env,at:at.map(a=>a[0]/R),len:o.length/R}}
const vWav=(p,R)=>{const v=new DataView(new ArrayBuffer(44+p.length*2)),w=(o,s)=>[...s].forEach((c,i)=>v.setUint8(o+i,c.charCodeAt()));w(0,'RIFF');v.setUint32(4,36+p.length*2,true);w(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,R,true);v.setUint32(28,R*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,p.length*2,true);for(let i=0;i<p.length;i++)v.setInt16(44+i*2,clamp(p[i],-1,1)*32767,true);return new Blob([v],{type:'audio/wav'})};
/* 用 <audio> 放：iPhone 拨到静音也听得见，微信里也行。手指点下去的那一刻先放一段空白，浏览器才准后面出声 */
let VA;const vUn=()=>{if(!VA){VA=new Audio;VA.setAttribute('playsinline','')}if(!VA.ok)try{VA.src=URL.createObjectURL(vWav(new Float32Array(160),16000));VA.play()?.then(()=>VA.ok=1,()=>{})}catch{}};
/* 念一串词。on(i) 念到第几个，lv(x) 嘴张多大，end(念完没有, 错在哪) */
function vRun(T,{ding,on=()=>{},lv=()=>{},note,end}={}){let dead=0,raf=0,url='',told=0;const sorry=()=>told++||note?.(),H={stop(){if(dead)return;dead=1;cancelAnimationFrame(raf);try{VA?.pause()}catch{}try{speechSynthesis.cancel()}catch{}H.src?.stop();if(url)URL.revokeObjectURL(url)}},
 /* 照着时间往前走，走到哪个词就报哪个词。2 秒没动静当作放不出来 */
 walk=(at,len,clock,over,env)=>new Promise((y,n)=>{let i=-1,lt=-1,w=performance.now();const g=()=>{if(dead)return y();const t=clock();while(i+1<at.length&&at[i+1]<=t+.03)on(at.b+ ++i);lv(env?env[t*30|0]||0:.25+.35*Math.abs(Math.sin(t*11)));if(over?.()||t>=len-.01){lv(0);return y()}if(t!=lt){lt=t;w=performance.now()}else if(performance.now()-w>2000)return n(Error('stall'));raf=requestAnimationFrame(g)};g()}),
 est=g=>{let t=.1;const at=g.map(x=>{const s=t;t+=[...x.t.replace(/[\s（）]/g,'')].length*.21+(VG[x.p]??.1);return s});at.b=g.b;return[at,t]},
 clip=async g=>{let m;try{m=await vMix(g,ding&&!g.b)}catch{if(dead)return;/* 录音解不开，和没下好一样处理 */sorry();return tts(g)}if(dead)return;m.at.b=g.b;H.pcm=m;
  try{const a=VA||(vUn(),VA);if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(vWav(m.o,m.R));a.src=url;await a.play();a.ok=1;await walk(m.at,m.len,()=>a.currentTime,()=>a.ended,m.env)}
  catch(e){if(dead)return;if(e.name=='NotAllowedError')throw e;/* 这个浏览器放不了，换另一套接口 */try{VA.pause()}catch{}const c=ac(),b=c.createBuffer(1,m.o.length,m.R),s=c.createBufferSource();b.getChannelData(0).set(m.o);s.buffer=b;s.connect(c.destination);s.start();H.src=s;const t0=c.currentTime;await walk(m.at,m.len,()=>c.currentTime-t0,0,m.env).catch(()=>mute(g))}},
 mute=g=>{const[at,len]=est(g),t0=performance.now();return walk(at,len,()=>(performance.now()-t0)/1000)},
 tts=async g=>{const v=zhV();if(!v)return mute(g);const u=new SpeechSynthesisUtterance(g.map(x=>x.t+x.p).join(''));u.lang='zh-CN';u.voice=v;let ok=0;u.onend=u.onerror=()=>ok=1;speechSynthesis.speak(u);const[at,len]=est(g),t0=performance.now();await walk(at,len*2.2+2,()=>(performance.now()-t0)/1000,()=>ok)};
 /* 连着的录音拼成一条；中间夹着没录音的，分开念 */
 const G=[];T.forEach((t,i)=>{const c=has(VC,t.k);if(!G.length||G.at(-1).c!=c||!c){const g=[];g.c=c;g.b=i;G.push(g)}G.at(-1).push(t)});
 (async()=>{try{if(G.some(g=>g.c))try{await Promise.all(vNeed(T).map(n=>vFile(n)))}catch{/* 声音没取到：手机会念就让它念，不会念就只走字幕 */sorry();for(const g of G)g.c=0}for(const g of G){if(dead)return;await(g.c?clip(g):tts(g))}if(!dead){H.stop();end?.(1)}}catch(e){if(!dead){H.stop();end?.(0,e.name=='NotAllowedError'?'tap':'bad')}}})();return H}
/* 不带画面，只出声：试听提醒、装一样报一样 */
let VS;const vsStop=()=>{VS?.stop();VS=null},vSay=(T,o={})=>{vsStop();vUn();VS=vRun(T,{...o,end:(ok,e)=>{VS=null;o.end?.(ok,e)}})};
/* ===== 播报的画面：底部卡片换成拿喇叭的小箱子和字幕，念到哪样，箱子里哪样就亮 ===== */
let VO=null,vaT;
const VTX=T=>T.map((t,i)=>`<i${t.t.length>10?' data-w':''}>${esc(!i||T[i-1].p?t.t.trimStart():t.t)}</i>${t.p}`).join('');
/* 站着喊话的箱子 */
function voDraw(cv,x,t){const w=cv.clientWidth,h=cv.clientHeight,K=Math.min(3,devicePixelRatio||1);if(!w)return;if(cv.width!=Math.round(w*K)){cv.width=Math.round(w*K);cv.height=Math.round(h*K)}const c=cv.getContext('2d'),s=h/262,zz=S.k=='night'&&S.lid,q=still()?0:1;c.setTransform(K,0,0,K,0,0);c.clearRect(0,0,w,h);
 const sm=w<100,X=w*(sm?.37:.4),Y=h-5,b=q*x*.028;mascot(c,{x:X,y:Y,s,sx:1+b*.6,sy:1-b,r:q*Math.sin(t*2.2)*.018,h:.12,open:q?x>.06?.18+x*.82:0:x>.06?.45:0,mouth:.6,look:.55,cap:zz?1:0,cs:.72,lid:zz?.22:0,al:[1.6,-2],ar:[.35,-2.2],tag:TR.near?'':tagC(TR.to),sh:.5});
 c.save();c.translate(X,Y);c.scale(s,s);c.translate(26,-108);c.rotate(-.16+q*Math.sin(t*9)*x*.03);c.lineJoin='round';
 const g=c.createLinearGradient(0,-30,0,30);g.addColorStop(0,'#FFE27A');g.addColorStop(1,'#FFB01F');c.fillStyle=g;c.beginPath();c.moveTo(8,-9);c.lineTo(62,-31);c.quadraticCurveTo(70,0,62,31);c.lineTo(8,9);c.quadraticCurveTo(2,0,8,-9);c.fill();c.fillStyle='#8A4B00';c.beginPath();c.ellipse(63,0,7,30.500,0,0,7);c.fill();c.fillStyle='#FFF3CF';c.beginPath();c.ellipse(63,0,3,12,0,0,7);c.fill();rr(c,-1,-10,13,20,5);c.fillStyle='#0E2148';c.fill();rr(c,24,8,11,22,5);c.fillStyle='#E98A00';c.fill();c.fillStyle='#1450C4';c.strokeStyle='rgba(190,220,255,.9)';c.lineWidth=2.500;c.beginPath();c.arc(29,25,10,0,7);c.fill();c.stroke();
 c.strokeStyle='#7BE4FF';c.lineWidth=5.500;c.lineCap='round';for(let k=0;k<(sm?2:3);k++){c.globalAlpha=clamp(x*1.500-k*.3,0,1);c.beginPath();c.arc(56,0,(sm?20+k*11:26+k*13)+q*x*3,-.5,.5);c.stroke()}c.restore()}
/* 念到的那一样要是被底部卡片挡住，就往上挪一点。用户自己在滑，不跟他抢 */
const voSee=e=>{if(!VO||VO.free)return;const r=loc(e.getBoundingClientRect()),b=loc($('#belt').getBoundingClientRect()).top,t=r.top+APP.scrollTop,z=t+r.height+12-b,y0=VO.y||0,y=Math.max(0,z>y0?z:t-74<y0?t-74:y0);if(Math.abs(y-y0)>1){VO.y=y;APP.scrollTo({top:y,behavior:still()?'auto':'smooth'})}},
 voTop=()=>{if(VO?.y&&!VO.free)APP.scrollTo({top:0,behavior:still()?'auto':'smooth'})};['touchmove','wheel'].forEach(n=>APP.addEventListener(n,()=>{if(VO)VO.free=1},{passive:true}));
/* 念到的那一样亮起来。它在别的包里，就先翻到那个包；箱子合着睡觉，就不掀开 */
function voMark(r){$$('.sayn',P).forEach(e=>e.classList.remove('sayn'));if(!r)return;for(const x of r.split(' ')){const y=x[0],id=x.slice(1);let e;
 if(y=='s')e=$(`#mon .spots [data-v="${id}"]`);else{const b=y=='d'?'todo':raw(id)&&item(id).bag;if(!b||S.k=='back'||b=='case'&&S.lid)continue;if(S.tab!=b){S.tab=b;rMon()}e=$(`#mon .box [data-id="${CSS.escape(id)}"]`);const L=e?.closest('.todo');if(L)L.scrollTop=e.offsetTop-L.clientHeight/2+e.offsetHeight/2}
 if(e){e.classList.add('sayn');voSee(e)}}}
const voTxt=()=>{const e=$('#belt .vot p');if(!e)return;e.innerHTML=VTX(VO.P[VO.i].t);e.style.transform='';$$('#belt .voh [role=tab]').forEach((b,j)=>{b.setAttribute('aria-selected',j==VO.i);b.classList.toggle('did',j<VO.i)})};
function voCard(){const el=$('#belt'),L=S.k=='prep'?'接着办':S.k=='back'?'接着看':'接着装',ok=!VO.P[1].n;el.className='belt vb';el.setAttribute('aria-live','off');
 el.innerHTML=`<div class="vo"><canvas class="vom" aria-hidden="true"></canvas><div class="vor">${VO.st?`<div class="voe">${VO.st=='tap'?'<p>点一下，我来报</p>':`<span>每个环节自动报一遍</span>${swc(U.va,'自动播报','data-act="va"')}`}</div><div class="act"><button class="go" data-act="${VO.st=='tap'?'vo':'vox'}">${VO.st=='tap'?'听播报':ok?'好':L}</button><button data-act="${VO.st=='tap'?'vox':'vo'}">${VO.st=='tap'?'不用':'再听一遍'}</button></div>`:`<div class="voh" role="tablist" aria-label="播报的三段">${VO.P.map((s,j)=>`<button role="tab" data-act="vog" data-v="${j}">${s.l}${s.n==null?'':` <b>${s.n}</b>`}</button>`).join('')}<button class="vox" data-act="vox" aria-label="停下">${ic(I.x)}</button></div><div class="vot"><p></p></div>`}</div></div>`;if(!VO.st)voTxt();voDraw($('.vom',el),0,0)}
/* 从第 i 段开始播。auto 是自动播的，播完自己收起来 */
function vo(i=0,full,auto){if(V!='trip'||!TR)return;if(!U.vo){U.vo=true;save()}const tab=VO?VO.tab:S.tab;voStop(1);vsStop();vUn();APP.scrollTop>8&&APP.scrollTo({top:0,behavior:still()?'auto':'smooth'});if(S.k=='prep'&&S.tab!='todo'){S.tab='todo';rMon()}
 const Pt=voT(full),T=Pt.slice(i).flatMap((s,j)=>s.t.map((t,q)=>({...t,s:i+j,q})));VO={P:Pt,i,tab,auto,lv:0,k:S.k};P.classList.add('voc');voCard();rVob();
 const my=VO,t0=performance.now();let at='';setTimeout(()=>VO==my&&!my.go&&!my.st&&toast('正在取声音，马上就好',4000),900);const paint=()=>{if(VO!=my)return;const cv=$('#belt .vom');my.v=mix(my.v||0,my.lv,.45);if(cv&&(!my.st||my.v>.01))voDraw(cv,my.v,(performance.now()-t0)/1000);if(!my.st)requestAnimationFrame(paint)};requestAnimationFrame(paint);
 VO.h=vRun(T,{ding:!i,lv:x=>my.lv=x,on:n=>{if(VO!=my)return;if(!my.go){my.go=1;$('.toast').classList.remove('on')}const t=T[n];if(t.s!=my.i){my.i=t.s;voTxt()}const p=$('#belt .vot p');if(p){const L=$$('i',p);let c=t.q;while(c&&!L[c].textContent)c--;L.forEach((e,j)=>e.className=j<c?'did':j==c?'on':'');/* 念到第三行，字幕往上走一行 */const lh=parseFloat(getComputedStyle(p).lineHeight),y=Math.round(L[c].offsetTop/lh)*lh,mx=p.offsetHeight-p.parentNode.clientHeight;p.style.transform=`translateY(${-clamp(y-lh,0,Math.max(0,mx))}px)`}if(at!=t.r){at=t.r;voMark(t.r)}},
  note:()=>VO==my&&toast(zhV()?'声音没下好，先用手机自带的念':'声音没下好，先看字幕'),
  end:(ok,e)=>{if(VO!=my)return;voMark('');voTop();my.y=0;my.lv=0;if(!ok&&auto)return voStop();if(!ok&&e!='tap')toast('这里放不出声音，先看字幕');my.st=e=='tap'?'tap':'end';if(S.tab!=tab){S.tab=tab;rMon()}rVob();if(auto)return void setTimeout(()=>VO==my&&voStop(),700);voCard()}})}
/* keep：用户自己点了别的，就停在他正看的地方 */
function voStop(keep){clearTimeout(vaT);if(!VO)return;const o=VO;o.h?.stop();if(!keep)voTop();VO=null;P.classList.remove('voc');voMark('');$('#belt').setAttribute('aria-live','polite');rVob();if(V!='trip'||!TR||S.k!=o.k)return;if(!keep&&S.tab!=o.tab){S.tab=o.tab;rMon()}rBelt()}
const VI='<path d="M4 10v4h3.200l5 4V6l-5 4zM16 9.200a4 4 0 0 1 0 5.600M18.500 6.800a7.500 7.500 0 0 1 0 10.400"/>',rVob=()=>{const b=$('#vob'),p=VO&&!VO.st;b.className='vob'+(p?' on':'');b.innerHTML=p?'<u><i></i><i></i><i></i></u>':ic(VI);b.setAttribute('aria-label',p?'停下播报':'念给我听：已经有什么，还差什么')};rVob();
/* 已经存在手机里的先读进来，点了马上就响。没存的，听过播报的人才提前下，不白费流量 */
const voPre=()=>{if(OFF0.has(VF)||!OFOK&&(U.vo||U.va)&&!navigator.connection?.saveData)setTimeout(()=>{if(V=='trip')for(const n of TR?.near?[0,1]:[0])vFile(n).catch(()=>{})},1500)};
/* ===== 自动播报：换到一个环节报一遍，装好一样报一声 ===== */
const voAuto=()=>{if(!U.va||V!='trip')return;vUn();clearTimeout(vaT);vaT=setTimeout(()=>{if(U.va&&V=='trip'&&!OV.length&&!VO&&!$('.fs',P))vo(0,0,1)},460)};
const voStep=f=>{if(!U.va)return;vUn();clearTimeout(vaT);vaT=setTimeout(()=>{if(!VO&&!OV.length&&V=='trip')vSay(f())},300)};
const voPut=i=>S.fin||voStep(()=>{const n1=S.k=='night',n=all().filter(x=>!on(x.id)&&(!n1||x.t=='night')).length;return[...vL(vI([i]),'，'),vt('放好了','。'),...(n?[vt('还差'),vn(n,'样','。')]:[vt(n1?'能提前装的都装好了':'都带齐了','。')])]});
const voDid=d=>voStep(()=>{const n=undo().length;return[...vL(vD([d]),'，'),vt('办好了','。'),...(n?[vt('还差'),vn(n,'件','。')]:[vt('没有要办的了','。')])]});
const voSpot=k=>voStep(()=>{const n=4-Object.keys(S.spot).length;return[vt(SPOT[k][0],'，'),vt('看过了','。'),...(n?[vt('还差'),vn(n,'处','。')]:[vt('四处都看过了','，'),vt('回家吧','。')])]});
document.addEventListener('visibilitychange',()=>{if(document.hidden){voStop(1);vsStop()}});
