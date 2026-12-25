# SKY Power

个人成长工具：语言、认知、资讯、锻炼四个模块，加每日习惯清单（网页版，可添加到手机主屏幕）。

- `site/`：网页成品。服务器每 5 分钟同步一次这个目录
- `src/page.html`：页面、语言场景、思维工具、锻炼动作
- `src/page.html` 里的 `HF`：高频词汇和句子，新词优先加到这里
- `src/news.json`、`cases.json`、`masters.json`、`books.json`、`explore.json`、`stories.json`、`deep.json`：资讯、案例、大牛、书籍、探索
- 只改 JSON：在 `src/` 下改完，复制到 `site/` 同名文件即可
- 改页面或语言场景：在 `src/` 下依次运行 `node jobs.js`、`python3 gen.py 0 1`、`python3 build.py`

## 内容规则

- 只写能查到来源的事实，每条附来源网址。单一来源标“单一来源，待核实”
- 用自己的话转述，不照抄原文。有版权的书不放全文
- 事实和分析分开写。大牛观点必须附反面意见。不给买卖建议，不承诺收益
- 新内容加在数组最前面，不改旧条目的 `id`。资讯保留最近 14 期
- 探索·前沿（explore.json 的 items）：kind 只用 推文 / 重磅 / 研究 / 项目，field 只用 AI / 具身智能 / 医疗 / 能源 / 通信 / 科学 / 加密，加密不超过两成。推文只写转述，必须有原帖或可靠报道；doubt 写明利益关系和未证实之处；涉及 Anthropic 时说明 Claude 是它的产品
- 战例与人物（stories.json）：照现有条目的结构写。史料有出入必须写进 doubt / shadow，人物不能只写优点；战例必须配 map（360×280 的图元，A 为主角方、B 为对手），画完要截图检查重叠
- 分工：资讯管宏观、加密、监管和大公司动态；探索·前沿管医疗、能源、具身智能、通信、科学、AI 技术和项目，不放加密。同一件事只出现在一处
- 深度分析（deep.json）：先给结论，再给数据、推理、反方、三种可能和信号；数字必须有来源，判断要标明是判断
- 仓库公开：不放密码、客户资料、业务数据、个人持仓或健康信息

语音由 Kokoro 模型合成。

## Sunny Power（同事版英语）

- 网址：主站后面加 `/sunny/`。页面 `src/friend.html`，词句 `src/friend.json`（w 工作词汇、s 工作句子、l 生活口语），图标 `src/friend-icon.svg`。
- 加词句：改 `friend.json`，同时把英文加进 `src/jobs-friend.json`（[文本, 声音, false]），再跑 `gen.py` 和 `build.py`。
- 语音和主站共用 `site/a/`。不放平台名称、客户资料和内部数据。
- 每日自动更新只管 SKY Power，不改这里。

## 2026-12-26 栏目调整

- 资讯：最上方“主要行情”（币安和腾讯财经公开接口，页面实时取，不用维护），下面是“今日要闻”（news.json 每期的 `top`，手机语音播报），再下面是“资讯速递”（每期 items）和“精选”（deep.json 中 zone 为 news 的文章）。只放金融、宏观、加密和交易所行业。
- 探索：AI、医疗、能源、具身智能、通信、科学。“深度”是 deep.json 中 zone 为 exp 的文章；“人物”是 stories.json 的 lives。
- 认知：书籍、案例、战例（stories.json 的 battles）、历史、大牛、工具。
- 历史：世界地图 + 专题。专题在 history.json；地名和导读在 places.json（`p` 是地名，`g` 是导读：名称 → [一句话, 正文]）。底图 `site/map/` 和国界、地名来自 Natural Earth（公有领域）；其余章节由页面实时读取中文维基百科（CC BY-SA 4.0）。地图库 Leaflet 1.9.4（BSD-2）。
- `top` 的写法：date（12 月 26 日）、min（分钟）、title、items（4 到 6 条 [标题, 播报稿]）。播报稿是给耳朵听的：短句，百分比和大数写成中文读法，不放网址、括号和符号。
- 要闻音频：写好 `top` 后运行 `python3 src/brief.py <模型目录>`，生成 `site/b/*.mp3` 并把 audio、t、min 写回 news.json（依赖和模型下载地址见脚本开头）。改了 top 的文字必须重新生成。页面在没有 audio 时才用手机自带语音，iPhone 上可能没声音。
- 加样式时先搜一遍类名，避免和已有的重名。
