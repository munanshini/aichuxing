"""首页大图的检查：有行程只放自己的，没行程推荐一处；滑的时候外框不动，只换里面的；右上角能改日期、能取消、能撤回。python3 home.py [网址]
天气用假的返回，不真的去取。要装：pip install playwright pillow"""
import sys,io,json,re,datetime as d
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
U=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8000/';ok=no=0
def ck(n,c,x=''):
    global ok,no
    if c:ok+=1
    else:no+=1;print('✗',n,str(x)[:500])
Z=lambda s:(d.datetime.fromisoformat(s)-d.timedelta(hours=8)).replace(tzinfo=d.timezone.utc)
day=lambda s,n:(d.date.fromisoformat(s)+d.timedelta(n)).isoformat()
NOW='2026-12-28T10:00';NWK=[];GOOD=(20,12,5,2,0,10,22);RAIN=(20,12,95,95,40,40,80);SOSO=(20,14,45,61,2,10,20)
def fc(start,chg={},base=GOOD,n=12):
    """假预报：每天是 (高,低,降水%,天气码,毫米,风,阵风)；chg={去处:{日期:(...)}}，也可以直接给一个去处换整段"""
    T=[day(start,i) for i in range(n)];out=[]
    for k in NWK:
        c=chg.get(k,{});V=[c if isinstance(c,tuple) else c.get(t,base) for t in T];f=lambda j:[v[j] for v in V]
        out.append({'daily':{'time':T,'temperature_2m_max':f(0),'temperature_2m_min':f(1),'precipitation_probability_max':f(2),'weather_code':f(3),'precipitation_sum':f(4),'wind_speed_10m_max':f(5),'wind_gusts_10m_max':f(6)}})
    return out
site=lambda at=NOW,**k:json.dumps({'at':int(Z(at).timestamp()*1000)-36e5,'order':NWK,'data':fc(at[:10],**k)})
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    def ctx(w=390,h=844,touch=True,rm='reduce',**k):
        c=b.new_context(service_workers='block',viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch,reduced_motion=rm,locale='zh-CN',timezone_id='Asia/Shanghai',**k);c.site=None
        c.route(re.compile('api.open-meteo.com|/weather.json'),lambda r:r.abort());c.route(re.compile('/weather-near.json'),lambda r:r.fulfill(status=200,content_type='application/json',headers={'access-control-allow-origin':'*'},body=c.site) if c.site else r.abort());return c
    def at(c,cst=NOW,h='',data=None):
        g=c.new_page();g.set_default_timeout(6000);g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)[:400]))
        if data:g.add_init_script("if(!localStorage.getItem('aichuxing-1.6'))localStorage.setItem('aichuxing-1.6',%s)"%json.dumps(json.dumps(data)))
        g.clock.set_fixed_time(Z(cst));g.goto(U+h);g.wait_for_timeout(450);return g
    T=lambda g,s:g.locator(s).first.inner_text().replace('\n',' ');E=lambda g,s:g.evaluate(s);N=lambda g,s:g.locator(s).count();w8=lambda g,t=120:g.wait_for_timeout(t)
    guest=lambda g:(g.click('[data-act=hi]'),g.click('[data-act=spno]'),w8(g))
    lab=lambda g:[e.get_attribute('aria-label') for e in g.locator('.tb').all()]
    tap=lambda g:(g.locator('.tb').nth(E(g,'TK')).click(),w8(g))
    D0=lambda trips=[],**u:{'C':{'must':{},'no':{},'bag':{},'t':{},'n':{},'note':{},'own':[]},'U':{'in':'','seen':True,'cities':[],'hotel':{},'snd':False,'go':[],**u},'TRIPS':trips,'P':{}}
    near=lambda i,s,to,a,**k:{'id':i,'near':1,'s':s,'to':to,'hc':'shenzhen','k':'near','a':a,'b':a,'f':'07:30','q':'1','go':60,'len':4,'two':0,**k}
    far=lambda i,to,a,b,k='work':{'id':i,'to':to,'a':a,'b':b,'k':k,'f':'10:00'}
    c=ctx();g=at(c);NWK=E(g,'NWK');c.close()
    # ---- 1 还没有行程：推荐一处 ----
    c=ctx();c.site=site();g=at(c);guest(g);L=lab(g);ck('大图推荐一处，写清周几去、去干嘛、合不合适、带几样',re.fullmatch(r'推荐，周六去爬山，梧桐山，适合去，12 到 20 度，多云，要带 \d+ 样，就去这',L[0]),L[0]);ck('看得见的只有一张',E(g,"$$('.tc').filter(e=>getComputedStyle(e).visibility!='hidden').length")==1);ck('大图里没有示例','示例' not in ''.join(L) and not E(g,"TL.some(i=>i=='demo'||i=='near0')"));ck('没去过的城市，不替人存照片',E(g,'oflC().length')==0,E(g,'oflC().join()'));ck('最多摆五个，去处不重样',2<=len(L)<=5 and len(set(E(g,'TL')))==len(L),L);ck('推荐没有圆点，有「换一个」',not N(g,'.pgs') and g.locator('.rnx').is_visible());ck('画面那层不念，念按钮上那句',E(g,"$('.stg').getAttribute('aria-hidden')")=='true' and all(L))
    # 每个推荐：点开以后，地方、日子、几样都和大图上写的一样
    for i in range(len(L)):
        E(g,f'(topTo({i}),null)');w8(g,60);x=T(g,'.tc.on');nm=T(g,'.tc.on b');n=re.search(r'要带\s*(\d+)\s*样',x).group(1);w=re.search(r'推荐，(\S\S)',x).group(1);tap(g);h=T(g,'.nb .pcx b');ck(f'推荐 {nm}：点开就是这一处、这一天、这么多样',h==nm and T(g,'#nbn').startswith(n+' 样') and E(g,"wk(NB.a)")==w,(x,h,T(g,'#nbn'),E(g,'NB.a')));g.click('.sheet .x');w8(g);ck(f'推荐 {nm}：不建，回来还停在这张',T(g,'.tc.on b')==nm)
    seen=[]
    E(g,'(topTo(0),null)')
    for i in range(len(L)):seen.append(T(g,'.tc.on b'));g.click('.rnx');w8(g,80)
    ck('「换一个」一个个换，换完回到第一个',len(set(seen))==len(L) and T(g,'.tc.on b')==seen[0],seen)
    g.click('.rnx');w8(g,60);x=T(g,'.tc.on b');g.click('.dkb[data-v=me]');w8(g);g.click('.dkb[data-v=home]');w8(g);ck('去别处看一眼再回来，还是刚换的那个',T(g,'.tc.on b')==x,(x,T(g,'.tc.on b')));E(g,'(wxShow(),null)');w8(g,60);ck('天气更新了，也不跳走',T(g,'.tc.on b')==x)
    tap(g);g.click('[data-act=nbok]');w8(g);tid=E(g,'TR.id');g.click('#bk1');w8(g);ck('点了推荐建好，首页就换成这一趟',E(g,'TL.join()')==tid and T(g,'.tc.on b')==x and '推荐' not in T(g,'.top') and not N(g,'.rnx,[data-act=demo]'),T(g,'.top'));ck('没报错1',not g.er,g.er);g.close();c.close()
    # 天气不合适的不推荐
    c=ctx();c.site=site(chg={k:RAIN for k in('wutong','nanshan','meishajian')});g=at(c);guest(g);ck('山上天天打雷，就不推荐爬山',not any('爬山' in x for x in lab(g)) and T(g,'.tc.on').startswith('推荐，'),lab(g));c.close()
    c=ctx();c.site=site(chg={'wutong':SOSO,'nanshan':SOSO,'meishajian':SOSO});g=at(c);guest(g);ck('有好几处适合的，凑合的不摆',not any('凑合' in x for x in lab(g)),lab(g));c.close()
    c=ctx();c.site=site(base=RAIN);g=at(c);guest(g);ck('哪都不合适，照实说，不硬推',T(g,'.tc.on b')=='还没有行程' and '不太合适' in T(g,'.tc.on') and not N(g,'.rnx'),T(g,'.tc.on'));tap(g);ck('点一下去挑目的',N(g,'.sct.in .sq')==9);ck('没报错2',not g.er,g.er);c.close()
    c=ctx();g=at(c);guest(g);A=E(g,'TL.join()');ck('天气还没取到，不瞎说适合',all('还没有预报' in x for x in lab(g)),lab(g));c.site=site();E(g,"(wxTry=0,NE=0,getWx())");w8(g,400);ck('天气到了，大图跟着换，先后不乱','适合去' in T(g,'.tc.on') and E(g,'TL.join()')==A,(A,E(g,'TL.join()')));c.close()
    # 换城市；没有整理好去处的城市，只推荐去干嘛
    c=ctx();c.site=site();g=at(c);guest(g);g.click('.scs .hc2');g.click('.hcl [data-v="@shanghai"]');w8(g);ck('住上海，推荐上海附近的',T(g,'.tc.on b')=='佘山',T(g,'.tc.on'));g.click('.scs .hc2');g.click('.hcl [data-v="@beijing"]');w8(g);ck('住北京，只推荐去干嘛，地方自己选',T(g,'.tc.on b')=='去爬山' and '选地方' in T(g,'.tc.on') ,lab(g));tap(g);ck('点开先写去哪',g.locator('#nbi').is_visible() and '爬山' in T(g,'.nbh h2'));ck('没报错3',not g.er,g.er);c.close()
    # 用过的人：去过的让一让，常去的城市也算
    c=ctx();c.site=site();g=at(c,data=D0([near('t1','hike','wutong','2026-12-20')],go=['hike']));ck('只有走完的行程，还是推荐',T(g,'.tc.on').startswith('推荐，'),T(g,'.tc.on'));ck('常爬山的先推荐爬山，去过的梧桐山让一让','去爬山' in T(g,'.tc.on') and T(g,'.tc.on b')!='梧桐山',T(g,'.tc.on'));ck('用过的人不摆「先看一趟示例」',not N(g,'[data-act=demo]'));g.close();c.close()
    c=ctx();c.site=site();g=at(c,data=D0([far('t1','chengdu','2026-12-20','2026-12-22')],go=['work'],cities=['chengdu','shanghai','beijing']));L=lab(g);ck('常出差的，先推荐常去的城市，刚回来的靠后',L[0].startswith('推荐，常去的城市，上海') and '北京' in L[1] and not any('成都' in x for x in L),L);n=re.search(r'要带 (\d+) 样',L[0]).group(1);tap(g);ck('点开就是去上海出差',E(g,"NT.to+NT.k")=='shanghaiwork' and N(g,'.ntb')==1);g.click('[data-act=ntok]');w8(g);ck('建好的清单和写的几样一样',E(g,'cnt().t')==int(n),(n,E(g,'cnt().t')));ck('没报错4',not g.er,g.er);g.close();c.close()
    c=ctx();c.site=site();g=at(c,data=D0([],cities=['shanghai','beijing']));L=lab(g);ck('有常去的城市，推荐里至少摆一座，附近的还是在前',len(L)==5 and '梧桐山' in L[0] and sum('常去的城市' in x for x in L)==1,L);g.click('.cw .wn[data-v=shanghai]');g.click('[data-act=uncity]');w8(g);ck('不常去的城市就不推荐了',not any('上海' in x for x in lab(g)),lab(g));c.close()
    sc={'id':'c1','n':'去水库钓鱼','im':'fish','len':1,'w':{'rain':1,'wind':1,'sun':1,'cold':0},'it':[['rod','鱼竿',1,None,None,'x1'],['bottle','水',1,None,None,'x2']],'rm':[]}
    c=ctx();c.site=site();g=at(c,data=D0([],go=['c1'],sc=[sc]));ck('自己定的目的也会推荐，名字不说两遍',T(g,'.tc.on b')=='去水库钓鱼' and T(g,'.tc.on em')=='推荐，周六',T(g,'.tc.on'));ck('没报错5',not g.er,g.er);c.close()
    # ---- 2 有行程：只放自己的，接着往下做 ----
    c=ctx();c.site=site();TR3=[far('t3','shanghai','2027-01-11','2027-01-13'),near('t1','hike','nanshan','2027-01-02'),near('t2','sea','dameisha','2027-01-03')];DM=[{'id':'demo','to':'dubai','a':'2026-12-29','b':'2027-01-02','k':'work','f':'14:20','l':'19:20','g':'16:10'},near('near0','hike','wutong','2027-01-02')]
    g=at(c,data=D0(TR3+DM+[near('t0','ride','szbay','2026-12-26')],go=['hike'],cities=['shanghai']));ck('只放自己的，近的在前；示例和走完的不放',E(g,'TL.join()')=='t1,t2,t3',E(g,'TL.join()'));ck('一趟一个圆点，没有「换一个」',N(g,'.pgs i')==3 and not N(g,'.rnx') and '推荐' not in T(g,'.top'),T(g,'.top'));ck('一打开先看最近的那趟',T(g,'.tc.on b')=='大南山' and E(g,"$$('.pgs i').findIndex(e=>e.classList.contains('on'))")==0)
    E(g,'(topTo(2),null)');w8(g);tap(g);ck('看着哪趟，点开就是哪趟',E(g,'TR.id')=='t3');g.click('#bk1');w8(g);ck('回来还停在这一趟',T(g,'.tc.on b')=='上海' and E(g,"$$('.pgs i').findIndex(e=>e.classList.contains('on'))")==2);E(g,'(topTo(1),me(),null)');w8(g);g.click('.dkb[data-v=home]');w8(g);ck('滑到哪趟，去「我的」再回来也停在哪趟',T(g,'.tc.on b')=='大梅沙',T(g,'.tc.on'));g.reload();w8(g,400);ck('重新打开，从最近的那趟看起',T(g,'.tc.on b')=='大南山')
    g.click('.scs [data-v=ride]') if N(g,'.scs [data-v=ride]') else E(g,"(goScene('ride'),null)");w8(g);g.click('[data-act=nbok]');w8(g);i=E(g,'TR.id');g.click('#bk1');w8(g);ck('刚建好的，回首页就停在它上面',E(g,'TL[TK]')==i,E(g,'[TL,TK]'));ck('没报错6',not g.er,g.er)
    E(g,"(TRIPS.filter(t=>!isD(t)&&t.b>=NOW0).map(t=>t.id).forEach(i=>{TRIPS=TRIPS.filter(t=>t.id!=i)}),home(),null)");w8(g);ck('都删掉以后，换成推荐',T(g,'.tc.on').startswith('推荐，'),T(g,'.tc.on'));c.close()
    # 示例：从下面那行进去；自己的行程和它不混
    for go,want in((['hike'],'near0'),([],'demo'),(['hike','work'],'demo')):
        c=ctx();c.site=site();g=at(c,data=D0([],go=go));g.click('[data-act=demo]');w8(g);ck(f'选过{go or "什么都没"}，看的示例是 {want}',E(g,'TR.id')==want and g.locator('#vt').is_visible(),E(g,'TR.id'));g.click('#bk1');w8(g);ck('看完示例，首页还是推荐',T(g,'.tc.on').startswith('推荐，') and not E(g,"TL.includes('%s')"%want));ck('没报错7',not g.er,g.er);c.close()
    # ---- 3 滑的时候外框不动 ----
    FR="()=>{const R=e=>{const r=e.getBoundingClientRect();return[r.left,r.top,r.width,r.height].map(v=>+v.toFixed(2)).join()};return{'外框':R($('.top')),'画面':R($('.stg')),'底下那条':R($('.fbar')),'按钮':R($('.fbar i')),'圆点':R($('.pgs')),'标志':R($('.hnav svg')),'名字':R($('.hnav b')),'每张':$$('.tc').map(R).join('|'),'照片':$$('.tc .ph').map(R).join('|')}}"
    px=lambda g,x0,y0,x1,y1:Image.open(io.BytesIO(g.screenshot(clip={'x':x0,'y':y0,'width':x1-x0,'height':y1-y0}))).convert('RGB');same=lambda a,b:max(m for _,m in ImageChops.difference(a,b).getextrema())<=48# 边上的虚化像素会差一点，挪动一个像素要差一百多
    for w,h in((390,844),(320,568),(430,932)):
        c=ctx(w,h,rm='no-preference');c.site=site();g=at(c,data=D0(TR3,go=['hike'],cities=['shanghai']));w8(g,500);t=E(g,"(()=>{const r=$('.top').getBoundingClientRect(),f=$('.fbar').getBoundingClientRect(),i=$('.fbar i').getBoundingClientRect(),p=$('.pgs').getBoundingClientRect();return[r.bottom,f.top,i.left,i.top,i.right,i.bottom]})()");a=E(g,FR)
        # 两个下角、按钮的左右两头：一个像素都不许挪
        corner=lambda:[px(g,0,t[0]-26,26,t[0]),px(g,w-14,t[0]-30,w,t[0]),px(g,t[2],t[3],t[2]+16,t[5]),px(g,t[4]-14,t[3],t[4],t[5])];A=corner();bad=[]
        for x in(.2,.5,.8,1.35,1.7):
            g.evaluate("x=>{const c=$('#cds');c.style.scrollSnapType='none';c.scrollLeft=c.clientWidth*x}",x);w8(g,260);q=E(g,FR);bad+=[(x,k,q[k]) for k in a if a[k]!=q[k]];B=corner();bad+=[(x,'像素变了',i) for i in range(len(A)) if not same(A[i],B[i])]
            v=E(g,"$$('.tc').filter(e=>getComputedStyle(e).visibility!='hidden').map(e=>[+getComputedStyle(e.querySelector('.ph')).opacity,+getComputedStyle(e.querySelector('.tx')).opacity])");bad+=[(x,'没有垫底的照片',v)] if v[0][0]!=1 or len(v)!=2 else [];bad+=[(x,'两段字叠在一起',v)] if v[0][1]>.05 and v[1][1]>.05 else []
        ck(f'{w}×{h} 滑到一半：四边、圆角、底下那条、按钮、圆点、标志都没动，字不叠',not bad,bad[:5]);ck(f'{w}×{h} 按钮上的字跟着当前这张',E(g,"$$('.tc.on .ft i').length==1&&$('.tc.on .ft i').textContent.length>1"));ck('没报错8',not g.er,g.er);c.close()
    # 真的用手指滑：滑一下换一张，不会误开；上下滑还是滚页面
    c=ctx(rm='no-preference');c.site=site();g=at(c,data=D0(TR3,go=['hike'],cities=['shanghai']));cd=c.new_cdp_session(g);TE=lambda k,*p:cd.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y} for x,y in p]})
    def sw(dx,dy,n=10):
        x,y=(330 if dx<0 else 60 if dx else 200),(520 if dy<0 else 300);TE('touchStart',(x,y))
        for i in range(1,n+1):TE('touchMove',(x+dx*i/n,y+dy*i/n))
        TE('touchEnd');w8(g,800)
    sw(-280,0);ck('手指往左滑，换到下一张',E(g,'TK')==1 and E(g,'V')=='home' and E(g,"$('#cds').scrollLeft/$('#cds').clientWidth")==1,E(g,"[TK,V,$('#cds').scrollLeft]"));sw(280,0);ck('往右滑，换回来',E(g,'TK')==0);sw(280,0);ck('到头了再滑，不动',E(g,'TK')==0 and E(g,"$('#cds').scrollLeft")==0);sw(0,-200);ck('上下滑还是滚页面',E(g,"$('#vh').scrollTop")>50 and E(g,'TK')==0,E(g,"$('#vh').scrollTop"));ck('没报错9',not g.er,g.er);c.close()
    # 电脑：鼠标拖、点圆点、键盘
    c=ctx(1280,900,touch=False,rm='no-preference');c.site=site();g=at(c,data=D0(TR3,go=['hike'],cities=['shanghai']));r=g.locator('.top').bounding_box();x,y=r['x']+r['width']*.6,r['y']+r['height']*.5
    def drag(dx,n=8,hold=0):g.mouse.move(x,y);g.mouse.down();g.mouse.move(x+dx,y,steps=n);w8(g,hold);g.mouse.up();w8(g,700)
    drag(-180);ck('按住往左拖，换到下一张，不会误开',E(g,'[TK,V].join()')=='1,home',E(g,'[TK,V]'));drag(-30,6,500);ck('只拖一点点，回到原来那张',E(g,'[TK,V].join()')=='1,home');g.locator('.pgs i').nth(2).click();w8(g,600);ck('点圆点换过去',E(g,'TK')==2);g.locator('.tb').nth(0).focus();w8(g,600);ck('键盘选到哪张，就滑到哪张',E(g,'TK')==0,E(g,'TK'));g.keyboard.press('Tab');w8(g,600);ck('再按一下 Tab，到下一张',E(g,"[TK,document.activeElement.dataset.v].join()")=='1,t2',E(g,"[TK,document.activeElement.dataset.v]"));g.keyboard.press('Enter');w8(g,300);ck('回车打开这一张',E(g,'[V,TR.id].join()')=='trip,t2',E(g,'[V,TR.id]'));g.click('#bk1');w8(g,400)
    g.mouse.click(x,y);w8(g,300);ck('点一下就打开',E(g,'V')=='trip');g.click('#bk1');w8(g,300);g.set_viewport_size({'width':760,'height':820});w8(g,300);ck('窗口变了大小，还停在这张',E(g,"$('#cds').scrollLeft/$('#cds').clientWidth==TK"),E(g,"[TK,$('#cds').scrollLeft]"));ck('没报错10',not g.er,g.er)
    g.click('[data-act=shell][data-v=mini-p]');E(g,"(TRIPS=[],rHome(),null)");w8(g,300);ck('小程序外壳里，「换一个」不压右上角的胶囊',E(g,"(()=>{const a=$('.rnx').getBoundingClientRect(),b=$('.cap').getBoundingClientRect();return a.right<=b.left+1})()"),E(g,"[$('.rnx').getBoundingClientRect().right,$('.cap').getBoundingClientRect().left]"));c.close()
    # 减少动态效果：不滑动，直接淡过去
    c=ctx();c.site=site();g=at(c,data=D0(TR3));g.evaluate("()=>{const c=$('#cds');c.style.scrollSnapType='none';c.scrollLeft=c.clientWidth*.3}");w8(g,150);ck('减少动态效果时，字不移动',E(g,"$$('.tc').filter(e=>e.style.visibility!='hidden').every(e=>+e.style.getPropertyValue('--d')==0)"));c.close()
    # 大字的时候整页放大，宽度带小数：每一张停下来都只剩这一张
    for w in(360,390,414,430):
        c=ctx(w,840);c.site=site();g=at(c,data=D0([],big=1));bad=[]
        for i in range(E(g,'TL.length')):E(g,f'(topTo({i}),null)');w8(g,90);q=E(g,"[TK,$$('.tc').filter(e=>getComputedStyle(e).visibility!='hidden').length,+$('.tc.on').style.getPropertyValue('--d')]");bad+=[] if q==[i,1,0] else [(i,q)]
        ck(f'{w} 宽大字，每张都停得正',not bad and E(g,'bigZ()')>1,bad);c.close()
    # ---- 4 大图下不来：先垫小图 ----
    c=ctx();c.site=site();c.route(re.compile(r'/n/[a-z]+\.webp'),lambda r:r.abort());g=at(c);guest(g);w8(g,400);ck('大图没下来，先垫着同一处的小图',E(g,"$('.tc.on .ph').style.backgroundImage").count('n/wutong-s.webp')==1 and E(g,"fetch('n/wutong-s.webp').then(r=>r.ok)"),E(g,"$('.tc.on .ph').style.backgroundImage"));ck('只先下眼前和隔壁的大图',E(g,"$$('.tc .ph img').filter(i=>i.getAttribute('src')).length")==2,E(g,"$$('.tc .ph img').filter(i=>i.getAttribute('src')).length"));ck('没报错11',not g.er,g.er);c.close()
    # ---- 5 右上角「···」：改日期、取消这一趟、撤回 ----
    c=ctx();c.site=site();g=at(c,data=D0(TR3,go=['hike'],cities=['shanghai']));top=lambda:T(g,'.tc.on b');bar=lambda:T(g,'.ubar') if N(g,'.ubar') else '';more=lambda k='':(g.click('[data-act=hmore]'),w8(g),k and (g.click(f'[data-act={k}]'),w8(g,200)))
    E(g,"(openTrip('t1'),stage('night'),put('snack'),put('towel'),null)");w8(g,300);A=E(g,"JSON.stringify([TRIPS.find(t=>t.id=='t1'),Object.keys(SS.t1.st).sort()])");g.click('#bk1');w8(g);ck('有行程，右上角是「···」',g.locator('[data-act=hmore]').is_visible() and g.locator('[data-act=hmore]').get_attribute('aria-label')=='改日期，或者取消这一趟');more();ck('点开只有两样：改日期、取消这一趟',T(g,'.sheet h2')=='大南山' and [x.replace('\n',' ') for x in g.locator('.sheet .mor li').all_inner_texts()]==['改日期 1月2日周六','取消这一趟 几秒内能撤回'],g.locator('.sheet .mor li').all_inner_texts())
    g.click('[data-act=hdrop]');w8(g,200);ck('取消了，换成下一趟，底下写着能撤回',E(g,'TL.join()')=='t2,t3' and top()=='大梅沙' and '大南山这趟取消了' in bar() and '撤回' in bar() and not N(g,'.sheet'),(E(g,'TL.join()'),top(),bar()));ck('存下来的也没了',not E(g,"JSON.parse(localStorage['aichuxing-1.6']).TRIPS.some(t=>t.id=='t1')"));g.click('.ubar button');w8(g,200);ck('撤回来，还在原来的位置，装好的也在',E(g,'TL.join()')=='t1,t2,t3' and top()=='大南山' and E(g,"JSON.stringify([TRIPS.find(t=>t.id=='t1'),Object.keys(SS.t1.st).sort()])")==A and '放回来了' in T(g,'.toast'),(E(g,'TL.join()'),top(),A));g.reload();w8(g,500);ck('重开还在，装好的也在',E(g,"TL.join()=='t1,t2,t3'&&SS.t1.st.snack&&SS.t1.st.towel")==1)
    E(g,'(topTo(2),null)');w8(g);more();ck('滑到哪趟，管的就是哪趟',T(g,'.sheet h2')=='上海' and '1/11 到 1/13' in T(g,'.sheet .mor'),T(g,'.sheet'));g.click('[data-act=hdrop]');w8(g,200);ck('最后面那趟取消了，停在前一趟',E(g,'TL.join()')=='t1,t2' and top()=='大梅沙',(E(g,'TL.join()'),top()));g.click('.dkb[data-v=me]');w8(g,300);ck('去别的页，提示条就收起来',not N(g,'.ubar'));g.click('.dkb[data-v=home]');w8(g);more('hdrop');ck('又取消一趟',E(g,'TL.join()')=='t1' and '大梅沙' in bar(),bar());more();w8(g,200);ck('打开弹层，提示条也收起来',not N(g,'.ubar') and T(g,'.sheet h2')=='大南山')
    g.click('[data-act=hdrop]');w8(g,200);L=lab(g);ck('一趟都没有了，换成推荐，先不推刚取消的',T(g,'.tc.on').startswith('推荐，') and '去爬山' not in L[0] and not any('大南山' in x or '大梅沙' in x for x in L) and g.locator('.rnx').is_visible() and not N(g,'[data-act=hmore]'),L);g.click('.ubar button');w8(g,200);ck('这时候也撤得回来',E(g,'TL.join()')=='t1' and top()=='大南山' and N(g,'[data-act=hmore]')==1);more('hdrop');g.wait_for_timeout(8600);ck('过几秒提示条自己收起来',not N(g,'.ubar'));ck('没报错12',not g.er,g.er);c.close()
    # 改日期：从首页改的回首页，在行程里改的回行程；「删掉」一样能撤回
    c=ctx();c.site=site();g=at(c,data=D0([{**TR3[1],'cal':{'door':'2027-01-02 06:30'}},TR3[0],TR3[2]],go=['hike'],cities=['shanghai']));more('hdate');ck('改日期，直接到选哪天',T(g,'.nbh h2')=='改这一趟' and T(g,'.pcx b')=='大南山' and g.locator('#nbd').is_visible());g.click('#nbd [data-v="2027-01-04"]');g.click('[data-act=nbok]');w8(g,300);ck('改好回首页，顺序跟着日期变，还停在这一趟',E(g,'V')=='home' and top()=='大南山' and E(g,'TL.join()')=='t2,t1,t3' and '周一' in T(g,'.tc.on em') and '改好了' in T(g,'.toast'),(E(g,'[V,TL.join()]'),T(g,'.tc.on'),T(g,'.toast')))
    more('hdrop');ck('写进过手机日历的，提醒自己去删','手机日历里的提醒要自己去删' in bar(),bar());g.click('.ubar button');w8(g,200);E(g,'(topTo(2),null)');w8(g);more('hdate');ck('去外地的也能改',N(g,'.ntb')==1 and '改这一趟' in T(g,'.sheet h2'));g.click('.cg [data-v="2027-01-12"]');g.click('.cg [data-v="2027-01-14"]');g.click('[data-act=ntok]');w8(g,300);ck('改好也回首页',E(g,'V')=='home' and top()=='上海' and '1/12 到 1/14' in T(g,'.tc.on'),T(g,'.tc.on'))
    tap(g);g.click('#shb');g.click('.mor [data-v=editrip]');w8(g);g.click('[data-act=ntok]');w8(g,200);ck('在行程里改的，还回行程',E(g,'[V,TR.id].join()')=='trip,t3',E(g,'[V,TR.id]'));g.click('#shb');g.click('.mor [data-v=editrip]');w8(g);g.click('[data-act=ntdel]');g.click('[data-act=ntdel]');w8(g,200);ck('在行程里删掉的，一样能撤回',E(g,'V')=='home' and '上海这趟取消了' in bar() and not E(g,"TL.includes('t3')"),bar());g.click('.ubar button');w8(g,200);ck('撤回来了',E(g,"TL.includes('t3')") and top()=='上海');ck('没报错13',not g.er,g.er);c.close()
    # 提示条在各种手机上：不出边、不压住底部的大标志，字不被裁；小程序的胶囊不挡「···」
    for w,h in((320,568),(360,640),(390,844),(430,932)):
        c=ctx(w,h);c.site=site();g=at(c,data=D0([near('t9','camp','','2027-01-02',pn='千岛湖黄金海岸露营地',cal={'door':'x'}),TR3[2]]));g.click('[data-act=hmore]');w8(g,200);r=E(g,"[...document.querySelectorAll('.sheet .mor b,.sheet .mor span,.sheet h2')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)");g.click('[data-act=hdrop]');w8(g,300);q=E(g,"(()=>{const u=$('.ubar').getBoundingClientRect(),h=$('.hub .hb').getBoundingClientRect(),b=$('.ubar button').getBoundingClientRect();return[u.left>=0,u.right<=innerWidth,u.bottom<=h.top+1,b.right<=u.right,b.height>=44,$('.ubar span').scrollWidth<=$('.ubar span').clientWidth+1]})()");ck(f'{w}×{h} 「···」和提示条都放得下',not r and all(q),(r,q));c.close()
    c=ctx(1280,900,touch=False);c.site=site();g=at(c,data=D0(TR3));g.click('[data-act=shell][data-v=mini-p]');w8(g,300);ck('小程序外壳里，「···」不压右上角的胶囊',E(g,"$('.hdm').getBoundingClientRect().right<=$('.cap').getBoundingClientRect().left+1"));c.close()
    b.close()
print(f'{ok} 项通过，{no} 项没过');sys.exit(1 if no else 0)
