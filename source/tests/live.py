"""做成真的那几处的检查：实时天气、天气突变、断网、链接带清单、搬手机、记住习惯、贴纸、日历重写。python3 live.py [网址]
天气用假的返回，不真的去取。断网那段会把整个仓库复制一份，自己起一个网站，再把它关掉、换新版。"""
import sys,json,re,os,shutil,subprocess,tempfile,time,threading,functools,datetime as d,http.server
from playwright.sync_api import sync_playwright
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
ORDER=['dubai','barcelona','singapore','tokyo','bangkok','seoul','london','paris','newyork','hongkong','beijing','shanghai','chengdu','harbin','sanya']
WXI='Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 MicroMessenger/8.0.64(0x18004034) NetType/WIFI Language/zh_CN'
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:500])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
day=lambda s,n:(d.date.fromisoformat(s)+d.timedelta(n)).isoformat()
def fc(start,chg={},base=(24,16,5,1,0)):
    """假预报：base 是每天的 (高,低,降水%,天气代码,毫米)；chg={城市:{日期:(...)}} 改其中几天"""
    out=[]
    for k in ORDER:
        T=[day(start,i) for i in range(10)];V=[chg.get(k,{}).get(t,base) for t in T]
        out.append({'daily':{'time':T,'temperature_2m_max':[v[0]+.4 for v in V],'temperature_2m_min':[v[1]-.3 for v in V],'precipitation_probability_max':[v[2] for v in V],'weather_code':[v[3] for v in V],'precipitation_sum':[v[4] for v in V]}})
    return json.dumps(out)
with sync_playwright() as p:
    b=p.chromium.launch()
    def ctx(sw='block',**k):
        c=b.new_context(service_workers=sw,viewport={'width':390,'height':760},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN',permissions=['clipboard-read','clipboard-write'],**k);c.wx=None;c.hits=[]
        def h(r):
            if 'wind_gusts' in r.request.url:return r.abort()# 附近的那份另外查，见 nearlive.py
            c.hits.append(r.request.url);w=c.wx
            if w is None:r.abort()
            elif isinstance(w,int):r.fulfill(status=w,body='{"error":true,"reason":"Daily API request limit exceeded."}')
            else:r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=w)
        c.site=None;c.sh=[]
        def st(r):
            c.sh.append(1);r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=c.site) if c.site is not None else r.fulfill(status=404)
        c.route('https://zhangnanai.com/**/weather.json',st);c.route('https://zhangnanai.com/**/weather-near.json',lambda r:r.abort());c.route('https://api.open-meteo.com/**',h);return c
    def at(c,cst,h='',u=U):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]))
        if cst:g.clock.set_fixed_time(Z(cst))
        g.goto(u+h);g.wait_for_timeout(500);return g
    T=lambda g,s:g.locator(s).first.inner_text().replace('\n',' ')
    txt=lambda g,s:g.evaluate("s=>document.querySelector(s).textContent",s)
    E=lambda g,s:g.evaluate(s)
    def guest(g):g.click('[data-act=hi]');g.click('[data-act=spno]');g.wait_for_timeout(150)
    def new(g,to,a,z,k='work',f='14:00'):
        E(g,"(home(),trip(null,'%s'),NT.a='%s',NT.b='%s',NT.k='%s',NT.f='%s',ntOk(),null)"%(to,a,z,k,f));g.wait_for_timeout(200);return E(g,'TR.id')
    W="document.querySelector('#inf .wxd')"
    def inf(g):E(g,"(there(),null)");g.wait_for_timeout(80);return txt(g,'#inf .wxd')# 天气那一段在「到当地」那一页
    def bell(g,s='#clh'):E(g,"(popAll(),bellS(),null)");t=txt(g,s);E(g,'popAll()');return t# 提醒的说明在「到点叫你」里
    # ---- 1 实时天气 ----
    c=ctx();c.wx=fc('2026-12-26',{'tokyo':{'2026-12-28':(9,2,10,3,0)}});g=at(c,'2026-12-26T10:00');guest(g)
    q=c.hits[0];ck('一次取 15 座',len(c.hits)==1 and q.count('%2C')+q.count(',')>=14*3,q);new(g,'dubai','2026-12-28','2026-12-31')
    x=inf(g);ck('近的日子用预报，写明来源和更新时间','Open-Meteo 的预报' in x and '12月26日 10:00 更新' in x and '估的' not in x,x);ck('署名写了授权','CC BY 4.0' in x);ck('温度是预报的','24° 16°' in x and '16° 到 24°' in x,x)
    new(g,'paris','2027-01-20','2027-01-23');x=inf(g);ck('远的按往年同期，写明是估的','按往年同期估的' in x and '10 天内换成预报' in x,x)
    new(g,'london','2027-01-03','2027-01-06');x=inf(g);ck('一半有预报的分开说','浅色的那几天还没有预报' in x and E(g,W+".querySelectorAll('.es').length")==2,x);g.close()
    g=at(c,'2026-12-26T12:30');ck('3 小时内不重复取',len(c.hits)==1,len(c.hits));g.close();c.wx=429
    g=at(c,'2026-12-26T14:00');ck('过了 3 小时再取',len(c.hits)==2);E(g,"(openTrip(TRIPS.find(t=>t.to=='dubai').id),null)");x=inf(g);ck('没取到，还在两天内的旧预报接着用，时间照实写','12月26日 10:00 更新' in x,x);g.close()
    g=at(c,'2026-12-29T08:00');E(g,"(openTrip(TRIPS.find(t=>t.to=='dubai').id),null)");x=inf(g);ck('太旧了就退回往年同期，说明没连上','没连上天气服务' in x and '估的' in x,x);ck('没报错1',not g.er,g.er);c.close()
    for n,w in(('不是 JSON','oops'),('城市数不对',json.dumps(json.loads(fc('2026-12-26'))[:3])),('空的','[]'),('数字是坏的',fc('2026-12-26').replace('24.4','"x"')),('时间是代码',fc('2026-12-26').replace('2026-12-2','<img src=x>'))):
        c=ctx();c.wx=w;g=at(c,'2026-12-26T10:00');guest(g);new(g,'dubai','2026-12-28','2026-12-30');x=inf(g);ck('坏返回当没取到：'+n,'估的' in x and not g.er and g.locator('#inf img[src=x]').count()==0,(x,g.er));c.close()
    c=ctx();c.wx=fc('2026-12-26',{'harbin':{'2026-12-28':(-12,-19,0,56,.1),'2026-12-29':(-9,-18,70,66,3)},'tokyo':{'2026-12-28':(8,2,90,3,0)}});g=at(c,'2026-12-26T10:00');guest(g);ck('零下不会写有雨',E(g,"wx('harbin','2026-12-28').w+wx('harbin','2026-12-29').w")=='cloudysnow');new(g,'tokyo','2026-12-28','2026-12-30');ck('没有雨量就不催带伞',not E(g,"!!raw('umbrella')"));c.close()
    # ---- 网站自己存的那份 ----
    ms=lambda s:int(Z(s).timestamp()*1000);wj=lambda s,**k:json.dumps({'at':ms(s),'order':ORDER,'data':json.loads(fc('2026-12-26',**k))});two=lambda g:E(g,"[LW.at,wx('dubai','2026-12-28').hi].join()")
    c=ctx();c.wx=fc('2026-12-26',base=(30,20,5,1,0));c.site=wj('2026-12-26T06:17');g=at(c,'2026-12-26T10:00');guest(g);new(g,'dubai','2026-12-28','2026-12-30');x=inf(g);ck('先用网站存的，不去找 Open-Meteo',not c.hits and '24° 16°' in x and '12月26日 06:17 更新' in x,(c.hits,x));g.close()
    g=at(c,'2026-12-26T12:00');ck('3 小时内不再看',len(c.sh)==1,c.sh);g.close();c.site=wj('2026-12-26T12:17',base=(26,16,5,1,0));g=at(c,'2026-12-26T14:00');ck('有新的就换上',len(c.sh)==2 and two(g)==f"{ms('2026-12-26T12:17')},26",two(g));g.close()
    c.site=None;c.wx=429;g=at(c,'2026-12-26T18:00');ck('两边都没取到，接着用手机里的',two(g)==f"{ms('2026-12-26T12:17')},26" and E(g,'WE')==1);g.close();c.site=wj('2026-12-26T06:17');g=at(c,'2026-12-26T22:00');ck('网站那份更旧，不会换回去',two(g)==f"{ms('2026-12-26T12:17')},26",two(g));c.close()
    c=ctx();c.site=wj('2026-12-26T06:17');c.wx=fc('2026-12-26',base=(30,20,5,1,0));g=at(c,'2026-12-26T20:00');ck('网站那份超过 12 小时，直接找 Open-Meteo',len(c.hits)==1 and two(g).endswith(',30'),two(g));c.close()
    c=ctx();c.site=wj('2026-12-26T06:17');c.wx=429;g=at(c,'2026-12-26T20:00');ck('Open-Meteo 也没取到，旧的先用着',two(g)==f"{ms('2026-12-26T06:17')},24",two(g));c.close()
    for n,w in(('不是 JSON','<html>'),('没有时间',json.dumps({'order':ORDER,'data':[]})),('时间在将来',wj('2027-01-26T06:17')),('放了三天',wj('2026-12-23T06:17')),('城市顺序不对',json.dumps({'at':ms('2026-12-26T06:17'),'order':ORDER[::-1],'data':json.loads(fc('2026-12-26'))})),('空的','null')):
        c=ctx();c.site=w;c.wx=fc('2026-12-26',base=(30,20,5,1,0));g=at(c,'2026-12-26T10:00');ck('网站那份坏了就找 Open-Meteo：'+n,two(g).endswith(',30') and not g.er,(two(g),g.er));c.close()
    # ---- 2 天气突变 ----
    c=ctx();c.wx=fc('2026-12-26');g=at(c,'2026-12-26T10:00');guest(g);tid=new(g,'dubai','2026-12-28','2026-12-31');ck('原来没有伞',not E(g,"!!raw('umbrella')"));E(g,"(stage('night'),put('shirt'),put('scarf'),null)");g.wait_for_timeout(200);n0=E(g,'[cnt().in,cnt().t].join()');g.close()
    c.wx=fc('2026-12-26',{'dubai':{'2026-12-30':(22,15,80,63,12.4)}});g=at(c,'2026-12-26T16:00');E(g,f"(openTrip('{tid}','night'),null)");g.wait_for_timeout(200);x=T(g,'#belt');ck('临时广播写明哪天、多少','临时广播' in x and '折叠伞申请登箱' in x and '30 日有雨' in x and '80%' in x and '12 毫米' in x,x);ck('装好的没动',E(g,'[cnt().in,cnt().t].join()')==n0)
    g.click('#belt .go');g.wait_for_timeout(300);ck('让它上',E(g,"on('umbrella')") and '临时广播' not in T(g,'#belt'));ck('理由跟着写','30 日有雨' in E(g,"raw('umbrella').w"),E(g,"raw('umbrella').w"));g.wait_for_timeout(300);g.close()
    c.wx=fc('2026-12-26');g=at(c,'2026-12-26T20:00');E(g,f"(openTrip('{tid}','night'),null)");ck('雨又没了，伞也不拿掉',E(g,"on('umbrella')") and '临时广播' not in T(g,'#belt'));ck('没报错2',not g.er,g.er);c.close()
    c=ctx();c.wx=fc('2026-12-26');g=at(c,'2026-12-26T10:00');guest(g);tid=new(g,'dubai','2026-12-28','2026-12-31');g.close();c.wx=fc('2026-12-26',{'dubai':{'2026-12-30':(22,15,80,63,12.4)}})
    g=at(c,'2026-12-26T16:00');E(g,f"(openTrip('{tid}','night'),null)");ck('没动过手的也广播','折叠伞申请登箱' in T(g,'#belt'),T(g,'#belt'));g.click('#belt [data-act=alr][data-v="0"]');g.wait_for_timeout(300);ck('不要就不加',not E(g,"!!raw('umbrella')"));g.close();g=at(c,'2026-12-26T21:00');E(g,f"(openTrip('{tid}','night'),null)");ck('说过不要，不再问','临时广播' not in T(g,'#belt'),T(g,'#belt'));c.close()
    # 一下冷很多：几样一起问；装好的一样不少
    c=ctx();c.wx=fc('2026-12-26');g=at(c,'2026-12-26T10:00');guest(g);tid=new(g,'shanghai','2026-12-28','2026-12-31');E(g,"(stage('night'),put('shirt'),put('skirt'),null)");g.wait_for_timeout(200);A=set(E(g,'all().map(i=>i.id)'));g.close();c.wx=fc('2026-12-26',base=(4,-3,5,1,0));g=at(c,'2026-12-26T16:00');E(g,f"(openTrip('{tid}','night'),null)");x=T(g,'#belt');ck('好几样一起广播',re.search(r'\d+ 样申请登箱',x) and '零下 3°' in x and '低 19 度' in x,x)
    g.click('#belt .go');g.wait_for_timeout(200);N=set(E(g,'all().map(i=>i.id)'));ck('都加进来，原来的都在',A<N and {'coat','gloves','beanie'}<=N,N-A);ck('加进来的还没装',not E(g,"on('coat')") and E(g,"on('skirt')"));ck('用不上的只是说一声','可能用不上' in E(g,"raw('cardigan').w"),E(g,"raw('cardigan').w"));B=E(g,"(()=>{const o=[];for(const i of all())if(i.bag=='case'){const p=pos(i.id);if(!p.every(Number.isFinite))o.push(i.id)}return o})()");ck('新加的都有位置',not B,B);ck('没报错3',not g.er,g.er);c.close()
    # 建的时候还没有预报，没动过手：等预报来了直接按预报配
    c=ctx();g=at(c,'2026-12-26T10:00');guest(g);tid=new(g,'dubai','2027-01-08','2027-01-10');g.close();c.wx=fc('2027-01-06',{'dubai':{'2027-01-09':(22,15,80,63,3)}});g=at(c,'2027-01-06T10:00');E(g,f"(openTrip('{tid}','night'),null)");ck('第一次有预报，清单直接按预报配',E(g,"!!BASE.umbrella") and '临时广播' not in T(g,'#belt'));c.close()
    # ---- 示例小纸条、落地提醒 ----
    c=ctx();g=at(c,'2026-12-26T10:00');guest(g);E(g,"(openTrip('demo'),null)");ck('示例行程有小纸条',E(g,"item('passport').note")=='在床头第二个抽屉');ck('示例行程的伞写着示例',E(g,"(S.umb=1,rBelt(),document.querySelector('#belt').textContent)").find('示例')>=0)
    new(g,'dubai','2027-01-04','2027-01-07');ck('自己的行程没有示例纸条',E(g,"all().every(i=>!i.note)"));g.click('#tt');x=T(g,'.sheet .t2');ck('自己的行程也有落地提醒','当地 18:00 前后落地' in x and '身体觉得是 22:00' in x,x);g.click('.sheet .x')
    new(g,'newyork','2027-01-04','2027-01-07',f='20:00');g.click('#tt');x=T(g,'.sheet .t2');ck('跨过零点的落地也对','4 日当地 23:00 前后落地' in x and '身体觉得是 12:00' in x,x);c.close()
    c=ctx();g=c.new_page();g.add_init_script("localStorage.setItem('aichuxing-1.6',JSON.stringify({C:{must:{},no:{},bag:{},t:{},n:{},note:{passport:'在床头第二个抽屉',pills:'自己写的'},own:[]},U:{seen:true,cities:['tokyo'],hotel:{},snd:false,in:''},TRIPS:[{id:'t1',to:'tokyo',a:'2027-01-04',b:'2027-01-07',k:'work',f:'10:00'}],P:{}}))");g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));g.clock.set_fixed_time(Z('2026-12-26T10:00'));g.goto(U);g.wait_for_timeout(400);ck('以前存进去的示例纸条收掉，自己写的留着',E(g,"JSON.stringify(C.note)")=='{"pills":"自己写的"}',E(g,"JSON.stringify(C.note)"));ck('旧数据能接着用',E(g,"TRIPS[0].w.length")==4 and not g.er,g.er);c.close()
    # ---- 4 发给 TA ----
    c=ctx();c.wx=fc('2026-12-26');g=at(c,'2026-12-26T10:00');guest(g);tid=new(g,'dubai','2026-12-28','2026-12-31')
    E(g,"""(()=>{stage('night');C.own.push({id:'o'+Date.now(),n:'猫条<b>x</b>',s:'猫条<b>x</b>',w:'这趟加的',bag:'pack',t:'night',img:'pouch',must:false});S.no.pen=1;C.must.power=true;C.t.pillow='door';S.q.shirt=7;C.bag.glasses='case';C.note.passport='<img src=x onerror=window.XSS=1>';C.note.pills='在玄关柜上';(TR.todo||=[]).push(['t'+Date.now(),'喂<i>猫</i>','自己加的','喂<i>猫</i>']);C.note.laptop='带上"引号"\\\\';S.hit=1;save();TR&&openTrip(TR.id);cardW()})()""");g.wait_for_timeout(150);x=T(g,'.shc');ck('说清楚带了几样',all(w in x for w in('加的 1 样','去掉的 1 样','改过的 4 样','3 张小纸条','1 件要办的事')),x);g.click('[data-act=cps]');g.wait_for_timeout(100);m=E(g,'navigator.clipboard.readText()');u=m.split('\n')[-1];print('  链接',len(u),'字',u[:150]);ck('链接不长，只有网址能用的字符',len(u)<500 and re.fullmatch(r'[\x21-\x7e]+',u) and u[-1].isalnum(),u);senderIds=E(g,'Object.keys(BASE).sort().join()')
    r=ctx();r.wx=fc('2026-12-26',base=(24,16,5,1,0));h=at(r,'2026-12-26T11:00',u[len(U):]);ck('TA 打开是同一趟',T(h,'#tt').startswith('迪拜') and E(h,"TRIPS.length==1&&cnt().in==0"));ck('配的底子一样',E(h,'Object.keys(BASE).sort().join()')==senderIds)
    ck('加的、去掉的、改的都在',E(h,"[all().some(i=>i.n=='猫条<b>x</b>'&&i.bag=='pack'),!all().some(i=>i.id=='pen'),item('power').must,item('pillow').t=='door',item('shirt').q==7,item('glasses').bag=='case',TODO.some(t=>t[1]=='喂<i>猫</i>')].every(Boolean)"),E(h,'JSON.stringify(TR.x)'));ck('没混进 TA 自己的清单',E(h,"C.own.length==0&&!Object.keys(C.must).length&&!Object.keys(C.note).length"))
    for s in('prep','night','door'):E(h,f"(stage('{s}'),null)");h.wait_for_timeout(120)
    E(h,"(list('edit'),null)");h.wait_for_timeout(100);E(h,"(LM='tick',rList(),popAll(),lock('prep'),null)");h.wait_for_timeout(100);E(h,"(popAll(),edit('passport'),null)");h.wait_for_timeout(100);E(h,"(popAll(),stage('night'),null)");ck('别人写的代码只当文字',not E(h,'window.XSS') and h.locator('.phone img[src=x]').count()==0 and E(h,"![...document.querySelectorAll('.phone i,.phone b')].some(e=>e.textContent=='猫'||e.textContent=='x')") and not h.er,h.er)
    seen=[]
    for _ in range(40):
        i=E(h,'now()?.id');
        if not i or E(h,"!!document.querySelector('#zp')"):break
        seen.append((i,'在玄关柜上' in txt(h,'#belt')));h.click('#belt .go');h.wait_for_timeout(30)
    ck('装到那样才看见纸条',[i for i,v in seen if v]==['pills'],seen);ck('没报错4',not h.er,h.er)
    # 自己再改，以自己的为准；对方改了再发，更新同一趟，装过的还在
    E(h,"(setMust('power',false),null)");ck('收到以后还能自己改',not E(h,"item('power').must"));n1=E(h,'cnt().in');E(g,"(C.note.pills='换到包里了',save(),null)");u2=E(g,'shareL().url');E(h,"u=>{location.hash=u.split('#')[1]}".replace('u=>',"(()=>{const u=%s;"%json.dumps(u2)).replace('{location','location')[:-1]+"})()");h.wait_for_timeout(300);ck('再发一次只更新',E(h,"TRIPS.length==1&&item('pills').note=='换到包里了'") and E(h,'cnt().in')==n1,(E(h,'cnt().in'),n1));r.close()
    # 自己点自己的链接
    E(g,"(()=>{location.hash=%s})()"%json.dumps(u.split('#')[1]));g.wait_for_timeout(300);ck('点自己的链接不会重复加',E(g,"all().filter(i=>i.n.startsWith('猫条')).length==1&&!TR.x"));
    # 断掉的、改过的、乱写的
    for n,v in(('断掉一截',u[:-20]),('断到只剩一点',u[:u.index('.L')+5]),('改了一个字',u[:-9]+('A' if u[-9]!='A' else 'B')+u[-8:]),('空的',u[:u.index('.L')+2])):
        r=ctx();h=at(r,'2026-12-26T11:00',v[len(U):]);ck('链接坏了也建好行程并说明：'+n,T(h,'#tt').startswith('迪拜') and '没带全' in T(h,'.toast') and not h.er,(T(h,'.toast'),h.er));r.close()
    evil=E(g,"""[{o:[['__proto__','x','case','night','pouch',0,1],['constructor','x'],['a b','x'],['ok1','x'.repeat(99),'car','noon','../x',5,1e9],['ok2','打火机','case','night','lighter',0,1],['passport','假护照<script>','body','night','coat',1,1]],n:['constructor',1,null],c:{__proto__x:{q:3},shirt:{b:'todo',t:'x',m:'yes',q:-5}},p:{pills:'\\u202e'+'长'.repeat(99),shirt:{a:1}},d:[1,null,'<img src=x>'],w:['a',2,3,4]},[],null,5,'x',{o:'x',n:{},c:[],p:[],d:{},w:{}}].map(zip2)""")
    for k,z in enumerate(evil):
        r=ctx();h=at(r,'2026-12-26T11:00','#t=tokyo.2027-01-04.2027-01-07.fun.1000.L'+z);
        for s in('prep','night','door','back'):E(h,f"(stage('{s}'),null)")
        ck(f'乱写的内容 {k}',T(h,'#tt').startswith('东京') and not h.er and h.locator('.phone img[src=x]').count()==0,h.er)
        if k==0:ck('名字截断、图和位置换成认识的',E(h,"(()=>{const o=raw('ok1');return[...o.n].length==12&&o.img=='pouch'&&o.bag=='case'&&o.t=='night'&&item('ok1').q==99})()"),E(h,"JSON.stringify(TR.x)"));ck('库里有的用自己的名字',E(h,"!all().some(i=>i.n.includes('假护照'))"));ck('纸条截到 18 字，去掉隐形字符',E(h,"[...item('pills').note].length==18&&!item('pills').note.includes('\\u202e')"));ck('打火机没有图可冒充',E(h,"raw('ok2')?.img!='lighter'"))
        r.close()
    # 很多很多：有上限，丢了几处照实说
    E(g,"(()=>{for(let i=0;i<60;i++)C.own.push({id:'o'+(1e12+i),n:'自己加的东西第'+i+'号呀',s:'x',w:'',bag:'case',t:'night',img:'pouch',must:i<5})})()");L=json.loads(E(g,"JSON.stringify(shareL())"));ck('链接有上限',len(L['url'])<=1800 and L['cut']>0,(len(L['url']),L['cut']));E(g,"(popAll(),cardW(),null)");ck('带不下的说出来',f"还有 {L['cut']} 处带不下" in T(g,'.shc'),T(g,'.shc'));ck('必带的留到最后',E(g,"shareL().j.o.filter(a=>a[5]).length")==5);ck('没报错5',not g.er,g.er);c.close()
    # ---- 搬到另一台手机 ----
    c=ctx();g=at(c,'2026-12-26T10:00');guest(g);t1=new(g,'dubai','2027-01-04','2027-01-07');E(g,"""(()=>{stage('night');put('shirt');S.todo.visa=true;S.tm.night='20:30';S.rem.prep=false;C.own.push({id:'o'+Date.now(),n:'降噪耳塞',s:'降噪耳塞',w:'每趟都带',bag:'pack',t:'night',img:'eyemask',must:true});S.st[C.own[0].id]=1;C.note.passport='书房';U.hotel.dubai=[.4,.5];U.un={pen:1};U.st={tokyo:'2026-12-01'};U.cities.push('harbin');save()})()""");new(g,'tokyo','2027-02-04','2027-02-07');E(g,"(home(),setV(),null)");g.click('[data-act=mvo]');x=T(g,'.sheet');ck('搬家页说清楚只发给自己','只发给自己' in x and '2 趟行程' in x and '不会同步' in x,x);g.click('[data-act=mvc]');g.wait_for_timeout(100);u=E(g,'navigator.clipboard.readText()').split('\n')[-1];print('  搬家链接',len(u),'字')
    r=ctx();h=at(r,'2026-12-26T11:00',u[len(U):]);x=T(h,'.sheet');ck('先问一声再搬','2 趟行程' in x and '迪拜、东京' in x and E(h,"TRIPS.every(t=>t.id=='demo')"),x);h.click('[data-act=mvy]');h.wait_for_timeout(200);ck('行程、清单、习惯、贴纸、城市都过来',E(h,"[TRIPS.length==2,C.own[0].n=='降噪耳塞',C.own[0].must,C.note.passport=='书房',U.hotel.dubai[1]==.5,U.un.pen==1,U.st.tokyo=='2026-12-01',U.cities.includes('harbin')].every(Boolean)"),E(h,"JSON.stringify([TRIPS,C,U])"));E(h,"(openTrip(TRIPS.find(t=>t.to=='dubai').id,'night'),null)");ck('装到哪了也过来',E(h,"on('shirt')&&on(C.own[0].id)&&cnt().in==2&&S.tm.night=='20:30'&&S.rem.prep===false"),E(h,"JSON.stringify(S)"));h.wait_for_timeout(300);h.reload();h.wait_for_timeout(400);ck('重新打开还在',E(h,"TRIPS.length==2") and not h.er,h.er)
    E(h,"(()=>{location.hash=%s})()"%json.dumps(u.split('#')[1]));h.wait_for_timeout(250);h.click('[data-act=mvy]');h.wait_for_timeout(200);ck('搬两次不重复',E(h,"TRIPS.length==2&&C.own.length==1"));r.close()
    r=ctx();h=at(r,'2026-12-26T11:00',u[len(U):]);h.click('.sheet .gh');h.wait_for_timeout(300);ck('不搬就照常打开登录页',h.locator('.fs.lg').count()==1 and E(h,"!C.own.length"));r.close()
    r=ctx();h=at(r,'2026-12-26T11:00',u[len(U):-9]);ck('搬家链接断了会说','没带全' in T(h,'.toast') and h.locator('.fs.lg').count()==1);r.close()
    for z in E(g,"[{T:[['dubai','2027-01-04','2027-01-07','work','14:00',5,'x'],['x'],0],C:[],U:'x'},{T:{},C:{own:'x',must:{a:'x'},note:{passport:{}}},U:{cities:['x','__proto__'],hotel:{dubai:[9,9],x:[.1,.1]},st:{x:'2026-01-01',dubai:'<b>'},un:'x'}}].map(zip2)"):
        r=ctx();h=at(r,'2026-12-26T11:00','#m='+z);h.click('[data-act=mvy]');h.wait_for_timeout(200);E(h,"(nextUp()[0]&&openTrip(nextUp()[0].id),stkS(),null)");ck('乱写的搬家链接',not h.er and E(h,"!Object.keys(U.st).length&&!Object.keys(U.hotel).length"),(h.er,E(h,'JSON.stringify(U)')));r.close()
    ck('没报错6',not g.er,g.er);c.close()
    # ---- 5 记住习惯 ----
    c=ctx();g=at(c,'2026-12-26T10:00');guest(g);new(g,'dubai','2027-01-04','2027-01-07');E(g,"(C.must.scarf=true,S.st.shirt=1,S.hit=1,stage('back'),null)")
    for _ in range(4):g.click('#belt .go')
    g.click('#belt .go');g.click('.pick [data-id=blazer]');g.click('.pick [data-id=umbrella]') if g.locator('.pick [data-id=umbrella]').count() else None;E(g,"S.un.scarf=true");g.click('#belt .go');ck('记住了，能回首页','西装外套，下次不默认带' in T(g,'#belt') and '回首页' in T(g,'#belt'),T(g,'#belt'));g.wait_for_timeout(300);g.reload();g.wait_for_timeout(400)
    new(g,'barcelona','2027-04-04','2027-04-07');ck('下一趟默认不带',E(g,"!!BASE.blazer&&!all().some(i=>i.id=='blazer')"));ck('建好时说了一声','上次没用上的 1 样先收起来了' in T(g,'.toast'),T(g,'.toast'));E(g,"(list('edit'),null)");x=T(g,'.tl.no[data-id=blazer]');ck('清单最下面写着上次没用上','上次没用上' in x,x);ck('必带的不受影响',E(g,"all().some(i=>i.id=='scarf'&&i.must)") if E(g,'!!BASE.scarf') else True);g.click('.tl.no[data-id=blazer] .bd');ck('点一下找回来',E(g,"all().some(i=>i.id=='blazer')&&!U.un.blazer"));ck('没报错7',not g.er,g.er)
    E(g,"(popAll(),delete SS.demo,TRIPS.push({...DEMO}),openTrip('demo','back'),S.un.cardigan=true,A.mem(),null)");ck('示例行程不真的记',not E(g,'U.un.cardigan') and '这是示例' in T(g,'#belt'));c.close()
    # ---- 6 贴纸 ----
    c=ctx();g=at(c,'2026-12-26T10:00');guest(g);new(g,'london','2027-01-04','2027-01-07');ck('一开始箱子上没有贴纸',E(g,'stuck()')=='');E(g,"(stage('door'),all().forEach(i=>S.st[i.id]=1),TODO.forEach(t=>S.todo[t[0]]=true),S.hit=1,done(),null)");g.wait_for_timeout(1200);x=T(g,'.gst');ck('看完起飞拿到贴纸','拿到伦敦的贴纸' in x and 'LHR' in txt(g,'.gst'),x);g.click('.pu .gh');g.wait_for_timeout(100);E(g,"(S.lid=true,S.tab='case',rMon(),null)");ck('贴在合上的箱子上','LHR' in txt(g,'#mon .lid'));g.wait_for_timeout(250);g.reload();g.wait_for_timeout(400);E(g,"(me(),null)");ck('我的里写着 1 张','1张' in T(g,'.pfn').replace(' ',''));g.click('[data-act=stks]');ck('能看到攒了哪些','伦敦' in T(g,'.skl') and '12月26日' in T(g,'.skl'))
    ck('15 座城市都有贴纸和代码',E(g,"ORDER.every(k=>STK[k]&&STK[k].includes('>'+CITIES[k].air.slice(0,3)+'<'))"));E(g,"(popAll(),TRIPS.push({...DEMO}),A.try({dataset:{v:'fly'}}),null)");g.wait_for_timeout(1500);ck('示例行程只给看，不收进来','自己的行程备齐了才收得到' in T(g,'.gst') and E(g,"!U.st.dubai"),T(g,'.gst'));ck('没报错8',not g.er,g.er);c.close()
    # ---- 日历重写、清空前先问、协议 ----
    c=ctx(accept_downloads=True);g=at(c,'2026-12-26T10:00');guest(g);tid=new(g,'dubai','2027-01-04','2027-01-07');E(g,"(calW(),null)")
    with g.expect_download() as w:g.click('[data-act=calgo]')
    s0=open(w.value.path(),encoding='utf8').read();g.wait_for_timeout(100);ck('刚写完不催','网页关掉' in bell(g));E(g,"(trip(TR.id),NT.a='2027-01-05',NT.b='2027-01-08',ntOk(),null)");g.wait_for_timeout(200);ck('改了日期马上说','手机日历里还是旧时间' in T(g,'.toast'),T(g,'.toast'));ck('提醒那里也写着','还是旧的' in bell(g) and '重新写进手机日历' in bell(g,'#calb'));g.wait_for_timeout(250);g.reload();g.wait_for_timeout(400);E(g,f"(openTrip('{tid}'),null)");ck('重新打开还记得','还是旧的' in bell(g));E(g,"(calW(),null)")
    with g.expect_download() as w:g.click('[data-act=calgo]')
    s1=open(w.value.path(),encoding='utf8').read();uid=lambda s:re.findall(r'UID:(.*)',s);ck('重写用同一个编号，日历认得是同一条',uid(s0)==uid(s1) and 'SEQUENCE:2' in s1,(uid(s0),uid(s1)));ck('写完就不催了','网页关掉' in bell(g));E(g,"(S.tm.night='20:00',null)");ck('改了提醒时间也算','还是旧的' in bell(g))
    E(g,"(home(),setV(),null)");g.click('[data-act=again0]');x=E(g,"[...document.querySelectorAll('.sheet')].at(-1).innerText");ck('清空前先问','1 趟行程' in x and '找不回来' in x and E(g,'TRIPS.length')==1,x);E(g,'popAll()')
    for v,ws in(('隐私政策',('只存在你这台手机','坐标','Open-Meteo','GitHub')),('用户协议',('CC BY 4.0','OpenStreetMap','Unsplash'))):E(g,"(setV(),null)");g.click(f'.mel [data-v={v}]');x=E(g,"[...document.querySelectorAll('.sheet')].at(-1).innerText");ck(v+'是真的',all(w in x for w in ws) and '正式版' not in x,x);E(g,'popAll()')
    ck('没报错9',not g.er,g.er);c.close()
    # ---- 3 断网、换新版 ----
    R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'));D=tempfile.mkdtemp();S=D+'/site';shutil.copytree(R,S,ignore=shutil.ignore_patterns('.git','node_modules','.cache','map-shots'))
    class H(http.server.SimpleHTTPRequestHandler):
        slow=0;log=[]
        def log_message(s,*a):pass
        def do_GET(s):
            H.log.append(s.path)
            if H.slow and s.path.split('?')[0] in('/','/index.html'):time.sleep(H.slow)
            try:super().do_GET()
            except (BrokenPipeError,ConnectionResetError):pass
    def up(port=0):
        v=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=S));threading.Thread(target=v.serve_forever,daemon=True).start();return v
    v=up();port=v.server_port;Q=f'http://127.0.0.1:{port}/';c=ctx('allow');g=at(c,None,u=Q);guest(g)
    wait=lambda g,s,n=40:any(E(g,s) or g.wait_for_timeout(500) for _ in range(n))
    a=E(g,'dd(NOW0,3)');z=E(g,'dd(NOW0,6)');new(g,'tokyo',a,z);ck('照片和地图提前存好',wait(g,"oflHas('tokyo')"),E(g,'[OFE,OFN,OFF0.size].join()'));E(g,"(there(),null)");g.wait_for_timeout(150);ck('存好了才说没网也能看','没网也能看' in txt(g,'#vp .ofn'),txt(g,'#vp .ofn'))
    E(g,"(home(),setV(),null)");g.wait_for_timeout(500);x=T(g,'#ofs');n=E(g,"(async()=>{const c=await caches.open(OFC);let n=0;for(const k of await c.keys())n+=(await(await c.match(k)).blob()).size;return(n/1048576).toFixed(1)})()");ck('写的是真实占用','1 座城市' in x and n+' MB' in x and float(n)>2,(x,n));print('  占用',x);g.click('[data-act=ofl]');g.wait_for_timeout(200);ck('逐座写明存没存好','东京 照片和地图存好了' in T(g,'#ofd'),T(g,'#ofd'));ck('没去过的城市不存',not E(g,"OFF0.has('c/paris.webp')"));E(g,'popAll()')
    v.shutdown();v.server_close();g.reload();g.wait_for_timeout(1200);ck('断网能打开',g.locator('.tb').count()==1 and T(g,'.tc.on b')=='东京',g.url);BAD="[...document.querySelectorAll('.phone img')].filter(i=>i.getAttribute('src')&&i.offsetParent&&i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src'))";ck('断网首页图都在',E(g,BAD)==[] and E(g,"document.querySelector('.tc.on .ph img').naturalWidth")>0,E(g,BAD));g.click('.tb');E(g,"(stage('night'),null)");n0=E(g,'cnt().in');g.click('#belt .go');g.wait_for_timeout(300);ck('断网能装箱',E(g,'cnt().in')==n0+1);E(g,"(bigMap('tokyo',0),null)");g.wait_for_timeout(600);ck('断网能看地图',E(g,"[...document.querySelectorAll('.bm img')].every(i=>i.naturalWidth>0)") and '没网也能看' in T(g,'.bm h2'));E(g,"(popAll(),login(),null)");g.wait_for_timeout(300);E(g,"(picker(),null)");g.wait_for_timeout(500);ck('断网选城市的小图都在',E(g,"[...document.querySelectorAll('.pw img')].filter(i=>i.complete).every(i=>i.naturalWidth>0)"));E(g,"closeFs()");E(g,"(openTrip(TRIPS[0].id),there(),null)");g.wait_for_timeout(700);ck('断网到当地那页照片都在',E(g,BAD)==[],E(g,BAD))
    q=c.new_page();q.goto(Q+'?v=abc#t=tokyo.'+a+'.'+z+'.work.1400');q.wait_for_timeout(700);ck('断网时带参数的网址也能打开',T(q,'#tt').startswith('东京'));q.close();ck('没报错10',not g.er,g.er)
    # 换新版：改了标题和一张图，重新拼一次
    s=open(S+'/source/build.py',encoding='utf8').read().replace("TITLE = '爱出行 1.11'","TITLE = '爱出行 新版'");open(S+'/source/build.py','w',encoding='utf8').write(s);shutil.copy(S+'/s/coat.webp',S+'/s/tee.webp');shutil.copy(S+'/p/tokyo-2.webp',S+'/p/tokyo-1.webp');subprocess.run([sys.executable,S+'/source/build.py'],check=True,capture_output=True)
    v=up(port);g.reload();g.wait_for_timeout(800);ck('有网一打开就是新版',g.title()=='爱出行 新版',g.title());same=lambda f,o:E(g,"async([f,o])=>{const h=async u=>{const b=await(await fetch(u,{cache:'reload'})).arrayBuffer();return[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].join()};return await h(f)==await h(o)}") if 0 else g.evaluate("async([f,o])=>{const h=async u=>{const b=await(await fetch(u)).arrayBuffer();return[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].join()};return await h(f)==await h(o)}",[f,o])
    t=0
    while t<30 and not(same('s/tee.webp','s/coat.webp') and same('p/tokyo-1.webp','p/tokyo-2.webp')):g.wait_for_timeout(500);t+=1
    ck('改过的图也换新',t<30,t);g.wait_for_timeout(800);dup=E(g,"(async()=>{const c=await caches.open(OFC),K=(await c.keys()).map(r=>new URL(r.url).pathname);return K.length-new Set(K).size})()");ck('旧图清掉，不越占越多',dup==0,dup);H.log.clear();g.reload();g.wait_for_timeout(1000);n=[x for x in H.log if x.split('?')[0].endswith('.webp')];ck('存过的图不再下载',not n,n[:5])
    v.shutdown();v.server_close();g.reload();g.wait_for_timeout(800);ck('再断网，打开的是新版',g.title()=='爱出行 新版' and g.locator('.tb').count()==1,g.title())
    # 网很慢：先用存着的，不干等
    H.slow=8;v=up(port);t=time.time();g.goto(Q,wait_until='commit');t=time.time()-t;ck('网很慢时 3 秒多就打开',2<t<5,t);H.slow=0
    g.wait_for_timeout(8200);UBR="document.querySelector('.ubar.on')?.textContent||''";ck('还是同一版，不多嘴',E(g,UBR)=='',E(g,UBR))
    # 网慢先打开了旧的，后台取到新版：说一声，点一下换上，东西都在
    s=open(S+'/source/build.py',encoding='utf8').read().replace("TITLE = '爱出行 新版'","TITLE = '爱出行 再新'");open(S+'/source/build.py','w',encoding='utf8').write(s);subprocess.run([sys.executable,S+'/source/build.py'],check=True,capture_output=True)
    H.slow=4.5;g.goto(Q,wait_until='commit');g.wait_for_timeout(400);ck('网慢，先是旧的',g.title()=='爱出行 新版',g.title());ck('后台取到了新版，说一声',wait(g,f"({UBR}).includes('有新版了')",24),E(g,UBR));H.slow=0;n=E(g,"[TRIPS.length,Object.keys(SS[TRIPS[0].id]?.st||{}).length]");g.click('.ubar button');g.wait_for_timeout(1500);ck('点一下换上，行程和装到哪都在',g.title()=='爱出行 再新' and E(g,"[TRIPS.length,Object.keys(SS[TRIPS[0].id]?.st||{}).length]")==n and n[0]>0,(g.title(),n));g.wait_for_timeout(1500);ck('换上以后不再说',E(g,UBR)=='')
    # 不常去了就清掉
    g.wait_for_timeout(500);E(g,"(TRIPS=[],TR=null,U.cities=['paris'],save(),null)");ck('换了城市，旧的清掉新的存上',wait(g,"oflKeys().then(()=>oflHas('paris')&&!OFF0.has('c/tokyo.webp'))"),E(g,"[...OFF0].filter(f=>/^[cmp]/.test(f)).join()"));ck('没报错11',not g.er,g.er);c.close()
    # 装到一半断网：下次接着装
    c=ctx('allow');g=at(c,None,u=Q);g.wait_for_timeout(200);v.shutdown();v.server_close();g.wait_for_timeout(2500);ck('没存好就不说存好了',not E(g,'oflOk()') or E(g,'OFF0.size')>190);v=up(port);g.reload();ck('有网了接着存完',wait(g,'oflOk()'));c.close();v.shutdown();shutil.rmtree(D)
    # iPhone 微信：存不了，说清楚换到 Safari
    c=ctx('allow',user_agent=WXI);c.add_init_script("delete Navigator.prototype.serviceWorker");g=at(c,'2026-12-26T10:00');guest(g);E(g,"(setV(),null)");ck('微信里写存不了','这里存不了' in T(g,'#ofs'));g.click('[data-act=ofl]');x=T(g,'.sheet');ck('提示换到 Safari','Safari' in x and '微信里存不了' in x,x);g.click('[data-act=mvc]');g.wait_for_timeout(100);ck('复制的是带清单的链接','#m=' in E(g,'navigator.clipboard.readText()'));ck('没报错12',not g.er,g.er);c.close()
    # ---- 大字：自己开的记得住；微信里把字调大了，页面跟着放大一圈，不让系统把字撑破 ----
    BIG="document.querySelector('.phone').classList.contains('big')"
    c=ctx();g=at(c,'2026-12-26T10:00');guest(g);g.click('.dkb[data-v=me]');g.click('.mnv [data-act=set]');w0=E(g,"document.querySelector('.mel b').getBoundingClientRect().height");g.click('.mel [data-act=big]');g.wait_for_timeout(120);w1=E(g,"document.querySelector('.mel b').getBoundingClientRect().height");ck('打开大字，字真的大了',E(g,BIG) and 1.1<w1/w0<1.2,(w0,w1));ck('大字不会横着滚',E(g,"document.documentElement.scrollWidth<=innerWidth"));g.wait_for_timeout(300);g.reload();g.wait_for_timeout(400);ck('重新打开还是大字',E(g,BIG));g.click('.dkb[data-v=me]');g.click('.mnv [data-act=set]');g.click('.mel [data-act=big]');ck('能换回来',not E(g,BIG) and not E(g,'U.big'));ck('没报错13',not g.er,g.er);c.close()
    for n,z,want in(('调大了','125%',True),('没动过','100%',False)):
        c=ctx(user_agent=WXI);c.add_init_script("window.WX=[];window.WeixinJSBridge={invoke:(n,o)=>WX.push(n+(o?.fontSize??''))};document.addEventListener('DOMContentLoaded',()=>document.body.style.webkitTextSizeAdjust='%s')"%z);g=at(c,'2026-12-26T10:00');g.wait_for_timeout(500);ck('微信里字号'+n,E(g,BIG)==want,(E(g,BIG),E(g,'WX')));ck('不让微信再放一次 '+n,'setFontSizeCallback0' in E(g,'WX') and E(g,"document.body.style.getPropertyValue('-webkit-text-size-adjust')")=='100%',(E(g,'WX'),E(g,"document.body.style.cssText")));guest(g);new(g,'dubai','2026-12-28','2026-12-31');ck('照样能用 '+n,g.locator('#mon').is_visible() and not g.er,g.er);c.close()
    # ---- 新弹层在各种屏幕上放得下 ----
    for w,h in((320,568),(360,640),(390,664),(430,932)):
        c=b.new_context(service_workers='block',viewport={'width':w,'height':h},has_touch=True,is_mobile=True,reduced_motion='reduce',locale='zh-CN');c.route(re.compile('api.open-meteo.com|weather[a-z-]*.json'),lambda r:r.abort());g=at(c,'2026-12-26T10:00');lg=E(g,"(()=>{const a=document.querySelector('.lgt').getBoundingClientRect(),b=document.querySelector('.lgc h1').getBoundingClientRect(),n=document.querySelector('.lgn').getBoundingClientRect();return[a.bottom<=b.top+1,n.bottom<=innerHeight+1,n.left>=0&&n.right<=innerWidth]})()");ck(f'{w}×{h} 第一次打开那页放得下',all(lg),lg);guest(g);new(g,'london','2027-01-04','2027-01-07');E(g,"(ORDER.forEach(k=>U.st[k]='2026-12-01'),C.note.passport='一二三四五六七八九十一二三四五六七八',null)")
        E(g,"(setV(),null)");g.wait_for_timeout(100);r=E(g,"(()=>{const s=document.querySelector('#vs'),o=[...s.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)&&!e.closest('svg')}).length,l=s.querySelector('.pto').getBoundingClientRect();s.scrollTop=1e4;return[s.scrollWidth<=s.clientWidth+1,!o,s.querySelector('.pto').getBoundingClientRect().bottom<=innerHeight+1]})()");ck(f'{w}×{h} 设置 放得下，滑到底看得全',all(r),r);E(g,"(me(),null)");g.wait_for_timeout(100);r=E(g,"(()=>{const s=document.querySelector('#vm');s.scrollTop=1e5;return[s.scrollWidth<=s.clientWidth+1,s.querySelector('#mpn').lastElementChild.getBoundingClientRect().bottom<=document.querySelector('.dock').getBoundingClientRect().top+1]})()");ck(f'{w}×{h} 我的 放得下，底下不被菜单挡住',all(r),r);E(g,"(openTrip(TRIPS[0].id),null)")
        for n,s in(('更多','moreS()'),('到点叫你','bellS()'),('贴纸','stkS()'),('离线','oflS2()'),('搬家','mvo()'),('隐私',"A.doc({dataset:{v:'隐私政策'}})"),('清空','A.again0()'),('两地时间','zone()')):
            E(g,f"({s},null)");g.wait_for_timeout(100);r=E(g,"(()=>{const s=[...document.querySelectorAll('.sheet .sh')].at(-1),q=s.getBoundingClientRect(),o=[...s.querySelectorAll('*')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)&&!e.closest('svg,.two')}).length;return[s.scrollWidth<=s.clientWidth+1,q.top>=0,!o]})()");ck(f'{w}×{h} {n} 放得下',all(r),r);E(g,'popAll()')
        E(g,"(S.k='door',S.hit=1,all().forEach(i=>S.st[i.id]=1),party(),null)");g.wait_for_timeout(900);r=E(g,"(()=>{const a=document.querySelector('.pu').getBoundingClientRect();return[a.top,a.bottom<=innerHeight]})()");ck(f'{w}×{h} 起飞结尾放得下',r[0]>40 and r[1],r);ck(f'{w}×{h} 没报错',not g.er,g.er);c.close()
    b.close()
print(ok,'项通过，',no,'项没过')
