# 任务包：T-2026-001-storyboard（逐句分镜）

> 前置：第14版脚本与声音已定稿（2026-12-27），用户已确认。写分镜前先把本文件读完，再从 `script.final.md` 开始，不要读旧版 `script.md`。

## 先读这些文件

1. `episodes/2026-001-音乐节票价刺客/script.final.md`（唯一现行脚本，52 句 + 证据映射 + 屏幕标注清单）
2. `episodes/2026-001-音乐节票价刺客/claims.json`（53+ 条事实台账，V9/V10 为试听稿新增）
3. `episodes/2026-001-音乐节票价刺客/audio/final/manifest.json`（定稿音频、时长 3:24.7、音频哈希）
4. `episodes/2026-001-音乐节票价刺客/audio/final/anchor_table.json`、`对照稿.txt`、`word_timestamps.json`、`voice_full.srt`
5. `episodes/2026-001-音乐节票价刺客/brief.json`（选题角度、目标平台/时长、风险）
6. `docs/04-系统架构与工作流.md`、`docs/06-内容与风格系统.md`
7. 外置盘视觉资产：`/Volumes/AddYoung_1T/视频制作/视觉设计/`（角色档案、二十轮试色、`布怕万一-视觉复核.html`）与 `/Volumes/AddYoung_1T/视频制作/素材库/`
8. `schemas/storyboard.schema.json`、`scripts/validate_storyboard.py`、`templates/episode/storyboard.example.json`

## 任务目标

把第14版定稿脚本写成可渲染前的 **逐句分镜契约**，让用户只需评审“每句配什么画面、来源怎么标、素材用什么”。

## 硬约束

- **一句一个锚点**：严格按 `script.final.md` 的 52 句编号（含 `s2.2`、`s4.1`、`s4.2`、`s4.7`、`s9.2`、`s10.2` 等现行编号），一句不漏、不多编；
- **锚点驱动**：分镜写锚点编号与相对动作，不手写秒数；渲染时用 `anchor_table.json` 解析时间；
- **事实不发明**：画面文字/图表数字只能来自 `claims.json`；屏幕来源标注按 `script.final.md` 末尾“屏幕标注清单”逐条落位（尤其 s9.5 的 Tech星球 2026-04-01、单一受访者说法、未经合同证实；s7.1 摊主不点名；1999 事故严肃处理）；
- **组件库优先**：目前 approved 仅有 TitleSmash / QuoteCard / Stamp / EndCard（见 brief），其余组件（Timeline、DataCard、BarChart、FlowDiagram、Comparison、MockTicket、VideoPlate、MapChart 等）先在分镜里标 `gap` 并说明需求，等人工验收后再实现，不自由发明新视觉；
- **素材优先动态影像**：默认优先短片/公有领域/CC/授权 B-roll，静态照片仅兜底；非真实影像标“示意画面，非真实事件”；AI 生成素材须标注；不随意剪现代影视/流媒体片段、不移水印；
- **字体与配色**：只用 OFL 白名单字体（如已试用的思源黑体），延续 `视觉设计/` 已评审的横屏石墨黑/灰白版画/薄荷绿强调方向，具体以视觉复核稿为准；
- **音效先不写死**：分镜里可标“音效位”（转场、数字落定、收尾等），但正式音效等动效锁定后另做。

## 交付物

1. `storyboard.json`（通过 `schemas/storyboard.schema.json` 与 `scripts/validate_storyboard.py` 校验）；
2. `storyboard.review.md`：逐句表（锚点 / 旁白 / 画面与动词 / 组件 / 素材 / 屏幕文字与来源标注 / 转场 / 音效位 / gap）；
3. `component_gaps.md`：缺口组件清单与优先级（哪些必须做、哪些可用现有组件替代）；
4. 关键段落（开场 888 票、伍德斯托克段、摊位段、500 万段、结尾围栏）的静帧或示意说明（如环境未就绪可先文字描述+参考图）。

## 验收

- 先给用户看 `storyboard.review.md` 和分镜草案，确认后再做静帧/动效；不要直接进入渲染或购买/下载未授权素材。
