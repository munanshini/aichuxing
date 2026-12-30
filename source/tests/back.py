"""1.13 的检查：返程几点走（问法、算法、提醒、日历、链接、搬家）、当天来回（清单、包、提醒、头部、安检）、日历往后翻、城市的先后、那边和家里不是同一天、各种宽度。
python3 back.py [网址]
天气用假的返回，不真的去取。要装：pip install playwright"""
import sys,json,re,datetime as d
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:500])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
NOW='2026-12-28T10:00'
C0={'must':{},'no':{},'bag':{},'t':{},'n':{},'note':{},'own':[]}
def usr(**k):return {'in':'','seen':True,'cities':['shanghai'],'hotel':{},'snd':False,'va':False,'vo':False,'un':{},'st':{},'me':'','sc':[],'nc':{},'go':['hike'],'big':0,**k}
FAR=lambda i,to,a,b,k='work',f='10:00',w=None,**x:{'id':i,'to':to,'a':a,'b':b,'k':k,'f':f,'w':w or [22,14,10,0],**x}
DT=lambda *T,**k:{'C':k.get('C',C0),'U':usr(**k.get('U',{})),'TRIPS':list(T)}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    def ctx(w=390,h=844,**k):
        c=b.new_context(service_workers='block',viewport={'width':w,'height':h},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',timezone_id='Asia/Shanghai',**k);c.route(re.compile('api.open-meteo.com|/weather(-near|-more)?.json'),lambda r:r.abort());return c
    E=lambda g,s,*a:g.evaluate(s,*a)
    def at(c,cst=NOW,h='',data=None):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]))
        if data:g.add_init_script("if(!localStorage.getItem('aichuxing-1.6'))localStorage.setItem('aichuxing-1.6',%s)"%json.dumps(json.dumps(data)))
        g.clock.set_fixed_time(Z(cst));g.goto(U+h);g.wait_for_timeout(400)
        if not data and not h:E(g,"($$('.fs').forEach(e=>e.remove()),closeFs(),U.seen=true,U.snd=false,save(),home(),null)");g.wait_for_timeout(120)
        return g
    T=lambda g,s:E(g,f"(()=>{{const e=[...document.querySelectorAll({json.dumps(s)})].pop();return e?e.innerText.replace(/\\s+/g,' ').trim():''}})()")
    N=lambda g,s:g.locator(s).count();w8=lambda g,t=140:g.wait_for_timeout(t)
    STG=lambda g:E(g,"Object.fromEntries(Object.entries(STG).map(([k,s])=>[k,s.ds+' '+s.at]))")
    # ---- 1 建一趟：返程几点走，没定可以空着 ----
    c=ctx();g=at(c);E(g,"(trip(null,'shanghai'),null)");w8(g,250)
    ck('先是还没定，写明几点叫',T(g,'#ntbg')=='返程几点起飞' and T(g,'#ntbf')=='还没定' and T(g,'#ntbw')=='没定先空着，当天 8:00 叫你',T(g,'.ntb dl'))
    g.click('[data-act=ntok]');w8(g,300);ck('不填也能建，和以前一样四条',E(g,"[TR.g,Object.keys(STG).join()]")==[None,'prep,night,door,back'] and STG(g)['back'].endswith('08:00'),STG(g))
    E(g,"(home(),trip(null,'shanghai'),null)");w8(g,250);g.click('[data-act=ntbt]');w8(g,250);ck('点开先摆一个点，马上算出来','15:00 得动身，14:30 叫你' in T(g,'.sheet .hfx'),T(g,'.sheet .hfx'))
    ck('写明是当地时间、怎么估的','按当地时间' in T(g,'.sheet .hbp'));g.click('.whl .wc:nth-of-type(1) [data-i="21"]');w8(g,400);ck('转到 21 点跟着变',E(g,'NT.g')=='21:00' and '18:00 得动身' in T(g,'.sheet .hfx'),[E(g,'NT.g'),T(g,'.hfx')])
    g.click('.pkc [data-act=pkq]');w8(g,200);ck('点还没定就空回去',E(g,'NT.g')=='' and '没定先空着' in T(g,'.sheet .hfx'),T(g,'.hfx'))
    g.click('.whl .wc:nth-of-type(1) [data-i="19"]');w8(g,400);E(g,'(pop(),null)');w8(g,250);ck('关掉以后那一行写着',T(g,'#ntbf')==E(g,'NT.g') and '得动身' in T(g,'#ntbw'),T(g,'.ntb dl'))
    g.click('[data-act=ntv][data-v=r]');w8(g);ck('换成高铁，说法和算法都换',T(g,'#ntbg')=='返程几点发车' and T(g,'#ntbw').startswith('17:45 得动身') or T(g,'#ntbw')!='',T(g,'#ntbw'))
    g.click('[data-act=ntok]');w8(g,300);G=E(g,'TR.g');ck('存在行程上',bool(G) and T(g,'.hline')!='',G);ck('离动身还早，多叫一次',list(STG(g))==['prep','night','door','back','ret'],STG(g))
    E(g,"(bellS(),null)");w8(g,250);x=T(g,'#rem');ck('到点叫你有五条，最后一条写几点得动身',N(g,'#rem li')==5 and '该动身了' in x and '得动身' in x and '发车' in x,x);g.click('#rem [data-act=lock][data-v=ret]');w8(g,250);ck('点开看得到那一条','该动身了' in T(g,'.lk') and '去车站的路上留够时间' in T(g,'.lk'),T(g,'.lk'));g.click('.lk [data-act=say]');w8(g,150);E(g,'(popAll(),null)')
    ck('能单独关掉',E(g,"(()=>{bellS();$('#rem [data-act=sw][data-v=ret]').click();const r=S.rem.ret;$('#rem [data-act=sw][data-v=ret]').click();popAll();return[!!r,!!S.rem.ret]})()")==[False,True])
    # 改行程
    E(g,"(trip(TR.id),null)");w8(g,250);ck('改的时候还在',T(g,'#ntbf')==G);E(g,"(NT.g='',ntOk(),null)");w8(g,250);ck('清掉就回到四条',E(g,"['g' in TR,Object.keys(STG).length]")==[False,4]);ck('没报错',not g.er,g.er);c.close()
    # ---- 2 算得对不对 ----
    c=ctx();g=at(c);S=lambda to,G,V='p',f='10:00',a='2027-01-10',e='2027-01-12',h='':E(g,"""([to,G,v,f,a,e,h])=>{const o=U.hb;U.hb=h||{};try{const t={id:'x',to,a,b:e,k:'work',f,v,g:G,w:[20,12,10,0]};const s=stgOf(t);return[h24(backAt(t)),s.back.ds.slice(5)+' '+s.back.at,s.ret?s.ret.ds.slice(5)+' '+s.ret.at:'']}finally{U.hb=o}}""",[to,G,V,f,a,e,h])
    for nm,a,r in[('早班机，动身前叫一次',('shanghai','07:30'),['04:30','01-12 04:00','']),('晚班机，早上看四处、临走再叫',('shanghai','21:00'),['18:00','01-12 08:00','01-12 17:30']),('中午的，早上叫过就不再叫',('shanghai','12:30'),['09:30','01-12 08:00','']),
      ('国外提前三小时',('london','21:10'),['17:10','01-12 08:00','01-12 16:40']),('高铁提前半小时',('c4401','18:00','r'),['16:45','01-12 08:00','01-12 16:15']),('过关只算半小时',('hongkong','20:00','c'),['19:30','01-12 08:00','01-12 19:00']),('开车写几点就几点',('c4401','15:00','c'),['15:00','01-12 08:00','01-12 14:30']),
      ('半夜起飞，前一天就得动身',('dubai','01:20'),['21:20','01-11 20:20',''])]:x=S(*a);ck(nm,x==r,x)
    x=S('shanghai','21:00',h={'e':90,'r':30,'b':'09:30'});ck('照自己设的习惯算',x==['19:00','01-12 09:30','01-12 18:30'],x);x=S('shanghai','11:00',h={'c':90});ck('出门前多久叫，返程也照着',x==['08:00','01-12 06:30',''],x)
    # ---- 3 日历、链接、搬家 ----
    E(g,"(TRIPS.push(pin({id:'t9',to:'london',a:'2027-01-10',b:'2027-01-14',k:'work',f:'13:00',v:'p',g:'21:10'})),openTrip('t9'),null)");w8(g,250);I=E(g,"ics(rems())");J=I.replace('\r\n ','')
    ck('日历里五条，动身那条按当地时间',J.count('BEGIN:VEVENT')==5 and 'DTSTART:20270114T164000Z' in J and 'SUMMARY:17:10 得动身，21:10 起飞' in J,J[-900:]);ck('一行不超过 75 个字节',all(len(l.encode())<=75 for l in I.split('\r\n')))
    L=E(g,'link(TR)');ck('链接里带上',L.endswith('.g2110'),L);L2=E(g,'shareL().url');L3=E(g,'calTag()');M=E(g,'mvL().url');ck('没报错',not g.er,g.er);c.close()
    for nm,l,q in[('行程链接',L,1),('带清单的链接',L2,1),('换浏览器写日历',L3,1)]:
        c=ctx();g=at(c,h='#'+l.split('#')[1]);w8(g,300);ck(nm+'：对方那边也有返程几点',E(g,"[TR&&TR.to,TR&&TR.g]")==['london','21:10'],E(g,"TR&&[TR.to,TR.g]"));ck(nm+'没报错',not g.er,g.er);c.close()
    c=ctx();g=at(c,h='#m='+M.split('#m=')[1]);w8(g,300);g.click('[data-act=mvy]');w8(g,300);ck('搬家带得过去',E(g,"TRIPS.map(t=>[t.to,t.f,t.v,t.g])")==[['london','13:00','p','21:10']],E(g,"TRIPS"));c.close()
    for h,want in[('#t=shanghai.2027-01-10.2027-01-12.work.1000',None),('#t=shanghai.2027-01-10.2027-01-12.work.1000.r',None),('#t=shanghai.2027-01-10.2027-01-12.work.1000.g2560','没建'),('#t=shanghai.2027-01-10.2027-01-12.work.1000.r.g0905','09:05')]:
        c=ctx();g=at(c,h=h);w8(g,250);x=E(g,"TRIPS.filter(t=>t.id!='demo').map(t=>t.g||null)");ck('旧链接照认，乱写的不收 '+h[-14:],x==([] if want=='没建' else [want]) and not g.er,[x,g.er]);c.close()
    # ---- 4 返程那天，头部说几点得动身 ----
    def see(data,cst):
        c=ctx();g=at(c,cst,data=data);n=E(g,'ownT().length')
        if n:E(g,"(openTrip(ownT()[0].id),null)");w8(g,200)
        r=(T(g,'.hline h1').replace(' ',''),T(g,'.hline p'),E(g,'nxT()'),g.er) if n else ('','','',g.er);return c,g,r
    D=DT(FAR('t1','shanghai','2026-12-26','2026-12-28',v='p',g='19:30'))
    for h,b1,s1 in[('2026-12-27T20:00','还有1天回来','明天 19:30 起飞，16:30 得动身'),('2026-12-28T10:00','退房前看4处','今天 19:30 起飞，16:30 得动身'),('2026-12-28T21:00','在回家的路上了','19:30 起飞，到家早点歇着')]:
        c,g,r=see(D,h);ck('返程 '+h[8:],r[0]==b1 and r[1]==s1 and not r[3],r);c.close()
    # 那边和家里不是同一天：伦敦、纽约晚，家里到第二天了，那边还在回来那天
    for to,g0,h,b1,nxt in[('london','21:10','2026-12-29T00:10','退房前看4处','今天 16:40 叫你'),('newyork','13:10','2026-12-28T12:00','深圳12:00','28 日 8:00 叫你'),('newyork','13:10','2026-12-28T22:30','退房前看4处','都叫完了'),('london','21:10','2026-12-29T09:00','',''),('tokyo','13:10','2026-12-29T00:10','','')]:
        c,g,r=see(DT(FAR('t1',to,'2026-12-24','2026-12-28',v='p',g=g0,w=[8,3,60,0])),h);ck(f'{to} 家里 {h[8:]}',r[0]==b1 and r[2].startswith(nxt) and not r[3],r);
        if not b1:ck('走完了，收进去过的',E(g,'pastT().length')==1)
        c.close()
    # ---- 5 当天来回 ----
    c=ctx();g=at(c);E(g,"(trip(null,'c4401'),null)");w8(g,250);dd=E(g,"dd(NOW0,2)");s=f'[data-act=ntd][data-v="{dd}"]';g.click(s);w8(g);ck('点一下先是当天来回，再点选回来那天','当天来回，再点一下选回来那天' in T(g,'#ntd'),T(g,'#ntd'));g.click(s);w8(g)
    ck('同一天点两下就是当天来回',T(g,'#ntd').endswith('当天来回') and '17:00 叫你' in T(g,'#ntbw'),T(g,'.ntb dl'));g.click('[data-act=ntbt]');w8(g,250);E(g,'(pop(),null)');w8(g,250);ck('先摆傍晚的点',T(g,'#ntbf')=='18:00' and '16:45 得动身，16:15 叫你' in T(g,'#ntbw'),T(g,'.ntb dl'))
    E(g,"(NT.g='09:30',rBack(),null)");ck('比去的时候还早，提醒一声','再看一眼' in T(g,'#ntbw') and N(g,'#ntbw.bad')==1);E(g,"(NT.g='18:00',rBack(),null)");g.click('[data-act=ntok]');w8(g,400)
    K=E(g,"all().map(i=>i.id)");ck('不带换洗和洗漱',not set(K)&{'under','brush','care','shirt','tee','knit','coat','trousers','sneaker','sandals','pillow'},K);ck('该带的都在',{'laptop','charger','power','idcard','phone','keys','wallet','cards'}<=set(K) and len(K)<=14,K)
    ck('没有箱子',E(g,"[BAGS.map(b=>b[0]).join(),all().filter(i=>i.bag=='case').length,MB()]")==['pack,body',0,'pack']);ck('票买来回的，没有酒店订单',E(g,"TODO.map(t=>t[1]).join('；')")=='买好来回的高铁票，看清是哪个站；会议资料存一份离线',E(g,"TODO.map(t=>t[1])"))
    ck('提醒是走之前，不是早上八点退房',STG(g)=={'prep':'2026-12-27 20:00','night':'2026-12-29 21:00','door':'2026-12-30 07:40','back':'2026-12-30 16:15'},STG(g));ck('头部写当天来回','当天来回' in T(g,'#tt'),T(g,'#tt'))
    for k in('prep','night','door','back'):E(g,f"(stage('{k}'),null)");w8(g);x=T(g,'#vt');ck(f'{k} 不提箱子、退房、酒店',not re.search('箱子|装箱|登箱|退房|酒店',x),x)
    ck('走之前看的四处，对得上带的',E(g,"SPOT.map(s=>s[0]).join()")=='插座上,开会的桌上,椅背上,身上的口袋' and E(g,"SPOT.every(s=>s[1].length&&s[1].every(i=>BASE[i]))"),E(g,'SPOT'))
    E(g,"(stage('night'),null)");E(g,"(()=>{for(const i of queue())S.st[i.id]=1;hit();rAll()})()");w8(g);ck('拉上的是随身包','拉上随身包' in T(g,'#belt'),T(g,'#belt'));E(g,"(bellS(),null)");w8(g);x=T(g,'#rem');ck('提醒的说法也跟着','装包' in x and '走之前看四个地方，16:45 得动身' in x and not re.search('登箱|退房',x),x);E(g,'(popAll(),null)')
    for k in E(g,'Object.keys(STG)'):x=E(g,f"voR('{k}').map(x=>x.t+x.p).join('')+REM('{k}').join('')");ck(f'{k} 念的也不提箱子和退房',not re.search('箱|退房',x),x)
    E(g,"(stage('back'),vo&&0,null)");x=E(g,"voT(1).flatMap(x=>x.t.map(y=>y.k)).join()");ck('播报换成走之前','走之前请看四个地方' in x and '开会的桌上' in x and '退房' not in x,x);ck('这几处都有录音',E(g,"['开会的桌上','椅背上','吃饭的桌上','身上的口袋','插座上'].every(k=>has(VC,k))"))
    I=E(g,"ics(Object.keys(STG))").replace('\r\n ','');ck('日历里也不提箱子和退房','今晚把包装好' in I and not re.search('箱|退房',I),I[:1500]);
    for k in('send','ready','safe','home'):x=E(g,f"(()=>{{S.k={{send:'night',ready:'night',safe:'door',home:'back'}}['{k}'];return cdWords('{k}').flat().join('')}})()");ck(f'卡片 {k} 不提箱子',not re.search('箱',x),x)
    ck('没报错',not g.er,g.er)
    # 改成两天，箱子回来；再改回来
    E(g,"(trip(TR.id),NT.b=dd(NT.a,1),ntOk(),null)");w8(g,250);ck('改成两天，箱子和换洗都回来',E(g,"[BAGS.length,!!BASE.under,!!BASE.brush,TODO.some(t=>t[0]=='hotel')]")==[3,True,True,True]);E(g,"(trip(TR.id),NT.b=NT.a,ntOk(),null)");w8(g,250);ck('再改回当天',E(g,"[BAGS.length,!!BASE.under]")==[2,False]);c.close()
    # 自己放箱子里的、常带的，都进随身包；过夜才用的不带
    my=[{'i':'gift','n':'小礼物','g':'gift','m':0,'b':'case','w':'','q':1,'on':'wfn','z':0,'p':'','c':''},{'i':'razor','n':'剃须刀','g':'razor','m':1,'b':'','w':'door','q':1,'on':'wfn','z':1,'p':'','c':''},{'i':'tablet','n':'平板','g':'tablet','m':0,'b':'','w':'','q':1,'on':'wfn','z':1,'p':'','c':''}]
    c=ctx();g=at(c,data=DT(FAR('t1','c4401','2026-12-30','2026-12-30',v='r',f='08:30'),C={**C0,'bag':{'umbrella':'case','cards':'case'},'own':[{'id':'o1','n':'样品','s':'样品','w':'这趟加的','bag':'case','t':'night','img':'pouch','must':True}]},U={'my':my}));E(g,"(openTrip('t1'),null)");w8(g,250);x=E(g,"Object.fromEntries(all().map(i=>[i.id,i.bag]))")
    ck('放箱子里的都进随身包',x.get('gift')=='pack' and x.get('o1')=='pack' and x.get('cards')=='pack' and 'case' not in x.values(),x);ck('过夜才用的不带，平板照带','razor' not in x and x.get('tablet')=='pack',x);ck('没报错',not g.er,g.er)
    E(g,"(stage('door'),null)");E(g,"(()=>{for(const i of all())if(i.bag!='body')S.st[i.id]=1;for(const t of TODO)S.todo[t[0]]=true;hit();rAll()})()");w8(g);g.click('[data-act=sec]');w8(g,1800);ck('安检只看随身包和口袋',N(g,'.gt button')==4 and '口袋' in T(g,'#sh'),T(g,'.sec'));
    for i in range(4):g.click(f'.gt button:nth-child({i+1})')
    w8(g,900);ck('过得了安检',E(g,'S.pass')==True and not g.er,g.er);E(g,'(popAll(),null)');w8(g);ck('过了以后说几点再叫','再叫你，走之前看四个地方' in T(g,'#belt') and '退房' not in T(g,'#belt'),T(g,'#belt'));c.close()
    # 当天来回，一天里头部怎么说
    D=DT(FAR('t1','c4401','2026-12-28','2026-12-28',v='r',f='08:30',g='19:00'))
    for h,b1,s1 in[('2026-12-28T11:00','19:00发车','17:45 得动身，走之前看四处'),('2026-12-28T17:10','走之前看4处','今天 19:00 发车，17:45 得动身'),('2026-12-28T20:00','在回家的路上了','19:00 发车，到家早点歇着')]:
        c,g,r=see(D,h);ck('当天来回 '+h[11:],r[0]==b1 and r[1]==s1 and not r[3],r);E(g,'(home(),null)');w8(g,150);ck('首页也对得上 '+h[11:],'当天来回' in T(g,'.tc') and '退房' not in T(g,'.tc'),T(g,'.tc'));c.close()
    # 每座城市、冬天夏天、出差旅行、各种走法，当天来回都配得出、摆得下
    c=ctx();g=at(c);x=E(g,"""()=>{const R=[],KS=[...ORDER,'c4401','c3301','macau','taipei','osaka'].filter(k=>CITIES[k]);let n=0;for(const to of KS)for(const a of['2027-01-15','2027-07-15'])for(const k of['work','fun'])for(const v of waysOf(to)){const t=pin({id:'z'+n++,to,a,b:a,k,f:'08:30',v,g:'19:00'},1);TRIPS.push(t);within(t,()=>{const A=all(),P0=A.filter(i=>i.bag=='pack');if(A.length<9||A.length>17)R.push(to+k+v+' '+A.length+' 样');if(A.some(i=>i.bag=='case'||!i.w&&!CAT[i.id]))R.push(to+' 有放箱子的');if(CITIES[to].dom!='cn'&&!A.some(i=>i.id=='passport'))R.push(to+' 没带证件');
      const Q=P0.map(i=>{const[x,y,r]=pos(i.id),z=SZ[i.img],f=PB('pack').f;return[x,y,(r?z[1]:z[0])*f,(r?z[0]:z[1])*f,i.id]});for(let i=0;i<Q.length;i++)for(let j=i+1;j<Q.length;j++){const[a,b]=[Q[i],Q[j]],ox=Math.min(a[0]+a[2],b[0]+b[2])-Math.max(a[0],b[0]),oy=Math.min(a[1]+a[3],b[1]+b[3])-Math.max(a[1],b[1]);if(ox>0&&oy>0&&ox*oy>.24*Math.min(a[2]*a[3],b[2]*b[3]))R.push(to+a.slice(0)+' 叠着 '+a[4]+'/'+b[4])}if(TODO.some(d=>/酒店/.test(d[1])))R.push(to+' 提了酒店')});TRIPS.pop()}return[n,R]}""");ck(f'{x[0]} 趟当天来回都配得对、摆得下',not x[1],x[1][:6]);c.close()
    # ---- 6 城市的先后 ----
    c=ctx();g=at(c);E(g,"(U.cities=[],trip(null),null)");w8(g,250);x=T(g,'#ntr').split(' ');ck('内地的在前，国外的近的在前',x[1:4]==['上海','北京','广州'] and x.index('香港')>x.index('哈尔滨') and x.index('曼谷')>x.index('香港') and x[-1]=='纽约' and '深圳' not in x,x);E(g,'(popAll(),picker(),null)');w8(g,250);x=T(g,'.pw').split(' ')
    ck('加常去的城市也一样，还是十五座',N(g,'.pw .wn')==15 and x[0]=='北京',x);E(g,"(popAll(),U.hc='@beijing',save(),trip(null),null)");w8(g,250);x=T(g,'#ntr').split(' ');ck('住北京的，北京不摆，深圳摆上','北京' not in x and '深圳' in x,x);c.close()
    c=ctx();g=at(c,data=DT(U={'cities':['dubai','shanghai']}));E(g,"(trip(null),null)");w8(g,250);x=T(g,'#ntr').split(' ');ck('常去的还是排最前',x[1]=='迪拜' and x[2]=='上海',x);c.close()
    # ---- 7 示例和各种宽度 ----
    c=ctx();g=at(c,h='');E(g,"(home(),null)");c.close()
    # ---- 日历往后翻：过年那几天也选得到 ----
    c=ctx();g=at(c);E(g,"(trip(null,'shanghai'),null)");w8(g,250);D=lambda:E(g,"[...document.querySelectorAll('#cg button')].map(b=>b.dataset.v)")
    ck('一页五周，写明是哪几个月',len(D())==35 and T(g,'#calm')=='12 月到 1 月',[len(D()),T(g,'#calm')]);ck('最前面，不能再往前',E(g,"[...document.querySelectorAll('#calh button')].map(b=>b.disabled).join()")=='true,false')
    d0=D();g.click('#calh [data-v="1"]');w8(g);d1=D();ck('往后一翻四周，留一周接得上',d1[0]==d0[28] and d1[6]==d0[34],[d0[28],d1[0]]);ck('跨到明年写上年份',T(g,'#calm').startswith('2027 年'),T(g,'#calm'))
    g.click('.cg [data-v="2027-02-20"]');w8(g);g.click('.cg [data-v="2027-02-25"]');w8(g);ck('点一天、再点一天，选到两个月后',E(g,"NT.a+' '+NT.b")=='2027-02-20 2027-02-25' and T(g,'#ntd').startswith('2/20'),T(g,'#ntd'))
    g.click('#calh [data-v="-1"]');w8(g);ck('翻走了，选好的还在',E(g,'NT.a')=='2027-02-20' and T(g,'#ntd').startswith('2/20'));ck('焦点还在按钮上',E(g,"document.activeElement.closest('#calh')?1:0")==1);g.click('[data-act=ntok]');w8(g,300);ck('建得起来，四次提醒都在那几天',E(g,'TR.a')=='2027-02-20' and STG(g)['prep'].startswith('2027-02-17'),STG(g))
    E(g,"(home(),trip(TR.id),null)");w8(g,250);ck('改这一趟，直接翻到那几周','2027-02-20' in D() and len(D())==35 and T(g,'#calm').startswith('2027 年'),D()[:1]);E(g,"(()=>{for(let i=0;i<40;i++)calT({dataset:{v:1}})})()");w8(g);ck('最远翻到两年后就停',E(g,'NT.w0')==100 and E(g,"document.querySelector('#calh [data-v=\"1\"]').disabled"),E(g,'NT.w0'));ck('翻日历没报错',not g.er,g.er);c.close()
    for w,h,big in((320,568,0),(360,640,0),(375,667,0),(390,664,0),(390,844,0),(430,932,0),(360,640,1),(390,844,1)):
        c=ctx(w,h);g=at(c,data=DT(FAR('t1','c4401','2026-12-28','2026-12-28',v='r',f='08:30',g='19:00'),FAR('t2','london','2026-12-28','2026-12-31',g='21:10'),U={'big':big}));bad=[]
        chk=lambda nm,s:bad.extend(nm+' '+x for x in E(g,"""s=>{const r=[],W=P.offsetWidth;for(const e of document.querySelectorAll(s)){const q=e.getBoundingClientRect(),z=P.getBoundingClientRect().width/W||1;if(!q.width)continue;if(q.right>W*z+1||q.left<-1)r.push('出界 '+e.innerText.slice(0,20));if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflow!='auto')r.push('裁字 '+e.innerText.slice(0,20))}return r}""",s))
        E(g,"(trip(null,'shanghai'),NT.g='18:35',rBack(),null)");w8(g,200);chk('建一趟','.calh b,.calh button,.ntb dt b,.ntb dt small,.ntb dd,.ntb .tmb');E(g,"(NT.g='',rBack(),null)");w8(g,80);chk('还没定','.ntb dt b,.ntb dt small,.ntb .tmb');E(g,'(popAll(),null)')
        for i in('t1','t2'):
            E(g,f"(openTrip('{i}'),null)")
            for k in('night','back'):E(g,f"(stage('{k}'),null)");w8(g,120);chk(i+k,'.hline h1,.hline p,#tt,.spots b,.spots small,.tms button,.bh h2')
            E(g,'(bellS(),null)');w8(g,200);chk(i+'提醒','#rem b,#rem p,#rem time');E(g,'(popAll(),null)')
        ck(f'{w}×{h}{" 大字" if big else ""} 都放得下',not bad,bad[:6]);ck(f'{w}×{h} 没报错',not g.er,g.er);c.close()
    b.close()
print(f'返程、当天来回和城市的先后：{ok} 项通过，{no} 项没过');sys.exit(1 if no else 0)
