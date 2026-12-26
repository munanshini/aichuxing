"""读写 source/js/00-data.js 第一行的三份数据：POS 物品在箱子里的位置，SZ 物品图的大小，MAPS 地图"""
import json, os
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(SRC)
F = os.path.join(SRC, 'js', '00-data.js')

def load():
    line, rest = open(F, encoding='utf8').read().split('\n', 1)
    d, dec = {}, json.JSONDecoder()
    for k in ('POS', 'SZ', 'MAPS'):
        d[k] = dec.raw_decode(line, line.index(k + '=') + len(k) + 1)[0]
    return d, rest

def save(d, rest):
    j = lambda v, a: json.dumps(v, ensure_ascii=a, separators=(',', ':'))
    open(F, 'w', encoding='utf8').write(f"const POS={j(d['POS'], True)},SZ={j(d['SZ'], True)},MAPS={j(d['MAPS'], False)};\n" + rest)
