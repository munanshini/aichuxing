"""标题字体只带了页面上用到的字。加了新标题、新城市，先查缺不缺字，缺了再重做。
缺的字如果只出现在一闪而过的小提示里，可以不管，那里用的是系统字体。

    pip install fonttools brotli
    python3 source/tools/fonts.py --check     # 只查，不改
    python3 source/tools/fonts.py             # 重做 title.woff2，会自动下载 18 MB 的思源黑体

思源黑体（Noto Sans SC）和 Barlow 都是 SIL OFL 1.1 授权。
"""
import os, re, sys, urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
import _data
URL = 'https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf'
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache', 'NotoSansSC.ttf'); OUT = _data.ROOT + '/title.woff2'

def used():
    J = _data.SRC + '/js/'; rd = lambda f: open(f, encoding='utf8').read()
    s = rd(_data.SRC + '/body.html') + ''.join(rd(J + f) for f in sorted(os.listdir(J)) if f.endswith('.js') and f != '00-data.js') + ''.join(re.findall(r"n:'([^']+)',en:", rd(J + '00-data.js')))
    s = re.sub(r'(?m)^\s*//.*$', '', re.sub(r'/\*.*?\*/', '', s, flags=re.S))   # 注释里的字不算
    return set(re.sub(r'[^\u3000-\u9fff\uff00-\uffef]', '', s)) | set(map(chr, range(32, 127))) | set('°')

if __name__ == '__main__':
    ch = used(); miss = sorted(c for c in ch if ord(c) not in TTFont(OUT).getBestCmap()); print('缺', len(miss), '个字', ''.join(miss))
    if '--check' in sys.argv: sys.exit()
    if not os.path.exists(CACHE): os.makedirs(os.path.dirname(CACHE), exist_ok=True); urllib.request.urlretrieve(URL, CACHE)
    t = instancer.instantiateVariableFont(TTFont(CACHE), {'wght': 800}); o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'palt']; o.hinting = False; o.name_IDs = [0, 1, 2, 13, 14]
    s = subset.Subsetter(o); s.populate(text=''.join(sorted(ch))); s.subset(t); t.flavor = 'woff2'; t.save(OUT); print('title.woff2', os.path.getsize(OUT) // 1024, 'KB', len(ch), '字')
