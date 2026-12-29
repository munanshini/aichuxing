/* ===== 滚轮：几点、多久、提前几天，都自己转出来 =====
   whl(e,cols,val,f)：cols 每列 {l 念出来叫什么, v 有哪些字, u 后面的单位, c 冒号}，val 现在停在第几个，f 停稳以后叫一声。返回 to(val)，点了常用的那几个就转过去；now() 马上算数 */
const WHH=44;
function whl(e,cols,val,f){let V0=[...val],t;e.className='whl';e.innerHTML=cols.map(c=>`${c.c?`<u aria-hidden="true">${c.c}</u>`:''}<div class="wc" role="listbox" tabindex="0" aria-label="${c.l}">${c.v.map((x,i)=>`<button role="option" tabindex="-1" data-i="${i}">${x}</button>`).join('')}</div>${c.u?`<i>${c.u}</i>`:''}`).join('');
 const C=$$('.wc',e),B=C.map(c=>[...c.children]),at=j=>clamp(Math.round(C[j].scrollTop/WHH),0,B[j].length-1),mark=j=>{const i=at(j);if(C[j].dataset.i==i)return 0;C[j].dataset.i=i;B[j].forEach((b,k)=>b.setAttribute('aria-selected',k==i));return 1},
  go=(j,i,q)=>C[j].scrollTo({top:clamp(i,0,B[j].length-1)*WHH,behavior:q||still()?'auto':'smooth'}),end=()=>{if(!e.isConnected)return;const v=C.map((_,j)=>at(j));if(v.join()==V0.join())return;V0=v;f(v)};
 C.forEach((c,j)=>{go(j,val[j],1);mark(j);
  /* 转的时候一格一声，停稳了才算数 */c.onscroll=()=>{if(mark(j)&&e.dataset.on)snd.lit(2);clearTimeout(t);t=setTimeout(end,130)};
  c.onclick=q=>{const b=q.target.closest('button');if(b)go(j,+b.dataset.i)};
  c.onkeydown=q=>{const d={ArrowUp:-1,ArrowDown:1,PageUp:-5,PageDown:5}[q.key];if(!d)return;q.preventDefault();go(j,at(j)+d,1)}});
 e.onpointerdown=()=>e.dataset.on=1;return{to:v=>{V0=[...v];C.forEach((c,j)=>go(j,v[j]))},/* 还在转就关掉了，转到哪算哪 */now:()=>{clearTimeout(t);end()}}}
/* 值有三种写法：21:00 是几点，数字是多少分钟，3/20:00 是提前几天、几点。滚轮跟着写法变；原来不是整 5 分的，那一格也摆上 */
const pkM=m=>[...new Set([...Array(12)].map((_,i)=>i*5).concat(m))].sort((a,b)=>a-b),pkC=(v,o)=>{if(typeof v=='number'){const M=pkM(v%60),H=[0,1,2,3,4,5,6];return{cols:[{l:'小时',v:H,u:'小时'},{l:'分钟',v:M,u:'分钟'}],to:v=>[Math.min(6,v/60|0),M.indexOf(v%60)],of:i=>clamp(H[i[0]]*60+M[i[1]],o.lo||5,360)}}
 const d=v.includes('/'),t=v.split('/').at(-1),M=pkM(+t.slice(3)),[h0,h1]=o.h||[0,23],H=[...Array(h1-h0+1)].map((_,i)=>h0+i),T1=[{l:'几点',v:H.map(pad)},{l:'几分',v:M.map(pad),c:':'}],h=i=>pad(H[i[0]])+':'+pad(M[i[1]]),p=t=>[clamp(+t.slice(0,2)-h0,0,H.length-1),M.indexOf(+t.slice(3))];
 return d?{cols:[{l:'提前几天',v:[...Array(14)].map((_,i)=>i+1),u:'天前'},...T1],to:v=>[v.split('/')[0]-1,...p(v.split('/')[1])],of:i=>`${i[0]+1}/${h(i.slice(1))}`}:{cols:T1,to:p,of:h}};
/* 选时间的弹层：q 问什么，v() 现在的值，show(v) 滚轮上摆哪个，c() 常用的几个，set(v) 改，fx() 改完会怎样 */
let PKO;
function pickT(o){snd.soft();o.show??=v=>v;PKO=o;ov(`<div class="hbh">${o.im?`<span>${mk(o.im)}</span>`:''}<h2>${esc(o.q)}</h2></div>${XB}${o.top?`<div class="pkt">${o.top}</div>`:''}<div id="pkw"></div><div class="pkc" id="pkc" role="group" aria-label="常用的"></div>${o.note?`<p class="hbp">${o.note}</p>`:''}<p class="hfx" aria-live="polite"></p><button class="wide" data-act="close">好了</button>`,'sheet',{label:o.q,end:()=>{o.go.now();PKO=0;o.end?.()}});pkW();pkR()}
function pkW(){const o=PKO,k=pkC(o.show(o.v()),o);o.k=k;o.go=whl($('#pkw'),k.cols,k.to(o.show(o.v())),i=>{const v=k.of(i);if(k.to(v).join()!=i.join())o.go.to(k.to(v));if(v!==o.v()){o.set(v);pkR()}})}
function pkR(){const o=PKO;$('#pkc').innerHTML=(o.C=o.c()).map(([l,v],i)=>`<button data-act="pkq" data-v="${i}" aria-pressed="${v===o.v()}">${l}</button>`).join('');$('.hfx').innerHTML=`<b>${ownT().length?'改完是这样':'比如这样'}</b>${esc(o.fx())}。${calN()}`}
/* 写进过手机日历的，改了时间要重新写 */const calN=()=>ownT().some(t=>t.cal)?'手机日历里写过的还是旧时间，要去那一趟的「到点叫你」重新写一次。':'';
Object.assign(AM,{pkq:b=>{const o=PKO,v=o.C[b.dataset.v][1];if(v===o.v())return snd.soft();o.set(v);snd.ok();const s=o.show(v);/* 滚轮上没有这一格，就重新摆 */if(o.k.to(s).includes(-1))pkW();else o.go.to(o.k.to(s));pkR()},
 hbz2:b=>{$$('[data-act=hbz2]').forEach(e=>{e.setAttribute('aria-selected',e==b);e.setAttribute('aria-checked',e==b)});PKO.sw(b.dataset.v);snd.soft();pkW();pkR()},
 /* 「到点叫你」里只改这一趟的 */lkt:b=>{const k=b.dataset.v,s=STG[k];pickT({q:`${s.n}，几点叫`,v:()=>T(k),c:()=>[[`原来的 ${s.at}`,s.at]],set:v=>{v==s.at?delete S.tm[k]:S.tm[k]=v;hit();save()},fx:()=>`只改去${CT().n}这一趟，${s.d}${s.w} ${nt(T(k))} 叫你`,end:()=>{const e=$('.lk .tm');if(e)e.textContent=T(k)}})},
 /* 短途几点出门 */nbtm:()=>pickT({q:'几点出门',v:()=>NB.f,h:[4,20],c:()=>{const f=plc(nbT()).leave||'09:00';return[[`这里平常 ${nt(f)}`,f]]},set:v=>{NB.f=v;nbF();nbR()},fx:()=>{const t=nbT(),P=planOf(t);return P.over?`${nt(NB.f)} 出门，天黑前下不来，最晚 ${hm(P.late)} 出门`:`${nt(NB.f)} 出门，${P.two?wk(t.b)+' ':''}${hm(P.home)} 左右到家`}})});
