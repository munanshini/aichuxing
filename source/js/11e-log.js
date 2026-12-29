/* ===== 操作记录：在这里做过什么。只存在这台手机上，最多留 200 条，能关、能清空 =====
   a 什么时候（按深圳时间），k 做了什么，i 哪一趟，n 去哪，c 几样，x 别的话；取消的那一趟整份留着（t、s），能放回来 */
const LGN=200,LGT=10,tsN=()=>{const s=szNow();return(SIM||s.slice(0,10))+s.slice(10,16)},tsM=s=>Date.parse(s+':00Z')/6e4;
/* 装东西、办事、改清单这种接连做的，一小时里合成一条 */
function lg(k,t,o={}){if(U.nl||t&&isD(t))return;const L=U.lg,a=tsN(),i=t?.id||'',p=L[0],near=p&&p.i==(i||undefined)&&tsM(a)-tsM(p.a)<60&&p.a.slice(0,10)==a.slice(0,10);
 if(near&&p.k==k){if(k=='put'||k=='todo'||k=='add'||k=='no'||k=='must'||k=='my'||k=='myx'||k=='do'){p.x=[...new Set([...p.x,...o.x])];p.a=a;return}if(k=='hb'&&p.h==o.h||k=='edit'||k=='go'||k=='city'||k=='home'||k=='say'||k=='card'&&p.x==o.x){Object.assign(p,o);p.a=a;return}}
 const e={a,k,...(i?{i,n:CITIES[t.to]?.n||t.pn||''}:{}),...o};L.unshift(e);let n=0;for(const x of L)if(x.t&&++n>LGT){delete x.t;delete x.s}L.length=Math.min(L.length,LGN)}
/* 又拿出来的，从那条里去掉；一样都不剩，这条就不留 */
function lgOut(t,id){const p=U.lg[0];if(p?.k!='put'||p.i!=t.id)return;p.x=p.x.filter(x=>x!=id);if(!p.x.length)U.lg.shift()}
const LGI={my:'plus',myx:'minus',do:'ok',new:'plus',link:'send',edit:'pen',drop:'x',undo:'undo',put:'case',todo:'todo',fly:'ok',spot:'back',cal:'cal',card:'send',stk:'ok',add:'plus',no:'minus',must:'list',reset:'undo',hb:'user',home:'map',go:'map',city:'map',sc:'plus',hotel:'bed',in:'user',out:'user',mv:'send',hdel:'x',say:'pen',set:'user'},
 L3=(x,u='样')=>x.length>3?`${x.slice(0,3).join('、')}等 ${x.length} ${u}`:names(x);
const lgS=e=>{const n=esc(e.n||''),x=e.x;return{new:()=>`建了去${n}的行程`,link:()=>`收到去${n}的行程`,edit:()=>`改了去${n}的行程`,drop:()=>`取消了去${n}的行程`,undo:()=>`把去${n}的行程放回来了`,put:()=>`去${n}，装好 ${x.length} 样`,todo:()=>`去${n}，办好 ${x.length} 件事：${esc(x.slice(0,3).join('、'))}${x.length>3?'等':''}`,fly:()=>`去${n}，东西都带齐了`,spot:()=>`从${n}回来前，四个地方都看过了`,cal:()=>`去${n}的提醒写进了手机日历`,card:()=>x=='l'?`复制了去${n}的链接`:`存了去${n}的卡片`,stk:()=>`拿到${n}的贴纸`,add:()=>`清单加了${esc(L3(x))}`,no:()=>`清单里不带${esc(L3(x))}了`,must:()=>`${esc(L3(x))}改成必带`,reset:()=>'清单恢复成预设',my:()=>`常带的加了${esc(L3(x))}`,myx:()=>`不再常带${esc(L3(x))}`,do:()=>`出门要做的加了${esc(L3(x,'件'))}`,hb:()=>`习惯改了：${esc(x)}`,home:()=>`住处换成${esc(x)}`,go:()=>`常用的目的选了 ${e.c} 个`,city:()=>`常去的城市选了 ${e.c} 座`,sc:()=>`自己定了一个目的：${esc(x)}`,hotel:()=>`在${esc(x)}的地图上标了酒店`,in:()=>`${esc(x)}登录（体验）`,out:()=>'退出登录',mv:()=>`从另一台手机搬过来${e.c?` ${e.c} 趟行程`:''}`,hdel:()=>`删掉了去${n}的记录`,say:()=>`给去${n}那趟写了一句`,set:()=>esc(x)}[e.k]?.()||''};
let LM1=60;
/* ===== 「记录」这一栏：按天分开，新的在上面 ===== */
function paL(){if(U.nl)return`<div class="mno"><b>记录关着</b><p>打开以后，建了、改了、取消了哪趟，装了几样，都会记在这里。</p><button class="wide" data-act="nl">打开记录</button></div>`;
 const L=U.lg.map((e,i)=>[e,i,lgS(e)]).filter(x=>x[2]);if(!L.length)return`<div class="mno">${mnM()}<b>还没有记录</b><p>建了、改了、取消了哪趟，装了几样，都会记在这里。只存在这台手机上。</p></div>`;let d='';
 return`<ul class="lgl">${L.slice(0,LM1).map(([e,i,s])=>{const D=e.a.slice(0,10),h=D!=d?(d=D,`<li class="lgd"><h2>${D==NOW0?'今天':D==dd(NOW0,-1)?'昨天':`${D.slice(0,4)!=NOW0.slice(0,4)?D.slice(0,4)+' 年 ':''}${md(D)}`}</h2></li>`):'',t=TRIPS.find(t=>t.id==e.i),in1=`<i>${ic(I[LGI[e.k]]||I.ok)}</i><span><b>${s}</b><small class="num">${nt(e.a.slice(11))}</small></span>`;
  return h+(e.t&&e.t.b>=NOW0&&!t?`<li><div>${in1}<button class="lgb1" data-act="lgb" data-v="${i}">放回来</button></div></li>`:t?`<li><button data-act="mtr" data-v="${t.id}">${in1}<img src="${tnS(t)}" alt="" loading="lazy"></button></li>`:`<li><div>${in1}</div></li>`)}).join('')}</ul>${L.length>LM1?'<button class="lk3 lgm" data-act="lgm">看更早的</button>':''}<div class="lgf"><p>只存在这台手机上，最多留 ${LGN} 条。</p><button class="lk3" data-act="lgc">清空记录</button></div>`}
/* 取消过的，从这里放回来，装到哪也一起回来 */
function lgB(i){const e=U.lg[i],t=e?.t;if(!t)return;if(TRIPS.some(x=>x.id==t.id||sameN(x,t)))return toast('这趟已经在行程里了');regN(t);TRIPS.push(t);if(e.s)SS[t.id]=e.s;delete e.t;delete e.s;CX=CX.filter(c=>c.to!=t.to);HID=t.id;lg('undo',t);save();rV();snd.ok();toast('放回来了')}
