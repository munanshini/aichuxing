"""更多城市：国内地级以上城市、常去的县级地方、国外常去的城市，生成 js/00b-cities.js。

    python3 -I source/tools/cities.py <wmo 文件夹> <city-geo 文件夹> <airports.json> <cityMap.json>

资料从哪来：
    平常的气温和下雨天数  世界气象组织「世界天气信息服务网」，各国气象局自己报的，抄自 github.com/doan-van/AtmosInfomatics 的 climate_classification/wmo_data/download
    国内城市的坐标        github.com/88250/city-geo
    机场代码              npm 的 airports-json（OurAirports）
    国外城市的坐标、时区  npm 的 city-timezones
没有自己站点的城市，用最近一处的。中文名、插座、是不是海岛，写在这个文件里，改了重新跑一遍。要装 pypinyin。
"""
import glob, json, math, os, sys
from pypinyin import lazy_pinyin
WMO, GEO, AIR, TZS = sys.argv[1:5]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'js', '00b-cities.js')
J = lambda p: json.load(open(p, encoding='utf8'))
def km(a, b):
    r = math.radians; x = math.sin(r(b[0] - a[0]) / 2) ** 2 + math.cos(r(a[0])) * math.cos(r(b[0])) * math.sin(r(b[1] - a[1]) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(x)))

# ---- 平常的气温：[12 个月最高, 最低, 下雨天数] ----
ST = []; HALF = []
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None
for f in sorted(glob.glob(os.path.join(WMO, '*_en.json'))):
    try: c = J(f)['city']
    except Exception: continue
    m = sorted((c.get('climate') or {}).get('climateMonth') or [], key=lambda x: x['month'])
    if len(m) != 12 or not c.get('cityLatitude'): continue
    g = {k: [num(x.get(k)) for x in m] for k in ('maxTemp', 'minTemp', 'meanTemp', 'raindays', 'rainfall')}
    g['raindays'] = [v if v is None or v <= 31 else v / 10 if v <= 310 else v / 100 for v in g['raindays']]   # 徐州三月写成 604，是 6.04 掉了小数点
    p = (float(c['cityLatitude']), float(c['cityLongitude'])); full = lambda k: all(v is not None for v in g[k])
    row = {'id': c['cityId'], 'n': c['cityName'], 'm': (c.get('member') or {}).get('memName') or '', 'p': p, 'g': g}
    # 各国自己报的，偶尔有填错的（最高比最低还低、下雨天数超过 31）
    if full('maxTemp') and full('minTemp') and all(a > b for a, b in zip(g['maxTemp'], g['minTemp'])) and full('raindays') and max(g['raindays']) <= 31: ST.append(row)
    elif full('maxTemp') and full('minTemp') and full('rainfall') or full('meanTemp') and full('raindays'): HALF.append(row)
CNM = ('China', 'Hong Kong', 'Macao'); cn = lambda x: any(k in x['m'] for k in CNM) or x['n'] in ('Hong Kong', 'Macao', 'Taibei')
near = lambda p, L: min(L, key=lambda x: km(p, x['p']))
# 只缺一样的，拿最近一处的补：缺下雨天数的按雨量折，缺高低温的按那边的早晚温差摆开
for x in [h for h in HALF if cn(h)]:
    b = near(x['p'], [s for s in ST if cn(s)])['g']; g = x['g']
    if g['maxTemp'][0] is None:
        g['maxTemp'] = [m + (a - c) / 2 for m, a, c in zip(g['meanTemp'], b['maxTemp'], b['minTemp'])]; g['minTemp'] = [m - (a - c) / 2 for m, a, c in zip(g['meanTemp'], b['maxTemp'], b['minTemp'])]
    if g['raindays'][0] is None: g['raindays'] = [min(28, d * max(.4, min(2.5, (r + 1) / (q + 1))) ** .6) for d, r, q in zip(b['raindays'], g['rainfall'], b['rainfall'] if b['rainfall'][0] is not None else g['rainfall'])]
    ST.append(x)
CN_ST = [s for s in ST if cn(s)]; used = {}
# 最近的站点也隔得远的，用 Open-Meteo 的历史天气（ERA5）自己算的一份：cities-extra.json，{名字: [最高, 最低, 下雨天数]}
XF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cities-extra.json'); EXTRA = J(XF) if os.path.exists(XF) else {}; FARS = []
def clim(p, L, tag):
    s = near(p, L); d = km(p, s['p'])
    if d > 130:
        FARS.append([tag, p[0], p[1]])
        if tag in EXTRA: e = EXTRA[tag]; s = {'id': 'x' + tag, 'n': tag, 'g': dict(zip(('maxTemp', 'minTemp', 'raindays'), e))}
        else: print(f"  {tag} 用的是 {s['n']}，{d:.0f} 公里外")
    return used.setdefault(s['id'], [len(used), s])[0]

# ---- 国内 ----
PV = {'北京市': '北京', '天津市': '天津', '内蒙古自治区': '内蒙古', '广西壮族自治区': '广西', '西藏自治区': '西藏', '宁夏回族自治区': '宁夏', '新疆维吾尔自治区': '新疆', '上海市': '上海', '重庆市': '重庆', '黑龙江省': '黑龙江'}
SHORT = {'延边朝鲜族自治州': '延边', '恩施土家族苗族自治州': '恩施', '湘西土家族苗族自治州': '湘西', '阿坝藏族羌族自治州': '阿坝', '甘孜藏族自治州': '甘孜', '凉山彝族自治州': '凉山', '黔西南布依族苗族自治州': '黔西南', '黔东南苗族侗族自治州': '黔东南', '黔南布依族苗族自治州': '黔南', '楚雄彝族自治州': '楚雄', '红河哈尼族彝族自治州': '红河', '文山壮族苗族自治州': '文山', '西双版纳傣族自治州': '西双版纳', '大理白族自治州': '大理', '德宏傣族景颇族自治州': '德宏', '怒江傈僳族自治州': '怒江', '迪庆藏族自治州': '香格里拉', '临夏回族自治州': '临夏', '甘南藏族自治州': '甘南', '海北藏族自治州': '海北', '黄南藏族自治州': '黄南', '海南藏族自治州': '海南州', '果洛藏族自治州': '果洛', '玉树藏族自治州': '玉树', '海西蒙古族藏族自治州': '海西', '昌吉回族自治州': '昌吉', '博尔塔拉蒙古自治州': '博尔塔拉', '巴音郭楞蒙古自治州': '巴音郭楞', '克孜勒苏柯尔克孜自治州': '克孜勒苏', '伊犁哈萨克自治州': '伊犁', '大兴安岭地区': '大兴安岭', '兴安盟': '兴安盟', '锡林郭勒盟': '锡林郭勒', '阿拉善盟': '阿拉善'}
# 有整套资料的，不用这一份
HAVE = {'1101', '3101', '5101', '2301', '4602'}; SKIP = {'4190', '4290', '4690', '5002', '6590', '4603'}
# 县级里常去的：代码（或者 省 + 名字），写成什么
XT = [('敦煌市', ''), ('阳朔县', ''), ('平遥县', ''), ('婺源县', ''), ('凤凰县', ''), ('都江堰市', ''), ('九寨沟县', '九寨沟'), ('稻城县', ''), ('武夷山市', '武夷山'), ('义乌市', ''), ('昆山市', ''), ('江阴市', ''), ('张家港市', ''), ('常熟市', ''), ('太仓市', ''), ('宜兴市', ''), ('慈溪市', ''), ('余姚市', ''), ('晋江市', ''), ('石狮市', ''), ('桐乡市', '乌镇'), ('安吉县', ''), ('德清县', '莫干山'), ('淳安县', '千岛湖'), ('象山县', ''), ('霞浦县', ''), ('平潭县', ''), ('南澳县', '南澳岛'), ('阿尔山市', ''), ('漠河市', ''), ('安图县', '长白山'), ('瑞丽市', ''), ('腾冲市', ''), ('荔波县', ''), ('井冈山市', '井冈山'), ('庐山市', '庐山'), ('曲阜市', ''), ('蓬莱市', '蓬莱'), ('北戴河区', '北戴河'), ('延吉市', ''), ('满洲里市', ''), ('额济纳旗', ''), ('库尔勒市', ''), ('布尔津县', '喀纳斯'), ('伊宁市', ''), ('万宁市', ''), ('陵水黎族自治县', '陵水'), ('琼海市', ''), ('文昌市', ''), ('五台县', '五台山'), ('丹江口市', '武当山'), ('神农架林区', '神农架'), ('华阴市', '华山'), ('峨眉山市', '峨眉山'), ('西昌市', ''), ('康定市', ''), ('色达县', ''), ('格尔木市', ''), ('德令哈市', ''), ('乌兰县', '茶卡'), ('仙桃市', ''), ('潜江市', ''), ('天门市', ''), ('济源市', ''), ('蒙自市', ''), ('凯里市', ''), ('都匀市', ''), ('兴义市', ''), ('景洪市', ''), ('福清市', ''), ('诸暨市', ''), ('永康市', ''), ('温岭市', ''), ('瑞安市', ''), ('乐清市', ''), ('海宁市', ''), ('桂平市', ''), ('荣成市', ''), ('寿光市', ''), ('龙口市', ''), ('胶州市', ''), ('神木市', ''), ('仁怀市', ''), ('陆丰市', ''), ('台山市', ''), ('英德市', '')]
SUN = {'三亚', '海口', '万宁', '陵水', '琼海', '文昌', '北海', '南澳岛', '平潭', '舟山', '象山', '儋州', '防城港'}
# 靠海的：选了住在这儿，「去海边」才摆出来
COAST = set('天津 大连 丹东 锦州 营口 盘锦 葫芦岛 秦皇岛 唐山 沧州 烟台 威海 青岛 日照 潍坊 东营 滨州 连云港 盐城 南通 嘉兴 宁波 舟山 台州 温州 宁德 福州 莆田 泉州 厦门 漳州 潮州 汕头 揭阳 汕尾 惠州 深圳 东莞 珠海 中山 江门 阳江 茂名 湛江 北海 钦州 防城港 海口 儋州 慈溪 余姚 晋江 石狮 象山 霞浦 平潭 南澳岛 蓬莱 北戴河 万宁 陵水 琼海 文昌 福清 温岭 瑞安 乐清 海宁 荣成 龙口 胶州 陆丰 台山 太仓'.split())
FIXPY = {'重庆': 'chong qing', '厦门': 'xia men', '六安': 'lu an', '亳州': 'bo zhou', '蚌埠': 'beng bu', '台州': 'tai zhou', '丽水': 'li shui', '宿迁': 'su qian', '宿州': 'su zhou', '长沙': 'chang sha', '长春': 'chang chun', '长治': 'chang zhi', '长白山': 'chang bai shan', '乐山': 'le shan', '乐清': 'yue qing', '朝阳': 'chao yang', '巴彦淖尔': 'ba yan nao er', '婺源': 'wu yuan', '儋州': 'dan zhou', '漯河': 'luo he', '都匀': 'du yun', '都江堰': 'du jiang yan', '临朐': 'lin qu', '乌兰察布': 'wu lan cha bu', '色达': 'se da', '曲阜': 'qu fu', '曲靖': 'qu jing', '阿坝': 'a ba', '那曲': 'na qu', '贺州': 'he zhou', '百色': 'bai se', '郴州': 'chen zhou', '荥阳': 'xing yang', '焦作': 'jiao zuo', '济宁': 'ji ning', '枣庄': 'zao zhuang', '大竹': 'da zhu', '大理': 'da li', '大连': 'da lian', '景德镇': 'jing de zhen', '莫干山': 'mo gan shan', '石狮': 'shi shi', '石河子': 'shi he zi'}
geo = J(os.path.join(GEO, 'data.json')); cc = J(os.path.join(GEO, 'cities.json')); pv = {x['code']: x['name'] for x in J(os.path.join(GEO, 'provinces.json'))}; ar = J(os.path.join(GEO, 'areas.json'))
prov = lambda code: PV.get(pv[code], pv[code].rstrip('省'))
pos = {(x['province'], x['city'], x.get('area') or ''): (float(x['lat']), float(x['lng'])) for x in geo if num(x['lat']) and num(x['lng'])}
cut = lambda n: SHORT.get(n) or (n[:-1] if n[-1] in '市县盟' and len(n) > 2 else n[:-2] if n.endswith('地区') else n)
rows = []
for c in cc:
    if c['code'] in HAVE | SKIP: continue
    P = pv[c['provinceCode']]; n = {'1201': '天津', '5001': '重庆'}.get(c['code']) or cut(c['name']); p = pos.get((P, c['name'], ''))
    if not p: print('没有坐标', P, c['name']); continue
    rows.append(['c' + c['code'], n, p, prov(c['provinceCode'])])
names = {r[1] for r in rows}; cy = {c['code']: c['name'] for c in cc}
for full_, n in XT:
    hit = [a for a in ar if a['name'] == full_]
    if len(hit) != 1:
        print('县级没认出来', full_, len(hit)); continue
    a = hit[0]; n = n or cut(full_); p = pos.get((pv[a['provinceCode']], cy[a['cityCode']], full_))
    if n in names or not p: print('跳过', n, p); continue
    names.add(n); rows.append(['c' + a['code'], n, p, prov(a['provinceCode'])])
# 机场代码：一个机场只归离它最近的那座地级市，80 公里以内
ap = [(x['iata_code'], (float(x['latitude_deg']), float(x['longitude_deg'])), x['type']) for x in J(AIR) if x['iso_country'] == 'CN' and x['iata_code'] and x['scheduled_service'] == 'yes' and x['type'] in ('large_airport', 'medium_airport')]
AX = {'天津': 'TSN', '重庆': 'CKG', '广州': 'CAN', '深圳': 'SZX', '杭州': 'HGH', '南京': 'NKG', '西安': 'XIY', '厦门': 'XMN', '福州': 'FOC', '武汉': 'WUH', '长沙': 'CSX', '郑州': 'CGO', '青岛': 'TAO', '沈阳': 'SHE', '大连': 'DLC', '昆明': 'KMG', '贵阳': 'KWE', '南宁': 'NNG', '桂林': 'KWL', '海口': 'HAK', '济南': 'TNA', '太原': 'TYN', '石家庄': 'SJW', '兰州': 'LHW', '乌鲁木齐': 'URC', '合肥': 'HFE', '南昌': 'KHN', '宁波': 'NGB', '温州': 'WNZ', '长春': 'CGQ', '拉萨': 'LXA', '丽江': 'LJG', '泉州': 'JJN', '珠海': 'ZUH', '无锡': 'WUX', '呼和浩特': 'HET', '银川': 'INC', '西宁': 'XNN', '烟台': 'YNT'}
code = dict(AX)
for i, p, _ in ap:
    r = min((r for r in rows if len(r[0]) == 5), key=lambda r: km(p, r[2]))
    if km(p, r[2]) < 80 and r[1] not in code and i not in code.values(): code[r[1]] = i
full = {'北京': (39.9, 116.4), '上海': (31.23, 121.47), '成都': (30.66, 104.06), '哈尔滨': (45.8, 126.53), '三亚': (18.25, 109.5)}
r1 = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
def py(n): return FIXPY.get(n) or ' '.join(lazy_pinyin(n))
L = ['|'.join([k, n, py(n), r1(p[0]) + ',' + r1(p[1]), P if P != n else '', code.get(n, ''), str(clim(p, CN_ST, n)), ('s' if n in SUN else '') + ('o' if n in COAST else '')]) for k, n, p, P in rows]

# ---- 国外和港澳台：键|名字|国家|插座|机场|怎么查坐标（英文名,国家代码 或 直接写 纬度,经度,时区）|标记 ----
# 插座 g 英标三孔，f 两圆孔，a 扁两脚，i 和国内一样，j 瑞士，d 印度圆三孔，m 南非大圆三孔，n 巴西，x 混着用
# 标记 s 海岛和沙滩，c 清真寺多，b 佛寺多；a 亚洲
W = '''macau|澳门|中国澳门|g|MFM|22.2,113.54,Asia/Macau|ha
taipei|台北|中国台湾|a|TPE|25.03,121.56,Asia/Taipei|ta
kaohsiung|高雄|中国台湾|a|KHH|22.63,120.3,Asia/Taipei|ta
osaka|大阪|日本|a|KIX|Osaka,JP|a
kyoto|京都|日本|a|KIX|Kyoto,JP|a
sapporo|札幌|日本|a|CTS|Sapporo,JP|a
fukuoka|福冈|日本|a|FUK|Fukuoka,JP|a
okinawa|冲绳|日本|a|OKA|26.21,127.68,Asia/Tokyo|as
nagoya|名古屋|日本|a|NGO|Nagoya,JP|a
yokohama|横滨|日本|a|HND|Yokohama,JP|a
kobe|神户|日本|a|UKB|Kobe,JP|a
nara|奈良|日本|a|KIX|34.69,135.83,Asia/Tokyo|a
hiroshima|广岛|日本|a|HIJ|Hiroshima,JP|a
sendai|仙台|日本|a|SDJ|Sendai,JP|a
busan|釜山|韩国|f|PUS|Busan,KR|a
jeju|济州岛|韩国|f|CJU|33.5,126.53,Asia/Seoul|a
chiangmai|清迈|泰国|a|CNX|Chiang Mai,TH|ab
phuket|普吉岛|泰国|a|HKT|Phuket,TH|as
samui|苏梅岛|泰国|a|USM|9.53,100.06,Asia/Bangkok|as
pattaya|芭提雅|泰国|a|UTP|12.93,100.88,Asia/Bangkok|as
krabi|甲米|泰国|a|KBV|Krabi,TH|as
hanoi|河内|越南|x|HAN|Hanoi,VN|a
hochiminh|胡志明市|越南|x|SGN|Ho Chi Minh City,VN|a
danang|岘港|越南|x|DAD|16.05,108.2,Asia/Ho_Chi_Minh|as
nhatrang|芽庄|越南|x|CXR|Nha Trang,VN|as
phuquoc|富国岛|越南|x|PQC|10.22,103.96,Asia/Ho_Chi_Minh|as
kualalumpur|吉隆坡|马来西亚|g|KUL|Kuala Lumpur,MY|ac
penang|槟城|马来西亚|g|PEN|5.41,100.33,Asia/Kuala_Lumpur|a
kotakinabalu|亚庇|马来西亚沙巴|g|BKI|Kota Kinabalu,MY|as
langkawi|兰卡威|马来西亚|g|LGK|6.33,99.84,Asia/Kuala_Lumpur|as
bali|巴厘岛|印度尼西亚|f|DPS|Denpasar,ID|abs
jakarta|雅加达|印度尼西亚|f|CGK|Jakarta,ID|a
manila|马尼拉|菲律宾|a|MNL|Manila,PH|a
cebu|宿务|菲律宾|a|CEB|10.32,123.9,Asia/Manila|as
boracay|长滩岛|菲律宾|a|MPH|11.97,121.92,Asia/Manila|as
phnompenh|金边|柬埔寨|x|KTI|Phnom Penh,KH|ab
siemreap|暹粒|柬埔寨|x|SAI|13.36,103.86,Asia/Phnom_Penh|ab
vientiane|万象|老挝|x|VTE|Vientiane,LA|ab
luangprabang|琅勃拉邦|老挝|x|LPQ|19.89,102.14,Asia/Vientiane|ab
yangon|仰光|缅甸|x|RGN|16.8,96.16,Asia/Yangon|ab
colombo|科伦坡|斯里兰卡|x|CMB|Colombo,LK|ab
male|马累|马尔代夫|g|MLE|Male,MV|as
kathmandu|加德满都|尼泊尔|d|KTM|Kathmandu,NP|ab
newdelhi|新德里|印度|d|DEL|New Delhi,IN|a
mumbai|孟买|印度|d|BOM|Mumbai,IN|a
bangalore|班加罗尔|印度|d|BLR|12.97,77.59,Asia/Kolkata|a
dhaka|达卡|孟加拉国|x|DAC|Dhaka,BD|a
karachi|卡拉奇|巴基斯坦|x|KHI|Karachi,PK|a
islamabad|伊斯兰堡|巴基斯坦|x|ISB|Islamabad,PK|ac
abudhabi|阿布扎比|阿联酋|g|AUH|Abu Dhabi,AE|ac
doha|多哈|卡塔尔|g|DOH|Doha,QA|ac
riyadh|利雅得|沙特阿拉伯|g|RUH|Riyadh,SA|ac
jeddah|吉达|沙特阿拉伯|g|JED|21.49,39.19,Asia/Riyadh|ac
kuwait|科威特城|科威特|g|KWI|Kuwait,KW|ac
muscat|马斯喀特|阿曼|g|MCT|Muscat,OM|ac
istanbul|伊斯坦布尔|土耳其|f|IST|Istanbul,TR|ac
antalya|安塔利亚|土耳其|f|AYT|Antalya,TR|as
cappadocia|卡帕多奇亚|土耳其|f|NAV|38.64,34.83,Europe/Istanbul|a
tbilisi|第比利斯|格鲁吉亚|f|TBS|Tbilisi,GE|a
almaty|阿拉木图|哈萨克斯坦|f|ALA|Almaty,KZ|a
astana|阿斯塔纳|哈萨克斯坦|f|NQZ|51.17,71.43,Asia/Almaty|a
tashkent|塔什干|乌兹别克斯坦|f|TAS|Tashkent,UZ|a
ulaanbaatar|乌兰巴托|蒙古国|f|UBN|47.92,106.92,Asia/Ulaanbaatar|a
moscow|莫斯科|俄罗斯|f|SVO|Moscow,RU|
saintpetersburg|圣彼得堡|俄罗斯|f|LED|St. Petersburg,RU|
vladivostok|海参崴|俄罗斯|f|VVO|Vladivostok,RU|a
cairo|开罗|埃及|f|CAI|Cairo,EG|c
marrakesh|马拉喀什|摩洛哥|f|RAK|Marrakesh,MA|c
casablanca|卡萨布兰卡|摩洛哥|f|CMN|Casablanca,MA|c
nairobi|内罗毕|肯尼亚|g|NBO|Nairobi,KE|
addisababa|亚的斯亚贝巴|埃塞俄比亚|f|ADD|Addis Ababa,ET|
lagos|拉各斯|尼日利亚|g|LOS|Lagos,NG|
capetown|开普敦|南非|m|CPT|Cape Town,ZA|
johannesburg|约翰内斯堡|南非|m|JNB|Johannesburg,ZA|
mauritius|毛里求斯|毛里求斯|x|MRU|Port Louis,MU|s
rome|罗马|意大利|f|FCO|Rome,IT|
milan|米兰|意大利|f|MXP|Milan,IT|
venice|威尼斯|意大利|f|VCE|Venice,IT|
florence|佛罗伦萨|意大利|f|FLR|Florence,IT|
naples|那不勒斯|意大利|f|NAP|Naples,IT|
madrid|马德里|西班牙|f|MAD|Madrid,ES|
seville|塞维利亚|西班牙|f|SVQ|Seville,ES|
lisbon|里斯本|葡萄牙|f|LIS|Lisbon,PT|
berlin|柏林|德国|f|BER|Berlin,DE|
munich|慕尼黑|德国|f|MUC|Munich,DE|
frankfurt|法兰克福|德国|f|FRA|Frankfurt,DE|
hamburg|汉堡|德国|f|HAM|Hamburg,DE|
cologne|科隆|德国|f|CGN|50.94,6.96,Europe/Berlin|
dusseldorf|杜塞尔多夫|德国|f|DUS|51.23,6.78,Europe/Berlin|
hannover|汉诺威|德国|f|HAJ|Hannover,DE|
amsterdam|阿姆斯特丹|荷兰|f|AMS|Amsterdam,NL|
brussels|布鲁塞尔|比利时|f|BRU|Brussels,BE|
zurich|苏黎世|瑞士|j|ZRH|Zurich,CH|
geneva|日内瓦|瑞士|j|GVA|Geneva,CH|
interlaken|因特拉肯|瑞士|j|ZRH|46.69,7.86,Europe/Zurich|
vienna|维也纳|奥地利|f|VIE|Vienna,AT|
prague|布拉格|捷克|f|PRG|Prague,CZ|
budapest|布达佩斯|匈牙利|f|BUD|Budapest,HU|
warsaw|华沙|波兰|f|WAW|Warsaw,PL|
athens|雅典|希腊|f|ATH|Athens,GR|
santorini|圣托里尼|希腊|f|JTR|36.42,25.43,Europe/Athens|s
belgrade|贝尔格莱德|塞尔维亚|f|BEG|Belgrade,RS|
copenhagen|哥本哈根|丹麦|f|CPH|København,DK|
stockholm|斯德哥尔摩|瑞典|f|ARN|Stockholm,SE|
oslo|奥斯陆|挪威|f|OSL|Oslo,NO|
tromso|特罗姆瑟|挪威|f|TOS|69.65,18.96,Europe/Oslo|
helsinki|赫尔辛基|芬兰|f|HEL|Helsinki,FI|
rovaniemi|罗瓦涅米|芬兰|f|RVN|66.5,25.73,Europe/Helsinki|
reykjavik|雷克雅未克|冰岛|f|KEF|Reykjavik,IS|
dublin|都柏林|爱尔兰|g|DUB|Dublin,IE|
edinburgh|爱丁堡|英国|g|EDI|Edinburgh,GB|
manchester|曼彻斯特|英国|g|MAN|Manchester,GB|
birmingham|伯明翰|英国|g|BHX|Birmingham,GB|
nice|尼斯|法国|f|NCE|Nice,FR|
lyon|里昂|法国|f|LYS|Lyon,FR|
losangeles|洛杉矶|美国|a|LAX|Los Angeles,US|
sanfrancisco|旧金山|美国|a|SFO|San Francisco,US|
sanjose|圣何塞|美国|a|SJC|37.34,-121.89,America/Los_Angeles|
seattle|西雅图|美国|a|SEA|Seattle,US|
sandiego|圣迭戈|美国|a|SAN|San Diego,US|
lasvegas|拉斯维加斯|美国|a|LAS|Las Vegas,US|
chicago|芝加哥|美国|a|ORD|Chicago,US|
boston|波士顿|美国|a|BOS|Boston,US|
washington|华盛顿|美国|a|IAD|38.9,-77.04,America/New_York|
philadelphia|费城|美国|a|PHL|Philadelphia,US|
houston|休斯敦|美国|a|IAH|Houston,US|
dallas|达拉斯|美国|a|DFW|Dallas,US|
austin|奥斯汀|美国|a|AUS|Austin,US|
atlanta|亚特兰大|美国|a|ATL|Atlanta,US|
miami|迈阿密|美国|a|MIA|Miami,US|s
orlando|奥兰多|美国|a|MCO|Orlando,US|
honolulu|夏威夷|美国檀香山|a|HNL|Honolulu,US|s
vancouver|温哥华|加拿大|a|YVR|Vancouver,CA|
toronto|多伦多|加拿大|a|YYZ|Toronto,CA|
montreal|蒙特利尔|加拿大|a|YUL|Montréal,CA|
mexicocity|墨西哥城|墨西哥|a|MEX|Mexico City,MX|
cancun|坎昆|墨西哥|a|CUN|21.16,-86.85,America/Cancun|s
havana|哈瓦那|古巴|a|HAV|Havana,CU|
saopaulo|圣保罗|巴西|n|GRU|Sao Paulo,BR|
riodejaneiro|里约热内卢|巴西|n|GIG|Rio de Janeiro,BR|s
buenosaires|布宜诺斯艾利斯|阿根廷|i|EZE|Buenos Aires,AR|
santiago|圣地亚哥|智利|f|SCL|Santiago,CL|
lima|利马|秘鲁|a|LIM|Lima,PE|
sydney|悉尼|澳大利亚|i|SYD|Sydney,AU|
melbourne|墨尔本|澳大利亚|i|MEL|Melbourne,AU|
brisbane|布里斯班|澳大利亚|i|BNE|Brisbane,AU|
goldcoast|黄金海岸|澳大利亚|i|OOL|-28,153.43,Australia/Brisbane|s
cairns|凯恩斯|澳大利亚|i|CNS|Cairns,AU|s
perth|珀斯|澳大利亚|i|PER|Perth,AU|
adelaide|阿德莱德|澳大利亚|i|ADL|Adelaide,AU|
auckland|奥克兰|新西兰|i|AKL|Auckland,NZ|
queenstown|皇后镇|新西兰|i|ZQN|-45.03,168.66,Pacific/Auckland|
christchurch|基督城|新西兰|i|CHC|Christchurch,NZ|
nadi|斐济|斐济楠迪|i|NAN|-17.8,177.42,Pacific/Fiji|s
saipan|塞班岛|美国北马里亚纳|a|SPN|15.19,145.75,Pacific/Saipan|s
guam|关岛|美国关岛|a|GUM|13.47,144.75,Pacific/Guam|s'''
cm = J(TZS); X = []
for l in W.split('\n'):
    k, n, c, pg, air, at, fl = l.split('|'); a = at.split(',')
    if len(a) == 3: p, tz = (float(a[0]), float(a[1])), a[2]
    else:
        h = [x for x in cm if x['iso2'] == a[1] and a[0].lower() in (x['city'].lower(), x['city_ascii'].lower())]
        if not h: print('国外没认出来', n, a); continue
        h = max(h, key=lambda x: x['pop'] or 0); p, tz = (h['lat'], h['lng']), h['timezone']
    X.append('|'.join([k, n, '', r1(p[0]) + ',' + r1(p[1]), c, air, str(clim(p, ST, n)), fl, pg, tz, ' '.join(lazy_pinyin(n))]))
S = [s for _, s in sorted(used.values(), key=lambda v: v[0])]
ri = lambda v: str(int(math.floor(v + .5)))
CL = ';'.join('/'.join(','.join(ri(v) for v in s['g'][k]) for k in ('maxTemp', 'minTemp', 'raindays')) for s in S)
open(OUT, 'w', encoding='utf8').write('''/* 更多城市，source/tools/cities.py 生成，不要手改。平常的气温和下雨天数来自世界气象组织的世界天气信息服务网，没有自己站点的用最近一处的。
   CN2 国内：编号|名字|拼音|纬度,经度|省|机场|用哪一处的气候|标记。CW2 国外：编号|名字||纬度,经度|国家|机场|气候|标记|插座|时区|拼音 */
const CLZ="''' + CL + '''",CN2=`''' + '\n'.join(L) + '''`,CW2=`''' + '\n'.join(X) + '''`;
''')
print('国内', len(L), '国外', len(X), '气候', len(S), '处', os.path.getsize(OUT) // 1024, 'KB')
if '--far' in sys.argv: print(json.dumps(FARS, ensure_ascii=False))
