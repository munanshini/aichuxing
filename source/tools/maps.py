"""重画城市地图：街道图截一张近的、一张远的，只留水面、绿地和主要道路，换成自己的颜色。数据 © OpenStreetMap 贡献者。

    pip install numpy opencv-python pillow
    python3 source/tools/maps.py              # 看每座城市要截哪几张，网址都列好
    python3 source/tools/maps.py lisbon       # 截图放齐以后，画出 m/lisbon.webp 和 m/lisbon-far.webp，数据写进 00-data.js

截图：浏览器窗口开成 1340×890，打开它给的网址，等街道画完再截整个窗口，存成 PNG，放进 source/tools/map-shots/。
这个文件夹不进仓库。左上角、左下角和右边的按钮会自动避开。

加一座城市：在 NEAR 写近图的中心和缩放级别，CC 写城市中心，P 写去处，LB 写地名（位置按近图的像素），再到 js/12-map.js 写介绍。
"""
import cv2,numpy as np,math,sys,os
from PIL import Image
import _data
SHOTS=os.environ.get('MAP_SHOTS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'map-shots'));O=os.path.join(_data.ROOT,'m')
# 近图：中心纬度、经度、缩放级别。一张装不下就写两张
NEAR={"dubai": [[25.17, 55.24, 13], [25.235, 55.24, 13]], "barcelona": [[41.3983, 2.14853, 14]], "singapore": [[1.28995, 103.84403, 14]], "tokyo": [[35.68322, 139.71856, 13]], "bangkok": [[13.74722, 100.48148, 14]], "seoul": [[37.56508, 126.96743, 14]], "london": [[51.50386, -0.11367, 14]], "paris": [[48.87114, 2.30378, 14]], "newyork": [[40.73513, -74.02236, 13]], "hongkong": [[22.28677, 114.14506, 14]], "beijing": [[39.90061, 116.38383, 14]], "shanghai": [[31.2199, 121.44789, 14]], "chengdu": [[30.68564, 104.06365, 13]], "harbin": [[45.7715, 126.56167, 13]], "sanya": [[18.2341, 109.50717, 12]]}
# 城市中心和近图的缩放级别，远图比近图小两级
CC={"dubai": [25.20083, 55.25717, 13], "barcelona": [41.40036, 2.16355, 14], "singapore": [1.2927, 103.85905, 14], "tokyo": [35.68768, 139.7486, 13], "bangkok": [13.74989, 100.4965, 14], "seoul": [37.56726, 126.98245, 14], "london": [51.50557, -0.09865, 14], "paris": [48.87295, 2.3188, 14], "newyork": [40.73929, -73.99232, 13], "hongkong": [22.28931, 114.16008, 14], "beijing": [39.90272, 116.39885, 14], "shanghai": [31.22225, 121.46291, 14], "chengdu": [30.69036, 104.09369, 13], "harbin": [45.77533, 126.59171, 13], "sanya": [18.26018, 109.54391, 12]}
# 每座城市的去处：名字, 当地写法, 纬度, 经度
P={
'dubai':[('哈利法塔','برج خليفة',25.19703,55.27413),('法希迪老城','حي الفهيدي التاريخي',25.26423,55.30017),('未来博物馆','متحف المستقبل',25.21911,55.28193),('帆船酒店旁的海滩','شاطئ أم سقيم',25.1452,55.1905)],
'barcelona':[('圣家堂','Sagrada Família',41.4036,2.1744),('奎尔公园','Park Güell',41.4145,2.1527),('卡梅尔碉堡','Búnquers del Carmel',41.41939,2.16170)],
'singapore':[('滨海湾花园','Gardens by the Bay',1.28200,103.86394),('甘榜格南','Kampong Glam',1.3022,103.8590),('鱼尾狮公园','Merlion Park',1.28569,103.85416)],
'tokyo':[('东京塔','東京タワー',35.6586,139.7454),('浅草寺','浅草寺',35.7148,139.7967),('涩谷十字路口','渋谷スクランブル交差点',35.6595,139.7005)],
'bangkok':[('大皇宫','พระบรมมหาราชวัง',13.74935,100.49186),('郑王庙','วัดอรุณ',13.74390,100.48851),('金属城堡寺','วัดราชนัดดาราม',13.7547,100.5045)],
'seoul':[('景福宫','경복궁',37.57975,126.97668),('北村韩屋村','북촌한옥마을',37.58239,126.98586),('南山首尔塔','N서울타워',37.55117,126.98823)],
'london':[('威斯敏斯特桥','Westminster Bridge',51.5009,-0.1219),('塔桥','Tower Bridge',51.5055,-0.0754),('千禧桥和圣保罗大教堂','Millennium Bridge',51.5095,-0.0985)],
'paris':[('埃菲尔铁塔','Tour Eiffel',48.8584,2.2945),('卢浮宫','Musée du Louvre',48.8610,2.3358),('蒙马特高地','Sacré-Cœur, Montmartre',48.8867,2.3431)],
'newyork':[('中央公园','Central Park',40.7762,-73.9716),('洛克菲勒观景台','Top of the Rock',40.75903,-73.97940),('布鲁克林大桥','Brooklyn Bridge',40.7061,-73.9969),('史泰登岛渡轮','Whitehall Ferry Terminal',40.70055,-74.01303)],
'hongkong':[('太平山顶','太平山頂',22.2711,114.1502),('天星小轮','尖沙咀天星碼頭',22.29355,114.16799),('庙街夜市','廟街夜市',22.30640,114.16997)],
'beijing':[('故宫','故宫博物院午门',39.9128,116.3908),('故宫角楼','故宫西北角楼',39.9212,116.3862),('天坛','天坛公园祈年殿',39.88225,116.40662)],
'shanghai':[('外滩','外滩',31.2370,121.4868),('豫园','豫园',31.22893,121.48798),('武康大楼','武康大楼',31.20626,121.43373)],
'chengdu':[('大熊猫基地','成都大熊猫繁育研究基地',30.7360,104.1345),('锦里','锦里古街',30.64871,104.04739),('安顺廊桥','安顺廊桥',30.64414,104.08343)],
'harbin':[('冰雪大世界','哈尔滨冰雪大世界',45.77534,126.55642),('圣索菲亚教堂','圣·索菲亚教堂',45.76819,126.62128),('中央大街','中央大街',45.77240,126.61286)],
'sanya':[('三亚湾','三亚湾椰梦长廊',18.2686,109.4849),('鹿回头','鹿回头风景区',18.2270,109.4964),('亚龙湾','亚龙湾沙滩',18.2325,109.6390)]}
S=lambda z:256*2**z
def px(lat,lon,z):s=S(z);return (lon+180)/360*s,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*s
def inv(x,y,z):s=S(z);return math.degrees(math.atan(math.sinh(math.pi*(1-2*y/s)))),x/s*360-180
def need(c):
    """这座城市要截的图：文件名和网址"""
    u=lambda la,lo,z:f'https://map.project-osrm.org/?z={z}&center={la}%2C{lo}&hl=en&alt=0&srv=0'
    la,lo,z=CC[c];x,y=px(la,lo,z-2);a,b=inv(x-175,y+4.5,z-2)
    return [(f'{c}-{i}.png',u(*v)) for i,v in enumerate(NEAR[c],1)]+[(f'{c}-far.png',u(round(a,5),round(b,5),z-2))]
def shot(c,i):return cv2.imread(f'{SHOTS}/{c}-{i}.png')
def load(c):
    """拼好的整图和左上角的世界像素坐标；界面遮挡的地方标成无效"""
    A=[]
    for i,(la,lo,z) in enumerate(NEAR[c],1):
        im=shot(c,i);h,w=im.shape[:2];ok=np.ones((h,w),bool);ok[:132,:402]=0;ok[782:,:380]=0;ok[:52,1288:]=0;ok[868:,465:]=0;ok[828:862,836:958]=0
        x,y=px(la,lo,z);A.append((im,ok,x-w/2,y-h/2))
    x0=min(a[2] for a in A);y0=min(a[3] for a in A);x1=max(a[2]+a[0].shape[1] for a in A);y1=max(a[3]+a[0].shape[0] for a in A);W,H=round(x1-x0),round(y1-y0)
    M=np.full((H,W,3),255,np.uint8);O=np.zeros((H,W),bool)
    for im,ok,x,y in A:
        X,Y=round(x-x0),round(y-y0);h,w=im.shape[:2];s=M[Y:Y+h,X:X+w];o=O[Y:Y+h,X:X+w];u=ok&~o;s[u]=im[u];o|=ok
    return M,O,x0,y0,NEAR[c][0][2]
def near(im,cs,t):
    r=np.zeros(im.shape[:2],bool)
    for c in cs:r|=(np.abs(im.astype(np.int16)-np.array(c[::-1],np.int16)).max(-1)<=t)
    return r
def E(k):return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def fill(m,mx):
    """补掉比 mx 小的洞，去掉比 mx 小的碎块"""
    for inv in(1,0):
        a=(~m if inv else m).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(a,connectivity=4);sm=np.flatnonzero(s[:,4]<mx);sm=sm[sm>0]
        if len(sm):m=np.where(np.isin(l,sm),bool(inv),m)
    return m
def layers(im):
    i=im.astype(np.int16);b,g,r=i[...,0],i[...,1],i[...,2]
    wat=near(im,[(170,211,223),(168,209,221),(181,208,208)],7)|((b-r>28)&(b-g>=4)&(b-g<26)&(r>120)&(g>170))
    wat=cv2.morphologyEx(wat.astype(np.uint8),cv2.MORPH_CLOSE,E(7))>0;wat=fill(wat,420);wat=cv2.morphologyEx(wat.astype(np.uint8),cv2.MORPH_OPEN,E(3))>0
    grn=(g-r>=9)&(g-b>=14)&(g>150)&~((r>236)&(g>240));grn=cv2.morphologyEx(grn.astype(np.uint8),cv2.MORPH_CLOSE,E(9))>0;grn=fill(grn,700);grn=cv2.morphologyEx(grn.astype(np.uint8),cv2.MORPH_OPEN,E(5))>0
    big=near(im,[(232,146,162),(234,125,84),(228,109,113),(249,178,156),(221,46,106),(226,110,146)],14)|((r-g>58)&(r>195)&(b<190)&(g>85))
    big=cv2.morphologyEx(big.astype(np.uint8),cv2.MORPH_CLOSE,E(9))>0;big=fill(big,90);n,l,s,_=cv2.connectedComponentsWithStats(big.astype(np.uint8));sm=np.flatnonzero((s[:,4]<170)|(np.maximum(s[:,2],s[:,3])<34));big&=~np.isin(l,sm)
    mid=near(im,[(252,214,164),(247,250,191),(253,218,170),(248,248,189)],9);mid=cv2.morphologyEx(mid.astype(np.uint8),cv2.MORPH_CLOSE,E(7))>0;n,l,s,_=cv2.connectedComponentsWithStats(mid.astype(np.uint8));sm=np.flatnonzero((s[:,4]<60)|(np.maximum(s[:,2],s[:,3])<22));mid&=~np.isin(l,sm)
    return wat,grn,mid,big
C=dict(land=(0xEA,0xF1,0xFC),wat=(0xB4,0xD3,0xFF),grn=(0xCF,0xE9,0xDC),mid=(0xFF,0xFF,0xFF),big=(0xFF,0xFF,0xFF),case=(0xC3,0xD5,0xF0))
K=2
def soft(m,sig):
    a=cv2.resize(m.astype(np.float32),None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC);a=cv2.GaussianBlur(a,(0,0),sig*K);return np.clip((a-.5)*3.2*sig+.5,0,1)
def draw(L):
    wat,grn,mid,big=L;H,W=wat.shape;o=np.full((H*K,W*K,3),C['land'],np.float32)
    def lay(a,c):o[:]=o*(1-a[...,None])+np.array(c,np.float32)*a[...,None]
    lay(soft(grn,1.5),C['grn']);lay(soft(wat,1.1),C['wat']);lay(soft(mid&~big,.7)*.85,C['mid']);d=cv2.dilate(big.astype(np.uint8),E(3))>0;lay(soft(d,.8),C['case']);lay(soft(big,.8),C['big']);return np.clip(o,0,255).astype(np.uint8)
# 裁切：默认避开原图上的按钮；个别城市另定
CR=dict(dubai=(300,1240,134,1196),sanya=(404,1150,90,640))
# 地名：文字, 截图里的像素位置（相对整图左上角）, 水面用斜体蓝字
LB=dict(dubai=[('波斯湾',620,330,1),('德拉',1062,212,0),('迪拜河',1190,390,1),('朱美拉',742,640,0),('扎比尔',1010,650,0),('朱美拉海滩',560,930,0)],
barcelona=[('格拉西亚区',784,318,0),('扩展区',846,520,0),('老城',1042,700,0),('地中海',1240,700,1),('蒙锥克山',800,796,0)],
singapore=[('乌节路',548,284,0),('小印度',760,234,0),('滨海湾',808,485,1),('牛车水',660,528,0),('加冷',932,198,0)],
tokyo=[('新宿',582,372,0),('涩谷',548,588,0),('皇居',866,440,0),('上野',1000,190,0),('银座',980,545,0),('东京湾',1010,690,1),('隅田川',1120,470,1)],
bangkok=[('湄南河',760,420,1),('老城',830,372,0),('暹罗',1230,470,0),('唐人街',960,560,0),('律实',1040,166,0)],
seoul=[('钟路',800,360,0),('明洞',876,478,0),('首尔站',716,600,0),('东大门',1170,440,0),('梨泰院',980,790,0)],
london=[('泰晤士河',590,630,1),('苏荷区',452,262,0),('金融城',922,232,0),('南岸',690,404,0),('考文特花园',566,300,0),('圣詹姆斯公园',446,455,0)],
paris=[('塞纳河',760,578,1),('凯旋门',576,412,0),('香榭丽舍',700,452,0),('歌剧院',1004,452,0),('皮加勒',1058,250,0),('玛黑区',1226,560,0)],
newyork=[('曼哈顿',876,300,0),('哈德逊河',690,420,1),('东河',1010,560,1),('布鲁克林',1010,800,0),('苏豪',760,560,0),('华尔街',770,640,0)],
hongkong=[('维多利亚港',800,350,1),('中环',824,508,0),('尖沙咀',1000,295,0),('旺角',960,44,0),('铜锣湾',1160,520,0)],
beijing=[('天安门',752,380,0),('王府井',905,270,0),('前门',752,490,0),('西单',500,330,0),('中南海',622,250,0)],
shanghai=[('黄浦江',1240,300,1),('陆家嘴',1232,170,0),('静安寺',610,316,0),('新天地',958,420,0),('徐家汇',512,778,0),('人民广场',905,250,0)],
chengdu=[('天府广场',667,604,0),('春熙路',745,640,0),('宽窄巷子',600,560,0),('火车北站',716,330,0),('武侯祠',560,735,0)],
harbin=[('太阳岛',760,350,0),('松花江',560,560,1),('中央大街',985,455,0),('哈尔滨站',1062,540,0),('松北',470,120,0)],
sanya=[('三亚市区',670,384,0),('三亚湾',470,360,1),('凤凰机场',455,262,0),('吉阳',864,298,0),('亚龙湾',1040,540,1)])
if __name__=='__main__':
    cs=sys.argv[1:];D={}
    if not cs:
        for c in NEAR:print(c,*[f'\n  {f}  {u}' for f,u in need(c)])
        sys.exit()
    for c in cs:
        miss=[(f,u) for f,u in need(c) if not os.path.exists(f'{SHOTS}/{f}')]
        if miss:sys.exit('还缺截图，放进 '+SHOTS+''.join(f'\n  {f}  {u}' for f,u in miss))
    os.makedirs(O,exist_ok=True)
    for c in cs:
        im,ok,x0,y0,z=load(c);x1,x2,y1,y2=CR.get(c,(404,1286,0,826));o=draw(layers(im))[y1*K:y2*K,x1*K:x2*K];la=np.mean([a[0] for a in NEAR[c]])
        # 近景四边渐隐，露出垫在下面的远景
        hh,ww=o.shape[:2];u=np.minimum(np.arange(ww),np.arange(ww)[::-1])[None,:];v=np.minimum(np.arange(hh),np.arange(hh)[::-1])[:,None];e=np.clip(np.minimum(u,v)/(34*K),0,1).astype(np.float32);e=e*e*(3-2*e)
        f=f'{O}/{c}.webp';Image.fromarray(np.dstack([o,(e*255).round().astype(np.uint8)])).save(f,quality=52,alpha_quality=60,method=6);W,H=x2-x1,y2-y1
        r=shot(c,'far')[90:791,465:1225];r=cv2.resize(draw(layers(r)),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA);f2=f'{O}/{c}-far.webp';Image.fromarray(r).save(f2,quality=50,method=6);wx,wy=px(CC[c][0],CC[c][1],z-2);far=[round((4*(wx-380)-x0-x1)/W,4),round((4*(wy-350.5)-y0-y1)/H,4),round(4*760/W,4),round(4*701/H,4)]
        q=[]
        for n,l,a,b in P[c]:
            x,y=px(a,b,z);q.append([round((x-x0-x1)/W,4),round((y-y0-y1)/H,4)])
        D[c]=dict(w=W,h=H,k=(os.path.getsize(f)+os.path.getsize(f2))//1024,far=far,mpp=round(156543.034*math.cos(math.radians(la))/2**z,3),p=q,lb=[[t,round((x-x1)/W,3),round((y-y1)/H,3),s] for t,x,y,s in LB[c]])
        assert all(.03<a<.97 and .03<b<.97 for a,b in q),(c,q);[print('  标签出界',c,l) for l in D[c]['lb'] if not(.05<l[1]<.95 and .03<l[2]<.97)];D[c]['lb']=[l for l in D[c]['lb'] if .05<l[1]<.95 and .03<l[2]<.97]
        print(c,W,H,D[c]['k'],'KB')
    d,rest=_data.load();d['MAPS'].update(D);_data.save(d,rest)
