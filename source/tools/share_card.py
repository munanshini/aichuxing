"""重做分享卡片 share.jpg（1200×630）：用首页同一架飞机和城市照片。

    pip install playwright pillow && playwright install chromium
    python3 -m http.server 8000            # 先在仓库根目录打开网页
    python3 source/tools/share_card.py     # 或者后面写网址
"""
import io, sys
import _data
U = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8000/'
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1200,'height':630},reduced_motion='reduce',locale='zh-CN');g=c.new_page();g.goto(U+'?d=2026-12-26');g.wait_for_timeout(500)
    g.click('.lgb .lk2');g.click('.pk footer .lk2');g.wait_for_timeout(200)
    print(g.evaluate("""()=>{for(const i of all())S.st[i.id]=1;hit();rHome();const pl=document.querySelector('.tc .pl'),r=pl.getBoundingClientRect(),ph=document.querySelector('.tc .ph'),d=document.createElement('div'),st=document.createElement('style');st.textContent='.shx::before,.shx::after{display:none!important}';document.head.append(st);
     d.style.cssText='position:fixed;inset:0;z-index:999;overflow:hidden;background:#0A2A6E';
     d.innerHTML=`<img src="${ph.getAttribute('src')}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 58%"><i style="position:absolute;inset:0;background:linear-gradient(100deg,rgba(4,20,60,.86) 8%,rgba(4,24,74,.5) 46%,rgba(4,24,74,.06) 74%),linear-gradient(0deg,rgba(4,20,60,.72),rgba(4,20,60,0) 46%)"></i>
     <div style="position:absolute;left:72px;top:58px;display:flex;align-items:center;gap:18px;color:#fff;font:800 46px &quot;AX Title&quot;,sans-serif" id="shl"></div>
     <h1 style="position:absolute;left:70px;top:150px;margin:0;color:#fff;font:800 84px/1.22 &quot;AX Title&quot;,sans-serif;letter-spacing:.01em">出门前，<br>该带的都带上</h1>`;
     document.body.append(d);const m=document.querySelector('.hnav svg').cloneNode(true);m.style.cssText='width:62px;height:62px;display:block';document.querySelector('#shl').append(m,'爱出行');
     const w=document.createElement('div'),k=940/r.width;w.style.cssText=`position:absolute;left:196px;top:372px;width:${r.width}px;height:${r.height}px;transform-origin:0 0;transform:scale(${k});filter:drop-shadow(0 6px 10px rgba(0,10,40,.35))`;const q=pl.cloneNode(true);q.style.cssText='position:absolute;inset:0;margin:0;width:100%;height:100%;transform:none';const host=document.createElement('div');host.className='tc shx';host.style.cssText='position:static;all:unset;display:block';host.append(q);w.append(host);d.append(w);return[r.width,r.height,k,getComputedStyle(document.querySelector('.hnav b')).fontFamily]}"""))
    g.wait_for_timeout(500);png=g.screenshot();b.close()
i=Image.open(io.BytesIO(png)).convert('RGB');i.save(_data.ROOT+'/share.jpg',quality=84,optimize=True,progressive=True);print(i.size)
