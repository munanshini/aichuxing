/* ===== 天光：同一张实景照片，按当地几点调成白天、黄昏或夜里 ===== */
const SKY=[[0,[4,10,32],[34,54,112]],[4.5,[10,20,54],[58,72,132]],[6,[58,79,148],[242,160,124]],[7.5,[72,132,220],[255,226,184]],[10,[36,112,226],[188,224,255]],[14,[34,108,226],[178,218,255]],[16.5,[52,112,212],[255,222,176]],[18,[74,79,154],[255,149,96]],[19.5,[20,30,76],[124,79,130]],[21,[7,15,42],[46,72,140]],[24,[4,10,32],[34,54,112]]];
const between=(K,h)=>{h=((h%24)+24)%24;const k=K.findIndex(s=>s[0]>h),a=K[k-1],b=K[k],t=(h-a[0])/(b[0]-a[0]);return a.slice(1).map((p,j)=>p.map((v,i)=>Math.round(mix(v,b[j+1][i],t))))};
const skyAt=h=>between(SKY,h),rgb=(c,k=1)=>`rgb(${c.map(v=>Math.round(v*k))})`,sky=h=>skyAt(h).map(c=>rgb(c)),dark=h=>{h=((h%24)+24)%24;return clamp(h<12?(7-h)/1.6:(h-17)/1.8,0,1)};
/* 盖在照片上的颜色，从上到下三段 */
const TIN=[[0,[26,46,112],[82,110,190],[132,158,220]],[5,[30,50,116],[92,114,190],[142,152,210]],[6.4,[104,124,190],[222,160,160],[255,208,170]],[8.2,[190,214,246],[250,246,240],[255,255,255]],[15.6,[176,206,246],[244,248,255],[255,255,255]],[17.2,[116,136,196],[226,170,158],[255,206,152]],[18.6,[62,72,142],[170,112,140],[238,150,120]],[20.2,[28,48,116],[86,114,194],[134,160,222]],[24,[26,46,112],[82,110,190],[132,158,220]]];
/* 每座城市的照片：[文件, 地标在照片里的横、竖位置, 是不是夜景]，依次是白天、黄昏、夜里 */
const BG={shenzhen:[['c/shenzhen',.7,.62]],dubai:[['c/dubai',.47,.6]],barcelona:[['c/barcelona',.46,.42]],singapore:[['p/singapore-1',.72,.42],['c/singapore',.56,.5,1]],tokyo:[['p/tokyo-1',.5,.62],,['c/tokyo',.7,.6,1]],bangkok:[['c/bangkok',.38,.74],['p/bangkok-2',.46,.42]],seoul:[['c/seoul',.5,.5]],london:[['p/london-2',.5,.5],['c/london',.7,.42]],paris:[['c/paris',.64,.5]],newyork:[['c/newyork',.46,.6],['p/newyork-2',.44,.5]],hongkong:[['p/hongkong-1',.5,.55],,['c/hongkong',.46,.42,1]],beijing:[['c/beijing',.36,.52]],shanghai:[['p/shanghai-2',.45,.36],['c/shanghai',.44,.55,1]],chengdu:[['p/chengdu-1',.5,.42],['c/chengdu',.42,.55,1]],harbin:[['c/harbin',.14,.5]],sanya:[['c/sanya',.6,.62],['p/sanya-2',.68,.62]]};
const shot=(k,h)=>{h=((h%24)+24)%24;const b=BG[k];return(h<6||h>=18.4?b[2]||b[1]||b[0]:h>=16.4||h<7?b[1]||b[0]:b[0])};
/* 网不好时图没下完，隔 0.7、1.4、2.8 秒各再试一次；都不行，下次用到时重新来 */
const RT=n=>700*2**n,IMG={},pic=n=>IMG[n]??=new Promise(r=>{let k=0;const go=()=>{const i=new Image;i.onload=()=>r(i);i.onerror=()=>k<3?setTimeout(go,RT(k++)):(delete IMG[n],r(null));i.src=n+'.webp'+(k?'?r='+k:'')};go()});
const again=i=>{const u=(i.getAttribute?.('src')||'').split('?')[0],n=+(i.dataset?.rt||0);if(i.tagName!='IMG'||n>2||!u.endsWith('.webp'))return;i.dataset.rt=n+1;setTimeout(()=>{if(i.isConnected&&i.getAttribute('src').split('?')[0]==u)i.src=u+'?r='+(n+1)},RT(n))};
document.addEventListener('error',e=>again(e.target),true);$$('img').forEach(i=>i.complete&&!i.naturalWidth&&again(i));
/* 把一张照片铺进一块区域，地标落在 fx、fy 的位置，再盖上那个钟点的颜色 */
function lay(c,im,s,h,x,y,w,H,fx=.5,fy=.62){const k=Math.max(w/im.width,H/im.height)*1.02,a=im.width*k,b=im.height*k,X=clamp(x+w*fx-s[1]*a,x+w-a,x),Y=clamp(y+H*fy-s[2]*b,y+H-b,y),T=between(TIN,h),q=s[3]?.34:1;c.save();c.beginPath();c.rect(x,y,w,H);c.clip();c.drawImage(im,X,Y,a,b);const g=c.createLinearGradient(0,y,0,y+H);T.forEach((v,i)=>g.addColorStop([0,.62,1][i],rgb(v.map(n=>mix(255,n,q)))));c.globalCompositeOperation='multiply';c.fillStyle=g;c.fillRect(x,y,w,H);c.restore()}
/* 左边是出发地，右边是目的地，中间融在一起。首屏和起飞动画都用它 */
async function duoSky(cv,w,H,a,ha,b,hb,K,shade=1){const sa=shot(a,ha),sb=shot(b,hb),[ia,ib]=await Promise.all([pic(sa[0]),pic(sb[0])]);cv.width=w*K;cv.height=H*K;const c=cv.getContext('2d');c.scale(K,K);const g=c.createLinearGradient(0,0,0,H);skyAt(ha).forEach((v,i)=>g.addColorStop(i,rgb(v)));c.fillStyle=g;c.fillRect(0,0,w,H);const W=Math.min(w,H*2.2);if(ia)lay(c,ia,sa,ha,0,0,W*.62,H,.4);
 if(ib){const o=document.createElement('canvas'),x0=W*.36,x1=w-x0;o.width=x1*K;o.height=H*K;const q=o.getContext('2d');q.scale(K,K);lay(q,ib,sb,hb,0,0,x1,H,w>W*1.2?.4:.56);q.globalCompositeOperation='destination-in';const m=q.createLinearGradient(0,0,W*.3,0);m.addColorStop(0,'rgba(0,0,0,0)');m.addColorStop(.5,'rgba(0,0,0,.5)');m.addColorStop(1,'#000');q.fillStyle=m;q.fillRect(0,0,x1,H);c.drawImage(o,x0,0,x1,H)}
 if(shade){const s=c.createLinearGradient(0,0,0,H);s.addColorStop(0,'rgba(6,18,58,.68)');s.addColorStop(.4,'rgba(6,18,58,.5)');s.addColorStop(.64,'rgba(6,18,58,.04)');s.addColorStop(1,'rgba(6,18,58,.16)');c.fillStyle=s;c.fillRect(0,0,w,H)}return cv}
/* ===== 停机坪：上面是两地时间，下面的飞机就是进度条，每装好一样亮一扇窗 ===== */
const duo=()=>S.k=='back'?{a:CT().n,b:'深圳',o:-OFF,ka:TR.to,kb:'shenzhen'}:{a:'深圳',b:CT().n,o:OFF,ka:'shenzhen',kb:TR.to};
const gap=(n,o)=>o?`${n}${o<0?'慢':'快'} ${Math.abs(o)} 小时`:'没有时差',diff=()=>gap(duo().b,duo().o);
/* 两边此刻：左边钟点、左边日期、右边钟点（可以越过 0 或 24）、右边日期 */
const clk=()=>{const o=duo().o;let a=STG[S.k].h,d=STG[S.k].ds;if(!SIM){a=nowH()+(S.k=='back'?OFF:0);d=dd(NOW0,Math.floor(a/24));a=(a+24)%24}return[a,d,a+o,dd(d,Math.floor((a+o)/24))]};
const T=k=>S.tm[k]||STG[k].at,remAt=k=>dn(NOW0,STG[k].ds)*24+hh(T(k))-(k=='back'?off(TR.to,STG.back.ds):0);
/* 某一条提醒离今天多远：今晚、明早、后天、周几 */
const lab=k=>{if(k=='back')return NOW0==STG.back.ds?'今天':+STG.back.ds.slice(8)+' 日';if(SIM)return k=='door'?STG.door.nx:'后天';const a=remAt(k),d=Math.floor(a/24),q=a-d*24,s=dd(NOW0,d);return d<=0?q>=18?'今晚':'今天':d==1?q<11?'明早':q>=18?'明晚':'明天':d==2?'后天':d<7?wk(s):sl(s)};
const NX=()=>{const k=SIM?{prep:'night',night:'door',door:'back'}[S.k]:['prep','night','door','back'].find(k=>remAt(k)>nowH());return k?[k,lab(k)]:[]};
/* 这趟离出发还有多久，按真实日期说 */
const flyNow=()=>{const n=dn(NOW0,TR.a),e=dn(NOW0,TR.b),w=goW(TR);if(S.k=='back'||n<0||!n&&nowH()>hh(TR.f))return e>1?`${e} 天后返程`:e==1?'明天返程':TR.g?`今天 ${nt(TR.g)} 起飞`:'今天返程';return n>2?`${n} 天后${w}`:`${dayW(NOW0,TR.a)} ${nt(TR.f)} ${w}`};
/* 当晚还要用的那几样，什么时候再装 */
const MW=()=>SIM||NOW0==STG.night.ds?STG.door.mw:'出门前';
let HS='';function rTime(){if(TR.near)return nTime();const s=STG[S.k],D=duo(),[ha,da,hb,db]=clk();
 $('#ta').innerHTML=`<small>${D.a} ${wk(da)}</small><b>${hm(ha)}</b>`;$('#tb').innerHTML=`<small>${D.b} ${wk(db)}</small><b>${hm((hb+24)%24)}</b>`;$('#td').innerHTML=`<em>${diff()}</em><small>${SIM?s.fly:flyNow()}</small>`;$('#tz').setAttribute('aria-label',`${D.a} ${hm(ha)}，${D.b} ${hm((hb+24)%24)}，${diff()}。点开看通话时间和天气`);
 $('#tt').innerHTML=`<b>${CT().n}</b><small>${sl(TR.a)} – ${TR.a.slice(0,7)==TR.b.slice(0,7)?+TR.b.slice(8):sl(TR.b)}</small>${ic(I.down)}`;$('#tt').setAttribute('aria-label',`${CT().n}，${md(TR.a)}到${md(TR.b)}，改日期`);
 const[k,d]=NX(),e=$('#nx'),of=k&&!S.rem[k];e.className='nx'+(of?' off':'');e.innerHTML=ic(I.bell)+(!k?'都叫完了':of?'提醒没开':`${d} ${nt(T(k))} 叫你`);rSky()}
function rSky(){if(TR.near)return nSky();const cv=$('#sky'),w=cv.clientWidth,H=cv.clientHeight,D=duo(),h=SIM?STG[S.k].h:Math.round(clk()[0]*4)/4,g=[w,H,D.ka,D.kb,h,OFF].join();if(!w||HS==g)return;HS=g;const o=document.createElement('canvas');duoSky(o,w,H,D.ka,h,D.kb,h+D.o,Math.min(2,devicePixelRatio||1)).then(()=>{if(HS!=g)return;cv.width=o.width;cv.height=o.height;cv.getContext('2d').drawImage(o,0,0);if(!still())cv.animate([{opacity:.2},{opacity:1}],{duration:260})})}
addEventListener('resize',()=>V=='trip'&&rSky());
/* 舷窗：左边一段是必带，右边一段是推荐 */
const winsH=G=>G.map(([k,n])=>`<span class="${k}" style="flex:${n||.01}">${'<i></i>'.repeat(n)}</span>`).join('');
function rCount(quiet){const{G,t:tot,d:don,p}=prog(),W=$('#wins'),sig=TR.id+G.map(g=>g[0]+g[1]).join(),c=cnt();if(TR.near)trCount(W,tot,don,G.length>1?c.mt-c.mi:0,quiet);else if(W.dataset.s!=sig){W.dataset.s=sig;W.className='wins '+(G.length<2?'few':'');W.innerHTML=winsH(G);quiet=1}
 if(!TR.near)G.forEach(([k,n,d],g)=>[...W.children[g].children].forEach((e,j)=>{const v=j<d;if(v!=e.classList.contains('on')){e.classList.toggle('on',v);if(v&&!quiet&&!still())e.animate([{transform:'scale(2.300)',filter:'brightness(1.6)'},{transform:'none',filter:'none'}],{duration:380,easing:'cubic-bezier(.2,1.400,.4,1)'})}}));
 const pc=Math.floor(p*100),L=WL();
 $('#ap1').textContent=L[0];flap($('#fl'),don);$('#ap2').textContent=`/ ${tot} ${L[1]}`;$('#ap3').textContent=pc+'%';W.setAttribute('aria-label',`${L[0]} ${don} ${L[1]}，共 ${tot} ${L[1]}，${pc}%`);
 const m=$('#cm'),r=$('#cr'),n=$('#cn');m.hidden=r.hidden=S.k=='prep'||S.k=='back';n.hidden=!m.hidden;n.textContent=S.k=='prep'?TR.near?'东西前一晚再装':'行李前一晚再装':`带出来 ${c.t} 样`;m.classList.toggle('ok',c.mi==c.mt);m.innerHTML=c.mi==c.mt?ic(I.ok)+'必带齐了':`必带 <b>${c.mi}/${c.mt}</b>`;r.classList.toggle('ok',c.ri==c.rt);r.innerHTML=c.ri==c.rt?ic(I.ok)+'推荐齐了':`推荐 <b>${c.ri}/${c.rt}</b>`;
 $('#mini').innerHTML=`<b>${L[0]} ${don}/${tot}</b><span class="mb">${G.map(([k,n,d])=>`<i class="${k}" style="flex:${n||.01}"><u style="width:${n?d/n*100:0}%"></u></i>`).join('')}</span><span class="num">${TR.near?'天黑 '+hm(planOf(TR).ss):duo().b+' '+hm((clk()[2]+48)%24)}</span>`;rBar()}
/* 这一样装好以后，该亮的是哪扇窗 */
const winOf=i=>{const c=cnt(),W=$('#wins');if(TR.near)return $$('.ds i',W)[c.in-1];return i.must?W.children[0]?.children[c.mi-1]:W.children[1]?.children[c.ri-1]};
/* ===== 底部菜单：四个时间点，中间的标在行程里是回首页，在首页是新建一趟 ===== */
const TABS=[['prep','3 天前'],['night','前一晚'],['door','出门前'],['back','返程']],TBN=['提前','前一晚','出门前','回家前'];
function rBar(){$('.ck1').textContent=hm(TR&&V=='trip'?clk()[0]:clock());const b=$('#bar'),trip=V=='trip',o=TABS.map(t=>t[0]),at=trip?o.indexOf(S.k):-1;let R=0,left=[];if(trip){const c=cnt();R=c.t?c.in/c.t:0;left=[todoLeft(),all().filter(i=>i.t=='night'&&!on(i.id)).length,c.t-c.in,4-Object.keys(S.spot).length]}
 $$('.tbt',b).forEach((e,j)=>{const cur=j==at,n=left[j],k=trip&&j<=at&&n==0;e.setAttribute('aria-current',cur?'page':'false');const d=$('em',e);d.className=k?'k':'';d.innerHTML=k?ic(I.ok):cur&&n?n:'';d.hidden=!k&&!(cur&&n);const nr=trip?TR.near:nextUp()[0]?.near,nm=nr?TBN[j]:TABS[j][1];$('b',e).textContent=nm;e.setAttribute('aria-label',nm+(k?'，都好了':cur&&n?`，还剩 ${n} ${j==0?'件':j==3?'处':'样'}`:''))});
 const h=$('.hub',b);h.classList.toggle('new',!trip&&V!='city');h.style.setProperty('--r',R);$('b',h).textContent=trip||V=='city'?'首页':'新行程';h.setAttribute('aria-label',trip||V=='city'?'回首页':'新建一趟行程')}
$('#bar').innerHTML=`<span class="bb" aria-hidden="true"><i></i><svg viewBox="0 0 108 60" preserveAspectRatio="none"><path d="M0 0H7C17 0 18.500 5 21 12.500C25 26.500 38 36.500 54 36.500S83 26.500 87 12.500C89.500 5 91 0 101 0H108V60H0Z"/></svg><i></i></span>`+[...TABS.slice(0,2),0,...TABS.slice(2)].map(t=>t?`<button class="tbt" data-act="stage" data-v="${t[0]}"><span>${ic(I[t[0]])}</span><b>${t[1]}</b><em hidden></em></button>`:`<button class="hub" data-act="hub"><span class="hb"><svg class="rg0" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29.500"/><circle class="p" cx="32" cy="32" r="29.500" pathLength="1"/></svg><span class="hm0">${MK}<i>${ic(I.plus)}</i></span></span><b></b></button>`).join('');
