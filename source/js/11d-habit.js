/* ===== 使用习惯：设了就真的改清单、提醒和推荐，没设过的按平常的来 =====
   k 记在 U.hb 的哪一格，g 哪一组，q 问什么，im 图，o 选项（值、说法、说明），d 平常是哪个，s 卡片上怎么写，l 记录里怎么写
   tp 是用滚轮自己选的：时间写成 21:00，多久记成分钟，tb 一张卡片里分开设的几样，p 是「几天/几点」；c 常用的几个，lo 最短几分钟。机场 r、车站 z 合在一张，国内 e、国外 i、高铁 s 合在一张 */
var HBO='';/* 临时当这一项没设过，用来比出多了什么；写 * 就是全当没设过 */
function hb(k){const v=U.hb?.[k];return v==null||HBO==k||HBO=='*'?{p:'3/20:00',n:'21:00',c:0,r:60,e:120,i:180,z:45,s:30,b:'08:00',t:0,w:0,x:0,d:0,o:0,g:0,q:'1'}[k]:v}
/* 一小时、半小时这几个整的说得顺一点 */const durZ=m=>({30:'半小时',60:'一小时',90:'一个半小时',120:'两小时',150:'两个半小时',180:'三小时',210:'三个半小时',240:'四小时',300:'五小时',360:'六小时'}[m]||' '+durH(m)),
 /* 1.10 以前存的是几个固定的选项，换成现在的记法：几点 → 21:00，多久 → 分钟。换过的再换一次也不变 */fixHb=h=>{if(typeof h?.n=='number')h.n=pad(h.n)+':00';if(h?.c>0&&h.c<5)h.c*=60;if(typeof h?.e=='number'&&Math.abs(h.e)<=1){const d=h.e*60;delete h.e;if(d){h.e=120+d;h.i=180+d}}return h},
 /* 滚轮选出来的合不合规矩 */okTp=(k,v)=>k=='n'?typeof v=='string'&&/^(1[2-9]|2[0-3]):[0-5]\d$/.test(v):k=='b'?okTm(v):k=='p'?typeof v=='string'&&/^([1-9]|1[0-4])\/([01]\d|2[0-3]):[0-5]\d$/.test(v):Number.isInteger(v)&&(k=='c'&&!v||v>=HBD.find(h=>h.k==k).lo&&v<=360);
/* 一张卡片里写两句，太长的把「分钟」的「钟」省掉 */const spZ=(...L)=>L.map(x=>`<span>${/小时.*分钟/.test(x)?x.slice(0,-1):x}</span>`).join('');
const HBG=['几点叫我','衣服和箱子','附近出门'],HBD=[
 {k:'p',g:0,im:'folder',q:'提前几天叫我准备',d:'3/20:00',tp:1,s:v=>`${v.split('/')[0]} 天前，${nt(v.split('/')[1])}`,l:v=>`提前 ${v.split('/')[0]} 天，${nt(v.split('/')[1])} 叫我准备`,x:'出差、旅行用这个。短途固定提前两天。',c:[['1 天','1/20:00'],['3 天','3/20:00'],['一周','7/20:00']]},
 {k:'n',g:0,im:'lantern',q:'前一晚几点叫我',d:'21:00',tp:1,h:[12,23],s:v=>v,l:v=>`前一晚 ${v} 叫我`,c:[['20:00','20:00'],['21:00','21:00'],['22:30','22:30']]},
 {k:'r',g:0,im:'phone',q:'从家过去要多久',d:60,tp:1,lo:5,tb:[['r','机场'],['z','车站']],s:()=>spZ('机场'+durZ(hb('r')),'车站'+durZ(hb('z'))),l:v=>`从家到机场${durZ(v)}`,c:[['半小时',30],['一小时',60],['一个半小时',90]]},
 {k:'z',g:9,q:'从家到车站多久',d:45,tp:1,lo:5,l:v=>`从家到车站${durZ(v)}`,c:[['20 分钟',20],['45 分钟',45],['一小时',60]]},
 {k:'e',g:0,im:'ticket',q:'要提前多久到',d:120,tp:1,lo:30,tb:[['e','国内'],['i','国外'],['s','高铁']],s:()=>spZ('国内'+durZ(hb('e')),'国外'+durZ(hb('i'))),l:v=>`国内提前${durZ(v)}到机场`,c:[['一个半小时',90],['两小时',120],['三小时',180]]},
 {k:'c',g:0,im:'watch',q:'出门前多久叫我',d:0,tp:1,lo:5,s:v=>v?`提前${durZ(v)}`:'提前一小时',l:v=>v?`出门前${durZ(v)}叫我`:'出门前多久叫我，按平常的来',x:'平常是提前一小时；早上 8 点前就得出门的，只提前半小时，多睡一会儿。',c:[['平常',0],['半小时',30],['一个半小时',90]]},
 {k:'b',g:0,im:'keys',q:'返程那天几点叫我',d:'08:00',tp:1,s:v=>nt(v),l:v=>`返程那天 ${nt(v)} 叫我`,x:'按当地时间。行程里填了返程几点走，赶早的会再早一点叫。短途和当天来回的不用设。',c:[['7:00','07:00'],['8:00','08:00'],['9:30','09:30']]},
 {k:'s',g:9,q:'高铁提前多久到车站',d:30,tp:1,lo:5,l:v=>`高铁提前${durZ(v)}到车站`,c:[['20 分钟',20],['半小时',30],['一小时',60]]},
 {k:'i',g:9,q:'国外提前多久到机场',d:180,tp:1,lo:30,s:v=>durZ(v),l:v=>`国外提前${durZ(v)}到机场`,c:[['两小时',120],['三小时',180],['四小时',240]]},
 {k:'t',g:1,im:'coat',q:'怕冷还是怕热',d:0,s:v=>v?v<0?'怕冷':'怕热':'都还好',l:(x,v)=>v?x:'冷热都还好',o:[[-4,'怕冷','按再低 4 度配衣服'],[0,'都还好','按预报配'],[4,'怕热','按再高 4 度配衣服，防晒的照带']]},
 {k:'w',g:1,im:'shirt',q:'换洗的衣服',d:0,l:x=>`换洗的衣服${x}`,o:[[-1,'少带，路上洗','上衣最多 2 件，内衣袜子最多 3 套'],[0,'一天一换','上衣一天一件，内衣袜子多带一套'],[1,'再多带一套','上衣和内衣袜子都多一套，备着']]},
 {k:'x',g:1,im:'case',q:'箱子托不托运',d:0,l:x=>`箱子${x}`,o:[[0,'托运','到柜台交给他们'],[1,'不托运','液体每瓶不能超过 100 毫升，清单和要办的事里会写上']]},
 {k:'d',g:2,im:'hpack',q:'哪天有空',d:0,l:x=>`挑日子${x}`,o:[[0,'先看周末','周末不合适，再看平时'],[1,'只看周末','平时的日子不推荐'],[2,'哪天都行','哪天天气先合适，就推荐哪天']]},
 {k:'o',g:2,im:'bottle',q:'喜欢几点出门',d:0,l:x=>x=='平常'?'按平常时间出门':x+'出门',o:[[-1,'早一小时','路上人少，也凉快'],[0,'平常','每个去处按整理好的时间'],[1,'晚一小时','天黑前回不来的，还按平常的']]},
 {k:'g',g:2,im:'umbrella',q:'下小雨还去吗',d:0,l:x=>`下小雨${x}`,o:[[1,'照去','小雨也算适合。大雨、打雷还是会劝你别去'],[0,'看情况','小雨算凑合'],[-1,'不去','可能下雨的日子都不推荐']]},
 {k:'q',g:2,im:'hboots',q:'爬山走多快',d:'1',l:x=>`爬山${x=='普通'?'按普通脚程':'走'+x}`,o:[['.85','快','上山下山，时间少算一成半'],['1','普通','按平常脚程'],['1.25','慢一点','时间多算四分之一，出门和往回走都提早']]}];
/* 清单先照旧算一遍，再把习惯加进去 */
function hbKit(t,f){const o=f(),F=hb('t');if(F){const h0=HBO;HBO='t';const z=f();HBO=h0;for(const i in o)if(!z[i])o[i].w=`你${F<0?'怕冷':'怕热'}，${o[i].w||'多配的'}`}
 const N=t.near;if(HBO!='*'&&HBO!='my')myKit(t,o);if(N&&scn(t.s).mine)return o;
 if(!N&&hb('x')&&wayOf(t)=='p')for(const i of['care','sunscreen'])if(o[i])o[i].w='每瓶不超过 100 毫升，才能带上飞机';return o}
function setHb(k,v){const h=HBD.find(h=>h.k==k);if(JSON.stringify(v)==JSON.stringify(h.d))delete U.hb[k];else U.hb[k]=v;
 /* 下雨的标准变了，不是天气变了，别弹「天气变了」 */if(k=='g')for(const t of TRIPS)if(t.near&&t.b>=NOW0&&!isD(t))t.vk=vdK(t);
 lg('hb',0,{h:k,x:h.tp?h.l(v):h.l(h.o.find(o=>o[0]==v)[1],v)});reTR();save()}
/* 卡片上那句回答 */
const hbA=h=>{const v=hb(h.k);return h.s?h.s(v):h.o.find(o=>o[0]==v)?.[1]||''},hbC=h=>U.hb[h.k]!=null||!!h.tb?.some(x=>U.hb[x[0]]!=null);
/* ===== 改了会怎样：拿真的行程算给他看。还没有行程，就按去上海出差、去附近爬山算。o：1 国内飞机，2 国外飞机，3 高铁，4 飞机 ===== */
const hbTo=o=>o==2?'tokyo':o==3?hmK()=='c4401'?'c4403':'c4401':hmK()=='shanghai'?'beijing':'shanghai',hbFar=(o=0)=>ownT().find(t=>!t.near&&(!o||(o==3?wayOf(t)=='r':wayOf(t)=='p'&&(o==4||(o==2)==(CITIES[t.to].dom!='cn')))))||{id:'tmp0',...farN(hbTo(o),'work'),...(o?{v:o==3?'r':'p'}:{})},hbIn=(t,f)=>{const r=within(t,f);if(t.id=='tmp0'){delete SS.tmp0;delete KT.tmp0}return r},
 /* 附近的拿常用的头一个目的来算 */hbS1=()=>scAll().find(k=>!scn(k).far&&!scn(k).mine&&plOf(scn(k)).length)||'hike',
 hbNr=(s,f)=>{const o=NB;try{NB=nbN(s);NB.f=lvHb(nbT());return f(nbT())}finally{NB=o}};
function hbDf(k,t){const A=kit(t);HBO=k;const B=kit(t);HBO='';const nm=o=>o.s||o.n,up=Object.keys(A).filter(i=>!B[i]).map(i=>nm(A[i])),dn1=Object.keys(B).filter(i=>!A[i]).map(i=>nm(B[i])),q=Object.keys(A).filter(i=>B[i]&&A[i].q!=B[i].q).map(i=>`${nm(A[i])} ${B[i].q} ${A[i].u||'件'}变 ${A[i].q} ${A[i].u||'件'}`),cut=L=>L.length>4?L.slice(0,4).join('、')+`等 ${L.length} 样`:names(L);return[up.length&&'多了'+cut(up),dn1.length&&'少了'+cut(dn1),...q.slice(0,3)].filter(Boolean).join('，')}
function hbFx(k){const far=hbFar({r:1,e:1,i:2,z:3,s:3,x:4}[k]),go=t=>hbIn(t,()=>`去${CT().n}`);
 if(k=='n'){const t=ownT()[0]||far;return hbIn(t,()=>`去${CT().n}那趟，${md(STG.night.ds)}${STG.night.w} ${nt(STG.night.at)} 叫你${t.near?'装包':'装箱'}`)}
 if(k=='p')return hbIn(far,()=>`去${CT().n}那趟，${md(STG.prep.ds)}${STG.prep.w} ${nt(STG.prep.at)} 叫你把要办的办好`);if(k=='b')return hbIn(far,()=>`去${CT().n}那趟，${md(STG.back.ds)}当地 ${nt(STG.back.at)} 叫你看四个地方`);
 if('creizs'.includes(k)){const t=k=='c'?ownT()[0]||far:far;return hbIn(t,()=>`去${CT().n}那趟，${nt(STG.door.at)} 叫你，${nt(h24(leaveAt(t)))} 出门${t.near?'':`，${nt(t.f)} ${goW(t)}`}`)}
 if('tw'.includes(k)){const d=hbDf(k,far);return d?`${go(far)}那趟，${d}`:`${go(far)}那趟，清单不用变`}
 if(k=='x')return hb('x')?`${go(far)}那趟，要办的事里多一件：护肤品、防晒霜分装好`:`${go(far)}那趟，照平常装`;
 const s=k=='q'?'hike':hbS1(),c=scn(s);
 if(k=='d'){const b=bestOf(s);return b.v>0?`${c.n}，推荐${md(b.s)}${wk(b.s)}${NPL[b.k]?'去'+NPL[b.k].n:''}`:b.v<0?`${c.n}，天气还没取到，先推荐${md(b.s)}${wk(b.s)}`:`${c.n}，这十天没有合适的日子`}
 return hbNr(s,t=>{const n=CT_(t),P=planOf(t);if(k=='g'){const D=[...Array(10)].map((_,i)=>fitOf(s,t.to,dd(NOW0,i+1),t.two).v),a=D.filter(v=>v==2).length,b=D.filter(v=>v==1).length;return D.every(v=>v<0)?'天气还没取到，联网以后再看':`去${n}，这十天里有 ${a} 天适合${b?`、${b} 天凑合`:''}`}
  const r=h=>nt(hm(Math.round(h%24*6)/6));return`去${n}，${nt(t.f)} 出门${P.top?`，${r(P.top)} 左右到山顶`:''}，${P.two?wk(t.b)+' ':''}${r(P.home)} 左右到家`})}
const CT_=t=>CITIES[t.to].n;
/* ===== 改一项 ===== */
function hbS(k){const h=HBD.find(h=>h.k==k);if(!h)return;if(h.tp)return hbT(h);snd.soft();ov(`<div class="hbh"><span>${mk(h.im)}</span><h2>${h.q}</h2></div>${XB}<div class="hbo" role="radiogroup" aria-label="${h.q}">${h.o.map(([v,l,x])=>`<button role="radio" data-act="hbv" data-k="${k}" data-v="${v}" aria-checked="${hb(k)==v}"><span><b>${l}</b><small>${x}</small></span><i class="ck">${ic(I.ok)}</i></button>`).join('')}</div><p class="hfx" aria-live="polite"></p><button class="wide" data-act="close">好了</button>`,'sheet',{label:h.q,end:()=>rV()});hbE(k)}
/* 几点、多久：滚轮自己选，上面几个常用的点一下就到。去机场还是车站、国内国外还是高铁，分开设 */
function hbT(h){const two=h.tb,D=()=>HBD.find(x=>x.k==KK);let KK=h.k;pickT({q:h.q,im:h.im,top:two?seg('hbz2',two,h.k,h.q):'',note:h.x,k:()=>KK,v:()=>hb(KK),show:v=>v||60,get lo(){return D().lo},h:h.h,c:()=>D().c,set:v=>setHb(KK,v),fx:()=>hbFx(KK),end:()=>rV(),sw:v=>KK=v})}
const hbE=k=>{const e=$('.hfx');if(e)e.innerHTML=`<b>${ownT().length?'改完是这样':'比如这样'}</b>${esc(hbFx(k))}。${calN()}`};
function hbV(b){const k=b.dataset.k,h=HBD.find(h=>h.k==k),v=h.o.find(o=>String(o[0])==b.dataset.v)[0];if(hb(k)==v)return snd.soft();setHb(k,v);snd.ok();$$('.hbo [role=radio]').forEach(e=>e.setAttribute('aria-checked',e==b));hbE(k)}
/* ===== 用着用着记下的：没用上的，下次先不带；自己改过的清单 ===== */
const /* 认得的、清单里自己加的、常带的，都算 */unO=i=>has(CAT,i)?{id:i,img:CAT[i].img||i,n:CAT[i].n}:(o=>o&&{id:i,img:o.g,n:o.n})(U.my.find(m=>m.i==i))||CF.own.find(o=>o.id==i),unL=()=>Object.keys(U.un).filter(i=>unO(i)),chN=()=>{const L=[CF,...Object.values(U.nc)],n=f=>L.reduce((s,c)=>s+f(c),0),own=n(c=>c.own?.length||0),no=n(c=>Object.keys(c.no||{}).length),must=n(c=>Object.values(c.must||{}).filter(Boolean).length),x=[own&&`加了 ${own} 样`,no&&`不带 ${no} 样`,must&&`改成必带 ${must} 样`].filter(Boolean);return x.slice(0,2).join('，')};
function unS(){const L=unL().map(unO);ov(`<h2>上次没用上的</h2>${XB}${L.length?`<p style="margin:4px 0 6px">出差、旅行再建一趟的时候，先不放进清单。</p><ul class="unl">${L.map(i=>`<li>${mk(i.img)}<b>${esc(i.n)}</b><button class="lk3" data-act="unb" data-v="${i.id}">下次还带</button></li>`).join('')}</ul>`:'<p style="margin:10px 0 16px">还没有。回来以后点一下没用上的，下次就先不带了。</p>'}<button class="wide" data-act="close">好了</button>`,'sheet',{label:'上次没用上的',end:()=>rV()})}
/* ===== 「习惯」这一栏 ===== */
function paH(){const u=unL().length,c=chN(),n=HBD.filter(h=>h.g<9&&hbC(h)).length;return myH()+doH()+HBG.map((g,i)=>`<h2 class="mh2" id="hg${i}">${g}</h2><div class="hbg">${HBD.filter(h=>h.g==i).map(h=>`<button class="hbc${hbC(h)?' on':''}" data-act="hbs" data-v="${h.k}"><span class="hbi">${mk(h.im)}</span><small>${h.q}</small><b>${hbA(h)}</b></button>`).join('')}</div>`).join('')+
 `<h2 class="mh2">用着用着记下的</h2><ul class="mel mel1"><li><button data-act="uns"><b>上次没用上的</b><span>${u?`${u} 样，下次先不带`:'还没有'}</span>${ic(I.go)}</button></li><li><button data-act="mylist"><b>改过的清单</b><span>${c||'还没改过'}</span>${ic(I.go)}</button></li>${U.sc.map(o=>`<li><button data-act="scmy" data-v="${o.id}"><b>${esc(o.n)}</b><span>自己定的目的</span>${ic(I.go)}</button></li>`).join('')}</ul>${n?`<button class="lk3 hbz" data-act="hbz">${n} 项都改回平常</button>`:''}`}
