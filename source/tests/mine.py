"""「我的」的检查：上半页、行程（走完的一直留着）、十二项习惯真的起作用、操作记录、设置、搬家、旧数据、各种宽度。python3 mine.py [网址]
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
NOW='2026-12-28T10:00';NWK=[];GOOD=(20,12,5,2,0,10,22);WETTISH=(20,13,45,61,.6,10,20);RAIN=(20,12,95,63,12,20,30)
def fc(start,chg={},base=GOOD,n=12):
    T=[day(start,i) for i in range(n)];out=[]
    for k in NWK:
        c=chg.get(k,chg.get('*',{}));V=[c if isinstance(c,tuple) else c.get(t,base) for t in T];f=lambda j:[v[j] for v in V]
        out.append({'daily':{'time':T,'temperature_2m_max':f(0),'temperature_2m_min':f(1),'precipitation_probability_max':f(2),'weather_code':f(3),'precipitation_sum':f(4),'wind_speed_10m_max':f(5),'wind_gusts_10m_max':f(6)}})
    return out
site=lambda at=NOW,**k:json.dumps({'at':int(Z(at).timestamp()*1000)-36e5,'order':NWK,'data':fc(at[:10],**k)})
C0={'must':{},'no':{},'bag':{},'t':{},'n':{},'note':{},'own':[]}
def usr(**k):return {'in':'','seen':True,'cities':['shanghai'],'hotel':{},'snd':False,'va':False,'vo':False,'un':{},'st':{},'me':'','sc':[],'nc':{},'go':['hike'],'big':0,**k}
FAR=lambda i,to,a,b,k='work',f='10:00',w=None,**x:{'id':i,'to':to,'a':a,'b':b,'k':k,'f':f,'w':w or [22,14,10,0],**x}
NEAR=lambda i,s,to,a,b,f='07:30',**x:{'id':i,'near':1,'k':'near','s':s,'to':to,'hc':'shenzhen','a':a,'b':b,'f':f,'q':'1',**x}
NW={'d':[[20,12,5,'partly',0,10,22,2,1],[20,12,5,'partly',0,10,22,2,1]],'c':[21,14]}
# 1.9.1 存下来的样子：没有习惯、记录、名字这些；走完的两趟，一趟在这里装过
OLD={'C':{**C0,'must':{'umbrella':True},'own':[{'id':'o1','n':'泳镜','s':'泳镜','w':'这趟加的','bag':'case','t':'night','img':'goggle','must':False}]},
 'U':usr(st={'shanghai':'2026-11-18'},un={'dress':1}),
 'TRIPS':[FAR('h1','shanghai','2026-11-18','2026-11-20'),NEAR('h2','camp','xichong','2026-12-12','2026-12-13','10:00',nw=NW,w=[20,12,5,2]),FAR('t1','shanghai','2027-01-10','2027-01-12'),NEAR('t2','hike','wutong','2027-01-02','2027-01-02',nw=NW,w=[20,12,5,2])],
 'P':{'h1':{'k':'back','st':{'shirt':1,'laptop':1,'passport':1,'phone':1,'knit':1,'o1':1},'todo':{},'no':{},'own':[],'late':{},'q':{},'pos':{},'tab':'case','lid':False,'sel':None,'umb':2,'n':0,'run':0,'last':0,'spot':{},'ph':0,'un':{'knit':True},'pass':True,'mdone':True,'fin':True,'hit':1,'al':[],'wno':{},'rem':{'prep':1,'night':1,'door':1,'back':1},'tm':{}}}}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    def ctx(w=390,h=844,touch=True,rm='reduce',**k):
        c=b.new_context(service_workers='block',viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion=rm,locale='zh-CN',timezone_id='Asia/Shanghai',permissions=['clipboard-read','clipboard-write'],**k);c.site=None
        c.route(re.compile('api.open-meteo.com|/weather.json'),lambda r:r.abort());c.route(re.compile('/weather-near.json'),lambda r:r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=c.site) if c.site else r.abort());return c
    def at(c,cst=NOW,h='',data=None,fix=True):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]))
        if data:g.add_init_script("if(!localStorage.getItem('aichuxing-1.6'))localStorage.setItem('aichuxing-1.6',%s)"%json.dumps(json.dumps(data)))
        if fix:g.clock.set_fixed_time(Z(cst))
        g.goto(U+h);g.wait_for_timeout(450);return g
    E=lambda g,s,*a:g.evaluate(s,*a)
    T=lambda g,s:E(g,f"(()=>{{const e=document.querySelector({json.dumps(s)});return e?e.innerText.replace(/\\s+/g,' ').trim():''}})()")
    N=lambda g,s:g.locator(s).count();w8=lambda g,t=140:g.wait_for_timeout(t)
    me=lambda g:(g.click('.dkb[data-v=me]'),w8(g));tab=lambda g,t:(g.click(f'.mtb [data-v={t}]'),w8(g,80));shut=lambda g:(E(g,'(popAll(),null)'),w8(g))
    c=ctx();g=at(c);NWK=E(g,'NWK');c.close()
    # 你好，新来的：什么都没有
    c=ctx();c.site=site();g=at(c);E(g,"($$('.fs').forEach(e=>e.remove()),closeFs(),U.seen=true,save(),home(),null)");me(g)
    ck('没名字就说没名字',T(g,'.pfu h1')=='还没起名字' and T(g,'.pfu p')=='住在深圳');ck('三个数都是零',[T(g,f'.pfn button:nth-child({i})') for i in(1,2,3)]==['0处 去过','0天 在外','0张 贴纸'],T(g,'.pfn'));ck('没有行程，去建一趟','还没有行程' in T(g,'#mpn') and N(g,'#mpn [data-act=hub]')==1 and N(g,'[data-act=hisd]')==0)
    g.click('#mpn [data-act=hub]');w8(g);ck('点开是选目的',N(g,'.sheet .sct')==1);shut(g);tab(g,'log');ck('没有记录也说明白','还没有记录' in T(g,'#mpn') and '只存在这台手机上' in T(g,'#mpn'));tab(g,'hb');ck('十三项习惯',N(g,'.hbc')==13 and N(g,'.hbc.on')==0 and N(g,'[data-act=hbz]')==0);ck('没有出错',not g.er,g.er);c.close()
    # 旧数据：1.9.1 存的，照常打开，走完的都在
    c=ctx();c.site=site();g=at(c,data=OLD);ck('旧数据打开没出错',not g.er,g.er);ck('首页只有没走完的',N(g,'.tc')==2);me(g)
    ck('去过两处，在外五天，一张贴纸',[T(g,f'.pfn button:nth-child({i})') for i in(1,2,3)]==['2处 去过','5天 在外','1张 贴纸'],T(g,'.pfn'));ck('四张卡片，没去的在前',N(g,'.ntc')==4 and N(g,'.ntc.past')==2,T(g,'#mpn'))
    ck('先按出差、旅行、附近分，数对得上',T(g,'.mch')=='全部 4 出差 2 旅行 附近 2',T(g,'.mch'));ck('里面再分还没去和去过的','还没去2 趟' in T(g,'#mpn').replace(' 2 趟','2 趟') and '去过的2 趟' in T(g,'#mpn').replace(' 2 趟','2 趟'),T(g,'#mpn'));ck('去过的',N(g,'.ntc.past')==2 and '露营 西涌，2 天' in T(g,'#mpn') and '12月12日到13日' in T(g,'#mpn'),T(g,'#mpn'));ck('拿过贴纸的城市，贴在照片上',N(g,'.ntc.past .ph svg')==1)
    ck('还没去的写还差什么',N(g,'.ntc em')==2 and '件事要办' in T(g,'.mfl') and '周六 7:30 出门' in T(g,'.mfl'),T(g,'.mfl'));ck('走完那趟的装箱进度，换成了那次带了什么',E(g,"[!SS.h1,TRIPS.find(t=>t.id=='h1').rc.it.length]")==[True,5] or E(g,"TRIPS.find(t=>t.id=='h1').rc.it.length")>=4,E(g,"TRIPS.find(t=>t.id=='h1').rc"))
    g.click('.mch [data-v=""]');w8(g);g.locator('.ntc.past',has_text='上海，3 天').click();w8(g)
    x=T(g,'.hst');ck('走完的一趟：去哪、哪几天、那几天几度','上海' in x and '11月18日到20日，出差 3 天，14 到 22 度' in x,x);n0=E(g,"TRIPS.find(t=>t.id=='h1').rc.it.length");ck('带了几样',f'带了 {n0} 样' in x,x);ck('回来那天点过没用上的，接着算',E(g,"document.querySelector('.hsl .no')?.dataset.v")=='knit')
    ck('必带的和身上的，不能点没用上',E(g,"[...document.querySelectorAll('.hsl button')].every(b=>!['laptop','phone'].includes(b.dataset.v))"));g.click('.hsl [data-v=shirt]');w8(g);ck('点一下，下次先不带',E(g,'U.un.shirt')==1 and N(g,'.hsl .no')==2 and '先不带长袖衬衫' in T(g,'.toast'),T(g,'.toast'))
    g.fill('#hsi','外滩夜跑，风比想的大');g.press('#hsi','Enter');w8(g);ck('写一句，存下了',E(g,"TRIPS.find(t=>t.id=='h1').say")=='外滩夜跑，风比想的大');g.click('.hsp+.x');w8(g);ck('卡片用那句话当标题','外滩夜跑，风比想的大' in T(g,'#mpn') and '上海，11月18日到20日' in T(g,'#mpn'),T(g,'#mpn'));tab(g,'hb');ck('没用上的收在习惯里','2 样，下次先不带' in T(g,'.mel1') or '3 样，下次先不带' in T(g,'.mel1'),T(g,'.mel1'));ck('改过的清单也写着','加了 1 样' in T(g,'.mel1') and '改成必带 1 样' in T(g,'.mel1'),T(g,'.mel1'))
    g.click('[data-act=uns]');w8(g);n1=N(g,'.unl li');g.click('.unl [data-v=shirt]');w8(g);ck('下次还带',E(g,'U.un.shirt')is None and N(g,'.unl li')==n1-1);shut(g)
    # 再去一趟、删掉、撤回
    tab(g,'trip');E(g,"(mTr('h2'),null)");w8(g);ck('那次没在这里装，直说','那次没有在这里装东西' in T(g,'.hst'),T(g,'.hst'));g.click('[data-act=hago]');w8(g);ck('再去一趟：目的和地方填好了',E(g,'[NB.s,NB.to,NB.a>NOW0]')==['camp','xichong',True],E(g,'[NB.s,NB.to]'));shut(g);E(g,"(mTr('h1'),null)");w8(g);g.click('[data-act=hago]');w8(g);ck('出差那趟也能再去',E(g,'[NT.to,NT.k,NT.a>NOW0]')==['shanghai','work',True]);shut(g)
    E(g,"(mTr('h2'),null)");w8(g);g.click('[data-act=hdel]');w8(g);ck('删掉以后数跟着变，能撤回',N(g,'.ntc.past')==1 and '1处' in T(g,'.pfn') and '那趟删掉了' in T(g,'.ubar'),T(g,'.pfn')+T(g,'.ubar'));g.click('.ubar button');w8(g);ck('撤回来了',N(g,'.ntc.past')==2 and '2处' in T(g,'.pfn') and E(g,"!U.lg.some(e=>e.k=='hdel')"))
    # 还没走完的点开是清单，返回回到我的
    E(g,"($('#vm').scrollTop=200,null)");w8(g,60);E(g,"(mTr('t1'),null)");w8(g);ck('还没走完的，打开清单',E(g,'V')=='trip' and E(g,'TR.id')=='t1' and g.get_attribute('#bk1','aria-label')=='回我的');g.click('#bk1');w8(g);ck('返回回到我的，停在刚才的地方',E(g,'V')=='me' and abs(E(g,"$('#vm').scrollTop")-200)<3,E(g,"[V,$('#vm').scrollTop]"));g.click('.dkb[data-v=home]');w8(g);g.click('.tb >> nth=0');w8(g);ck('从首页点开的，返回还是首页',g.get_attribute('#bk1','aria-label')=='回首页');g.click('#bk1');w8(g);ck('回到首页',E(g,'V')=='home')
    g.reload();w8(g,500);ck('关掉再打开，都还在',E(g,"[pastT().length,TRIPS.find(t=>t.id=='h1').say]")==[2,'外滩夜跑，风比想的大']);ck('没有出错',not g.er,g.er);c.close()
    # 附近的没用上，按目的记
    c=ctx();c.site=site();dt=json.loads(json.dumps(OLD));dt['P']['h2']={**dt['P']['h1'],'st':{'tent':1,'sbag':1,'pot':1,'chair':1},'un':{}};g=at(c,data=dt);me(g);E(g,"(mTr('h2'),null)");w8(g);g.click('.hsl [data-v=chair]');w8(g);ck('露营没用上的，只记在露营里',E(g,"[U.nc.camp.no.chair,!!U.un.chair]")==['a',False] and '下次去露营先不带' in T(g,'.toast'),T(g,'.toast'));shut(g);E(g,"(nearB(null,'camp','xichong'),nbOk(),null)");w8(g);ck('下次露营就不带折叠椅了',E(g,"!all().some(i=>i.id=='chair')&&gone().some(i=>i.id=='chair')"));c.close()

    # ===== 习惯：每一项都要真的改 =====
    c=ctx();c.site=site(chg={'*':{'2027-01-02':WETTISH,'2027-01-03':WETTISH}});g=at(c,data=OLD)
    def hb(k,v):
        E(g,"(MT='hb',me(),null)");w8(g,80);g.click(f'[data-act=hbs][data-v={k}]');w8(g,80);g.click(f'[data-act=hbv][data-v="{v}"]');w8(g,80);x=T(g,'.hfx');g.click('.sheet .wide');w8(g,80);return x
    def tp(k,v,z=''):
        E(g,"(MT='hb',me(),null)");w8(g,80);g.click(f'[data-act=hbs][data-v={k}]');w8(g,80)
        if z:g.click(f'[data-act=hbz2][data-v={z}]');w8(g,60)
        for j,t in enumerate(v):g.locator('.wc').nth(j).locator('button',has_text=re.compile('^%s$'%t)).evaluate('e=>e.click()')
        w8(g,320);x=T(g,'.hfx');g.click('.sheet .wide');w8(g,80);return x
    F=lambda s:E(g,f"within(TRIPS.find(t=>t.id=='t1'),()=>({s}))");R=lambda s:E(g,f"within(TRIPS.find(t=>t.id=='t2'),()=>({s}))")
    ck('平常：前一晚 21 点，提前 3 小时出门，再提前半小时叫',F("[STG.night.at,hm(leaveAt(TR)),STG.door.at]")==['21:00','07:00','06:30'],F("[STG.night.at,hm(leaveAt(TR)),STG.door.at]"));x=tp('n',['20','00']);ck('前一晚改 20 点，两种行程都变',F('STG.night.at')=='20:00' and R('STG.night.at')=='20:00' and '20:00 叫你' in x,x);ck('卡片变蓝，写着改成什么',T(g,'.hbc.on')=='前一晚几点叫我 20:00',T(g,'.hbc.on'))
    x=tp('r',['1','30']);ck('家到机场一个半小时，早半小时出门',F("[hm(leaveAt(TR)),STG.door.at]")==['06:30','06:00'] and '6:30 出门' in x,x);tp('e',['3','0']);ck('到机场宽松点，再早一小时',F("hm(leaveAt(TR))")=='05:30');x=tp('c',['1','30']);ck('出门前一个半小时叫',F('STG.door.at')=='04:00' and R('STG.door.at')=='06:00',F('STG.door.at')+R('STG.door.at'))
    ck('短途几点出门不跟着机场变',R('TR.f')=='07:30');ck('提醒列表也是新时间','20:00' in (E(g,"(openTrip('t1'),bellS(),null)")or T(g,'#rem')) and '4:00' in T(g,'#rem'),T(g,'#rem'));shut(g)
    b0=set(F("Object.keys(BASE)"));x=hb('t',-4);b1=set(F("Object.keys(BASE)"));ck('怕冷，多配几样',b1>b0 or b1-b0,b1-b0);ck('多出来的写着怕冷',all(F(f"BASE.{i}.w").startswith('你怕冷') for i in b1-b0),[F(f"BASE.{i}.w") for i in b1-b0]);ck('那句话说的是真的',x.startswith('改完是这样') and ('多了' in x or '少了' in x),x);ck('写出来的度数还是真的',E(g,"within(TRIPS.find(t=>t.id=='t1'),()=>Object.values(BASE).every(i=>!/最低 10°/.test(i.w)))"));r1=set(R("Object.keys(BASE)"));hb('t',4);b2=set(F("Object.keys(BASE)"));r2=set(R("Object.keys(BASE)"));ck('怕热，衣服少或者换薄的',b2!=b1 and 'cardigan' not in b2 or 'tee' in b2,b2^b0);ck('爬山也跟着变，怕热的不带抓绒',('fleece' in r1) and ('fleece' not in r2),(r1-r2,r2-r1));hb('t',0);ck('改回来就和没设过一样',set(F("Object.keys(BASE)"))==b0 and E(g,"'t' in U.hb")is False)
    q0=F("[BASE.shirt.q,BASE.under.q]");hb('w',1);q1=F("[BASE.shirt.q,BASE.under.q]");hb('w',-1);q2=F("[BASE.shirt.q,BASE.under.q]");ck('换洗衣服多带、少带',q1==[q0[0]+1,q0[1]+1] and q2[0]<=2 and q2[1]<q0[1],(q0,q1,q2));hb('w',0)
    hb('x',1);ck('不托运：要办的多一件，液体写上 100 毫升',F("TODO.some(t=>t[0]=='mini')") and '100 毫升' in F('BASE.care.w') and F('TODO.length')<=7);ck('附近的不受影响',not R("TODO.some(t=>t[0]=='mini')"));hb('x',0)
    E(g,"(['lenses','camera','razor'].forEach(i=>myAdd(myNew(i,myN(i),i,{m:i=='lenses'?1:0}))),null)");ck('出差的清单里都有，隐形眼镜是必带',F("['lenses','camera','razor'].every(i=>BASE[i])&&BASE.lenses.must==1&&BASE.camera.w=='你常带的'"));ck('当天来回的爬山不带剃须刀',R("[!!BASE.lenses,!!BASE.camera,!!BASE.razor]")==[True,True,False])
    E(g,"(openTrip('t1'),list('tick'),null)");w8(g);ck('清单里看得到','隐形眼镜' in T(g,'.lc') and '剃须刀' in T(g,'.lc'));shut(g);E(g,"(openTrip('t2'),stage('night'),null)");w8(g);ck('背包里放得下，画面没错',not g.er,g.er)
    B=lambda s="'hike'":E(g,f"(()=>{{const b=bestOf({s});return[b.s,b.v]}})()");y0=B();ck('平常先看周末，周末小雨就看平时',y0==['2026-12-29',2],y0);hb('g',1);y1=B();ck('小雨照去：周末就算适合',y1==['2027-01-02',2],y1);hb('g',-1);ck('有雨就不去：那天是别去',E(g,"fitOf('hike','wutong','2027-01-02',0).v")==0);ck('标准变了，不弹天气变了',E(g,"within(TRIPS.find(t=>t.id=='t2'),()=>VD())")=='');hb('g',0);hb('d',1);y2=B();ck('只看周末：挑的是周末',y2[0] in('2027-01-02','2027-01-03'),y2);hb('d',2);y3=B();ck('哪天都行：最早适合的一天',y3==['2026-12-29',2],y3);hb('d',0)
    f0=E(g,"(()=>{NB=nbN('hike','wutong');NB.f=lvHb(nbT());return NB.f})()");x=hb('o',-1);f1=E(g,"(()=>{NB=nbN('hike','wutong');NB.f=lvHb(nbT());return NB.f})()");ck('早一小时出门',f0=='07:30' and f1=='06:30' and '6:30 出门' in x,(f0,f1,x));hb('o',1);ck('晚一小时，天黑前回得来才往后挪',E(g,"(()=>{const t={...nbT(),f:'x'};NB=nbN('hike','wutong');const f=lvHb(nbT()),P=planOf({...nbT(),f});return!P.over})()"));hb('o',0);hb('q',1.25) if 0 else hb('q','1.25');ck('走得慢，建的时候先选好慢一点',E(g,"nbN('hike','wutong').q")=='1.25');E(g,"(nearB(null,'hike','wutong'),null)");w8(g);ck('那一页上也是',E(g,"document.querySelector('[data-act=nbq][aria-checked=true]')?.dataset.v")=='1.25');shut(g)
    E(g,"(MT='hb',me(),null)");w8(g);n=N(g,'.hbc.on');ck('一键都改回平常',T(g,'.hbz')==f'{n} 项都改回平常',T(g,'.hbz'));g.click('.hbz');w8(g);ck('都回到平常',E(g,'Object.keys(U.hb).length')==0 and N(g,'.hbc.on')==0 and F("[STG.night.at,hm(leaveAt(TR)),STG.door.at]")==['21:00','07:00','06:30'] and set(F("Object.keys(BASE)"))==b0|{'lenses','camera','razor'});ck('没有出错',not g.er,g.er);c.close()
    # 自己定的目的：常带的也放进去
    c=ctx();c.site=site();dt=json.loads(json.dumps(OLD));dt['U']['hb']={'k':['camera'],'n':22};dt['U']['sc']=[{'id':'u1','n':'夜钓','im':'fish','len':1,'w':{'rain':1,'wind':0,'sun':0,'cold':0},'it':[['fish','鱼竿',1,'pack','night','c0']] ,'rm':[['1n','买鱼饵']]}];g=at(c,data=dt);x=E(g,"(()=>{const t=regN({...NEAR0,id:'z9'});return[Object.keys(nkit(t,1)),stgOf(t).u0?.at]})()".replace('NEAR0',"{near:1,k:'near',s:'u1',to:'',hc:'shenzhen',pn:'水库',go:60,len:6,two:0,a:'2027-01-05',b:'2027-01-05',f:'16:00',q:'1'}"));ck('自己定的目的也加常带的，前一晚的提醒跟着 22 点','camera' in x[0] and x[1]=='22:00',x);c.close()

    # ===== 操作记录 =====
    c=ctx();c.site=site();g=at(c,data=OLD);K=lambda:E(g,"U.lg.map(e=>e.k)")
    E(g,"(trip(null,'chengdu','fun'),NT.a='2027-01-20',NT.b='2027-01-22',ntOk(),null)");w8(g);ck('建一趟，记一条',K()==['new'] and E(g,"lgS(U.lg[0])")=='建了去成都的行程',K());E(g,"(stage('night'),null)");w8(g);[E(g,"(put(queue()[0].id),null)") or w8(g,60) for _ in range(3)];ck('接连装的合成一条',K()==['put','new'] and E(g,"lgS(U.lg[0])")=='去成都，装好 3 样',E(g,"lgS(U.lg[0])"));E(g,"(()=>{const i=Object.keys(S.st)[0];A.out({dataset:{id:i}})})()");ck('又拿出来的不算',E(g,"lgS(U.lg[0])")=='去成都，装好 2 样')
    E(g,"(stage('prep'),null)");w8(g);g.click('#mon .todo button >> nth=0');w8(g);ck('办好一件',K()[0]=='todo' and '办好 1 件事' in E(g,"lgS(U.lg[0])"),K());E(g,"(list('edit'),null)");w8(g);E(g,"(edit('knit'),null)") if E(g,"!!BASE.knit") else E(g,"(edit(all().find(i=>!i.must&&i.bag!='body').id),null)");w8(g);g.click('.k3 .no');w8(g);ck('清单里不带了',K()[0]=='no' and '清单里不带' in E(g,"lgS(U.lg[0])"));shut(g)
    ns=E(g,"Object.keys(SS[TRIPS.find(t=>t.to=='chengdu').id].st).length");E(g,"(dropT(TRIPS.find(t=>t.to=='chengdu').id),null)");w8(g);ck('取消也记，整份留着',K()[0]=='drop' and E(g,"U.lg[0].t.to")=='chengdu' and ns>0 and E(g,"Object.keys(U.lg[0].s.st).length")==ns);g.click('.ubar button');w8(g);ck('马上撤回，就当没取消过','drop' not in K() and E(g,"TRIPS.some(t=>t.to=='chengdu')"));E(g,"(dropT(TRIPS.find(t=>t.to=='chengdu').id),undoX(),null)");w8(g);g.reload();w8(g,500);me(g);tab(g,'log');ck('关掉再打开，还能放回来',N(g,'[data-act=lgb]')==1 and '取消了去成都的行程' in T(g,'.lgl') and '今天' in T(g,'.lgl'),T(g,'.lgl'))
    g.click('[data-act=lgb]');w8(g);ck('放回来了，装到哪也回来',E(g,"(()=>{const t=TRIPS.find(t=>t.to=='chengdu');return[!!t,Object.keys(SS[t.id].st).length]})()")==[True,ns] and N(g,'[data-act=lgb]')==0 and K()[0]=='undo',K());g.click('.lgl [data-act=mtr] >> nth=0');w8(g);ck('点一条，打开那一趟',E(g,'V')=='trip' and E(g,'TR.to')=='chengdu');g.click('#bk1');w8(g)
    ck('示例的不记',E(g,"(()=>{const n=U.lg.length;lg('put',{id:'demo',to:'dubai'},{x:'a'});return U.lg.length==n})()"));E(g,"(()=>{for(let i=0;i<260;i++)lg('set',0,{x:'第'+i+'条'})})()");ck('最多两百条',E(g,'U.lg.length')==200);E(g,'(me(1),null)');w8(g);ck('先摆六十条，再往前要点一下',N(g,'.lgl li:not(.lgd)')==60);g.click('[data-act=lgm]');w8(g);ck('看更早的',N(g,'.lgl li:not(.lgd)')==140)
    g.click('[data-act=lgc]');w8(g,60);ck('清空要点两次',E(g,'U.lg.length')==200);g.click('[data-act=lgc]');w8(g);ck('清空了，能撤回',E(g,'U.lg.length')==0 and N(g,'.ubar')==1);g.click('.ubar button');w8(g);ck('记录撤回来了',E(g,'U.lg.length')==200);E(g,"(U.lg=[],save(),setV(),null)");w8(g);g.click('.mel [data-act=nl]');w8(g);ck('设置里能关',E(g,'U.nl')==1);E(g,"(lg('set',0,{x:'a'}),null)");ck('关了就不记',E(g,'U.lg.length')==0);g.click('.sth .bk0');w8(g);ck('那一栏说关着','记录关着' in T(g,'#mpn'));g.click('#mpn [data-act=nl]');w8(g);ck('在那儿也能打开',not E(g,'U.nl') and '还没有记录' in T(g,'#mpn'));ck('没有出错',not g.er,g.er);c.close()
    # 别的操作也记对
    c=ctx();c.site=site();g=at(c,data=OLD);E(g,"(A.hcgo({dataset:{v:'@shanghai'}}),null)");w8(g);ck('换住处','住处换成上海'==E(g,"lgS(U.lg[0])"));E(g,"(U.hc='shenzhen',PK={s:new Set(['shanghai','tokyo'])},pkDone(true),null)");ck('常去的城市','常去的城市选了 2 座'==E(g,"lgS(U.lg[0])"),E(g,"lgS(U.lg[0])"));E(g,"(openTrip('t1'),cardW(),null)");w8(g,700);E(g,'(cdCopy(),null)');w8(g);ck('复制链接','复制了去上海的链接'==E(g,"lgS(U.lg[0])"),E(g,"lgS(U.lg[0])"));shut(g);E(g,"(()=>{const a=HTMLAnchorElement.prototype;a.click=()=>{};calGo()})()");ck('写进日历','去上海的提醒写进了手机日历'==E(g,"lgS(U.lg[0])"));E(g,"(trip('t1'),NT.f='12:00',ntOk(),null)");w8(g);ck('改行程','改了去上海的行程'==E(g,"lgS(U.lg[0])"));ck('名字里的符号不会当成网页',E(g,"(()=>{lg('sc',0,{x:'<img src=x onerror=alert(1)>'});return lgS(U.lg[0]).includes('<img')})()")is False);c.close()

    # ===== 编辑资料、封面、设置 =====
    c=ctx();c.site=site();g=at(c,data=OLD);me(g);ck('封面是下一趟要去的地方','n/wutong' in g.get_attribute('.pfc img','src'),g.get_attribute('.pfc img','src'));g.click('.pfe');w8(g);g.fill('#pnm','小楠<b>');g.fill('#pbi','周末爬山，平时出差');g.click('.avr [data-v="3"]');w8(g);ck('换头像，写了一半的名字还在',g.input_value('#pnm')=='小楠<b>' and E(g,'U.av')==3);g.click('.cvr [data-v=shanghai]');w8(g);g.click('.sheet .wide');w8(g);ck('改完就在页面上',T(g,'.pfu h1')=='小楠<b>' and T(g,'.pfb')=='周末爬山，平时出差' and 'shanghai' in g.get_attribute('.pfc img','src'),T(g,'.pf'))
    im=Image.new('RGB',(900,600),(220,60,40));bf=io.BytesIO();im.save(bf,'JPEG');g.click('.avt');w8(g);g.set_input_files('#avf',{'name':'a.jpg','mimeType':'image/jpeg','buffer':bf.getvalue()});w8(g,500);ck('从相册选一张，缩小以后单独存',E(g,"[U.av,avP().startsWith('data:image/jpeg'),avP().length<40000]")==['p',True,True],E(g,"[U.av,avP().length]"));g.set_input_files('#avf',{'name':'a.txt','mimeType':'text/plain','buffer':b'hello'});w8(g,300);ck('不是照片就说打不开','打不开' in T(g,'.toast') and E(g,'U.av')=='p');g.click('.sheet .wide');w8(g);g.reload();w8(g,500);me(g);ck('重开以后头像和名字都在',g.get_attribute('.pfu .avt img','src').startswith('data:image/jpeg') and T(g,'.pfu h1')=='小楠<b>')
    g.click('.mnv [data-act=set]');w8(g);x=T(g,'#vs');ck('平常的设置都在',all(k in x for k in('住在哪','大字','声音','自动播报','操作记录','没网也能用','搬到另一台手机','隐私政策','用户协议','返回实验室','看起飞','从头看一遍','去登录')),x);ck('设置页没有底部菜单',not g.locator('.dock').is_visible());g.click('.mel [data-act=snd]');w8(g);ck('开关能用',E(g,'U.snd')is True);g.click('.mel [data-v=隐私政策]');w8(g);x=T(g,'.sheet >> nth=-1') if 0 else E(g,"[...document.querySelectorAll('.sheet')].at(-1).innerText");ck('隐私政策写了记录和头像','操作记录' in x and '最多 200 条' in x and '相册' in x and '12 月 30 日' in x,x[:200]);shut(g);g.click('.sth .bk0');w8(g);ck('返回回到我的',E(g,'V')=='me');g.click('.mnv [data-act=set]');w8(g);g.click('[data-act=again0]');w8(g);g.click('[data-act=again1]');w8(g,300);ck('从头看一遍，全清空',E(g,"[TRIPS.filter(t=>!isD(t)).length,U.nm,U.lg.length,avP(),Object.keys(U.hb).length]")==[0,'',0,'',0]);ck('没有出错',not g.er,g.er);c.close()
    # 三个快捷入口和三个数
    c=ctx();c.site=site();g=at(c,data=OLD);me(g);x=T(g,'.pfq');ck('快捷入口写着现在的数','常用的目的 1 个' in x and '常去的城市 1 座' in x and '必带' in x,x);g.click('.pfq [data-act=scgo]');w8(g);ck('常用的目的',N(g,'.fs.sp')==1);g.click('[data-act=spno]');w8(g,400);g.click('.pfq [data-act=addcity]');w8(g);ck('常去的城市',N(g,'.fs.pk')==1);g.click('[data-act=pkno]');w8(g,400);ck('回来还在我的',E(g,'V')=='me');g.click('.pfq [data-act=mylist]');w8(g);ck('我的清单',N(g,'.lc')==1 and E(g,'LM')=='edit');shut(g);g.click('#bk1');w8(g);ck('看完清单回到我的',E(g,'V')=='me');g.click('.pfn button >> nth=2');w8(g);ck('贴纸',N(g,'.skl li')==1);shut(g);tab(g,'log');g.click('.pfn button >> nth=0');w8(g);ck('点去过，直接滑到去过的',E(g,'[MT,MC]')==['trip',''] and E(g,"(()=>{const a=$('#mpast').getBoundingClientRect().top,b=$('#vm').getBoundingClientRect();return a>b.top&&a<b.bottom-60})()") and T(g,'.mtb [aria-selected=true]')=='行程');c.close()

    # ===== 滑动：上半页收起来，栏目条停在顶上；左右划换栏 =====
    c=ctx(rm='no-preference');c.site=site();g=at(c,data=OLD,fix=False);me(g);w8(g,400);g.wait_for_function("document.querySelector('.mtb i').style.transform");tp=lambda s:E(g,f"document.querySelector('{s}').getBoundingClientRect().top")
    ck('一开始顶上是透明的',not E(g,"$('.mnv').classList.contains('on')"));E(g,"($('#vm').scrollTop=700,null)");w8(g,150);ck('滑下去，头像和栏目条停在顶上',E(g,"$('.mnv').classList.contains('on')") and abs(tp('.mnv'))<2 and abs(tp('.mtb')-52)<2,(tp('.mnv'),tp('.mtb')));tab(g,'hb');w8(g,400);ck('换一栏，从头看起，栏目条不动',abs(tp('.mtb')-52)<2 and tp('.mh2')<140,(tp('.mtb'),tp('.mh2')))
    cd=c.new_cdp_session(g)
    def swipe(dx,dy=0,y=500):
        x0=300 if dx<0 else 90;cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y}]})
        for i in range(1,7):cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dx*i/6,'y':y+dy*i/6}]});g.wait_for_timeout(16)
        cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});g.wait_for_timeout(420)
    swipe(-160);ck('往左划，到记录',E(g,'MT')=='log');swipe(160);ck('往右划，回习惯',E(g,'MT')=='hb');swipe(-40);ck('划一点点不换',E(g,'MT')=='hb');n=N(g,'.sheet');ck('划的时候不会点开卡片',n==0,n);swipe(-90,-160);ck('斜着往上滑不换',E(g,'MT')=='hb');swipe(160);swipe(160);ck('第一栏再往右划，停住',E(g,'MT')=='trip');ck('没有出错',not g.er,g.er);c.close()

    # ===== 搬到另一台手机 =====
    c=ctx();c.site=site();dt=json.loads(json.dumps(OLD));dt['U'].update(hb={'t':-4,'k':['lenses','camera'],'n':20},nm='小楠',bio='周末爬山',av=3,cv='shanghai');dt['TRIPS'][0]['say']='外滩夜跑';g=at(c,data=dt);u=E(g,'mvL().url');E(g,'(mvo(),null)');w8(g);ck('搬家说清楚带什么','去过的 2 趟' in T(g,'.sheet') and '习惯' in T(g,'.sheet') and '操作记录不带' in T(g,'.sheet'),T(g,'.sheet'));c.close()
    c=ctx();c.site=site();g=at(c,h=u[u.index('#'):]);w8(g);ck('那边先问一声','去过的 2 趟' in T(g,'.sheet'),T(g,'.sheet'));g.click('[data-act=mvy]');w8(g,400);ck('习惯、名字、封面都过来了',E(g,"[U.hb.t,U.hb.n,U.my.map(m=>m.i).join(),U.nm,U.bio,U.av,U.cv]")==[-4,'20:00','lenses,camera','小楠','周末爬山',3,'shanghai'],E(g,"JSON.stringify([U.hb,U.nm,U.av,U.cv])"));ck('去过的也过来了，不混进没去的',E(g,"[pastT().length,ownT().length,pastT().find(t=>t.to=='shanghai').say]")==[2,2,'外滩夜跑'],E(g,"JSON.stringify(TRIPS.map(t=>[t.to,t.a]))"));me(g);ck('那边的我的也对','小楠' in T(g,'.pf') and '2处' in T(g,'.pfn'));ck('没有出错',not g.er,g.er)
    E(g,"(()=>{const j={C:{},U:{hb:{t:-99,n:'x',k:['lenses','坏的',1],zz:1},nm:'a'.repeat(80),av:77,cv:'../x'},T:[],H:[['mars','2026-01-01','2026-01-02','work','10:00'],['shanghai','2099-01-01','2099-01-02','work','10:00'],['tokyo','2026-02-01','2026-02-03','fun','10:00','<b>好']]};U=U0();U.seen=true;TRIPS=[];location.hash='#m='+zip2(j);mvIn()})()");w8(g);g.click('[data-act=mvy]');w8(g,300);ck('外面来的一项一项核对',E(g,"[JSON.stringify(U.hb)+U.my.map(m=>m.i),U.nm.length,U.av,U.cv,TRIPS.length,TRIPS[0].to]")==['{}lenses',12,0,'',1,'tokyo'],E(g,"JSON.stringify([U.hb,U.nm,U.av,U.cv,TRIPS.length])"));me(g);ck('写的那一句不会当成网页','<b>好' in T(g,'#mpn'),T(g,'#mpn'));c.close()
    c=ctx();c.site=site();g=at(c,data=OLD);E(g,"(()=>{for(let i=0;i<90;i++)TRIPS.push(pin({id:'q'+i,to:ORDER[i%15],a:dd('2024-01-01',i*7),b:dd('2024-01-01',i*7+2),k:'fun',f:'10:'+String(10+i%50),say:'第'+i+'次出门写的一句话'+i*7919}));arcAll()})()");x=E(g,"(()=>{const m=mvL();return[m.url.length,m.his,m.hl,m.lost]})()");ck('去过的太多，先丢最早的，没去的一趟不丢',x[0]<=3700 and x[1]>0 and x[3]==0,x);me(g);ck('九十多趟也摆得开',N(g,'.ntc')==94 and not g.er,g.er);c.close()

    # ===== 发给 TA、换到浏览器写日历：习惯配出来的也带过去 =====
    c=ctx();c.site=site();dt=json.loads(json.dumps(OLD));dt['U']['hb']={'t':-4,'k':['lenses','camera','makeup'],'w':1,'n':20,'r':90,'c':1.5};g=at(c,data=dt);LS_="within(TRIPS.find(t=>t.id=='%s'),()=>all().map(i=>i.n+i.q+(i.must?'必':'')).sort())";a1=E(g,LS_%'t1');a2=E(g,LS_%'t2');u1=E(g,"shareL(TRIPS.find(t=>t.id=='t1')).url") if 0 else E(g,"(use(TRIPS.find(t=>t.id=='t1')),shareL().url)");u2=E(g,"(use(TRIPS.find(t=>t.id=='t2')),shareL().url)")
    E(g,"(use(TRIPS.find(t=>t.id=='t1')),S.tm.back='07:30',S.rem.prep=false,null)");v1=E(g,'calTag()');w1=E(g,"[STG.night.ds+' '+T('night'),STG.door.ds+' '+T('door'),T('back')]");v2=E(g,"(use(TRIPS.find(t=>t.id=='t2')),calTag())");w2=E(g,"[T('night'),T('door')]");c.close()
    for u,a,n in((u1,a1,'出差'),(u2,a2,'爬山')):
        c=ctx();c.site=site();g=at(c,h=u[u.index('#'):]);w8(g);z=E(g,"all().map(i=>i.n+i.q+(i.must?'必':'')).sort()");ck(f'发给 TA 的{n}清单，和我这边一样',z==a,(sorted(set(a)-set(z)),sorted(set(z)-set(a))));ck('TA 的习惯没被改',E(g,'Object.keys(U.hb).length')==0);c.close()
    c=ctx();c.site=site();g=at(c,h=v1);w8(g);ck('浏览器里写日历，时间和这边一样',E(g,"[STG.night.ds+' '+T('night'),STG.door.ds+' '+T('door'),T('back')]")==w1 and E(g,'S.rem.prep')is False and '写进手机日历' in T(g,'.sheet'),(E(g,"[STG.night.ds+' '+T('night'),STG.door.ds+' '+T('door'),T('back')]"),w1));ck('没有出错',not g.er,g.er);c.close()
    c=ctx();c.site=site();g=at(c,h=v2);w8(g);ck('爬山那趟也一样',E(g,"[T('night'),T('door')]")==w2,(E(g,"[T('night'),T('door')]"),w2));c.close()
    # 自己写的去处，走完再去；自己定的目的删掉了，名字还在
    c=ctx();c.site=site();dt=json.loads(json.dumps(OLD));dt['U']['sc']=[{'id':'u1','n':'夜钓','im':'fish','len':1,'w':{'rain':1,'wind':0,'sun':0,'cold':0},'it':[['fish','鱼竿',1,'pack','night','c0']],'rm':[]}];dt['TRIPS']+=[NEAR('h3','hike','','2026-12-20','2026-12-20',pn='松山湖',go=120,len=6,two=0,nw={'d':NW['d'][:1],'c':NW['c']},w=[20,12,5,1]),NEAR('h4','u1','','2026-12-19','2026-12-19','16:00',pn='水库',go=60,len=6,two=0,nw={'d':NW['d'][:1],'c':NW['c']},w=[20,12,5,1])];g=at(c,data=dt);me(g);ck('自己写的去处也在','爬山 松山湖' in T(g,'#mpn') and '夜钓 水库' in T(g,'#mpn') and '4处' in T(g,'.pfn'),T(g,'.mfl'));E(g,"(mTr('h3'),null)");w8(g);g.click('[data-act=hago]');w8(g);ck('再去：名字和路上多久都填好',E(g,'[NB.s,NB.to,NB.pn,NB.go]')==['hike','','松山湖',120] and g.input_value('#nbi')=='松山湖',E(g,'[NB.s,NB.to,NB.pn,NB.go]'));shut(g);E(g,"(U.sc=[],U.go=['hike'],save(),me(),null)");w8(g);ck('目的删掉了，名字还在','夜钓 水库' in T(g,'#mpn'),T(g,'#mpn'));E(g,"(mTr('h4'),null)");w8(g);g.click('[data-act=hago]');w8(g);ck('再去就重新选目的',N(g,'.sheet .sct')==1);ck('没有出错',not g.er,g.er);c.close()

    # ===== 各种宽度、大字、微信 =====
    for w,h,k in((320,568,''),(360,640,''),(375,667,'mini-p'),(390,844,''),(414,896,'ios'),(430,932,''),(320,568,'big'),(1200,900,'mini-p')):
        c=ctx(w=w,h=h,touch=w<700);c.site=site();g=at(c,data=OLD);E(g,"(U.nm='名字最长十二个字也放得下',U.bio='一句话介绍最长能写二十四个字再长就写不下了',lg('todo',TRIPS.find(t=>t.id=='t1'),{x:['约好去机场的车','酒店订单截图']}),lg('my',0,{x:['隐形眼镜','相机','眼罩耳塞']}),['lenses','eyemask','pills'].forEach(i=>U.my.push(myNew(i,myN(i),i,{on:i=='pills'?'wf':'wfn'}))),U.my.push(myNew('y1','名字最长十二个字也放得下','pouch',{m:1,on:'n'})),U.do.push({i:'d1',n:'十六个字的事情写在这里也要放得下啊',w:'d',on:'wn'}),null)")
        if k=='big':E(g,'(U.big=1,fit(),null)')
        elif k:E(g,f"(P.classList.remove('web'),P.classList.add('{k}'),fit(),null)")
        me(g);OV="""()=>{const v=$(VW[V]),z=P.getBoundingClientRect(),o=[];for(const e of v.querySelectorAll('*')){const r=e.getBoundingClientRect();if(!r.width||e.closest('.ph,.pfc,svg,.cvr img')||e.matches('.pfu h1,.mn1 b'))continue;if(r.right>z.right+1||r.left<z.left-1)o.push('出界 '+e.className+' '+e.textContent.slice(0,14));if(!e.children.length&&e.textContent.trim()&&e.scrollWidth>e.clientWidth+1&&e.clientWidth&&getComputedStyle(e).display!='inline')o.push('字放不下 '+e.textContent.slice(0,14))}return o.slice(0,5)}"""
        BT="""()=>[...$(VW[V]).querySelectorAll('button,a,label')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.mch,.cvr')&&(r.height<43||r.width<34)}).map(e=>(e.getAttribute('aria-label')||e.textContent).slice(0,12)+e.getBoundingClientRect().height)"""
        for t in('trip','hb','log'):tab(g,t);ck(f'{w}{k} {t} 没有出界',E(g,OV)==[],E(g,OV));ck(f'{w}{k} {t} 按钮够大',w>700 or E(g,BT)==[],E(g,BT))
        if w>700:ck('微信的胶囊不挡设置',E(g,"document.querySelector('.mnv .hbt').getBoundingClientRect().right<document.querySelector('.cap').getBoundingClientRect().left+2"))
        E(g,'(setV(),null)');w8(g);ck(f'{w}{k} 设置没有出界',E(g,OV)==[],E(g,OV));E(g,'(me(2),null)');w8(g)
        for n,s in(('一项习惯',"hbS('t')"),('滚轮',"hbS('p')"),('加常带的','myA()'),('改常带的',"myE('lenses')"),('出门要做的','doE()'),('走完的一趟',"hisS('h1')"),('编辑资料','ped()'),('没用上的','unS()')):
            E(g,f'({s},null)');w8(g,120);r=E(g,"(()=>{const s=[...document.querySelectorAll('.sh')].at(-1),z=P.getBoundingClientRect(),q=s.getBoundingClientRect(),b=[...s.querySelectorAll('.wide')].at(-1),f=s.querySelector('.lf')||0;return[Math.round(q.left-z.left),Math.round(z.right-q.right),[...s.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.hsp,svg')&&(r.right>z.right+1||r.left<z.left-1)}).map(e=>e.className+e.textContent.slice(0,10)).slice(0,3)]})()");ck(f'{w}{k} {n} 没有出界',r==([8,8,[]] if w>700 else [0,0,[]]),r);E(g,'(popAll(),null)');w8(g,60)
        ck(f'{w}{k} 没有出错',not g.er,g.er);c.close()
    b.close()
print(f'我的：{ok} 项通过，{no} 项没过')
sys.exit(1 if no else 0)
