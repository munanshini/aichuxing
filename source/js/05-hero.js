/* ===== 天光：同一张实景照片，按当地几点调成白天、黄昏或夜里 ===== */
const SKY=[[0,[4,10,32],[34,54,112]],[4.5,[10,20,54],[58,72,132]],[6,[58,79,148],[242,160,124]],[7.5,[72,132,220],[255,226,184]],[10,[36,112,226],[188,224,255]],[14,[34,108,226],[178,218,255]],[16.5,[52,112,212],[255,222,176]],[18,[74,79,154],[255,149,96]],[19.5,[20,30,76],[124,79,130]],[21,[7,15,42],[46,72,140]],[24,[4,10,32],[34,54,112]]];
const between=(K,h)=>{h=((h%24)+24)%24;const k=K.findIndex(s=>s[0]>h),a=K[k-1],b=K[k],t=(h-a[0])/(b[0]-a[0]);return a.slice(1).map((p,j)=>p.map((v,i)=>Math.round(mix(v,b[j+1][i],t))))};
const skyAt=h=>between(SKY,h),rgb=(c,k=1)=>`rgb(${c.map(v=>Math.round(v*k))})`,sky=h=>skyAt(h).map(c=>rgb(c)),dark=h=>{h=((h%24)+24)%24;return clamp(h<12?(7-h)/1.6:(h-17)/1.8,0,1)};
/* 盖在照片上的颜色，从上到下三段 */
const TIN=[[0,[26,46,112],[82,110,190],[132,158,220]],[5,[30,50,116],[92,114,190],[142,152,210]],[6.4,[104,124,190],[222,160,160],[255,208,170]],[8.2,[190,214,246],[250,246,240],[255,255,255]],[15.6,[176,206,246],[244,248,255],[255,255,255]],[17.2,[116,136,196],[226,170,158],[255,206,152]],[18.6,[62,72,142],[170,112,140],[238,150,120]],[20.2,[28,48,116],[86,114,194],[134,160,222]],[24,[26,46,112],[82,110,190],[132,158,220]]];
/* 每座城市的照片：[文件, 地标在照片里的横、竖位置, 是不是夜景]，依次是白天、黄昏、夜里 */
const BG={shenzhen:[['c/shenzhen',.7,.62]],dubai:[['c/dubai',.47,.6]],barcelona:[['c/barcelona',.46,.42]],singapore:[['p/singapore-1',.72,.42],['c/singapore',.56,.5,1]],tokyo:[['p/tokyo-1',.5,.62],,['c/tokyo',.7,.6,1]],bangkok:[['c/bangkok',.38,.74],['p/bangkok-2',.46,.42]],seoul:[['c/seoul',.5,.5]],london:[['p/london-2',.5,.5],['c/london',.7,.42]],paris:[['c/paris',.64,.5]],newyork:[['c/newyork',.46,.6],['p/newyork-2',.44,.5]],hongkong:[['p/hongkong-1',.5,.55],,['c/hongkong',.46,.42,1]],beijing:[['c/beijing',.36,.52]],shanghai:[['p/shanghai-2',.45,.36],['c/shanghai',.44,.55,1]],chengdu:[['p/chengdu-1',.5,.42],['c/chengdu',.42,.55,1]],harbin:[['c/harbin',.14,.5]],sanya:[['c/sanya',.6,.62],['p/sanya-2',.68,.62]]};
/* 更多城市没有自己的实景：窗外就是云。几座有现成照片的用现成的 */
for(const k of LITE)BG[k]=[['sky',.5,.5]];BG.c4403=BG.shenzhen;BG.c3205=[['n/suzhou',.55,.5]];BG.c4406=[['n/foshan',.56,.45]];BG.c4451=[['n/chaozhou',.5,.42]];BG.c4401=[['n/luhu',.45,.6]];const SKYB=[['sky',.5,.5]];
const shot=(k,h)=>{h=((h%24)+24)%24;const b=BG[k]||SKYB;return(h<6||h>=18.4?b[2]||b[1]||b[0]:h>=16.4||h<7?b[1]||b[0]:b[0])};
/* 网不好时图没下完，隔 0.7、1.4、2.8 秒各再试一次；都不行，下次用到时重新来 */
const RT=n=>700*2**n,IMG={},pic=n=>IMG[n]??=new Promise(r=>{let k=0;const go=async()=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>k<3?setTimeout(go,RT(k++)):(delete IMG[n],r(null));let u=n+'.webp'+(k?'?r='+k:'');/* 原型开在别的网页的框里，直接引用的图画上画布以后导不出来，先取成自己的 */if(PROTO)try{const q=await fetch(u);if(q.ok)u=URL.createObjectURL(await q.blob())}catch{}i.src=u};go()});
const again=i=>{const u=(i.getAttribute?.('src')||'').split('?')[0],n=+(i.dataset?.rt||0);if(i.tagName!='IMG'||n>2||!u.endsWith('.webp'))return;i.dataset.rt=n+1;setTimeout(()=>{if(i.isConnected&&i.getAttribute('src').split('?')[0]==u)i.src=u+'?r='+(n+1)},RT(n))};
document.addEventListener('error',e=>again(e.target),true);$$('img').forEach(i=>i.complete&&!i.naturalWidth&&again(i));
/* 把一张照片铺进一块区域，地标落在 fx、fy 的位置，再盖上那个钟点的颜色 */
function lay(c,im,s,h,x,y,w,H,fx=.5,fy=.62){const k=Math.max(w/im.width,H/im.height)*1.02,a=im.width*k,b=im.height*k,X=clamp(x+w*fx-s[1]*a,x+w-a,x),Y=clamp(y+H*fy-s[2]*b,y+H-b,y),T=between(TIN,h),q=s[3]?.34:1;c.save();c.beginPath();c.rect(x,y,w,H);c.clip();c.drawImage(im,X,Y,a,b);const g=c.createLinearGradient(0,y,0,y+H);T.forEach((v,i)=>g.addColorStop([0,.62,1][i],rgb(v.map(n=>mix(255,n,q)))));c.globalCompositeOperation='multiply';c.fillStyle=g;c.fillRect(x,y,w,H);c.restore()}
/* 左边是出发地，右边是目的地，中间融在一起。首屏和起飞动画都用它 */
async function duoSky(cv,w,H,a,ha,b,hb,K,shade=1){const sa=shot(a,ha),sb=shot(b,hb),[ia,ib]=await Promise.all([pic(sa[0]),pic(sb[0])]);cv.width=w*K;cv.height=H*K;const c=cv.getContext('2d');c.scale(K,K);const g=c.createLinearGradient(0,0,0,H);skyAt(ha).forEach((v,i)=>g.addColorStop(i,rgb(v)));c.fillStyle=g;c.fillRect(0,0,w,H);const W=Math.min(w,H*2.2);if(ia)lay(c,ia,sa,ha,0,0,W*.62,H,.4);
 if(ib){const o=document.createElement('canvas'),x0=W*.36,x1=w-x0;o.width=x1*K;o.height=H*K;const q=o.getContext('2d');q.scale(K,K);lay(q,ib,sb,hb,0,0,x1,H,w>W*1.2?.4:.56);q.globalCompositeOperation='destination-in';const m=q.createLinearGradient(0,0,W*.3,0);m.addColorStop(0,'rgba(0,0,0,0)');m.addColorStop(.5,'rgba(0,0,0,.5)');m.addColorStop(1,'#000');q.fillStyle=m;q.fillRect(0,0,x1,H);c.drawImage(o,x0,0,x1,H)}
 if(shade){const s=c.createLinearGradient(0,0,0,H);s.addColorStop(0,'rgba(6,18,58,.68)');s.addColorStop(.4,'rgba(6,18,58,.5)');s.addColorStop(.64,'rgba(6,18,58,.04)');s.addColorStop(1,'rgba(6,18,58,.16)');c.fillStyle=s;c.fillRect(0,0,w,H)}return cv}
/* ===== 停机坪：上面是两地时间，下面的飞机就是进度条，每装好一样亮一扇窗 ===== */
const duo=()=>S.k=='back'?{a:CT().n,b:hmN(),o:-OFF,ka:TR.to,kb:hmK()}:{a:hmN(),b:CT().n,o:OFF,ka:hmK(),kb:TR.to};
const gap=(n,o)=>o?`${n}${o<0?'慢':'快'} ${Math.abs(o)} 小时`:'没有时差',diff=()=>gap(duo().b,duo().o);
/* 两边此刻：左边钟点、左边日期、右边钟点（可以越过 0 或 24）、右边日期 */
const clk=()=>{const o=duo().o;let a=STG[S.k].h,d=STG[S.k].ds;if(!SIM){a=nowH()+(S.k=='back'?OFF:0);d=dd(NOW0,Math.floor(a/24));a=(a+24)%24}return[a,d,a+o,dd(d,Math.floor((a+o)/24))]};
const T=k=>S.tm[k]||STG[k].at,isB=k=>k=='back'||k=='ret',remAt=k=>dn(NOW0,STG[k].ds)*24+hh(T(k))-(isB(k)?off(TR.to,STG[k].ds):0);
/* 某一条提醒离今天多远：今晚、明早、后天、周几 */
const lab=k=>{if(isB(k)&&!TR.near)return locD()==STG[k].ds?'今天':+STG[k].ds.slice(8)+' 日';if(SIM)return k=='door'?STG.door.nx:'后天';const a=remAt(k),d=Math.floor(a/24),q=a-d*24,s=dd(NOW0,d);return d<=0?q>=18?'今晚':'今天':d==1?q<11?'明早':q>=18?'明晚':'明天':d==2?'后天':d<7?wk(s):sl(s)};
const NX=()=>{const k=SIM?{prep:'night',night:'door',door:'back',back:STG.ret&&'ret'}[S.k]:Object.keys(STG).find(k=>remAt(k)>nowH());return k?[k,lab(k)]:[]};
/* 正看的这趟，那边今天是几号 */const locD=()=>SIM||TR.near?NOW0:dd(NOW0,Math.floor((nowH()+OFF)/24));
/* 这趟离出发还有多久，按真实日期说 */
const flyNow=()=>{const n=dn(NOW0,TR.a),e=dn(locD(),TR.b),w=goW(TR);if(S.k=='back'||n<0||!n&&nowH()>hh(TR.f))return e>1?`${e} 天后返程`:e==1?'明天返程':TR.g?`今天 ${nt(TR.g)} ${w}`:'今天返程';return n>2?`${n} 天后${w}`:`${dayW(NOW0,TR.a)} ${nt(TR.f)} ${w}`};
/* 当晚还要用的那几样，什么时候再装 */
const MW=()=>SIM||NOW0==STG.night.ds?STG.door.mw:'出门前';
/* ===== 头部只说一句话：这个时候最要紧的是什么。返回 [大字, 小字]，大字里的 <u> 是数字 ===== */
const N0=()=>SIM?STG[S.k].ds:NOW0,H0=()=>SIM?STG[S.k].h:nowH();
/* 哪天几点出门：国内外的航班要从起飞往前推，短途就是自己选的那个点 */
const lvOf=t=>{const l=leaveAt(t);return[dd(t.a,Math.floor(l/24+1e-6)),h24(l)]},durH=m=>m>=60?`${m/60|0} 小时${m%60?` ${m%60} 分钟`:''}`:`${m} 分钟`;
/* 飞过去了、还没到回来那天 */
const away=()=>!SIM&&S.k=='back'&&!TR.near&&locD()<TR.b&&stgNow(TR)=='back';
/* 今天、明天、后天、周几；一周以外写日期 */const dayN=(a,b)=>{const n=dn(a,b);return n>=0&&n<3?dayW(a,b):n>0&&n<7?wk(b):md(b)};
/* 哪天晚上开始装 */const nD=()=>SIM&&TR.near?dayN(STG[S.k].ds,STG.night.ds):lab('night');
/* 当天来回，人在那边、还没到动身的点 */const dayOut=()=>{if(SIM||!isDay(TR)||S.k!='back'||stgNow(TR)!='back'||S.ph||Object.keys(S.spot).length)return false;const l=backAt(TR);return nowH()+OFF<(l==null?15:l-1)};
/* 返程的飞机、高铁已经开了 */const goneB=()=>{if(SIM||!TR.g||TR.near||S.k!='back'||stgNow(TR)!='back')return false;const d=locD();return d>TR.b||d==TR.b&&(nowH()+OFF+48)%24>hh(TR.g)};
/* 到了当地还没点开返程四处的，先看附近 */
const isLoc=()=>away()&&PL[TR.to]&&!S.lq&&!S.ph&&!Object.keys(S.spot).length;
/* 在当地、在短途的路上，四处还没开始看：飞机和小路留着装好的样子，不用一上来就是空的 */
const onWay=()=>{if(SIM||S.ph||Object.keys(S.spot).length)return false;if(!TR.near)return goneB()||(isDay(TR)?dayOut():PL[TR.to]?isLoc():away());const h=nowH()-dn(NOW0,TR.a)*24;return h>hh(TR.f)&&h<planOf(TR).home};
function hd(){const c=cnt(),k=S.k,NR=TR.near,[ld,lt]=lvOf(TR),B=N0(),L=nt(lt),go=`${dayN(B,ld)} ${L} 出门`,got=`已带 ${c.in} / ${c.t} 样`,m=c.mt-c.mi,n=c.t-c.in;
 if(k=='prep'){const t=todoLeft();return t?[`还有<u>${t}</u>件事要办`,go]:['要办的都办好了',`${nD()} ${nt(T('night'))} 开始${NR?'装包':'装箱'}`]}
 if(k=='night'){const q=queue(),a=q.filter(i=>i.must).length;return S.pass||!n?['都带齐了',go]:a?[`还差<u>${m}</u>样必带`,`${go}，${got}`]:q.length?[`还差<u>${q.length}</u>样`,`必带的${m?` ${m} 样${MW()}装`:'齐了'}，${got}`]:[SIM||NOW0==STG.night.ds?'今晚装好了':'先装的都装好了',n?`剩下 ${n} 样${MW()}装，${nt(T('door'))} 叫你`:go]}
 if(k=='door'){const x=S.pass||!n?'都带齐了，路上慢点':m?`还差 ${m} 样必带`:`必带的齐了，推荐的还有 ${n} 样`,w=Math.round((dn(B,ld)*24+hh(lt)-H0())*60),fl=dn(B,TR.a)*24+hh(TR.f)-H0();
  return w>0&&w<=240?[`<u>${L}</u>出门`,`还有 ${durH(w)}，${x}`]:w<=0&&fl>0&&!NR&&(S.pass||!n)?[`<u>${nt(TR.f)}</u>${goW(TR)}`,x]:w<=0?['该出门了',`原定 ${L}，${x}`]:[`<u>${L}</u>出门`,`${dn(B,ld)>0?dayN(B,ld)+'，':''}${x}`]}
 const s4=4-Object.keys(S.spot).length;
 if(NR){const P=planOf(TR),o24=P.two?24:0,ss=P.two?sunOf(TR.to,TR.b)[1]:P.ss,out=!SIM&&NOW0==TR.b&&(TR.a!=TR.b||nowH()>hh(TR.f)),at=out?nowH():hh(STG.back.at),tn=nGo(P)-o24,hm1=P.home-o24,left=ss-at;
  if(!SIM&&NOW0<TR.b)return[`<u>${nt(hm(tn))}</u>往回走`,`${dayN(NOW0,TR.b)}，${nt(hm(hm1))} 左右到家`];
  const by=tBy(P),dk=`天黑 ${hm(ss)}`;if(at<by&&at<hm1)return[`最晚<u>${nt(hm(by))}</u>往回走`,tn>by?`没到山顶也往回走，${dk}`:at<tn?`按计划 ${nt(hm(tn))}，${dk}`:`${dk}，下山要 ${hmD(P.back-tn)}`];
  return at<tn&&at<hm1?[`<u>${nt(hm(tn))}</u>往回走`,`${dk}，${nt(hm(hm1))} 左右到家`]:at<hm1?[`<u>${nt(hm(hm1))}</u>到家`,left>0?`离天黑还有 ${hmD(Math.round(left*6)/6)}`:'天已经黑了，慢点走']:['该到家了','给家里报个平安']}
 if(away()){const d=dn(locD(),TR.b);if(OFF){const h=nowH();return[`${esc(hmN())}<u class="sp">${hm(h)}</u>`,`比这边${OFF<0?'快':'慢'} ${Math.abs(OFF)} 小时，${h>=8&&h<22?'家里还没睡，能打电话':'家里正在睡觉'}`]}return[`还有<u>${d}</u>天回来`,TR.g?`${dayN(locD(),TR.b)} ${nt(TR.g)} ${goW(TR)}，${backAt(TR)<0?'前一天 ':''}${nt(h24(backAt(TR)))} 得动身`:`${md(TR.b)}返程`]}
 /* 填了返程几点走，就说得出几点得动身 */const bl=backAt(TR),lv=bl==null?'':`${nt(h24(bl))} 得动身`,bk=`${dayN(SIM?B:locD(),TR.b)}${TR.g?` ${nt(TR.g)} ${goW(TR)}，${lv}`:'回'+esc(hmN())}`,D1=isDay(TR);
 if(goneB())return['在回家的路上了',`${nt(TR.g)} ${goW(TR)}，到家早点歇着`];
 if(dayOut())return TR.g?[`<u>${nt(TR.g)}</u>${goW(TR)}`,`${lv}，走之前看四处`]:[`今天回${esc(hmN())}`,'走之前看四处，东西别落下'];
 return s4?[`${D1?'走之前':'退房前'}看<u>${s4}</u>处`,bk]:['都看过了，回家吧',bk]}
const txt=h=>h.replace(/<[^>]+>/g,'');
/* 城市名下面那一行：那边几点、差几小时。手机顶上本来就有自己这边的时间，不再写一遍 */
const ttSub=()=>{const D=duo(),[,,hb]=clk();if(away()){const w=wx(TR.to,NOW0);return`${sl(TR.a)} 到 ${sl(TR.b)}${w.live?`，今天 ${w.hi} 度`:''}`}return!D.o?isDay(TR)?`${sl(TR.a)} ${wk(TR.a)}，当天来回`:`${sl(TR.a)} 到 ${sl(TR.b)}`:`${D.b==CT().n?'当地':D.b} ${hm((hb+48)%24)}，${D.o<0?'慢':'快'} ${Math.abs(D.o)} 小时`};
function rHd(){const[b,s]=hd(),e=$('#hb');if(e.dataset.h!=b){const o=e.dataset.h;e.dataset.h=b;e.innerHTML=b;if(o&&!still()&&e.dataset.t==TR.id+S.k)$('u',e)?.animate([{transform:'translateY(35%)',opacity:.2},{transform:'none',opacity:1}],{duration:220,easing:'cubic-bezier(.2,.8,.3,1)'});e.dataset.t=TR.id+S.k}$('#hs').textContent=s}
let HS='';function rTime(){if(TR.near)return nTime();const v=wy(TR).im+'.webp',p=$('.plane>img');if(p.getAttribute('src')!=v)p.src=v;$('#tt').innerHTML=`<b>${esc(CT().n)}</b><small>${ttSub()}</small>`;$('#tt').setAttribute('aria-label',`${CT().n}，${ttSub()}。点开看两地时间和天气`);rHd();rSky()}
function rSky(){if(TR.near)return nSky();const cv=$('#sky'),w=cv.clientWidth,H=cv.clientHeight,D=duo(),h=SIM?STG[S.k].h:Math.round(clk()[0]*4)/4,g=[w,H,D.ka,D.kb,h,OFF].join();if(!w||HS==g)return;HS=g;const o=document.createElement('canvas');duoSky(o,w,H,D.ka,h,D.kb,h+D.o,Math.min(2,devicePixelRatio||1)).then(()=>{if(HS!=g)return;cv.width=o.width;cv.height=o.height;cv.getContext('2d').drawImage(o,0,0);if(!still())cv.animate([{opacity:.2},{opacity:1}],{duration:260})})}
addEventListener('resize',()=>V=='trip'&&rSky());
/* 舷窗：左边一段是必带，右边一段是推荐 */
const winsH=G=>G.map(([k,n])=>`<span class="${k}" style="flex:${n||.01}">${'<i></i>'.repeat(n)}</span>`).join('');
function rCount(quiet){const{G,t:tot,d:don,p}=prog(),W=$('#wins'),sig=TR.id+G.map(g=>g[0]+g[1]).join(),c=cnt();if(TR.near)trCount(W,tot,don,G[0][0]=='m'?c.mt-c.mi:0,quiet);else if(W.dataset.s!=sig){W.dataset.s=sig;W.className='wins '+(G.length<2?'few':'');W.innerHTML=winsH(G);quiet=1}
 if(!TR.near)G.forEach(([k,n,d],g)=>[...W.children[g].children].forEach((e,j)=>{const v=j<d;if(v!=e.classList.contains('on')){e.classList.toggle('on',v);if(v&&!quiet&&!still())e.animate([{transform:'scale(2.300)',filter:'brightness(1.6)'},{transform:'none',filter:'none'}],{duration:380,easing:'cubic-bezier(.2,1.400,.4,1)'})}}));
 const L=WL();W.setAttribute('aria-label',`${L[0]} ${don} ${L[1]}，共 ${tot} ${L[1]}`);rHd();
 $('#mini').innerHTML=`<b>${txt(hd()[0])}</b><span class="mb">${G.map(([k,n,d])=>`<i class="${k}" style="flex:${n||.01}"><u style="width:${n?d/n*100:0}%"></u></i>`).join('')}</span>`;rBar()}
/* 这一样装好以后，该亮的是哪扇窗 */
const winOf=i=>{const c=cnt(),W=$('#wins');if(TR.near)return $$('.ds i',W)[c.in-1];return i.must?W.children[0]?.children[c.mi-1]:W.children[1]?.children[c.ri-1]};
/* ===== 四个时间点：放在头部下面，一页只有这一组切换。做完的打勾 ===== */
const TABS=[['prep','3 天前'],['night','前一晚'],['door','出门前'],['back','返程']],TBN=['提前','前一晚','出门前','回家前'];
function rTms(){const c=cnt(),at=TABS.findIndex(t=>t[0]==S.k),left=[todoLeft(),all().filter(i=>i.t=='night'&&!on(i.id)).length,c.t-c.in,4-Object.keys(S.spot).length];
 $('#tms').innerHTML=TABS.map((t,j)=>{const cur=j==at,k=j<=at&&!left[j],nm=TR.near?TBN[j]:j?t[1]:STG.prep.t;return`<button class="tbt${k?' k':''}" role="tab" data-act="stage" data-v="${t[0]}" aria-selected="${cur}" aria-label="${nm}${k?'，都好了':(cur||!j&&at<3)&&left[j]?`，还剩 ${left[j]} ${j==0?'件':j==3?'处':'样'}`:''}">${k?ic(I.ok):''}<b>${nm}</b>${!j&&at&&at<3&&left[0]?`<em class="bdg" aria-hidden="true">${left[0]}</em>`:''}</button>`}).join('');
 /* 一次最多说一句：前面有事没办，才提一声 */const e=$('#tip1'),n=S.k=='night'||S.k=='door'?todoLeft():0;e.hidden=!n;e.dataset.act='stage';e.dataset.v='prep';e.innerHTML=n?`<span>还有 ${n} 件事没办</span><b>去办</b>${ic(I.go)}`:''}
/* ===== 底部菜单：只在首页和「我的」，中间的标是新建一趟 ===== */
function rBar(){$('.ck1').textContent=hm(TR&&V=='trip'?clk()[0]:clock());if(V=='trip'&&TR)rTms();$$('.dkb').forEach(e=>e.setAttribute('aria-current',e.dataset.v==V?'page':'false'))}
$('#bar').innerHTML=`<span class="bb" aria-hidden="true"><i></i><svg viewBox="0 0 108 60" preserveAspectRatio="none"><path d="M0 0H7C17 0 18.500 5 21 12.500C25 26.500 38 36.500 54 36.500S83 26.500 87 12.500C89.500 5 91 0 101 0H108V60H0Z"/></svg><i></i></span><button class="dkb" data-act="home" data-v="home"><span>${ic(I.case)}</span><b>行程</b></button><button class="hub" data-act="hub" aria-label="新建一趟行程"><span class="hb"><span class="hm0">${MK}<i>${ic(I.plus)}</i></span></span></button><button class="dkb" data-act="me" data-v="me"><span>${ic(I.user)}</span><b>我的</b></button>`;
