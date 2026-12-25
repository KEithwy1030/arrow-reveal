# 《Arrow Reveal（箭头揭图）》游戏日志

## 规格要点（2026-12-25，源 SPEC.md）
- 一句话：点折线箭头按方向滑出解缠，清空区域逐步揭开底图，集齐图鉴。
- 棋盘网格折线箭长 2–6 格；被挡扣 1 心，3 心失败；续命走分享/广告真闭环，无假按钮。
- 程序生成 120 关 + 每日关，逆向生成保证可解 + 求解器验证；难度=箭数/交错/特殊箭比例。
- 特殊箭：双向（任一端可出）、锁链（钥匙箭先清解锁）、彩虹（任意方向一次）。
- 揭图收集：36 图 / 6 册（动物/名画风/城市/海洋/森林/星空），Canvas 程序绘制统一风格。
- 首局 60 秒：第 1 关 8 箭揭小猫、手指教学零文字；第 2 关引入锁链；第 3 关 16 箭大图+连锁。
- 双语：默认中文试玩，?lang=zh/en，URL>存档>浏览器；CrazyGames 版构建注入强制英文。
- 埋点 Supabase lab-logs site='arrow-reveal'，内部测试事件 internal 标记排除。
- 判生死（SPEC）：满 500 局平均局 <3 分钟或 D1<10% 砍。

## 实现（2026-12-25）
- 原生 JS+Canvas 单文件 index.html（约 90KB，无外部依赖），竖屏优先兼桌面；DOM 做 HUD/弹窗，Canvas 做棋盘/底图/粒子。
- 生成器：逆向插入（新箭必须能穿过已放箭滑出，逆序即解序，构造保证可解），候选按「挡住已有箭数+弯折+铺满程度」打分制造交错；多重试取最满盘面。锁链配对保证钥匙在解序中先于锁箭，任意清箭顺序不会死局（单调性）。
- 求解器贪心完备（清箭只解除阻挡/解锁）；solver-test.mjs 从 index.html 抽 CORE 段在 Node 跑。
- 揭图：底图在棋盘下，未揭格盖深蓝瓷砖；箭清掉其格揭开+扫光，空格按进度比例揭，通关全图+彩带+星星逐颗+结算晚 1.5 秒。
- 36 图全部 Canvas 程序绘制（渐变+形状+种子变化），每张中英名字；图鉴册未解锁为剪影+？。
- 连击倍率 ×1–×5、音调随连击爬坡（WebAudio 合成、随机变调）、粒子分级、连锁全屏扫光、分数飘字、震动可关。
- 道具提示 15/撤销 10（限 3 次）/炸弹 30 金币；闲置 5 秒自动微亮一步；通关赚币、失败发币减半、星级 3 星（失误/用时）、连签每日奖励（20→150 递增）。
- 续命/双倍/赚币：Web Share 成功或模拟广告 3 秒倒计时后发奖，取消分享不发；金币分享奖励每日限 5 次防刷。
- 存档 localStorage（进度/星级/图鉴/金币/连签/设置/语言），坏存档兜底回新档。
- 埋点事件：test_ping/session_start/level_start/level_complete/level_fail/mistake/prop_use/revive/share/ad_offer/ad_complete/album_open/album_progress/streak_claim/lang_switch；队列持久化+退避重试，file/localhost/?test=1 标 internal。
- 暴露 window.gameState()（含每支箭 cells/dir/type/locked/exitDir、removableIds、cellPx）供真点测试定位。

## 验证（2026-12-25）
- 求解器：120 关 + 90 天每日关 100% 可解（node solver-test.mjs ALL PASS）；平均 18.7 箭/关；单关生成平均 67ms、最差 218ms。
- Playwright 真点（verify.py，桌面 1100×900 + 手机 390×844 触摸）：全按钮全弹窗逐个真点核数值（提示/撤销/炸弹扣币、锁箭不扣心、失败弹窗、广告续命+1 心、广告双倍金币、设置开关、中英切换、Esc/点遮罩关、选关 120 格与锁关、图鉴 36 格与大图、每日关、连签领取、存档刷新保留、坏存档兜底、?lang=en）；第 1 关桌面真点 8 步清完、手机触摸 8 步清完。
- 埋点：test_ping POST 201 并经 Supabase 连接器读回行（site='arrow-reveal'，internal=true）。沙箱浏览器直连 Supabase 被隧道拦截，队列会留队补发；真机网络不受影响。
- 封面 covers/ 三尺寸（1920×1080 / 800×1200 / 512×512）由真实游戏截图合成（make-covers.py）。
- CrazyGames 单文件版 crazygames-single/index.html 强制默认英文；submit-crazygames.md 英文文案齐。

## 已知短板
- 底图为程序绘制插画，精细度不及生图批量产图；36 张风格统一但个别图（如名画风）偏抽象。
- 广告为模拟倒计时占位，上 CrazyGames 需接 SDK 激励视频替换 showAd()。
- 后期关棋盘 10×14 格，手机格约 36px，靠点按吸附最近箭段补偿；真机手感待老k试玩确认。
- 无真人社交/排行榜（留存靠每日+图鉴+连签）；平均局时长与 D1 待真实流量判生死。
- 分享奖励在无 Web Share 的桌面浏览器走剪贴板复制发奖（每日限次），非系统分享面板确认。
- 部署：GitHub Pages https://keithwy1030.github.io/arrow-reveal/（仓库 KEithwy1030/arrow-reveal，main 源码 / gh-pages 单文件），线上 index.html 与本地逐字节一致（md5 083b87b87a3517d238092fa083012131）。沙箱 Chromium 外网隧道不通，线上全清单无法在沙箱直跑；以逐字节一致+本地最终版 47/47 真点为验收证据。
