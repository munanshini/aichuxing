/* ===== 日期、时差、天气 ===== */
const dz=s=>Date.parse(s+'T00:00:00Z'),dd=(s,n)=>new Date(dz(s)+n*864e5).toISOString().slice(0,10),dn=(a,b)=>Math.round((dz(b)-dz(a))/864e5),wk=s=>'周'+'日一二三四五六'[new Date(dz(s)).getUTCDay()],md=s=>`${+s.slice(5,7)}月${+s.slice(8)}日`,sl=s=>`${+s.slice(5,7)}/${+s.slice(8)}`,hh=t=>{const[h,m]=t.split(':').map(Number);return h+m/60},nt=t=>t.replace(/^0/,'');
const pad=n=>String(n).padStart(2,'0'),hm=h=>{const m=Math.round(h*60);return pad((m/60|0)%24)+':'+pad(m%60)};
/* 目的地比深圳快几小时，按那一天的夏令时算 */
const OFM={},off=(k,s)=>OFM[k+s]??=(()=>{const d=new Date(s+'T12:00:00Z'),f={};for(const p of new Intl.DateTimeFormat('en-US',{timeZone:CITIES[k].tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric'}).formatToParts(d))f[p.type]=+p.value;return(Date.UTC(f.year,f.month-1,f.day,f.hour,f.minute)-d)/36e5-8})();
/* 有预报用预报，没有就用往年同期。old 为真时只看往年同期。预报怎么取，在 13a-live.js */
const wx=(k,s,old)=>{const i=dn(SNAP.from,s),a=old?0:SIM?i>=0&&SNAP.d[k]?.[i]:liveOf(k,s);if(a)return{hi:a[0],lo:a[1],pop:a[2],w:a[3],mm:a[4]||0,live:1,wd:a[5],g:a[6],c:a[7]};const c=CITIES[k].clim,m=+s.slice(5,7)-1,p=Math.round(c[2][m]/30*100);return{hi:c[0][m],lo:c[1][m],pop:p,w:p<20?'clear':p<38?'partly':p<52?'cloudy':c[0][m]<2?'snow':'rain'}};
const span=t=>[...Array(Math.min(dn(t.a,t.b)+1,14))].map((_,i)=>dd(t.a,i));
const clim=(k,S,old)=>{const W=S.map(s=>wx(k,s,old));return{hi:Math.max(...W.map(w=>w.hi)),lo:Math.min(...W.map(w=>w.lo)),pop:Math.max(...W.map(w=>w.pop)),live:W.every(w=>w.live),n:W.filter(w=>w.live).length}};
/* 清单按哪份天气配的：建好那一刻记在行程上（t.w：最高、最低、降水、有几天是预报），之后预报再变也不会悄悄换掉清单 */
const qOf=t=>t.w?{hi:t.w[0],lo:t.w[1],pop:t.w[2]}:clim(t.to,span(t),!SIM&&t.id=='demo'),pin=(t,old)=>{const q=clim(t.to,span(t),old);t.w=[q.hi,q.lo,q.pop,q.n];if(t.near)pinN(t,old);return t},/* 示例行程：不收贴纸，不记习惯，有了真行程就收起来 */isD=t=>t.id=='demo'||t.id=='near0';
/* 冷热分四档，决定箱子里摆哪几样 */
const zoneOf=q=>q.lo<=-5?'ice':q.hi>=25?'hot':q.lo<=10?'cold':'mild';
const deg=n=>n<0?`零下 ${-n}°`:`${n}°`,/* 几度、几度到几度 */dgr=n=>n<0?`零下 ${-n} 度`:`${n} 度`,rng=(a,b)=>a<0?`${dgr(a)}到${b<0?dgr(b):` ${b} 度`}`:`${a} 到 ${b} 度`,low=n=>n<0?`最低零下 ${-n}°`:`最低 ${n}°`,goW=t=>t.near?'出门':CITIES[t.to].dom=='hk'?'出发':'起飞';
/* ===== 所有物品：n 名字，s 箱内短名，q 数量，w 为什么带，bag 放哪，t 什么时候装，must 必带 ===== */
const CAT={
 adapter:{n:'转换插头',u:'个',bag:'case',t:'night',must:1},
 shirt:{n:'长袖衬衫',u:'件',bag:'case',t:'night'},tee:{n:'短袖 T 恤',s:'T 恤',u:'件',bag:'case',t:'night'},knit:{n:'薄针织衫',u:'件',bag:'case',t:'night'},cardigan:{n:'针织开衫',u:'件',bag:'case',t:'night'},blazer:{n:'西装外套',u:'件',w:'见客户那天穿',bag:'case',t:'night'},coat:{n:'大衣',u:'件',bag:'case',t:'night'},down:{n:'羽绒服',u:'件',bag:'case',t:'night'},thermal:{n:'保暖内衣',u:'套',bag:'case',t:'night'},
 skirt:{n:'过膝长裙',u:'条',bag:'case',t:'night'},dress:{n:'连衣裙',u:'条',w:'凉快，也不占地方',bag:'case',t:'night'},shorts:{n:'短裤',u:'条',w:'白天热，走路穿',bag:'case',t:'night'},trousers:{n:'西裤',u:'条',w:'和衬衫都能搭',bag:'case',t:'night'},swim:{n:'泳衣',u:'套',w:'酒店泳池和海边都用得上',bag:'case',t:'night'},
 under:{n:'内衣裤和袜子',s:'内衣袜子',u:'套',w:'比天数多带一套',bag:'case',t:'night'},loafer:{n:'乐福鞋',u:'双',w:'配西裤，见客户穿',bag:'case',t:'night'},boots:{n:'雪地靴',u:'双',w:'路面有冰，底要防滑',bag:'case',t:'night'},sandals:{n:'凉鞋',u:'双',w:'脱鞋进殿、去沙滩都方便',bag:'case',t:'night'},sneaker:{n:'轻便运动鞋',s:'运动鞋',u:'双',w:'一天走一两万步也不累',bag:'case',t:'night'},
 scarf:{n:'围巾',u:'条',w:'风大，脖子先暖',bag:'case',t:'night'},gloves:{n:'手套',u:'双',w:'在外面看手机也冷',bag:'case',t:'night'},beanie:{n:'毛线帽',u:'顶',w:'盖住耳朵',bag:'case',t:'night'},hat:{n:'遮阳帽',u:'顶',w:'比防晒霜省事',bag:'case',t:'night'},umbrella:{n:'折叠伞',u:'把',bag:'case',t:'night'},
 warm:{n:'暖宝宝',u:'片',img:'pouch',w:'贴在衣服外面，别贴皮肤',bag:'case',t:'night'},sunscreen:{n:'防晒霜',u:'支',w:'日照强，选 SPF50',bag:'case',t:'night'},
 brush:{n:'牙刷牙膏',u:'套',d:'刷完牙就放进来',bag:'case',t:'door'},care:{n:'护肤品',u:'包',w:'今晚还要用',d:'用完就放进来',bag:'case',t:'door'},
 passport:{n:'护照',u:'本',w:'有效期要超过 6 个月',bag:'pack',t:'night',must:1},laptop:{n:'电脑和电源',s:'电脑',u:'套',w:'今晚可能还要用',d:'昨晚用过，看看书桌上',bag:'pack',t:'door',must:1},charger:{n:'充电器和线',s:'充电器',u:'套',w:'今晚手机还要充电',d:'昨晚充过电，看看插座上',bag:'pack',t:'door',must:1},power:{n:'充电宝',u:'个',w:'只能随身带，不能托运',bag:'pack',t:'door'},
 pillow:{n:'颈枕',u:'个',bag:'pack',t:'night'},bottle:{n:'空水杯',u:'个',w:'过了安检再接水',bag:'pack',t:'night'},pills:{n:'常用药',u:'份',bag:'pack',t:'night'},masks:{n:'口罩和湿纸巾',s:'口罩湿巾',u:'包',w:'飞机上用',bag:'pack',t:'night'},glasses:{n:'墨镜',u:'副',w:'白天日照强',bag:'pack',t:'night'},cards:{n:'名片',u:'盒',bag:'pack',t:'night'},pen:{n:'中性笔',u:'支',w:'入境填表用',bag:'pack',t:'night'},
 idcard:{n:'身份证',u:'张',bag:'body',t:'door',must:1},phone:{n:'手机',u:'部',w:'出门最后一眼',bag:'body',t:'door',must:1},keys:{n:'钥匙',u:'串',w:'回来还要开门',bag:'body',t:'door',must:1},wallet:{n:'钱包',u:'个',w:'银行卡和一点现金',bag:'body',t:'door',must:1}};
const PLUG={dubai:'当地是英标三孔',barcelona:'当地是两圆孔',singapore:'当地是英标三孔',tokyo:'两脚的能直接插，电脑三脚的要转换',bangkok:'两脚的多数能插，电脑三脚的要转换',seoul:'当地是两圆孔',london:'当地是英标三孔',paris:'当地是两圆孔',newyork:'两脚的能直接插，电脑三脚的要转换',hongkong:'当地是英标三孔'},SOFT=['tokyo','bangkok','newyork'];
/* 按目的地、日期、天气和出差还是旅行，配一份清单 */
function kit(t,q=qOf(t)){if(t.near)return nkit(t,arguments.length>1);return hbKit(t,()=>kit0(t,q))}
/* F 是怕冷怕热挪的几度，fl 是挪过以后的最低温；W 是换洗衣服多带还是少带。写出来的度数一直是真的 */
function kit0(t,q){const c=CITIES[t.to],n=dn(t.a,t.b)+1,F=hb('t'),fl=q.lo+F,z=zoneOf({hi:q.hi+F,lo:fl}),zr=zoneOf(q),W=hb('w'),job=t.k=='work',cn=c.dom=='cn',top=W<0?Math.min(clamp(n-1,1,5),2):clamp(n-1,1,5)+W,o={},put=(id,x={})=>o[id]={q:1,...CAT[id],...x},wet=q.pop>=50;
 if(!cn)put('adapter',{w:PLUG[t.to],must:SOFT.includes(t.to)?0:1});
 if(z=='mild'){put('shirt',{q:top,w:job?'开会每天换一件':'每天换一件'});put('knit',{w:`白天 ${q.hi}°，单穿正好`});put('cardigan',{w:`最低 ${q.lo}°，早晚和空调房里要穿`});if(job)put('blazer');put('skirt',{w:c.cover?'盖过膝盖，进宗教场所不用再换':'过膝，见客户也得体'});put('trousers')}
 if(z=='cold'){put('coat',{w:`${low(q.lo)}，路上就穿着走`});put('knit',{n:'毛衣',q:2,w:'穿在大衣里面，进屋好脱'});if(fl<=2)put('thermal',{w:`${low(q.lo)}，贴身穿一层`});if(job){put('shirt',{q:top,w:'开会每天换一件'});put('blazer')}put('trousers',{q:n>4?2:1,n:job?'西裤':'长裤',w:'和毛衣都能搭'})}
 if(z=='ice'){put('down',{w:`${low(q.lo)}，下飞机就要穿`});put('thermal',{q:2,w:'换着穿'});put('knit',{n:'毛衣',q:2,w:'屋里 20 多度，脱了外套就穿它'});if(job)put('blazer',{w:'穿在羽绒服里面'});put('trousers',{n:'加绒裤',q:2,w:'普通裤子一阵风就透'})}
 if(z=='hot'){if(!c.cover||!job)put('tee',{q:top,w:'出汗多，每天换一件'});if(job||c.cover)put('shirt',{q:job?Math.min(top,3):1,w:c.cover?'盖住胳膊，也防晒':'见客户穿'});put('dress');if(!c.cover||t.to=='bangkok')put('shorts');put('cardigan',{w:'室内冷气很足'});put('trousers',{n:'薄长裤',w:c.cover?'进寺庙不能穿短裤':'晚上和冷气房里穿'});if(zr=='hot'&&(!job||t.to=='sanya'))put('swim')}
 put('under',W<0&&n>2?{q:Math.min(n,3),w:'少带几套，路上洗'}:{q:Math.min(n+1,8)+(W>0?1:0),w:n>7?'够一周，中途洗一次':W>0?'比天数多带两套':'比天数多带一套'});
 if(job&&z!='hot'&&!(z=='ice'&&q.hi<=-3))put('loafer',z=='mild'?{w:'配西裤和长裙'}:{});if(z=='ice'&&q.hi<=-3)put('boots');else put('sneaker');if(zr=='hot')put('sandals');
 if(z=='mild'&&c.cover)put('scarf',{n:'大丝巾',w:'进清真寺包头发'});if(z=='cold'||z=='ice')put('scarf');if(z=='ice'||fl<=1)put('gloves');if(z=='ice'||fl<=-1)put('beanie');if(z=='ice')put('warm',{q:n*2});
 if(zr=='hot')put('hat');if(zr=='hot'||(c.ac||c.sun)&&q.hi>=22)put('sunscreen',c.sun?{w:'选对珊瑚友好的'}:{});if(wet||t.to=='london')put('umbrella',{w:wet?`降水概率最高 ${q.pop}%`:'雨小，但说来就来'});
 put('brush',{w:cn||c.dom||['tokyo','seoul','bangkok','singapore'].includes(t.to)?'不少酒店不再主动提供':'当地酒店多半不提供'});put('care',c.dry?{w:'当地干，唇膏和护手霜一起放'}:{});
 if(!cn)put('passport',c.dom=='hk'?{n:'港澳通行证',s:'通行证',w:'签注有效，还有次数'}:{});if(job)put('laptop');put('charger');put('power');if(c.fly>=4)put('pillow',{w:`要飞 ${t.id=='demo'?9:Math.round(c.fly)} 个小时`});put('bottle');put('pills',{w:cn||c.dom?'感冒药、肠胃药各带一点':'留原包装，处方药带英文处方'});put('masks');if(q.hi>=15||c.sun)put('glasses');if(job)put('cards',{w:c.dom?'比平时多带一些':'带英文那一面'});if(!c.dom)put('pen');
 put('idcard',{w:cn?'登机、住店都要用':'国内坐车、住店要用'});put('phone');put('keys');put('wallet');return o}
/* 提前要办的事：编号、标题、说明、广播里怎么念 */
const TD={barcelona:[['visa','申根签证看一遍','有效期和可停留天数','签证'],['tix','圣家堂、奎尔公园订好票','官网按时段入场，现场常没票','景点门票']],singapore:[['card','填电子入境卡 SGAC','抵达前 3 天内，官网免费','入境卡']],tokyo:[['visa','日本签证在有效期内','翻到签证页看一眼','签证'],['card','填 Visit Japan Web','生成二维码，入境更快','入境信息']],bangkok:[['card','填数字入境卡 TDAC','抵达前 72 小时内，官网免费','入境卡']],seoul:[['visa','韩国签证在有效期内','翻到签证页看一眼','签证'],['card','填电子入境卡','抵达前 3 天内，免费','入境卡']],london:[['visa','英国签证，打开 eVisa 看看','登录 UKVI 账户，能打开才行','电子签证']],paris:[['visa','申根签证看一遍','有效期和可停留天数','签证']],newyork:[['visa','签证和 EVUS 登记都有效','十年签要登记有效才能登机','签证登记'],['paper','打印回程票和邀请函','边检可能会问','打印回程票']],hongkong:[['visa','看签注还剩几次','商务和旅游是不同签注','港澳签注']],beijing:[['tix','故宫、国博提前预约','热门日期很快约满','故宫预约']],shanghai:[['port','看清是虹桥还是浦东','两个机场相距约 1 小时','核对机场']],chengdu:[['port','看清是双流还是天府','两个机场相距约 1 小时','核对机场'],['tix','约熊猫基地早场','上午 9 点前最活跃','熊猫基地预约']],harbin:[['tix','冰雪大世界买好票','走官方渠道，看开放日期','冰雪大世界门票']],sanya:[['free','去免税店带身份证','还要离岛机票信息','免税店证件']]};
function todoOf(t){if(t.near)return ntodo(t);const c=CITIES[t.to],job=t.k=='work',talk=['talk','会议资料存一份离线','飞机上没有网','会议资料'],L=c.dom=='cn'?[...TD[t.to]||[],['hotel','酒店订单截图','没信号也能看','订单截图'],...(job?[talk]:[]),['ride','约好去机场的车','早高峰提前约','去机场的车']]:c.dom?[...TD[t.to],['net','开通港澳漫游','过关就能用','港澳漫游'],['hotel','酒店订单截图','没信号也能看','订单截图'],...(job?[talk]:[])]:[...TD[t.to]||[],['pass','护照有效期超过 6 个月','翻到照片那页看一眼','护照有效期'],['ins','买含医疗的旅行保险','当地看病贵','旅行保险'],['net','开通境外流量','落地就能用','境外流量'],...(t.to=='dubai'?[['rx','处方药备英文处方','安眠、止痛类管得严','英文处方']]:[]),...(job?[talk]:[]),['hotel','酒店订单和返程机票截图','入境可能会查','订单截图']];if(hb('x')&&c.dom!='hk')L.splice(Math.min(2,L.length),0,['mini','护肤品、防晒霜分装好','每瓶不超过 100 毫升，才能带上飞机','护肤品']);return L.slice(0,7)}
/* 一趟行程的四个时间点。先从起飞倒推几点得出门：国外提前 3 小时到机场，国内 2 小时，路上都算 1 小时；去香港走口岸或高铁，只算半小时。
   再往前 1 小时叫；8 点前就得出门的，只提前半小时，多睡一会儿。零点前后的航班，前一晚也跟着往前挪一天。
   自己设过习惯的按习惯：r 家到机场几分钟，e 早到多久，c 出门前多久叫，n 前一晚几点叫 */
const leaveAt=t=>{if(t.near)return hh(t.f);const c=CITIES[t.to];return hh(t.f)-(c.dom=='hk'?.5:(c.dom?2:3)+hb('r')/60+hb('e'))},callAt=t=>{const l=leaveAt(t);return Math.floor((l-(hb('c')||((l+24)%24<8?.5:1)))*6+1e-6)/6},h24=h=>hm((h+48)%24),dayW=(a,b)=>['今天','明天','后天'][dn(a,b)]||md(b);
function stgOf(t){if(t.near)return nstg(t);const l=leaveAt(t),c=callAt(t),L=dd(t.a,Math.floor(l/24+1e-6)),D=dd(t.a,Math.floor(c/24+1e-6)),N=dd(L,-1),m=(d,at)=>({d:md(d),w:wk(d),ds:d,at,h:hh(at)}),go=d=>`${dayW(d,t.a)} ${nt(t.f)} ${goW(t)}`;
 return{prep:{t:'3 天前',...m(dd(L,-3),'20:00'),n:'备齐',fly:`${wk(t.a)} ${nt(t.f)} ${goW(t)}`},night:{t:'前一晚',...m(N,hb('n')+':00'),n:'登箱',fly:go(N)},door:{t:'出门前',...m(D,h24(c)),n:'最后召集',fly:go(D),nx:D==N?'今晚':hh(h24(c))<11?'明早':'明天',mw:D==N?'出门前':hh(h24(c))<11?'明早':'明天'},back:{t:'返程',...m(t.b,'08:00'),n:'返程四看',fly:t.g?`今天 ${nt(t.g)} 起飞`:'今天回深圳'}}}
const spotOf=B=>[['插座上',['charger','adapter','power'],'充电器最爱留在墙上'],['浴室里',['brush','care','sunscreen'],'淋浴间里也看一眼'],['衣柜里',['coat','down','blazer','skirt','dress','cardigan','knit'],'挂着的最容易忘'],['保险柜里',['passport','idcard','wallet','laptop'],'锁进去就容易想不起来']].map(s=>[s[0],s[1].filter(i=>B[i]).slice(0,3),s[2]]);
/* ===== 顺便逛逛：名字、当地写法、一句话、什么时候去、要带什么（物品和原因）===== */
const PL={
dubai:[['哈利法塔','برج خليفة','白天和夜景，一次都能看到','日落前一小时上去',['cardigan','观景层冷气足']],['法希迪老城','حي الفهيدي التاريخي','土黄色老房子和窄巷','上午或傍晚',['sneaker','巷子要走很久']],['未来博物馆','متحف المستقبل','外墙镂空的是阿拉伯文书法','天黑后外墙会亮',['power','拍夜景费电']],['帆船酒店旁的海滩','شاطئ أم سقيم','公共沙滩，正对帆船酒店','傍晚',['swim','只在沙滩上穿，离开要换衣服']]],
barcelona:[['圣家堂','Sagrada Família','高迪的教堂，盖了一百多年','晴天下午，彩窗最亮',['shirt','进教堂要盖住肩膀']],['奎尔公园','Park Güell','碎瓷片拼的长椅，能看到海','一早去，人少',['sneaker','一路上坡']],['卡梅尔碉堡','Búnquers del Carmel','山顶上看整座城','日落前',['scarf','山顶风大']]],
singapore:[['滨海湾花园','Gardens by the Bay','超级树晚上有灯光表演','天黑以后',['umbrella','雨说来就来']],['甘榜格南','Kampong Glam','金顶的苏丹回教堂和老街','下午',['trousers','进清真寺要盖住腿']],['鱼尾狮公园','Merlion Park','对面就是金沙酒店','天黑以后',['power','拍夜景费电']]],
tokyo:[['东京塔','東京タワー','从旁边的芝公园看最好','天黑亮灯后',['coat','晚上冷']],['浅草寺','浅草寺','雷门进去是一条老街，买了小吃在店门口吃完','一早去，人少',['wallet','小店多收现金']],['涩谷十字路口','渋谷スクランブル交差点','绿灯一亮，四面八方一起过马路','傍晚以后',['sneaker','逛街要走很久']]],
bangkok:[['大皇宫','พระบรมมหาราชวัง','玉佛寺也在里面','一开门就去',['trousers','穿短裤和无袖进不去']],['郑王庙','วัดอรุณ','湄南河边的大佛塔','日落时在河对岸看',['cardigan','进寺庙盖住肩膀']],['金属城堡寺','วัดราชนัดดาราม','三十七座金属尖塔，人不多','上午',['sandals','进殿要脱鞋']]],
seoul:[['景福宫','경복궁','有守门将换岗仪式，周二不开门','上午',['gloves','院子大，风也大']],['北村韩屋村','북촌한옥마을','老韩屋里住着人家，小声走','白天',['sneaker','坡多']],['南山首尔塔','N서울타워','坐缆车上山，看整座首尔','日落前后',['beanie','山顶风大']]],
london:[['威斯敏斯特桥','Westminster Bridge','大本钟和红色巴士一张拍齐','傍晚亮灯时',['umbrella','雨说来就来']],['塔桥','Tower Bridge','泰晤士河上最好认的一座桥','白天',['coat','河边风大']],['千禧桥和圣保罗大教堂','Millennium Bridge','过桥就是泰特现代美术馆','早上，人少',['sneaker','沿河能一直走']]],
paris:[['埃菲尔铁塔','Tour Eiffel','天黑后，每到整点会闪灯','日落以后',['coat','塔上风大']],['卢浮宫','Musée du Louvre','票要提前订，周二不开门','傍晚看金字塔亮灯',['sneaker','馆很大']],['蒙马特高地','Sacré-Cœur, Montmartre','圣心堂台阶上看巴黎。有人往手上套绳子，别停','早上',['scarf','山上风大']]],
newyork:[['中央公园','Central Park','曼哈顿中间的一大片绿地','上午',['sneaker','从南走到北要一个多小时']],['洛克菲勒观景台','Top of the Rock','正对帝国大厦','日落前一小时上去',['gloves','楼顶风大']],['布鲁克林大桥','Brooklyn Bridge','往曼哈顿方向走，正对着高楼','早上，人少',['scarf','桥上风大']],['史泰登岛渡轮','Whitehall Ferry Terminal','免费，路上能看见自由女神','白天',['beanie','甲板上冷']]],
hongkong:[['太平山顶','太平山頂','看维港的经典位置','日落前上去',['cardigan','山上比市区凉']],['天星小轮','尖沙咀天星碼頭','坐船过维港','傍晚',['wallet','备点零钱']],['庙街夜市','廟街夜市','小吃和地摊','天黑以后',['wallet','小摊备点现金']]],
beijing:[['故宫','故宫博物院（午门进）','要提前预约，周一不开门','一开门就进',['idcard','刷身份证进']],['故宫角楼','故宫西北角楼','不进故宫，在护城河边就能拍','日落',['gloves','河边冷']],['天坛','天坛公园','祈年殿，还有晨练的北京人','早上',['sneaker','园子很大']]],
shanghai:[['外滩','外滩','看对岸的陆家嘴亮灯','天黑以后',['coat','江边风大']],['豫园','豫园','老园林，背后是上海中心','上午',['sneaker','旁边老街也能逛']],['武康大楼','武康大楼','像一艘船的老公寓楼，附近好散步','下午',['sneaker','梧桐树下能一直走']]],
chengdu:[['大熊猫基地','成都大熊猫繁育研究基地','上午熊猫最活跃','一开门就去',['idcard','实名预约，刷身份证']],['锦里','锦里古街','武侯祠旁边的老街','傍晚亮灯时',['pills','吃辣备点肠胃药']],['安顺廊桥','安顺廊桥','锦江边最亮的一座桥','天黑以后',['coat','河边冷']]],
harbin:[['冰雪大世界','哈尔滨冰雪大世界','冰砌的城堡，冬天才有','下午进，等到亮灯',['power','太冷，手机会突然关机']],['圣索菲亚教堂','圣索菲亚教堂','绿色洋葱顶的老教堂','白天',['beanie','广场上风大']],['中央大街','中央大街','石头路老街，冬天也吃冰棍','傍晚',['gloves','拿冰棍的手会冻住']]],
sanya:[['三亚湾','三亚湾椰梦长廊','海边一长条椰子树','日落',['sandals','沙滩上好走']],['鹿回头','鹿回头风景区','山顶上看整个三亚湾','日落前上山',['sneaker','要爬坡']],['亚龙湾','亚龙湾沙滩','沙细，水也清','上午',['swim','想下水就带上']]]};
/* 给司机看的那句话 */
const SAY={dubai:['خذني إلى هنا من فضلك','rtl'],barcelona:['Por favor, lléveme aquí'],singapore:['Please take me here'],tokyo:['ここまでお願いします'],bangkok:['กรุณาพาไปที่นี่'],seoul:['여기로 가 주세요'],london:['Please take me here'],paris:['Emmenez-moi ici, s’il vous plaît'],newyork:['Please take me here'],hongkong:['唔該，去呢度']};
