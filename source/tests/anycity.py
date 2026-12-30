"""1.12 的检查：搜任意城市、自己写一座、从哪出发、怎么去（飞机、高铁、开车、过关）、一分一格的滚轮、第三份天气、链接、加到主屏幕、反馈、各种宽度、断网。
python3 anycity.py [网址]
天气用假的返回，不真的去取。要装：pip install playwright pillow"""
import sys,io,json,re,datetime as d
from playwright.sync_api import sync_playwright
from PIL import Image
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:500])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
day=lambda s,n:(d.date.fromisoformat(s)+d.timedelta(n)).isoformat()
NOW='2026-12-28T10:00';LK=[];JS={'access-control-allow-origin':'*'}
IPH='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
AND='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
WXI=IPH+' MicroMessenger/8.0.50'
def more(at=NOW,hi=26,lo=18,p=20,mm=0,cd=2,n=10,chg={}):
    """第三份天气的假返回，和网站定时任务写出来的一个样子。chg={城市:(高,低,降水%,毫米×10,天气码)}"""
    v=lambda k:chg.get(k,(hi,lo,p,mm,cd))
    return json.dumps({'at':int(Z(at).timestamp()*1000)-36e5,'from':at[:10],'order':LK,'data':[[0]+[[x]*n for x in v(k)] for k in LK]})
C0={'must':{},'no':{},'bag':{},'t':{},'n':{},'note':{},'own':[]}
def usr(**k):return {'in':'','seen':True,'cities':['shanghai'],'hotel':{},'snd':False,'va':False,'vo':False,'un':{},'st':{},'me':'','sc':[],'nc':{},'go':['hike'],'big':0,**k}
FAR=lambda i,to,a,b,k='work',f='10:00',w=None,**x:{'id':i,'to':to,'a':a,'b':b,'k':k,'f':f,'w':w or [22,14,10,0],**x}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    def ctx(w=390,h=844,touch=True,sw='block',site=None,add=None,**k):
        """site：第三份天气给什么；不给就是取不到"""
        c=b.new_context(service_workers=sw,viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion='reduce',locale='zh-CN',timezone_id='Asia/Shanghai',permissions=['clipboard-read','clipboard-write'],**k);c.site=site;c.hit=[];c.om=[]
        if add:c.add_init_script(add)
        c.route(re.compile('api.open-meteo.com'),lambda r:(c.om.append(r.request.url),r.abort()));c.route(re.compile('/weather(-near)?.json'),lambda r:r.abort())
        c.route(re.compile('/weather-more.json'),lambda r:(c.hit.append(1),r.fulfill(status=200,content_type='application/json',headers=JS,body=c.site) if c.site else r.fulfill(status=404)));return c
    def at(c,h='',data=None,cst=NOW,home=True):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]))
        if data:g.add_init_script("if(!localStorage.getItem('aichuxing-1.6'))localStorage.setItem('aichuxing-1.6',%s)"%json.dumps(json.dumps(data)))
        if cst:g.clock.set_fixed_time(Z(cst))
        g.goto(U+h);g.wait_for_timeout(450)
        if home and not data and not h:E(g,"($$('.fs').forEach(e=>e.remove()),closeFs(),U.seen=true,U.snd=false,save(),home(),null)");w8(g)
        return g
    E=lambda g,s,*a:g.evaluate(s,*a)
    T=lambda g,s:E(g,f"(()=>{{const e=[...document.querySelectorAll({json.dumps(s)})].at(-1);return e?e.innerText.replace(/\\s+/g,' ').trim():''}})()")
    N=lambda g,s:g.locator(s).count();w8=lambda g,t=140:g.wait_for_timeout(t);shut=lambda g:(E(g,'(popAll(),null)'),w8(g))
    D=lambda **k:{'C':C0,'U':usr(**{x:y for x,y in k.items() if x!='T'}),'TRIPS':k.get('T',[])}
    def find(g,q,k=None):
        """在搜城市那页打字，给了 k 就点它"""
        g.fill('#csi',q);w8(g,80)
        if k:g.click(f'.csl [data-v="{k}"]');w8(g,200)
        return E(g,"[...document.querySelectorAll('.csl button')].map(b=>b.dataset.v)") if N(g,'#csi') else []
    # ---- 1 城市资料自己对一遍 ----
    c=ctx();g=at(c);LK=E(g,'LITE');ck('国内四百多座、国外一百多座',len(LK)==573 and E(g,"LITE.filter(k=>CITIES[k].dom=='cn').length")==417,len(LK))
    ck('编号不重，也不和 15 座撞',len(set(LK))==len(LK) and not set(LK)&set(E(g,'ORDER')))
    x=E(g,"LITE.filter(k=>{const c=CITIES[k],q=c.clim;return!(c.n&&c.py&&c.en&&c.c&&Array.isArray(c.ll)&&Math.abs(c.ll[0])<=70&&Math.abs(c.ll[1])<=180&&q.length>=3&&q.slice(0,3).every(a=>a.length==12&&a.every(Number.isFinite))&&q[0].every((h,i)=>h>=q[1][i]&&h<50&&q[1][i]>-45&&q[2][i]>=0&&q[2][i]<=31))})");ck('名字、拼音、坐标、十二个月的冷热都齐',x==[],x)
    x=E(g,"LITE.filter(k=>{try{new Intl.DateTimeFormat('en',{timeZone:CITIES[k].tz});return false}catch{return true}})");ck('时区都认得',x==[],x)
    x=E(g,"LITE.filter(k=>!CITIES[k].dom&&!PGT[CITIES[k].pg])");ck('国外每座都写了插座',x==[],x)
    x=E(g,"(()=>{const m={};for(const k of LITE)if(/^c\\d{4}$/.test(k))(m[CITIES[k].n]??=[]).push(k);return Object.entries(m).filter(e=>e[1].length>1)})()");ck('地级市没有重名的',x==[],x)
    ck('坐标在中国里面',E(g,"LITE.filter(k=>CITIES[k].dom=='cn'&&!(CITIES[k].ll[0]>3&&CITIES[k].ll[0]<54&&CITIES[k].ll[1]>73&&CITIES[k].ll[1]<136))")==[])
    n=E(g,"[dstH('c4401'),dstH('c4301'),dstH('beijing'),dstH('osaka')].map(Math.round)");ck('到广州、长沙、北京、大阪的远近对',90<n[0]<130 and 600<n[1]<680 and 1900<n[2]<2000 and 2400<n[3]<2600,n)
    # ---- 2 搜 ----
    E(g,"trip(null)");w8(g,250);ck('一排窗的头一个是搜城市','搜城市' in T(g,'#ntr .wn:first-child') if N(g,'#ntr .wn:first-child')==1 else E(g,"document.querySelector('#ntr .wn').innerText.includes('搜城市')"));ck('住的那座不摆出来',N(g,'#ntr [data-v=c4403]')==0);g.click('[data-act=ncs]');w8(g,250)
    ck('没打字先摆常去的','国内' in T(g,'#csr') and '港澳和国外' in T(g,'#csr') and '自己写一个' in T(g,'#csr'),T(g,'#csr'))
    for q,k in(('长沙','c4301'),('changsha','c4301'),('cs','c4301'),('西安','c6101'),('xian','c6101'),('大阪','osaka'),('osaka','osaka'),('dali','c5329'),('大理','c5329'),('义乌','c330782'),('成都','chengdu'),('cd','chengdu'),('Tokyo','tokyo'),(' 重 庆 ','c5001')):
        L=find(g,q);ck(f'搜 {q}',k in L[:3],L[:6])
    ck('打国家，出那个国家的几座',set(find(g,'日本'))>={'tokyo','osaka','kyoto'},find(g,'日本'));ck('打省，出那个省的',set(find(g,'云南'))>={'c5301','c5329','c5307'})
    find(g,'火星');ck('搜不到的说没找到，能自己写','没找到「火星」' in T(g,'#csr') and N(g,'[data-act=csnew]')==1,T(g,'#csr'));find(g,'<img src=x onerror=alert(1)>'[:16]);ck('打的字当字看，不当代码',N(g,'#csr img')==0)
    find(g,'深圳');ck('住的那座点不了','你住在这' in T(g,'#csr') and g.locator('.csl [data-v=c4403]').is_disabled(),T(g,'#csr'));find(g,'成都');ck('有整套资料的写出来','有地图和去处' in T(g,'#csr'),T(g,'#csr'));ck('搜到的字不撑出去',E(g,"document.querySelector('.sh').scrollWidth<=document.querySelector('.sh').clientWidth"))
    # ---- 3 长沙：高铁 ----
    find(g,'changsha','c4301');ck('挑好回到建一趟',E(g,"[NT.to,NT.v]")==['c4301','r'] and T(g,'#ntr .on b')=='长沙' if N(g,'#ntr .on b') else E(g,"NT.to")=='c4301',E(g,'[NT.to,NT.v]'));x=T(g,'#ntv');ck('写离家多远，先选好高铁','离深圳 6' in x and '公里' in x and E(g,"document.querySelector('#ntv [aria-checked=true],#ntv [aria-selected=true]').textContent")=='高铁',x)
    ck('问的是几点发车',T(g,'#ntg')=='几点发车');ck('提前半小时到，路上 45 分钟',T(g,'#ntw')=='8:45 得出门，7:40 叫你',T(g,'#ntw'))
    g.click('#ntv [data-v=p]');w8(g);ck('换成飞机，马上重算',T(g,'#ntg')=='几点起飞' and T(g,'#ntw').startswith('7:00 得出门'),(T(g,'#ntg'),T(g,'#ntw')));g.click('#ntv [data-v=c]');w8(g);ck('换成开车，问几点出发',T(g,'#ntg')=='几点出发' and '动身' in T(g,'#ntw'),(T(g,'#ntg'),T(g,'#ntw')));g.click('#ntv [data-v=r]');w8(g)
    # ---- 4 几点发车：一分一格的滚轮 ----
    g.click('#ntf');w8(g,300);x=E(g,"[...document.querySelectorAll('#pkw .wc')].map(c=>c.children.length)");ck('小时 24 格，分钟 60 格',x==[24,60],x);E(g,"document.querySelectorAll('#pkw .wc')[0].focus()");
    for _ in range(3):g.keyboard.press('ArrowDown')
    E(g,"document.querySelectorAll('#pkw .wc')[1].focus()")
    for _ in range(7):g.keyboard.press('ArrowDown')
    w8(g,350);ck('转到哪算哪，一分也行',E(g,'NT.f')=='13:07' and '11:52 得出门' in T(g,'.hfx'),(E(g,'NT.f'),T(g,'.hfx')));g.click('.sheet:last-child .wide[data-act=close]') if N(g,'.sheet:last-child .wide[data-act=close]') else E(g,'pop()');w8(g,200);ck('回到建一趟，时间换了',T(g,'#ntf')=='13:07' and T(g,'#ntw').startswith('11:52 得出门'),(T(g,'#ntf'),T(g,'#ntw')))
    g.click('[data-act=ntok]');w8(g,400);t=E(g,"({v:TR.v,to:TR.to,f:TR.f})");ck('建好了，记下怎么去',t=={'v':'r','to':'c4301','f':'13:07'},t);ck('说清按哪座城市的冷热配的','清单按长沙' in T(g,'.toast'),T(g,'.toast'));I=E(g,"all().map(i=>i.id)");td=E(g,"TODO.map(t=>t[1]).join()");ck('在国内：不要护照、转换插头',not {'passport','adapter'}&set(I),I);ck('要办的是高铁票','高铁票' in td and '机票' not in td,td);ck('没有「看起飞」这种话','起飞' not in E(g,"document.querySelector('.phone').innerText"),E(g,"document.querySelector('.phone').innerText")[:300])
    E(g,"(stage('door'),null)");w8(g);x=T(g,'#hero, .guide') or T(g,'.phone');E(g,"(there(),null)");w8(g,200);x=T(g,'#inf');ck('没整理的那几样写明没有','长沙还没有整理地图、去处和当地礼仪' in x and '入境' not in x,x[:300]);ck('没有空的地图和空图',N(g,'#vp .st')==0 and E(g,"[...document.querySelectorAll('.phone img')].filter(i=>i.offsetParent&&i.complete&&!i.naturalWidth).length")==0)
    ck('没报错1',not g.er,g.er)
    # 高铁走完：结尾是发车，票面写车站
    E(g,"(openTrip(TR.id,'door'),all().forEach(i=>S.st[i.id]=1),TODO.forEach(t=>S.todo[t[0]]=true),S.pass=S.mdone=S.lid=true,hit(),rAll(),party(),null)");w8(g,1200);x=E(g,"document.querySelector('.phone').innerText");ck('结尾说的是出发，票面写拼音','都备齐了，出发' in x and '起飞' not in x and '登机' not in x and 'Changsha' in x,x[-300:]);ck('结尾的图是高铁',E(g,"[...document.querySelectorAll('.phone img')].some(i=>/train.webp/.test(i.src)&&i.getBoundingClientRect().width>100)"),E(g,"[...document.querySelectorAll('.phone img')].map(i=>i.getAttribute('src')).join()")[-300:]);shut(g);ck('没报错2',not g.er,g.er);c.close()
    # ---- 5 第三份天气：用得上才取 ----
    c=ctx(site=more());g=at(c);w8(g,300);ck('没去更多城市，不取第三份',c.hit==[],c.hit);E(g,"(trip(null,'c4301'),null)");w8(g,500);ck('挑了才取，取一次',len(c.hit)==1,c.hit);E(g,"ntTo('c3702')");w8(g,300);ck('再换一座不用重取',len(c.hit)==1 and E(g,"!!LX.d.c3702"),(c.hit,E(g,'Object.keys(LX.d)')));E(g,"(NT.a='2026-12-30',NT.b='2027-01-01',rCal(),null)");g.click('[data-act=ntok]');w8(g,300);ck('按预报配的',E(g,"TR.w")[:2]==[26,18],E(g,'TR.w'));E(g,'(there(),null)');w8(g,200);x=T(g,'#inf');ck('写清是预报','Open-Meteo 的预报' in x and '更新' in x,x[:300])
    ck('要的时候没单独问这座城市',not c.om or all(u.count('%2C')+u.count(',')>10 for u in c.om),c.om[:2]);n=len(json.dumps(E(g,"localStorage.getItem('aichuxing-wxm')")));ck('手机里只留用得上的几座',E(g,"Object.keys(JSON.parse(localStorage.getItem('aichuxing-wxm')).d).length")<=3 and n<4000,n)
    # 预报变了：说一声
    E(g,"(S.hit=1,save(),null)");c.site=more(chg={'c3702':(9,2,90,85,63)});g.clock.set_fixed_time(Z('2026-12-28T15:00'));E(g,"(LX.ck=0,LX.at-=4*36e5,MJ=null,getWx())");w8(g,500);E(g,"(stage('night'),null)");w8(g,200);x=E(g,"AL().map(i=>i.id)");ck('变天了，多出来的先问',bool(x) and 'umbrella' in E(g,"[...S.al,...all().map(i=>i.id)]"),x);ck('没报错3',not g.er,g.er);c.close()
    c=ctx();g=at(c);E(g,"(trip(null,'c4301'),null)");w8(g,500);E(g,"(NT.a='2026-12-30',NT.b='2027-01-01',rCal(),null)");g.click('[data-act=ntok]');w8(g,300);E(g,'(there(),null)');w8(g,200);x=T(g,'#inf');ck('取不到就按往年，说清楚','没连上天气服务' in x and '往年同期' in x,x[:300]);ck('取不到也不拿着坐标去问别人',all('28.' not in u or len(u)>300 for u in c.om) and not any('latitude=28' in u for u in c.om));ck('没报错4',not g.er,g.er)
    for bad in('{}','[]','null','{"at":1}',json.dumps({'at':9e15,'from':'x','order':[],'data':[]}),json.dumps({'at':int(Z(NOW).timestamp()*1000)-36e5,'from':NOW[:10],'order':['c4301'],'data':[[0,[1],[2],[3]]]}),json.dumps({'at':int(Z(NOW).timestamp()*1000)-36e5,'from':NOW[:10],'order':['c4301'],'data':[['x',['a'],['b'],[None],[None],[None]]]})):
        c.site=bad;E(g,"(LX={at:0,d:{}},MJ=null,ME0=0,wxTry=0,getWx())");w8(g,120)
    ck('第三份写得乱七八糟，也不坏',not g.er and E(g,"!Object.keys(LX.d.c4301||{}).length"),(g.er,E(g,'JSON.stringify(LX)')));c.close()
    # ---- 6 自己写一座 ----
    c=ctx(site=more());g=at(c);E(g,"(trip(null),null)");w8(g,200);g.click('[data-act=ncs]');w8(g,200);find(g,'老家村');g.click('[data-act=csnew]');w8(g,200);ck('把打过的名字带过来',g.input_value('#cun')=='老家村');ck('国内不问时差',N(g,'[data-act=cuo]')==0);g.click('[data-act=cug][data-v=""]');w8(g);ck('国外才问时差',N(g,'[data-act=cuo]')==2);g.click('[data-act=cuo][data-v="1"]');w8(g);ck('时差能改','快 1 小时' in T(g,'.stp2'),T(g,'.stp2'));g.click('[data-act=cug][data-v=cn]');w8(g);g.click('[data-act=cuz][data-v=ice]');w8(g)
    g.click('[data-act=cuok]');w8(g,250);k=E(g,'NT.to');ck('就去这',k.startswith('u') and E(g,f"U.cu[{json.dumps(k)}]")==['老家村','ice','cn',0],k);x=T(g,'.ntb dl');ck('不知道多远，不写多远','公里' not in x and '怎么去' in x,x);g.click('[data-act=ntok]');w8(g,300);ck('说清按什么配的','清单按「零下」配的' in T(g,'.toast'),T(g,'.toast'));I=E(g,"all().map(i=>i.n).join()");ck('按零下配：羽绒服在，短裤不在','羽绒' in I and '短裤' not in I,I);E(g,'(there(),null)');w8(g,200);x=T(g,'#inf');ck('写明没有预报','没有预报' in x and '自己写的' in x,x[:260]);ck('不编每天的天气',E(g,"document.querySelectorAll('#inf .wxs li').length")==0)
    g.reload();w8(g,500);ck('重新打开还在',E(g,f"CITIES[{json.dumps(k)}]?.n")=='老家村' and E(g,"nextUp()[0].to")==k);E(g,"(popAll(),home(),trip(null),cityS({on:ntTo}),null)");w8(g,200);ck('下次直接点','自己写过的' in T(g,'#csr') and '老家村' in T(g,'#csr'));find(g,'laojia');E(g,"(CS.q='',cuS(),null)");w8(g,150);g.click('[data-act=cuok]');w8(g);ck('没写名字就先写','先写个名字' in T(g,'.toast'));g.fill('#cun','大阪');g.click('[data-act=cuok]');w8(g,250);ck('写的正好认得，就用认得的',E(g,'NT.to')=='osaka' and '本来就认得' in T(g,'.toast'),(E(g,'NT.to'),T(g,'.toast')))
    # 名字里带尖括号的：哪一页都只当文字，不当网页代码
    c2=ctx(site=more());h=at(c2);E(h,"(window.UK=addU('<q id=zz>a','cold','',3),TRIPS.push(pin({id:'z1',to:UK,a:'2027-01-05',b:'2027-01-07',k:'work',f:'10:00',v:'p'})),TRIPS.push(pin({id:'z0',to:UK,a:'2026-12-10',b:'2026-12-12',k:'fun',f:'10:00',v:'p'})),U.cities.push(UK),U.st[UK]=NOW0,save(),null)");bad=[];saw=0
    for s in('home()','trip(null,UK)',"trip('z1')",'cityS({on:()=>{}})',"(cityS({on:()=>{}}),CS.q='<q id=zz>a',csR())","(CS={q:'<q id=zz>a',on:()=>{}},cuS())","openTrip('z1','prep')","openTrip('z1','night')","openTrip('z1','door')","openTrip('z1','back')",'moreS()','bellS()','zone()',"(S.k='night',zone())",'there()',"list('edit')","cardW('peace')",'calW()','city(UK)','picker()','stkS()',"(me(),mTo('trip'))","mTo('log')","hisS('z0')",'ped()','oflS2()','A.again0()','mvo()','hsS()',"lock('door')",'security()',"topM('z1')",'undoB(CITIES[UK].n,()=>{},900)','party()'):
        E(h,"(popAll(),document.querySelectorAll('.fs').forEach(e=>e.remove()),closeFs(),null)")
        try:E(h,f'(({s}),null)')
        except Exception as e:bad.append((s,str(e)[:90]));continue
        w8(h,170);saw+='<q id=zz>a' in E(h,"document.querySelector('.phone').innerText")
        if N(h,'#zz'):bad.append(s)
    ck('自己写的名字带尖括号，哪一页都只当文字',not bad and saw>12,(bad,saw));l=E(h,"(openTrip('z1'),shareL().url)");ck('没报错5a',not h.er,h.er);c2.close();c2=ctx(site=more());h=at(c2,h='#'+l.split('#')[1]);w8(h,200);ck('别人发来的，尖括号直接去掉',N(h,'#zz')==0 and E(h,'CT().n')=='q id=zza',E(h,'CT().n'));c2.close()
    # ---- 7 国外：大阪 ----
    x=T(g,'#ntr .on b') if N(g,'#ntr .on b') else '';ck('国外不问怎么去',not g.locator('#ntv').is_visible() and T(g,'#ntg')=='几点起飞',T(g,'.ntb dl'));g.click('[data-act=ntok]');w8(g,300);I=E(g,"Object.fromEntries(all().map(i=>[i.id,i.w]))");td=E(g,"TODO.map(t=>t[1]).join()");ck('要护照和签证','passport' in I and '签证' in td,(list(I),td));ck('插头写清是哪种','两脚' in I.get('adapter',''),I);ck('时差对',E(g,"off('osaka',NOW0)")==1);E(g,'(there(),null)');w8(g,200);x=E(g,"document.querySelector('#inf').textContent");ck('签证写去哪查，不瞎说','没有整理' in x and '领事服务网' in x,x[:400]);ck('没报错5',not g.er,g.er)
    x=E(g,"['kualalumpur','sydney','losangeles','istanbul','kyoto'].map(k=>[flyH(k),PGT[CITIES[k].pg][0]])");ck('飞多久大概对',3<=x[0][0]<=5 and 8<=x[1][0]<=10.5 and 12<=x[2][0]<=15 and 8<=x[3][0]<=11,x);c.close()
    # ---- 8 从哪出发 ----
    c=ctx(site=more());g=at(c);E(g,"(setV(),null)");w8(g,200);g.click('#vs [data-act=hcity]');w8(g,200);g.click('[data-act=hcs]');w8(g,200);ck('挑住的城市，只摆国内和港澳','港澳和国外' not in T(g,'#csr') and find(g,'大阪')==[],T(g,'#csr'));find(g,'wuhan','c4201');ck('住在武汉了',E(g,'[U.hc,hmN()]')==['c4201','武汉'],E(g,'[U.hc,hmN()]'));ck('设置里写着','武汉' in T(g,'#vs'));E(g,"(home(),trip(null,'chengdu'),null)");w8(g,200);x=T(g,'#ntv');ck('远近从武汉算','离武汉 9' in x and E(g,'NT.v')=='p',x);E(g,"ntTo('c4301')");w8(g);ck('武汉去长沙是高铁',E(g,'NT.v')=='r' and '离武汉' in T(g,'#ntv'),T(g,'#ntv'));g.click('[data-act=ncs]');w8(g,200);find(g,'深圳','c4403');ck('换了住处，深圳也能当目的地',E(g,'NT.to')=='c4403' and T(g,'#ntr [data-v=c4403] b')=='深圳');ck('深圳用自己的照片',E(g,"document.querySelector('#ntr [data-v=c4403] img').getAttribute('src')")=='t/shenzhen-0.webp')
    g.click('[data-act=ntok]');w8(g,300);x=E(g,"document.querySelector('.phone').innerText");E(g,"(zone(),null)");w8(g,150);y=T(g,'.sheet');shut(g);ck('页面上不再写死深圳出发','比深圳' not in x+y and '武汉' in y,y[:200]);g.reload();w8(g,500);ck('重新打开还是武汉',E(g,'hmN()')=='武汉');E(g,"(goScene('hike'),null)");w8(g,300);x=T(g,'.nb');ck('武汉附近没整理去处，直接让写','从 武汉 出发' in x and N(g,'.nb .plc')==0 and N(g,'#nbi')==1 and '这是武汉市区的天气' in x,x[:300]);ck('武汉的天气有预报',E(g,"wx(hcOf(nbT()),dd(NOW0,1)).live")==True);ck('没报错6',not g.er,g.er);c.close()
    # 老用户：之前选过住在北京的
    c=ctx(site=more());g=at(c,data=D(hc='@beijing',T=[FAR('t1','shanghai','2027-01-10','2027-01-12'),FAR('t2','hongkong','2027-01-15','2027-01-16')]));ck('旧数据照旧算：没记怎么去的当飞机，香港当过关',E(g,"TRIPS.map(wayOf)")==['p','c']);ck('住的地方认得',E(g,'[hmN(),hmK()]')==['北京','beijing']);E(g,"(openTrip('t1'),null)");w8(g,300);ck('几点出门没变',E(g,'leaveAt(TR)')==420 or E(g,'leaveAt(TR)')==7,E(g,'leaveAt(TR)'));ck('没报错7',not g.er,g.er);c.close()
    # ---- 9 过关、开车 ----
    c=ctx(site=more());g=at(c);E(g,"(trip(null,'hongkong'),null)");w8(g,200);ck('深圳去香港先选过关',E(g,'NT.v')=='c' and '过关' in T(g,'#ntv'),T(g,'#ntv'));ck('写几点动身','动身' in T(g,'#ntw'),T(g,'#ntw'));g.click('[data-act=ntok]');w8(g,300);x=E(g,"[...TODO.map(t=>t[1]),...all().map(i=>i.n)].join()");ck('要通行证，不要高铁票','通行证' in x and '高铁票' not in x,x);E(g,"(home(),trip(null,'c4413'),null)");w8(g,200);ck('去惠州先选高铁',E(g,'NT.v')=='r');g.click('#ntv [data-v=c]');w8(g);ck('国内开车就叫开车','开车' in T(g,'#ntv') and '过关' not in T(g,'#ntv'));g.click('[data-act=ntok]');w8(g,300);x=E(g,"TODO.map(t=>t[1]).join()");ck('开车要检查车子','油' in x and '高铁票' not in x and '机票' not in x,x);E(g,"(home(),trip(null,'c4413'),null)");w8(g,200);ck('上次开车去的，这次还先选开车',E(g,'NT.v')=='c');ck('去海南隔着海，选飞机',E(g,"wayDef('sanya')")=='p' and E(g,"wayDef('c4601')")=='p');shut(g)
    # ---- 10 链接 ----
    R=E(g,"TRIPS.map(t=>[t.to,link(t)])");E(g,"(addU('老家村','cold','cn',0),trip(null,Object.keys(U.cu)[0]),null)");w8(g,200);g.click('[data-act=ntok]');w8(g,300);S1=E(g,'link(TR)');S2=E(g,'shareL().url');S3=E(g,'calTag()');E(g,"(U.hc='c4201',regH('c4201'),save(),null)");M=E(g,'mvL().url');ck('没报错8',not g.er,g.er);c.close()
    for nm,l,to,v in(('过关',R[0][1],'hongkong','c'),('开车',R[1][1],'c4413','c'),('自己写的',S1,'老家村',None),('自己写的带清单',S2,'老家村',None),('日历里的',S3,'老家村',None)):
        c=ctx(site=more());g=at(c,h='#'+l.split('#')[1]);w8(g,300);x=E(g,"TR&&[TR.to,wayOf(TR),CT().n]");ck(f'打开{nm}链接',x and to in(x[0],x[2]) and(v is None or x[1]==v) and not g.er,(x,g.er,l[:120]));c.close()
    c=ctx(site=more());g=at(c,h='#'+M.split('#')[1]);w8(g,200);g.click('[data-act=mvy]');w8(g,300);x=E(g,"[TRIPS.map(t=>[CITIES[t.to].n,wayOf(t)]),U.hc,hmN(),Object.values(U.cu)]");ck('搬手机：怎么去、住哪、自己写的都带过去',x==[[['香港','c'],['惠州','c'],['老家村','r']],'c4201','武汉',[['老家村','cold','cn',0]]] and not g.er,(x,g.er));c.close()
    for h in('#t=c4301.2027-01-04.2027-01-07.work.1000.r','#t=c9999.2027-01-04.2027-01-07.work.1000.r','#t=x.2027-01-04.2027-01-07.work.1000','#t=c4301.2027-01-04.2027-01-07.work.1000.zz','#t=__proto__.2027-01-04.2027-01-07.work.1000.r','#t=osaka.2027-01-04.2027-01-07.fun.1000.r'):
        c=ctx();g=at(c,h=h);x=E(g,"[TRIPS.filter(t=>t.id!='demo').length,TR?.to,TR?.v]");ck('手写的链接 '+h[3:16],not g.er and((h.startswith('#t=c4301') and(x[1]=='c4301' or h.endswith('.zz') and x[0]==0)) or(h.startswith('#t=osaka') and x[1]=='osaka' and E(g,'wayOf(TR)')=='p') or('c9999' in h or 'x.' in h or 'proto' in h) and x[1]!='c4301' and x[0]==0),(x,g.er));c.close()
    # ---- 11 加到主屏幕 ----
    T0=[FAR('t1','c4301','2027-01-10','2027-01-12',v='r'),FAR('t3','osaka','2027-02-10','2027-02-12','fun',v='p')];SA="Object.defineProperty(navigator,'standalone',{get:()=>true})"
    c=ctx(user_agent=IPH);g=at(c,data=D());ck('还没建过行程，不提加到主屏幕',N(g,'.hsb')==0);c.close()
    c=ctx(user_agent=IPH,site=more());g=at(c,data=D(T=T0));ck('建过了，首页提一次',N(g,'.hsb')==1 and '加到主屏幕' in T(g,'.hsb'),T(g,'.hsb'));ck('iPhone 不放 manifest，放了就不记网址',N(g,'link[rel=manifest]')==0 and N(g,'link[rel=apple-touch-icon]')==1);g.click('[data-act=hs]');w8(g,200);H=E(g,'location.hash');ck('开着的时候网址里带着行程',H.startswith('#m=') and len(H)<9000,len(H));x=T(g,'.sheet');ck('三步写清楚','分享' in x and '添加到主屏幕' in x and '不会同步' in x,x);shut(g);ck('关掉就把网址收回去',E(g,'location.hash')=='');ck('提过就不再提',N(g,'.hsb')==0);ck('设置里还能找到',E(g,"(setV(),1)") and N(g,'#vs [data-act=hs]')==1);ck('没报错9',not g.er,g.er);c.close()
    c=ctx(user_agent=IPH,add=SA,site=more());g=at(c,h=H,home=False);w8(g,300);ck('第一次从图标打开，东西都在',E(g,"[TRIPS.map(t=>t.to+t.v),U.seen,location.hash]")==[['c4301r','osakap'],True,''],E(g,"[TRIPS.map(t=>t.to+t.v),U.seen,location.hash]"));E(g,"(dropT(TRIPS[0].id),null)");w8(g);g.goto(U+H);w8(g,500);ck('再从图标打开，不重读旧的',E(g,"TRIPS.map(t=>t.to)")==['osaka'] and N(g,'.sheet')==0,E(g,"TRIPS.map(t=>t.to)"));E(g,'(setV(),null)');w8(g);ck('图标里不再劝人加',N(g,'#vs [data-act=hs]')==0);ck('没报错10',not g.er,g.er);c.close()
    c=ctx(user_agent=IPH,add=SA,site=more());g=at(c,home=False);w8(g,300);ck('图标里是空的，能把原来的搬过来','把原来的搬过来' in T(g,'.lgn'),T(g,'.lgn'));g.click('[data-act=hsi]');w8(g,200);g.fill('#hsl','随便写的');g.click('[data-act=hspo]');w8(g);ck('贴错了说一声','没认出来' in T(g,'.toast'));g.fill('#hsl','搬家\n'+U+H);g.click('[data-act=hspo]');w8(g,300);ck('贴上链接就能搬',N(g,'[data-act=mvy]')==1,T(g,'.sheet'));g.click('[data-act=mvy]');w8(g,300);ck('搬过来了',E(g,'TRIPS.length')==2 and not g.er,g.er);c.close()
    c=ctx(user_agent=AND);g=at(c,data=D(T=T0));ck('安卓有 manifest',N(g,'link[rel=manifest]')==1);g.click('[data-act=hs]');w8(g,200);ck('安卓写点菜单，不改网址','菜单' in T(g,'.sheet') and E(g,'location.hash')=='',T(g,'.sheet'));E(g,"(()=>{const e=new Event('beforeinstallprompt');e.prompt=()=>{window.PR=1};e.userChoice=Promise.resolve({outcome:'dismissed'});dispatchEvent(e)})()");w8(g);ck('能直接弹的就给一个按钮',N(g,'[data-act=hsp]')==1);g.click('[data-act=hsp]');w8(g);ck('点了真的去问，没答应还能再点',E(g,'window.PR')==1 and N(g,'[data-act=hsp]')==1);ck('没报错11',not g.er,g.er);c.close()
    c=ctx(user_agent=WXI);g=at(c,data=D(T=T0));ck('微信里首页不提',N(g,'.hsb')==0);E(g,'(hsS(),null)');w8(g);ck('微信里说换到 Safari','微信里加不了' in T(g,'.sheet') and 'Safari' in T(g,'.sheet'),T(g,'.sheet'));ck('没报错12',not g.er,g.er);c.close()
    c=ctx();g=at(c);x=E(g,"fetch('app.webmanifest').then(r=>r.json())");ck('manifest 写对了',x['name']=='爱出行' and x['display']=='standalone' and len(x['icons'])>=3,x)
    for i in x['icons']:
        s=g.request.get(U+i['src']);m=Image.open(io.BytesIO(s.body()));ck('图标大小 '+i['src'],f'{m.width}x{m.height}'==i['sizes'],m.size)
    m=Image.open(io.BytesIO(g.request.get(U+'icon-180.png').body()));ck('iPhone 的图标 180，没有透明边',m.size==(180,180) and(m.mode=='RGB' or m.convert('RGBA').getextrema()[3][0]==255),(m.size,m.mode));c.close()
    # ---- 12 反馈 ----
    c=ctx(user_agent=IPH);g=at(c,data=D(T=T0));E(g,'(setV(),null)');w8(g);g.click('#vs [data-act=fb]');w8(g,200);x=T(g,'.sheet');ck('先给看会带上哪一行','爱出行 1.' in x and 'iPhone' in x and '行程和清单不会带' in x,x);g.click('[data-act=fbg]');w8(g);ck('没写就先写两句','先写两句' in T(g,'.toast'));g.fill('#fbt','我去的城市搜不到');g.click('[data-act=fbc]');w8(g);x=E(g,'navigator.clipboard.readText()');ck('复制的只有写的话和那一行','我去的城市搜不到' in x and '长沙' not in x and '大阪' not in x and '#t=' not in x and '@' in x,x);ck('没报错13',not g.er,g.er);c.close()
    # ---- 13 换城市、常去的 ----
    c=ctx(site=more());g=at(c);E(g,'(picker(),null)');w8(g,200);g.click('[data-act=pks]');w8(g,200);find(g,'qingdao','c3702');ck('搜到的直接选上',E(g,"PK.s.has('c3702')") and g.locator('.pw [data-v=c3702]').get_attribute('aria-pressed')=='true');g.click('[data-act=pkok]');w8(g,300);ck('加进常去的',E(g,"U.cities.includes('c3702')"));E(g,"(city('c3702'),null)");w8(g,250);x=T(g,'#vc');ck('城市页有天气没地图','天气和穿着' in x and '还没有整理' in x and N(g,'#vc .st')==0,x[:300]);ck('没报错14',not g.er,g.er)
    # ---- 14 贴纸 ----
    E(g,"(Object.assign(U.st,{c4301:NOW0,osaka:NOW0,c3702:NOW0,[addU('老家村','cold','cn',0)]:NOW0}),save(),stkS(),null)");w8(g,250);x=T(g,'.sheet');ck('更多城市也有贴纸',all(w in E(g,"[...document.querySelectorAll('.sheet svg,.sheet')].map(e=>e.textContent).join()") for w in('长沙','大阪','青岛')),x[:300]);ck('没报错15',not g.er,g.er);c.close()
    # ---- 15 放得下 ----
    for w,h,big in((320,568,0),(360,640,0),(390,664,0),(390,844,1),(430,932,0)):
        c=ctx(w,h,site=more());g=at(c,data=D(big=big,T=T0,hc='c420624' if False else 'c4201'));bad=[]
        for nm,s in(('首页','home()'),('建一趟',"trip(null,'c4301')"),('搜城市',"cityS({on:()=>{}})"),('自己写',"(CS={q:'火星',on:()=>{}},cuS())"),('几点',"(trip(null,'c4301'),A.nttm())"),('主屏幕','hsS()'),('搬过来','hsP()'),('反馈','fbS()'),('长沙',"openTrip('t1')"),('当地','there()'),('城市页',"city('osaka')"),('设置','setV()'),('住在哪',"A.hcity()"),('加城市','picker()')):
            try:E(g,f'({s},null)')
            except Exception as e:bad.append((nm,str(e)[:120]));continue
            w8(g,120);r=E(g,"(()=>{const P=document.querySelector('.phone'),o=[...document.querySelectorAll('.sheet .sh,.fs,.vw.on,#vh,#vc,#vs')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.id||e.className);const last=[...document.querySelectorAll('.sheet .sh')].at(-1),q=last?.getBoundingClientRect();return[document.documentElement.scrollWidth<=innerWidth,o,!q||q.top>=0]})()")
            if not r[0] or r[1] or not r[2]:bad.append((nm,r))
            if N(g,'.sheet .sh'):
                t=E(g,"[...[...document.querySelectorAll('.sheet .sh')].at(-1).querySelectorAll('button,input')].filter(b=>b.offsetParent&&!b.disabled&&!b.closest('.whl,.cg')).map(b=>{const r=b.getBoundingClientRect();return[b.dataset.act||b.id,Math.round(r.width),Math.round(r.height)]}).filter(x=>x[2]<36)")
                if t:bad.append((nm,'太矮',t[:4]))
            E(g,"(popAll(),document.querySelectorAll('.fs').forEach(e=>e.remove()),closeFs(),null)")
        ck(f'{w}×{h}{" 大字" if big else ""} 都放得下',not bad,bad);ck(f'{w}×{h} 没报错',not g.er,g.er);c.close()
    # ---- 16 断网：更多城市也能打开 ----
    c=ctx(sw='allow',site=more());g=at(c,cst=None);a=E(g,'dd(NOW0,3)');z=E(g,'dd(NOW0,5)');E(g,f"(trip(null,'c4301'),NT.a='{a}',NT.b='{z}',ntOk(),null)");wait=lambda s,n=60:any(E(g,s) or g.wait_for_timeout(500) for _ in range(n));ck('网页和图存好了',wait("oflOk()"),E(g,'[OFE,OFN,OFF0.size].join()'));c.set_offline(True);g.reload();w8(g,900);BAD="[...document.querySelectorAll('.phone img')].filter(i=>i.getAttribute('src')&&i.offsetParent&&i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src'))";ck('断网能打开，图都在',E(g,"nextUp()[0]?.to")=='c4301' and E(g,BAD)==[],E(g,BAD));E(g,"(openTrip(nextUp()[0].id),null)");w8(g,400);ck('断网进行程，图都在',E(g,BAD)==[],E(g,BAD));E(g,"(there(),null)");w8(g,300);ck('断网看当地',E(g,BAD)==[] and '长沙' in T(g,'#inf'),E(g,BAD));E(g,"(home(),trip(null),cityS({on:ntTo}),null)");w8(g,200);ck('断网也能搜',find(g,'大阪')[:1]==['osaka']);ck('没报错16',not g.er,g.er);c.set_offline(False);c.close()
    b.close()
print(f'任意城市：{ok} 项通过，{no} 项没过');sys.exit(1 if no else 0)
