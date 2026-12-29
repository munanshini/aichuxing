/* ===== 使用习惯：设了就真的改清单、提醒和推荐，没设过的按平常的来 =====
   k 记在 U.hb 的哪一格，g 哪一组，q 问什么，im 图，o 选项（值、说法、说明），d 平常是哪个，s 卡片上怎么写，l 记录里怎么写 */
var HBO='';/* 临时当这一项没设过，用来比出多了什么；写 * 就是全当没设过 */
function hb(k){const v=U.hb?.[k];return v==null||HBO==k||HBO=='*'?{n:21,c:0,r:60,e:0,t:0,w:0,x:0,k:[],d:0,o:0,g:0,q:'1'}[k]:v}
const HBG=['几点叫我','带什么','附近出门'],HBD=[
 {k:'n',g:0,im:'lantern',q:'前一晚几点叫我',d:21,l:x=>`前一晚 ${x} 叫我`,o:[[20,'20:00','早点装完，早点睡'],[21,'21:00','平常的时间'],[22,'22:00','下班晚，到家再装']]},
 {k:'c',g:0,im:'watch',q:'出门前多久叫我',d:0,s:v=>v==.5?'提前半小时':v?'提前一个半小时':'提前一小时',l:x=>`出门前${x}叫我`,o:[[.5,'半小时','拿上就走'],[0,'一小时','赶早班的那天只提前半小时，多睡一会儿'],[1.5,'一个半小时','慢慢收拾']]},
 {k:'r',g:0,im:'phone',q:'从家到机场多久',d:60,l:x=>`从家到机场${x}`,o:[[30,'半小时','住得近'],[60,'一小时','平常按这个算'],[90,'一个半小时','住得远，或者常赶上堵车'],[120,'两小时','要换车']]},
 {k:'e',g:0,im:'ticket',q:'到机场要多早',d:0,l:x=>`到机场${x}`,o:[[-.5,'踩着点','国内提前 1.5 小时到，国外 2.5 小时'],[0,'平常','国内提前 2 小时到，国外 3 小时'],[1,'宽松点','国内提前 3 小时到，国外 4 小时']]},
 {k:'t',g:1,im:'coat',q:'怕冷还是怕热',d:0,s:v=>v?v<0?'怕冷':'怕热':'都还好',l:(x,v)=>v?x:'冷热都还好',o:[[-4,'怕冷','按再低 4 度配衣服'],[0,'都还好','按预报配'],[4,'怕热','按再高 4 度配衣服，防晒的照带']]},
 {k:'w',g:1,im:'shirt',q:'换洗的衣服',d:0,l:x=>`换洗的衣服${x}`,o:[[-1,'少带，路上洗','上衣最多 2 件，内衣袜子最多 3 套'],[0,'一天一换','上衣一天一件，内衣袜子多带一套'],[1,'再多带一套','上衣和内衣袜子都多一套，备着']]},
 {k:'x',g:1,im:'case',q:'箱子托不托运',d:0,l:x=>`箱子${x}`,o:[[0,'托运','到柜台交给他们'],[1,'不托运','液体每瓶不能超过 100 毫升，清单和要办的事里会写上']]},
 {k:'k',g:1,im:'lenses',q:'每次都带的',d:[],m:1},
 {k:'d',g:2,im:'hpack',q:'哪天有空',d:0,l:x=>`挑日子${x}`,o:[[0,'先看周末','周末不合适，再看平时'],[1,'只看周末','平时的日子不推荐'],[2,'哪天都行','哪天天气先合适，就推荐哪天']]},
 {k:'o',g:2,im:'bottle',q:'喜欢几点出门',d:0,l:x=>x=='平常'?'按平常时间出门':x+'出门',o:[[-1,'早一小时','路上人少，也凉快'],[0,'平常','每个去处按整理好的时间'],[1,'晚一小时','天黑前回不来的，还按平常的']]},
 {k:'g',g:2,im:'umbrella',q:'下小雨还去吗',d:0,l:x=>`下小雨${x}`,o:[[1,'照去','小雨也算适合。大雨、打雷还是会劝你别去'],[0,'看情况','小雨算凑合'],[-1,'不去','可能下雨的日子都不推荐']]},
 {k:'q',g:2,im:'hboots',q:'爬山走多快',d:'1',l:x=>`爬山${x=='普通'?'按普通脚程':'走'+x}`,o:[['.85','快','上山下山，时间少算一成半'],['1','普通','按平常脚程'],['1.25','慢一点','时间多算四分之一，出门和往回走都提早']]}];
/* 每次都带的：编号、什么时候装、只有过夜才放进去、是不是必带 */
const HBK=[['lenses','door',0,1],['makeup','door',0],['razor','door',1],['headset','night',0],['camera','night',0],['tablet','night',1],['laptop','door',1],['eyemask','night',1],['umbrella','night',0],['glasses','night',0],['pills','night',0],['watch','door',1]],hkN=i=>LIB.find(l=>l[0]==i)?.[1]||CAT[i].s||CAT[i].n;
/* 清单先照旧算一遍，再把习惯加进去 */
function hbKit(t,f){const o=f(),F=hb('t');if(F){const h0=HBO;HBO='t';const z=f();HBO=h0;for(const i in o)if(!z[i])o[i].w=`你${F<0?'怕冷':'怕热'}，${o[i].w||'多配的'}`}
 const N=t.near;if(N&&scn(t.s).mine)return o;const day=N&&t.a==t.b;
 for(const[i,w,z,m]of HBK)if(hb('k').includes(i)&&!(day&&z)&&!o[i]){const l=LIB.find(l=>l[0]==i),b=N&&NC[i]||CAT[i]||{n:l[1],u:'',bag:l[2]};o[i]={q:1,...b,bag:N?'pack':b.bag,t:w,must:m?1:0,w:'你每次都带',d:''}}
 if(!N&&hb('x')&&CITIES[t.to].dom!='hk')for(const i of['care','sunscreen'])if(o[i])o[i].w='每瓶不超过 100 毫升，才能带上飞机';return o}
function setHb(k,v){const h=HBD.find(h=>h.k==k);if(JSON.stringify(v)==JSON.stringify(h.d))delete U.hb[k];else U.hb[k]=v;
 /* 下雨的标准变了，不是天气变了，别弹「天气变了」 */if(k=='g')for(const t of TRIPS)if(t.near&&t.b>=NOW0&&!isD(t))t.vk=vdK(t);
 lg('hb',0,{h:k,x:h.m?v.length?'每次都带'+(v.length>3?v.slice(0,3).map(hkN).join('、')+`等 ${v.length} 样`:names(v.map(hkN))):'没有每次都带的了':h.l(h.o.find(o=>o[0]==v)[1],v)});if(TR&&TRIPS.includes(TR))use(TR);save()}
/* 卡片上那句回答 */
const hbA=h=>{const v=hb(h.k);if(h.m)return v.length?v.length>2?`${hkN(v[0])}等 ${v.length} 样`:v.map(hkN).join('、'):'还没选';return h.s?h.s(v):h.o.find(o=>o[0]==v)?.[1]||''},hbC=h=>U.hb[h.k]!=null;
/* ===== 改了会怎样：拿真的行程算给他看。还没有行程，就按去上海出差、去附近爬山算 ===== */
const hbFar=()=>ownT().find(t=>!t.near)||{id:'tmp0',...farN('shanghai','work')},hbIn=(t,f)=>{const r=within(t,f);if(t.id=='tmp0'){delete SS.tmp0;delete KT.tmp0}return r},
 /* 附近的拿常用的头一个目的来算 */hbS1=()=>scAll().find(k=>!scn(k).far&&!scn(k).mine&&plOf(scn(k)).length)||'hike',
 hbNr=(s,f)=>{const o=NB;try{NB=nbN(s);NB.f=lvHb(nbT());return f(nbT())}finally{NB=o}};
function hbDf(k,t){const A=kit(t);HBO=k;const B=kit(t);HBO='';const nm=o=>o.s||o.n,up=Object.keys(A).filter(i=>!B[i]).map(i=>nm(A[i])),dn1=Object.keys(B).filter(i=>!A[i]).map(i=>nm(B[i])),q=Object.keys(A).filter(i=>B[i]&&A[i].q!=B[i].q).map(i=>`${nm(A[i])} ${B[i].q} ${A[i].u||'件'}变 ${A[i].q} ${A[i].u||'件'}`),cut=L=>L.length>4?L.slice(0,4).join('、')+`等 ${L.length} 样`:names(L);return[up.length&&'多了'+cut(up),dn1.length&&'少了'+cut(dn1),...q.slice(0,3)].filter(Boolean).join('，')}
function hbFx(k){const far=hbFar(),go=t=>hbIn(t,()=>`去${CT().n}`);
 if(k=='n'){const t=ownT()[0]||far;return hbIn(t,()=>`去${CT().n}那趟，${md(STG.night.ds)}${STG.night.w} ${nt(STG.night.at)} 叫你${t.near?'装包':'装箱'}`)}
 if('cre'.includes(k)){const t=k=='c'?ownT()[0]||far:far;return hbIn(t,()=>`去${CT().n}那趟，${nt(STG.door.at)} 叫你，${nt(h24(leaveAt(t)))} 出门${t.near?'':`，${nt(t.f)} ${goW(t)}`}`)}
 if('tw'.includes(k)){const d=hbDf(k,far);return d?`${go(far)}那趟，${d}`:`${go(far)}那趟，清单不用变`}
 if(k=='x')return hb('x')?`${go(far)}那趟，要办的事里多一件：护肤品、防晒霜分装好`:`${go(far)}那趟，照平常装`;
 if(k=='k'){const d=hbDf(k,far);return hb('k').length?d?`${go(far)}那趟，${d}`:`${go(far)}那趟，这些本来就有`:'点上以后，每趟的清单里都有'}
 const s=k=='q'?'hike':hbS1(),c=scn(s);
 if(k=='d'){const b=bestOf(s);return b.v>0?`${c.n}，推荐${md(b.s)}${wk(b.s)}${NPL[b.k]?'去'+NPL[b.k].n:''}`:b.v<0?`${c.n}，天气还没取到，先推荐${md(b.s)}${wk(b.s)}`:`${c.n}，这十天没有合适的日子`}
 return hbNr(s,t=>{const n=CT_(t),P=planOf(t);if(k=='g'){const D=[...Array(10)].map((_,i)=>fitOf(s,t.to,dd(NOW0,i+1),t.two).v),a=D.filter(v=>v==2).length,b=D.filter(v=>v==1).length;return D.every(v=>v<0)?'天气还没取到，联网以后再看':`去${n}，这十天里有 ${a} 天适合${b?`、${b} 天凑合`:''}`}
  const r=h=>nt(hm(Math.round(h%24*6)/6));return`去${n}，${nt(t.f)} 出门${P.top?`，${r(P.top)} 左右到山顶`:''}，${P.two?wk(t.b)+' ':''}${r(P.home)} 左右到家`})}
const CT_=t=>CITIES[t.to].n;
/* ===== 改一项 ===== */
function hbS(k){const h=HBD.find(h=>h.k==k);if(!h)return;snd.soft();ov(`<div class="hbh"><span>${mk(h.im)}</span><h2>${h.q}</h2></div>${XB}${h.m?`<p class="hbp">点上的，出差、旅行和附近的清单里都会有。只有过夜才用的，当天来回不放。</p><div class="tls sel hbk">${HBK.map(([i])=>`<button class="tl" data-act="hbk" data-v="${i}" aria-pressed="${hb('k').includes(i)}"><span class="im">${mk(i)}</span><b>${hkN(i)}</b><i class="ck">${ic(I.ok)}</i></button>`).join('')}</div>`:`<div class="hbo" role="radiogroup" aria-label="${h.q}">${h.o.map(([v,l,x])=>`<button role="radio" data-act="hbv" data-k="${k}" data-v="${v}" aria-checked="${hb(k)==v}"><span><b>${l}</b><small>${x}</small></span><i class="ck">${ic(I.ok)}</i></button>`).join('')}</div>`}<p class="hfx" aria-live="polite"></p><button class="wide" data-act="close">好了</button>`,'sheet',{label:h.q,end:()=>rV()});hbE(k)}
const hbE=k=>{const e=$('.hfx');if(e)e.innerHTML=`<b>${ownT().length?'改完是这样':'比如这样'}</b>${esc(hbFx(k))}。`};
function hbV(b){const k=b.dataset.k,h=HBD.find(h=>h.k==k),v=h.o.find(o=>String(o[0])==b.dataset.v)[0];if(hb(k)==v)return snd.soft();setHb(k,v);snd.ok();$$('.hbo [role=radio]').forEach(e=>e.setAttribute('aria-checked',e==b));hbE(k)}
function hbK1(b){const i=b.dataset.v,L=[...hb('k')],n=L.indexOf(i);n<0?L.push(i):L.splice(n,1);setHb('k',HBK.map(x=>x[0]).filter(x=>L.includes(x)));n<0?snd.put(L.length%9):snd.soft();b.setAttribute('aria-pressed',n<0);hbE('k')}
/* ===== 用着用着记下的：没用上的，下次先不带；自己改过的清单 ===== */
const unL=()=>Object.keys(U.un).filter(i=>CAT[i]||CF.own.some(o=>o.id==i)),chN=()=>{const L=[CF,...Object.values(U.nc)],n=f=>L.reduce((s,c)=>s+f(c),0),own=n(c=>c.own?.length||0),no=n(c=>Object.keys(c.no||{}).length),must=n(c=>Object.values(c.must||{}).filter(Boolean).length),x=[own&&`加了 ${own} 样`,no&&`不带 ${no} 样`,must&&`改成必带 ${must} 样`].filter(Boolean);return x.slice(0,2).join('，')};
function unS(){const L=unL().map(i=>CAT[i]?{id:i,img:CAT[i].img||i,n:CAT[i].n}:CF.own.find(o=>o.id==i));ov(`<h2>上次没用上的</h2>${XB}${L.length?`<p style="margin:4px 0 6px">出差、旅行再建一趟的时候，先不放进清单。</p><ul class="unl">${L.map(i=>`<li>${mk(i.img)}<b>${esc(i.n)}</b><button class="lk3" data-act="unb" data-v="${i.id}">下次还带</button></li>`).join('')}</ul>`:'<p style="margin:10px 0 16px">还没有。回来以后点一下没用上的，下次就先不带了。</p>'}<button class="wide" data-act="close">好了</button>`,'sheet',{label:'上次没用上的',end:()=>rV()})}
/* ===== 「习惯」这一栏 ===== */
function paH(){const u=unL().length,c=chN(),n=HBD.filter(hbC).length;return HBG.map((g,i)=>`<h2 class="mh2">${g}</h2><div class="hbg">${HBD.filter(h=>h.g==i).map(h=>{const v=h.m&&hb('k').length?hb('k').slice(0,3):0;return`<button class="hbc${hbC(h)?' on':''}" data-act="hbs" data-v="${h.k}"><span class="hbi${v?' n'+v.length:''}">${v?v.map(i=>mk(i)).join(''):mk(h.im)}</span><small>${h.q}</small><b>${hbA(h)}</b></button>`}).join('')}</div>`).join('')+
 `<h2 class="mh2">用着用着记下的</h2><ul class="mel mel1"><li><button data-act="uns"><b>上次没用上的</b><span>${u?`${u} 样，下次先不带`:'还没有'}</span>${ic(I.go)}</button></li><li><button data-act="mylist"><b>改过的清单</b><span>${c||'还没改过'}</span>${ic(I.go)}</button></li>${U.sc.map(o=>`<li><button data-act="scmy" data-v="${o.id}"><b>${esc(o.n)}</b><span>自己定的目的</span>${ic(I.go)}</button></li>`).join('')}</ul>${n?`<button class="lk3 hbz" data-act="hbz">${n} 项都改回平常</button>`:''}`}
