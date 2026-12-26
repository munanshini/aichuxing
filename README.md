# 爱出行

出门前，该带的都带上。给经常出差、旅行的人用的行前准备小工具，按手机设计。

在线使用：https://munanshini.github.io/aichuxing/

同一版也放在个人网站：https://zhangnanai.com/words/vibe-coding/aichuxing-next/

## 能做什么

- **建一趟**：选城市、日期、出差还是旅行、几点出发，清单按目的地的天气和天数自动配好。覆盖 15 座城市。
- **装箱**：东西一样一样送过来，装好一样，飞机亮一扇窗。必带的和推荐的分开，清单能加、能删、能改。
- **两地时间**：最上面一直写着两边几点、差几小时，按出行那天的夏令时算。
- **到点提醒**：先算几点得出门，再往前推。四条提醒能写进手机日历，关掉网页也会响。
- **出门安检和返程四看**：必带的少一样就拦下来；退房前只看四个地方。
- **顺便逛逛**：每座城市 3 到 4 处，配实景照片和地图，还能把当地文字放大给司机看。
- **发给对方**：一条链接，对方点开就是这一趟。

## 还没做完的

- 登录只走流程，没有真的账号。
- 天气按往年同期估，没接实时预报；天气突变提醒加伞，只有示例行程里有。
- 断网以后不能重新打开。
- 发给对方的链接只带行程和预设清单，自己改过的和小纸条带不过去。
- 「没用上的下次不带」还没有真的记住，目的地贴纸还没做。

## 文件怎么放

| 位置 | 是什么 |
|---|---|
| `index.html` 和旁边的图片、字体 | 做好的网页，GitHub Pages 直接用这些 |
| `source/js`、`source/style.css`、`source/body.html` | 源码，按文件名前面的数字先后拼在一起 |
| `source/build.py` | 把源码拼成 `index.html`；网址和标题也在这里改 |
| `source/tests` | 自动检查 |
| `source/tools`、`source/art` | 画物品、裁照片、做地图、补字体的小工具，加城市和物品时用 |
| `source/照片出处.md` | 每张照片的 Unsplash 编号 |
| `交接说明.md` | 接着做之前先看这个：还差哪几处、怎么改、怎么上线 |

不要直接改 `index.html`，改完源码运行一次：

```sh
python3 source/build.py
```

要把同一版也放进个人网站，后面加上那个仓库的位置：`python3 source/build.py --website ../my-personal-website`

## 在自己电脑上打开

```sh
python3 -m http.server 8000
```

然后打开 http://127.0.0.1:8000/ 。网址后面加 `?d=2026-12-26`，会固定在那一天，方便演示。

跑检查：

```sh
pip install playwright icalendar && playwright install chromium
python3 source/tests/play.py      # 玩法：装箱、清单、安检、逛逛、登录
python3 source/tests/clock.py     # 真实日期和时钟
python3 source/tests/share.py     # 行程链接和日历提醒
python3 source/tests/network.py   # 网不好时照片会不会自己补上
```

这些检查都是在电脑上模拟手机做的，还没在真手机和真微信里测过。

## 发布

推送到 `main` 后，GitHub Pages 会自动更新在线页面。

## 版本

| 版本 | 日期 | 改动 |
|---|---|---|
| 1.6 | 2026-12-25 | 重心从看天气、穿着转到「带没带」和「到点叫你」。整页重做：首页、底部菜单、装箱、安检、提醒、逛逛、登录流程 |
| 1.3.1 | 2026-12-24 | 天气、穿着、当地礼仪、出发时间和行李清单。想看这一版，打开提交 `9462280` |

## 来源

照片来自 [Unsplash](https://unsplash.com/license)，地图用 [OpenStreetMap](https://www.openstreetmap.org/copyright) 贡献者的数据重画，字体是 Noto Sans SC 和 Barlow（SIL OFL 1.1）。

入境和礼仪信息核对于 2026 年 12 月，只供行前参考，出发前以官方为准。行程和清单只存在用户自己的浏览器里。
