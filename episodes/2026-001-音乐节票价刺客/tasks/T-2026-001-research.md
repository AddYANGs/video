# 任务包：T-2026-001-research（调研员）

> 用法：新开一个对话窗口（同一仓库/工作目录），把「角色提示词」和本文件整段粘贴进去作为第一条消息。
> **不要把会议室的聊天记录带过来。**

## 角色提示词

先读取并遵守：`prompts/roles/researcher.md`

## 任务目标

为《音乐节是怎么从“爱与和平”变成“票价刺客”的？》产出第一版事实台账：

- 输出：`episodes/2026-001-音乐节票价刺客/claims.json`、`episodes/2026-001-音乐节票价刺客/sources/`
- 数量：**12–15 条** claims（宁缺毋滥）
- 必须覆盖四类：
  1. **起源/历史**：1969 伍德斯托克（人数口径、免费入场的经过、Three Days of Peace and Music 的出处）
  2. **商业化/收入结构**：票务、赞助、摊位/餐饮、周边、文旅补贴等，找可引用的行业报道或财报/官方口径
  3. **转折/事故**：1999 伍德斯托克事故（只收事实，措辞严肃；如找不到可靠来源就放进 open_questions，不要硬写）
  4. **2026 现状/票价**：场次“减少约四成”（注意是单一受访者口径，标 low 并找第二来源）、具体票价案例（如泡泡岛、超级草莓等，记清票档与日期）、VIP/分区等

## 输入文件

- `episodes/2026-001-音乐节票价刺客/brief.json`（尤其 `topic.must_answer`、`risks`、`research_leads`）
- `prompts/roles/researcher.md`

## 已知线索（先核实，不要照抄）

- https://www.thepaper.cn/newsDetail_forward_32870495 （Tech星球/澎湃，2026-04-02；“场次减少约四成”、票价对比，单一受访者口径）
- https://m.cbndata.com/information/295156 （CBNData，2026-04-01；泡泡岛票档）
- https://m.pedaily.cn/news/562308 （投资界；东莞超级草莓票档）
- https://www.cbc.ca/radio/q/blog/woodstock-at-50-fascinating-facts-about-the-weekend-that-defined-a-generation-1.5245497 （CBC；伍德斯托克人数/放弃收票）
- http://news.bbc.co.uk/1/hi/entertainment/402367.stm （BBC；人数/放弃售票）
- https://about.usps.com/newsroom/national-releases/2019/0808-woodstock-rocks-on-forever.pdf （USPS；“Three Days of Peace and Music”）

## 快照要求

- 每个来源在 `sources/` 存一份可读文本/网页存档（例如用抓取工具保存正文或 HTML，命名如 `woodstock_cbc.md`），并在 claim 的 `snapshot_path` 里指向它；
- 快照里保留原文引文所在段落，标注访问日期。

## 约束

- 只写 `claims.json`、`sources/`、`tasks/T-2026-001-research.result.md`；不要改 `brief.json`；
- 不写旁白/脚本，不做价值判断；
- 不调用付费 API、不安装任何软件、不发布；
- **预算上限：搜索 + 抓取工具调用合计最多 15 次**（不是聊天轮数）。到 15 次必须停下来，把已完成的写进文件并交回执，未完成项列进 `open_questions`；找不到就诚实标 low，不要硬编。

## 完成标准

- `claims.json` 字段齐全、可被 `python3 -m json.tool` 解析；
- 每条 claim 有真实可打开的 URL 和原文引文；
- 至少 12 条，覆盖上面四类；
- 单一信源/口径冲突项在回执中单独列出，等我人工核验（人工闸门 2）。

## 结束后

按 `prompts/roles/researcher.md` 的回执格式写入
`episodes/2026-001-音乐节票价刺客/tasks/T-2026-001-research.result.md`，并在回复里给摘要。

