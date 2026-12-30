/* ===== 任意城市 =====
   15 座有整套资料（实景照片、地图、去处、当地礼仪、贴纸）；另外五百多座只有坐标、时区、插座和平常的冷热，在 00b-cities.js，标 lite。
   lite 的城市照样按天气配清单、叫人、算时差，没有的那几样页面上写明没有。
   再搜不到的自己写，记在 U.cu：{编号: [名字, 冷热, 国内写 cn 国外留空, 比国内快几小时]}，没有预报，按自己选的冷热配 */
const CLS=CLZ.split(';').map(s=>s.split('/').map(a=>a.split(',').map(Number))),LITE=[],capA=s=>s.replace(/^./,c=>c.toUpperCase()),
 /* 车票上写的拼音：西安是 Xi'an */pyE=p=>capA(p.split(' ').map((s,i)=>i&&/^[aeo]/.test(s)?"'"+s:s).join('')),
 litC=(k,o)=>CITIES[k]={en:'',py:'',c:'',air:'',fly:0,rules:[],docs:[],visa:[''],wear:'',lite:1,...o},ll2=s=>s.split(',').map(Number);
for(const l of CN2.split('\n')){const[k,n,py,ll,c,air,cl,f]=l.split('|');litC(k,{n,py,en:pyE(py),c:c||'中国',dom:'cn',tz:'Asia/Shanghai',ll:ll2(ll),air,clim:CLS[cl],sun:f.includes('s')?1:0,inl:f.includes('o')?0:1});LITE.push(k)}
for(const l of CW2.split('\n')){const[k,n,,ll,c,air,cl,f,pg,tz,py]=l.split('|');litC(k,{n,py,en:capA(k),c,...(f.includes('h')?{dom:'hk'}:f.includes('t')?{dom:'tw'}:{}),tz,ll:ll2(ll),air,clim:CLS[cl],pg,sun:f.includes('s')?1:0,/* 1 清真寺多，2 佛寺多 */cover:f.includes('c')?1:f.includes('b')?2:0,as:f.includes('a')?1:0});LITE.push(k)}
/* 有整套资料的那 15 座，也能用拼音搜 */
for(const[k,p]of Object.entries({dubai:'di bai',barcelona:'ba sai luo na',singapore:'xin jia po',tokyo:'dong jing',bangkok:'man gu',seoul:'shou er',london:'lun dun',paris:'ba li',newyork:'niu yue',hongkong:'xiang gang',beijing:'bei jing',shanghai:'shang hai',chengdu:'cheng du',harbin:'ha er bin',sanya:'san ya'}))CITIES[k].py=p;
/* 插座：g 英标，f 两圆孔，a 扁两脚，i 和国内一样，j 瑞士，d 印度，m 南非，n 巴西，x 几种混着用，u 自己写的 */
const PGT={g:['当地是英标三孔','英标三孔，国内插头要转换'],f:['当地是两圆孔','两圆孔，国内扁插头要转换'],a:['两脚的能直接插，电脑三脚的要转换','扁两脚的能直接插，三脚的要转换'],i:['','和国内的三脚插头差不多，多数能直接插'],j:['当地是瑞士三孔','瑞士三孔，两圆脚的也能插，国内扁插头要转换'],d:['当地是圆三孔','圆三孔，国内插头要转换'],m:['当地是大圆三孔','大圆三孔，国内插头要转换'],n:['当地是巴西三圆孔','巴西三圆孔，国内扁插头要转换'],x:['当地几种插座混着用，带万能的','几种插座混着用，带一个万能转换插头最稳'],u:['当地插座不确定，带万能的','出发前查一下，拿不准就带一个万能转换插头']};
/* 自己写的城市：那边多冷。最高、最低各一个数，只用来配清单 */
const ZNS={ice:['零下',-6,-16,'零下十来度'],cold:['冷',9,2,'几度'],mild:['不冷不热',21,13,'十几二十度'],hot:['热',32,25,'三十度上下']},
 regU=k=>{const u=U.cu?.[k];if(!u||CITIES[k])return;const[n,z,g,o]=u,[,h,l]=ZNS[z],u8=8+(+o||0),A=v=>Array(12).fill(v);litC(k,{n,c:g?'国内':'国外',...(g?{dom:'cn',tz:'Asia/Shanghai'}:{tz:'Etc/GMT'+(u8>0?'-'+u8:u8<0?'+'+-u8:'')}),ll:null,clim:[A(h),A(l),A(6),[]],cu:z,pg:'u',inl:1})},
 addU=(n,z,g,o)=>{const k='u'+h36([n,z,g,o].join());U.cu[k]=[n,z,g,o];regU(k);return k},
 /* 外面来的一座自己写的，一项一项核对 */okCu=a=>{if(!Array.isArray(a))return'';const n=okS(a[0],12).replace(/[<>]/g,''),g=a[2]=='cn'?'cn':'',o=g?0:okN(a[3],-20,6)||0;return n&&has(ZNS,a[1])?addU(n,a[1],g,o):''},
 cuP=k=>CITIES[k]?.cu?U.cu[k]:k,
 /* 去得了的城市：15 座、更多城市、自己写的。附近的去处和住的城市不算 */okTo=k=>Array.isArray(k)?okCu(k):typeof k=='string'&&has(CITIES,k)&&(ORDER.includes(k)||LITE.includes(k)||CITIES[k].cu)?k:'',isLite=k=>!!CITIES[k]?.lite;
/* ===== 从哪出发：跟着「住在哪」走。国内和港澳的城市都能住，时间都是一样的 ===== */
const HOMK={shenzhen:'c4403','@guangzhou':'c4401','@hangzhou':'c3301','@shanghai':'shanghai','@hongkong':'hongkong','@beijing':'beijing','@chengdu':'chengdu'},
 /* 住的城市 → 当目的地时的编号；反过来 */hmK=()=>HOMK[hcK()]||hcK(),toH=k=>Object.keys(HOMK).find(h=>HOMK[h]==k)||k,hmN=()=>HOME[hcK()][0],
 regH=k=>{const c=CITIES[k];if(k&&!HOME[k]&&c&&(c.dom=='cn'||c.dom=='hk')&&!c.cu)HOME[k]=[c.n,c.ll,c.clim,c.inl||k=='harbin'?1:0];return HOME[k]};
const kmT=(a,b)=>{const r=Math.PI/180,x=Math.sin((b[0]-a[0])*r/2)**2+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.sin((b[1]-a[1])*r/2)**2;return 12742*Math.asin(Math.min(1,Math.sqrt(x)))},dstH=k=>CITIES[k].ll?kmT(HOME[hcK()][1],CITIES[k].ll):0,
 /* 大概飞几个小时。从深圳出发的那 15 座是查过的，别的按直线距离估 */flyH=k=>{const c=CITIES[k];return hcK()=='shenzhen'&&c.fly?c.fly:c.ll?Math.max(1,Math.round((dstH(k)/850+.6)*2)/2):0};
/* ===== 怎么去：p 飞机，r 高铁，c 开车或者过关。1.11 以前建的没记过，照旧算 ===== */
const WAY={p:{n:'飞机',go:'起飞',at:'机场',im:'plane',fl:'plane-f',top:.142,see:'看起飞'},r:{n:'高铁',go:'发车',at:'车站',im:'train',fl:'train',top:.212,see:'看发车'},c:{n:'开车',go:'出发',at:'',im:'bus',fl:'bus',top:.236,see:'看出发'}},
 wayOf=t=>t.v||(CITIES[t.to]?.dom=='hk'?'c':'p'),wy=t=>WAY[wayOf(t)],/* 过关：一头在内地，一头在港澳 */gkOf=k=>(CITIES[k].dom=='hk')!=(CITIES[hmK()].dom=='hk')&&CITIES[k].dom!='tw'&&!!CITIES[k].dom,hnK=k=>k=='sanya'||/^c46/.test(k),
 /* 能选哪几种 */waysOf=k=>!CITIES[k].dom||CITIES[k].dom=='tw'?['p']:['p','r','c'],wayN=(v,k)=>v=='c'&&gkOf(k)?'过关':WAY[v].n,
 /* 先替他选好：上次怎么去的，这次还怎么去；没去过的看远近，八百公里以内坐高铁，隔着海的坐飞机，过关的看离口岸近不近 */
 wayDef=k=>{const c=CITIES[k],W=waysOf(k),l=TRIPS.filter(t=>!t.near&&!isD(t)&&t.to==k&&t.v).at(-1)?.v;if(W.length<2)return'p';if(l)return l;if(c.cu)return'r';if(c.dom=='hk'&&CITIES[hmK()].dom=='hk')return'c';const d=dstH(k);if(gkOf(k)&&d<200)return'c';return hnK(k)!=hnK(hmK())||d>=800||k=='macau'?'p':'r'};
/* 票面上城市名下面那一行：飞机写机场代码，高铁和开车写拼音 */
const stC=(k,v='p')=>{const c=CITIES[k];return v=='p'&&c.air?c.air.slice(0,3):c.en||''},tagC=k=>{const c=CITIES[k];return c.air.slice(0,3)||(c.py?c.py.split(' ').map(s=>s[0]).join('').toUpperCase().slice(0,3):c.n.slice(0,1))};
/* 没有整理过穿着的，按那几天的冷热说一句 */
const wearOf=(k,S0)=>CITIES[k].wear||{ice:'外面冷、屋里暖，一层一层穿，进屋好脱',cold:'早晚冷，外套里面多穿一层',mild:'早晚凉，随身带件薄外套',hot:'白天热，屋里冷气足，带件薄外套'}[zoneOf(clim(k,S0))];
/* ===== 搜城市：中文、拼音、拼音首字母、英文、省和国家都认 ===== */
const HOTC='c4401 c4403 c3301 c3201 c3205 c4201 c6101 c5001 c4301 c3502 c3702 c5301 c1201 c4101 c2102 c3302 c3501 c4503 c5201 c4501 c4601 c5307 c5329 c3202'.split(' '),HOTW='osaka kyoto kualalumpur phuket bali chiangmai jeju macau sydney losangeles sanfrancisco istanbul rome madrid amsterdam munich'.split(' ');
const qZ=s=>s.toLowerCase().normalize('NFKC').replace(/[\s'’·.\-]/g,''),
 srchC=(q,home)=>{q=qZ(q);if(!q)return[];const za=/^[a-z]+$/.test(q),R=[];for(const k of[...ORDER,...LITE,...Object.keys(U.cu)]){const c=CITIES[k];if(!c||home&&(c.cu||c.dom!='cn'&&c.dom!='hk'))continue;let s=9;if(za){const p=c.py.replace(/ /g,''),i=c.py.split(' ').map(x=>x[0]).join(''),e=qZ(c.en);s=p==q||e==q||i==q?0:p.startsWith(q)||e.startsWith(q)?1:i.startsWith(q)&&q.length>1?2:q.length>2&&(p.includes(q)||e.includes(q))?4:9}else s=c.n==q?0:c.n.startsWith(q)?1:c.n.includes(q)||q.length>1&&q.startsWith(c.n)?2:c.c.startsWith(q)?5:c.c.includes(q)?6:9;if(s<9){const h=ORDER.includes(k)?-1:[...HOTC,...HOTW].indexOf(k);R.push([s*1e3+(h<0?ORDER.includes(k)?0:500:h+1)+(/^c\d{6}$/.test(k)?200:0),k])}}return R.sort((a,b)=>a[0]-b[0]).map(x=>x[1])};
