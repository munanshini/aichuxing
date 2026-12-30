/* ===== 目的地贴纸：全部备齐，拿到那座城市的一张，贴在合上的箱子上 ===== */
const TX='font-family="AX Num,DIN Alternate,sans-serif" font-weight="600" text-anchor="middle"',ED='stroke="#fff" stroke-width="4.500" stroke-linejoin="round"',code3=k=>CITIES[k].air.slice(0,3),cd=(k,y,f,z=17)=>`<text y="${y}" font-size="${z}" fill="${f}" ${TX}>${code3(k)}</text>`;
const STK={
 barcelona:'<circle r="37" fill="#FFD24A" '+ED+'/><path d="M-15 9V-8l3.500-12 3.500 12V9zM-4 9v-23l4-13 4 13V9zM8 9V-8l3.500-12L15-8V9z" fill="#8A3B12"/>'+cd('barcelona',26,'#8A3B12'),
 tokyo:'<rect x="-37" y="-29" width="74" height="58" rx="10" fill="#fff" stroke="#E7ECF5" stroke-width="2"/><circle cy="-7" r="15" fill="#E0322F"/>'+cd('tokyo',23,'#1B2A44',16),
 harbin:'<path d="M0-41 36-20.500V20.500L0 41-36 20.500V-20.500z" fill="#CFF3FF" '+ED+'/><path d="M0-25V9M-14.700-16.500 14.700.500M14.700-16.500-14.700.500M-5-21 0-17l5-4M-5 5 0 1l5 4" stroke="#0065F5" stroke-width="3" fill="none" stroke-linecap="round"/>'+cd('harbin',28,'#0047B0',14),
 dubai:'<rect x="-34" y="-42" width="68" height="84" rx="12" fill="#FF8A3C" '+ED+'/><circle cx="15" cy="-23" r="8" fill="#FFE27A"/><path d="M-27 16h54v6h-54zM-3.500 17V-15l3.500-20 3.500 20v32zM-10 17V-4h6V17zM5 17V-8h6V17zM-21 17V3h8v14zM15 17V6h7v11z" fill="#7A2C06"/>'+cd('dubai',37,'#7A2C06',16),
 singapore:'<path d="M-24-34h48a12 12 0 0 1 12 12v44a12 12 0 0 1-12 12h-48a12 12 0 0 1-12-12v-44a12 12 0 0 1 12-12z" fill="#E94B5A" '+ED+'/><path d="M-25-19q25-9 50 0l-2 5h-46zM-20-12h8l-2 22h-8zM-4-12h8v22h-8zM12-12h8l2 22h-8z" fill="#fff"/>'+cd('singapore',28,'#fff',16),
 bangkok:'<path d="M0-42 38 26a8 8 0 0 1-7 9h-62a8 8 0 0 1-7-9z" fill="#7B3FB5" '+ED+'/><path d="M0-30l3 12 5 9 4 9 5 11h-34l5-11 4-9 5-9z" fill="#FFD24A"/>'+cd('bangkok',29,'#fff',15),
 seoul:'<circle r="37" fill="#2E8F79" '+ED+'/><path d="M-28-8q8-3 11-12h34q3 9 11 12v4h-56zM-20-2h40v13h-40z" fill="#F4FFF9"/><path d="M-5 11V4a5 5 0 0 1 10 0v7z" fill="#2E8F79"/>'+cd('seoul',27,'#fff',15),
 london:'<rect x="-32" y="-40" width="64" height="80" rx="10" fill="#1E3F8F" '+ED+'/><path d="M-9 18V-16h18v34zM-11-16 0-34l11 18z" fill="#FFD98A"/><circle cy="-6" r="6.500" fill="#fff"/><path d="M0-10v4h3.500" stroke="#1E3F8F" stroke-width="1.800" fill="none"/>'+cd('london',34,'#fff',15),
 paris:'<ellipse rx="33" ry="41" fill="#F7B9C4" '+ED+'/><path d="M0-35l3 22 6 16 7 13h-9q-7-11-14 0h-9l7-13 6-16z" fill="#4A2A5E"/><path d="M-9-4h18v3.500h-18z" fill="#4A2A5E"/>'+cd('paris',32,'#4A2A5E',15),
 newyork:'<path d="M-36-30h72v46q0 16-36 24-36-8-36-24z" fill="#13294F" '+ED+'/><path d="M-28 12V-6h9v18zM-17 12v-26h9v26zM-5 12v-28l5-10 5 10v28zM8 12v-21h9v21zM19 12V0h9v12z" fill="#FFCF5C"/>'+cd('newyork',29,'#fff',16),
 hongkong:'<circle r="37" fill="#D8332E" '+ED+'/><path d="M-4-29q18 6 20 28H-4zM-8-22v21h-13q3-14 13-21zM-25 4h50l-7 9h-36z" fill="#fff"/>'+cd('hongkong',29,'#fff',15),
 beijing:'<path d="M-34-34h68v68h-68z" fill="#C52A22" '+ED+'/><path d="M0-30l13 9h-26zM-17-17h34l4 6h-42zM-22-6h44l5 6h-54zM-16 1h32v9h-32z" fill="#FFD24A"/>'+cd('beijing',27,'#FFE9A8',15),
 shanghai:'<rect x="-31" y="-41" width="62" height="82" rx="31" fill="#5B4BD6" '+ED+'/><path d="M-1.500-35h3v14h-3z" fill="#FFD6EC"/><circle cy="-18" r="5" fill="#FF8FC2"/><path d="M-1.500-13h3V2h-3z" fill="#FFD6EC"/><circle cy="4" r="8" fill="#FF8FC2"/><path d="M-3 11h6l5 8H-8z" fill="#FFD6EC"/>'+cd('shanghai',33,'#fff',14),
 chengdu:'<circle r="37" fill="#8FD17A" '+ED+'/><circle cx="-14" cy="-22" r="7" fill="#1B2A44"/><circle cx="14" cy="-22" r="7" fill="#1B2A44"/><circle cy="-8" r="18" fill="#fff"/><ellipse cx="-7" cy="-9" rx="4.500" ry="6" fill="#1B2A44" transform="rotate(24 -7 -9)"/><ellipse cx="7" cy="-9" rx="4.500" ry="6" fill="#1B2A44" transform="rotate(-24 7 -9)"/><circle cx="-6" cy="-10" r="1.500" fill="#fff"/><circle cx="6" cy="-10" r="1.500" fill="#fff"/><ellipse cy="-1" rx="3" ry="2" fill="#1B2A44"/>'+cd('chengdu',28,'#17401B',15),
 sanya:'<ellipse rx="40" ry="32" fill="#19B5C9" '+ED+'/><path d="M-27 9q27-9 54 0-10 7-27 7T-27 9z" fill="#FFE2A0"/><path d="M-2 7q4-14 1-25l4-1q4 14 0 26z" fill="#8A5524"/><path d="M1-18q-14-8-20 4 12-6 20-4zM1-18q14-8 20 4-12-6-20-4zM1-18q-5-10-15-7 9 1 15 7zM1-18q5-10 15-7-9 1-15 7z" fill="#0C6B3C"/>'+cd('sanya',27,'#fff',14)};
/* 更多城市没有专门画的：按编号挑一个形状和颜色，写上城市名 */
const SKC=[['#0B7FD9','#fff','#BFE7FF'],['#E8643C','#fff','#FFE0C7'],['#1C8C6C','#fff','#C9F3DF'],['#7B4BC4','#fff','#E6D6FF'],['#D43F5E','#fff','#FFD7DF'],['#1B3A7A','#FFD24A','#BFD4FF']],SKF=['<circle r="38"','<rect x="-39" y="-31" width="78" height="62" rx="15"','<path d="M0-41 37-20.500V20.500L0 41-37 20.500V-20.500z"','<ellipse rx="42" ry="33"'],
 stkG=k=>{if(STK[k])return STK[k];const c=CITIES[k];if(!c)return'';const h=hsh(k),[a,b,d]=SKC[h%6],n=[...c.n].slice(0,6),z=[0,30,28,22,18,14.5,12.5][n.length],e=c.air.slice(0,3)||c.en.toUpperCase().slice(0,10);return`${SKF[(h/6|0)%4]} fill="${a}" ${ED}/><path d="M-13-19H13" stroke="${d}" stroke-width="2.600" stroke-linecap="round"/><text y="${7+(z>20?2:0)}" font-size="${z}" fill="${b}" font-family="PingFang SC,Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-weight="800" text-anchor="middle">${esc(n.join(''))}</text>${e?`<text y="24" font-size="${e.length>7?8.5:e.length>3?10:13}" fill="${d}" ${TX}>${esc(e)}</text>`:''}`};
const stkSvg=k=>`<svg viewBox="-46 -46 92 92" aria-hidden="true">${stkG(k)}</svg>`;
/* 合上的箱子贴哪几张：这一趟刚拿到的排第一，其余按新旧，最多五张 */
const STP=[[232,330,-7,.92],[66,292,-10,1],[284,264,8,.88],[150,336,7,.84],[62,206,6,.8]];
const got=()=>Object.keys(U.st).filter(k=>STK[k]||isLite(k)).sort((a,b)=>U.st[a]<U.st[b]?1:-1),stuck=()=>{const c=TR.to,L=got(),me=L.includes(c)||TR.id=='demo'&&S.pass;return[me&&c,...L.filter(k=>k!=c)].filter(Boolean).slice(0,5).map((k,i)=>{const[x,y,r,s]=STP[i];return`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})">${stkG(k)}</g>`}).join('')};
/* 起飞看完，发贴纸。示例行程只给看看，不收进「我的」 */
function gain(e){const k=TR.to,demo=TR.id=='demo',had=has(U.st,k);if(!demo&&!had){U.st[k]=NOW0;lg('stk',TR);save()}if(!e)return;e.innerHTML=`${stkSvg(k)}<span>${demo?`${CT().n}的贴纸，自己的行程备齐了才收得到`:had?`${esc(CT().n)}的贴纸已经在箱子上了`:`拿到${esc(CT().n)}的贴纸，贴在箱子上了`}</span>`}
function stkS(){const L=got();ov(`<h2>我的贴纸</h2>${XB}${L.length?`<p>${L.length} 张，${L.length>5?'最近的 5 张':'都'}贴在合上的箱子上。</p><ul class="skl">${L.map(k=>`<li>${stkSvg(k)}<b>${esc(CITIES[k].n)}</b><small>${md(U.st[k])}</small></li>`).join('')}</ul>`:'<p style="margin:10px 0 16px">一趟的东西全部备齐，就拿到那座城市的一张，贴在合上的箱子上。</p>'}<button class="wide" data-act="close">好</button>`,'sheet',{label:'我的贴纸'})}
/* ===== 隐私政策和用户协议 ===== */
const DOC={隐私政策:`<div class="dcs"><p>2026 年 12 月 30 日起生效。</p>
<h3>数据存在哪</h3><p>行程、清单、小纸条、标过的酒店、常去的城市、住在哪座城市、自己写的城市和去处、自己定的目的、常带的东西、出门要做的、习惯和贴纸，还有走完的行程、名字、介绍、头像和封面，只存在你这台手机的浏览器里。我们没有后台，看不到，也没有上传。</p>
<h3>操作记录</h3><p>「我的」里的记录，写的是你在这里做过什么：建了、改了、取消了哪趟，装好几样，改了哪项习惯。只存在这台手机上，最多 200 条，不上传，也不拿来分析你。随时能清空，也能在设置里关掉。</p>
<h3>什么时候会联网</h3><p>取天气：先读 zhangnanai.com 上存好的三份，一份是 ${ORDER.length} 座有地图和去处的城市，一份是附近的去处和 ${NWK.length-Object.keys(NPL).length} 座居住城市，还有一份是另外 ${LITE.length} 座城市，用得上才取。每次都整份取，看不出你要去哪、住在哪。前两份读不到时，才直接向天气服务 Open-Meteo 要，发过去的也是整份名单的坐标，它会像普通网站一样看到你的 IP 地址，处理方式见它的<a href="https://open-meteo.com/en/terms" target="_blank" rel="noopener">说明</a>。第三份读不到，就按往年同期估。自己写的城市和去处不会发出去。</p><p>打开网页：网页、图片和天气都放在 GitHub Pages 上，GitHub 会记录访问的 IP 地址，用来保障安全。</p><p>没有统计代码，没有广告，也不读取你的定位和通讯录。只有你自己点「相册」换头像的时候，才会用到你选的那一张，缩小以后存在这台手机上。</p>
<h3>发出去的链接</h3><p>「发给 TA」的链接里写着这趟的行程、清单和小纸条，自己写的去处、自己定的目的也在里面；「搬到另一台手机」的链接里还有去过哪、常带的东西、出门要做的、习惯、名字、标过的酒店和住在哪座城市，没有操作记录和头像照片。内容就在链接本身，不经过我们。发给 TA 的卡片是在你手机上画的，图里的二维码就是这条链接，识别以后能看到清单和小纸条；报平安和「告诉 TA 几点回」的卡片，码里只有行程。谁拿到链接，谁就能打开看，别发到公开的地方。</p>
<h3>语音播报</h3><p>声音是提前录好的短句，跟网页一起下载，在你手机上拼成一段话。清单里有什么、播了什么，都不会传出去。你自己打的名字没有录音，由手机自带的语音念，只用装在手机里的那种，不发到网上。不用麦克风，也不录音。</p>
<h3>加到主屏幕</h3><p>iPhone 上，桌面图标和 Safari 各存各的。所以加的时候，你的行程和清单会写进那个图标的网址里，第一次从图标打开时读出来。一直在你手机上，不经过我们。</p>
<h3>反馈</h3><p>「说说哪里不好用」会打开你自己的邮件，写了什么、带了哪一行设备信息，发之前都看得见。不点发送，什么都不会发出去。</p>
<h3>写进日历的提醒</h3><p>点了才写，写进去以后由手机日历保管。</p>
<h3>登录</h3><p>现在只是体验流程。不会连微信、不会发短信，填的手机号也不会记下来。以后真的接上，会先改这份说明，再请你重新同意。</p>
<h3>怎么删掉</h3><p>在「我的」右上角的设置里点「从头看一遍」，行程、清单、习惯、记录、头像和贴纸就都清空了。走完的某一趟，点进去能单独删掉。存下来的照片和地图，在浏览器设置里清除这个网站的数据就会删掉。</p>
<h3>有问题找谁</h3><p>爱出行是 Jeff Zhang 做的个人项目，联系方式在 <a href="https://zhangnanai.com/contact/" target="_blank" rel="noopener">zhangnanai.com</a>。</p></div>`,
用户协议:`<div class="dcs"><p>2026 年 12 月 30 日起生效。</p>
<h3>这是什么</h3><p>爱出行是一个免费的行前准备小工具，个人项目，不卖东西，也不替你订票订房。</p>
<h3>哪些只供参考</h3><p>天气是预报，或者按往年同期估的。出门时间是按常见情况算的，堵车、转机要自己留余量；票面上的时间以你买的票为准。入境、礼仪和地点信息核对于 2026 年 12 月，出发前以使领馆、航空公司和景点官方为准。没有整理过的城市，签证、入境和当地礼仪要自己查。</p>
<h3>短途和户外</h3><p>路上要多久、几点到山顶、最晚几点往回走，是按平常脚程和日落时间估的，不是导航，也不会定位你在哪。「适合、凑合、别去」只看天气预报，不包括台风、暴雨、雷电、森林火险这些官方预警，也不知道山路和海边的实际情况。下雨、天黑、身体不舒服，就往回走。出门前看当地气象台和景区的通知，告诉一个人你去哪、几点回。</p>
<h3>提醒和播报</h3><p>网页关掉就叫不了你，写进手机日历才会响。重要的航班，请另外再定一个闹钟；山里没信号、手机没电，提醒也可能不响。播报照着清单念，清单里没写的，它不会知道。</p>
<h3>数据自己保管</h3><p>东西只存在这台手机上。清除浏览器数据、换手机或者长时间不打开，都可能丢。iPhone 上加到主屏幕，从图标打开的更稳。换手机前先用「搬到另一台手机」。</p>
<h3>请不要</h3><p>不要用小纸条和链接发送违法或骚扰别人的内容。</p>
<h3>内容来源</h3><p>天气：<a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a>（CC BY 4.0），数值取了整。平常的气温和下雨天数：<a href="https://worldweather.wmo.int/" target="_blank" rel="noopener">世界气象组织世界天气信息服务网</a>和各地气象部门，离站点远的用 Open-Meteo 的历史天气（ERA5，欧盟哥白尼气候变化服务）估的。照片：<a href="https://unsplash.com/license" target="_blank" rel="noopener">Unsplash</a>。地图：用 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> 贡献者的数据重画。字体：思源黑体和 Barlow（SIL OFL 1.1）。播报的声音是电脑合成的，不是真人，模型是 matcha-icefall-zh-en 和 vocos（Apache-2.0）。</p>
<h3>会改吗</h3><p>功能变了，这里会跟着改，并换掉最上面的日期。</p></div>`};
