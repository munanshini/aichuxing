/* ===== 没网也能用：网页本身、物品图和常去城市的照片、地图，还有短途要用的，都由 sw.js 存在手机里。怎么存、怎么换新版，写在 source/sw.js ===== */
const OFC='aichuxing-16',OFOK=LIVE&&'serviceWorker'in navigator&&'caches'in self;
const cityF=k=>[...BG[k].filter(Boolean).map(s=>s[0]),`m/${k}`,`m/${k}-far`,...PL[k].map((_,i)=>`p/${k}-${i+1}`)].map(f=>f+'.webp').filter((f,i,a)=>a.indexOf(f)==i);
/* 常去的，和还没回来的行程要去的 */
/* 短途：首页那排目的的小图人人都存；选过短途目的、或者建过短途的，再存住的城市那几处的小图、户外的物品图和短途的录音；要去的那几处存大图 */
const nearU=()=>U.go.some(k=>!SCN[k]?.far)||TRIPS.some(t=>t.near&&!isD(t)&&t.b>=NOW0)||U.sc.length>0,nearF=()=>{const F=new Set(scCo().map(k=>SCN[k]).filter(c=>!c.far).map(c=>c.im+'-s'));for(const o of U.sc)F.add('n/'+o.im+'-s');/* 「加常带的」那一页摆出来的 */for(const i of MYL.flatMap(g=>g[1]))if(NIT.includes(i))F.add('s/'+i);if(nearU()){for(const c of Object.values(SCN))for(const k of plOf(c))F.add('n/'+NPL[k].im+'-s');NIT.forEach(i=>[i,i+'-0',i+'-1'].forEach(f=>F.add('s/'+f)));F.add('s/trunk');F.add('s/hpack')}/* 常带的用了短途才有的图，也存 */for(const m of U.my)if(NIT.includes(m.g))[m.g,m.g+'-0',m.g+'-1'].forEach(f=>F.add('s/'+f));for(const t of TRIPS)if(t.near&&t.b>=NOW0&&!isD(t))F.add(BG[t.to]?.[0]?.[0]);F.delete(undefined);return[...F].map(f=>f+'.webp').concat(nearU()?[VFN]:[])};
/* 只有短途才用得上的物品图 */const NIT=[...new Set([...Object.keys(NC).map(k=>NC[k].img||k),...SLB.map(x=>x[0])])].filter(k=>!has(CAT,k)&&!LIB.some(l=>l[0]==k));
/* 示例那座城市不存，免得白费流量 */const oflC=()=>ORDER.filter(k=>U.cities.includes(k)||TRIPS.some(t=>t.to==k&&t.b>=NOW0&&!isD(t)));
let OFF0=new Set,OFB=0,OFE=0,OFN=0,ofW='';/* 存好的文件、总字节、出错没有、正在存几批 */
const oflHas=k=>cityF(k).every(f=>OFF0.has(f)),oflT=k=>!WEB?'地图没网也能看':oflHas(k)?'照片和地图存好了，没网也能看':'配好了地图';
const rOfn=()=>$$('.ofn',P).forEach(e=>{const t=oflT(e.dataset.c);if(e.textContent!=t)e.textContent=t});
async function oflKeys(){if(!OFOK)return[];try{if(!await caches.has(OFC))return[];const c=await caches.open(OFC),K=await c.keys(),b=new URL('./',location).pathname;OFF0=new Set(K.map(r=>new URL(r.url).pathname.replace(b,'')));rOfn();return[c,K]}catch{return[]}}
/* 真的占了多少：把存着的每个文件加起来 */
async function oflSize(){const[c,K]=await oflKeys();if(!c)return OFB=0;let n=0;try{for(const k of K){const r=await c.match(k);if(r)n+=(await r.blob()).size}}catch{}return OFB=n}
const mb=n=>(n/1048576).toFixed(1)+' MB',oflOk=()=>OFF0.has('index'),oflN=()=>nearF().every(f=>OFF0.has(f)),oflS=()=>{const L=oflC(),n=L.filter(oflHas).length;return!OFOK?'这里存不了':OFN&&(!oflOk()||n<L.length)?'正在存':!oflOk()?'还没存好':L.length?`${n==L.length?`${n} 座城市`:`${n}/${L.length} 座城市`}，${mb(OFB)}`:`存好了，${mb(OFB)}`};
/* 省流量模式下不自动存，在「我的」里可以手动存 */
let ofT;function oflSync(force){if(!OFOK)return;const w=oflC().join()+'|'+nearF().join();if(!force&&w==ofW)return;if(!force&&navigator.connection?.saveData)return;ofW=w;clearTimeout(ofT);ofT=setTimeout(oflGo,force?0:900)}
async function oflGo(){OFN++;try{await navigator.serviceWorker.register('sw.js',{updateViaCache:'none'});const r=await navigator.serviceWorker.ready,C1=new MessageChannel;await new Promise((y,n)=>{C1.port1.onmessage=e=>y(OFE=e.data?.ok?0:1);setTimeout(n,18e4);r.active.postMessage({want:[...oflC().flatMap(cityF),...nearF(),VF]},[C1.port2])});if(!OFE&&!/Firefox/.test(navigator.userAgent))navigator.storage?.persist?.().catch(()=>{})}catch{OFE=1}finally{OFN--;if(OFE)ofW='';await oflSize();const a=$('#ofs');if(a)a.textContent=oflS();if($('#ofd'))$('#ofd').innerHTML=ofdH()}}
const ofdH=()=>{const L=oflC(),bad=!OFN&&(!oflOk()||!oflN()||L.some(k=>!oflHas(k)));return`<ul class="memo b"><li><span>网页和物品图</span><b>${oflOk()?'存好了':OFN?'正在存':'还没存好'}</b></li>${L.map(k=>`<li><span>${CITIES[k].n}</span><b>${oflHas(k)?'照片和地图存好了':OFN?'正在存':'还没存好'}</b></li>`).join('')}${nearU()?`<li><span>短途</span><b>${oflN()?'照片和户外用品图存好了':OFN?'正在存':'还没存好'}</b></li>`:''}</ul><p class="nb">${OFB?`一共占 ${mb(OFB)}。`:''}断了网也能打开、装东西、看地图。天气要联网才会更新。${IOS?'iPhone 上一周多没打开，系统可能会清掉，出发前一天再打开一次最稳。':'手机空间不够时，系统可能会清掉，出发前再打开看一眼。'}</p>${bad?'<button class="wide" data-act="ofg">再存一次</button>':''}`};
function oflS2(){popAll();if(OFOK){ov(`<h2>没网也能用</h2>${XB}<div id="ofd">${ofdH()}</div>`,'sheet',{label:'没网也能用'});return oflSize().then(()=>{if($('#ofd'))$('#ofd').innerHTML=ofdH()})}
 ov(`<h2>没网也能用</h2>${XB}<p style="margin:8px 0 14px">${INWX?`微信里存不了，断网就打不开。${IOS?'复制链接，换到 Safari 打开':'点右上角的 ···，选「在浏览器打开」，或者复制链接去浏览器粘贴'}，就能存下来，断网也能装箱、看地图。`:'这个浏览器存不了网页。换成手机自带的浏览器打开，就能存下来。'}</p><p class="nb">链接会把你的行程和清单一起带过去，只发给自己。</p><button class="wide" data-act="mvc">复制链接</button>`,'sheet',{label:'没网也能用'})}
/* 网慢的时候，先拿出来的是存着的旧网页。后台取到新版以后，在首页或者「我的」说一声，点一下就换上，行程和装到哪都在 */
const VER=$('meta[name=ver]')?.content||'';let NV=0;function nvB(){if(NV<1||V!='home'&&V!='me'||OV.length||$('.fs',P)||UB)return;NV--;undoB('有新版了，行程和清单都在',()=>{save();location.reload()},12e3,'换上')}
if(OFOK)navigator.serviceWorker.addEventListener('message',e=>{const v=e.data?.fresh;if(typeof v=='string'&&v!=VER){NV=2;nvB()}});
if(OFOK)oflKeys();
if(OFOK){let had=!!navigator.serviceWorker.controller;/* 新版接手以后，照着新的清单再存一遍 */navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had)oflSync(1);had=true})}
