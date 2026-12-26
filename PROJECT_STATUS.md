# 项目总控台 · PROJECT_STATUS

> 本文件由 `scripts/collect_project_status.py` 自动生成；总控维护，子工位不要直接修改。
> 最近更新时间：2026-12-27T06:08:37+08:00
> 扫描范围：主工作树 `/Users/a1/orca/projects/视频制作` + 子工作树目录 `/Users/a1/orca/workspaces/视频制作`（共 8 个子工作树）
> 已合并 `docs/21-旧主对话要点归档.md` 中仍然有效的内容；过时或与仓库冲突项未覆盖，见风险清单与总控汇报。

## 一、项目目标与当前阶段

- 项目目标：做「差评君 × 回形针」风格的二维动效科普频道：代码做视频（HyperFrames 主 / Remotion 备选）+ GPT-6.3 编导/QA + DeepSeek 工程执行 + Seed TTS 3.0 配音 + 人工三道闸门；稳定周更、95% AI + 5% 人工。
- 首期：2026-001《音乐节票价刺客》（B 站横屏 16:9 主成片 + 竖屏 9:16 二次包装，52 句，总时长 204.717625s）
- 当前项目/期数：2026-001-音乐节票价刺客
- 当前阶段：2026-001-音乐节票价刺客 · 30秒小样：质感样板 v0.1/v0.2 被用户否决，暂停待用户拍板
- 阶段映射说明：最新业务状态 state.stage=lookdev_rejected_waiting_user 属于 30秒小样阶段内的质感样板（look-dev）子步骤，因此 current_stage_id=teaser_30s 且状态 blocked；storyboard_motion 为 review_pending（v6 已交付、人工复审闸门未通过）；asset_visual 为 in_progress（素材路线待用户拍板）。
- 下一步：暂停，等用户发话（用户表示考虑等 GPT 点数恢复再用；不勉强、不擅自生成）。重新开工前先定素材路线：AI 生成锚点风图像素材（或专业插画/建模）+ 2.5D 动效组装，禁止用 SVG 几何图元手画主体；并先读 docs/23 反面教材与 docs/16 v1.5；3D 仍只限用户拍板的 1–2 个关键镜头。
- 审批状态：topic=已通过、script=已通过、audio=已通过、publish=待定、storyboard_motion=暂定通过（待确认）
- 人工闸门：✅ 选题角度与 brief 人工确认（approved）；✅ 事实台账 + 定稿脚本人工确认（锁定后不得修改）（approved）；⏳ 分镜与动效版本人工复审确认（tentatively_approved）；✅ 旁白与混音试听人工确认（第 14 版已通过）（approved）；⏳ 30 秒风格小样人工确认（横屏 16:9 + 竖屏 9:16 包装版）（未记录）；⏳ 缺口组件人工验收后登记 components/catalog.json（未记录）；⏳ 成片发布终审；人工确认并保留 AI 生成内容标识，禁止自动发布（pending）
- 主工作树：分支 `weever`，状态：干净（主工作树 HEAD 以 `git log -1` 为准，避免生成文件自引用）
- 锁定文件校验：通过（manifest v14 / approved_final；script.final、claims、audio/final 等哈希一致）

## 二、当前基线（锁定文件与硬规则）

### 锁定文件与依据
- 定稿脚本：episodes/2026-001-音乐节票价刺客/script.final.md（第 14 版，52 句；旧版 script.md/script.v2.md/script.cut02.md/script.teaser*.md 已取代；SHA256 与 manifest 一致）
- 定稿音频：episodes/2026-001-音乐节票价刺客/audio/final/ 全部锁定（mix.mp3、manifest.json、anchor_table.json、word_timestamps.json、voice_full.srt、对照稿.txt、mix_cues.json；wav 被 .gitignore 排除但在外置盘/本地归档）；manifest v14/approved_final，204.717625s，52 句；结尾做法见 docs/13-混音收尾操作手册.md
- 事实台账：episodes/2026-001-音乐节票价刺客/claims.json（55 条 claims + 13 条 open_questions；SHA256 与 manifest 一致）；sources/ 30 份来源快照
- 视觉锚点：四张视觉锚点：分镜与动效/docs/assets/style-anchors/ 锚点01–04（外置盘 /Volumes/AddYoung_1T/视频制作/视觉设计/风格锚点/ 副本）
### 锁定色板
- 深黑底 #070A09 / #0B0F0D，网格 rgba(170,190,180,.10–.16)
- 灰白线稿 #ECEFEA / #C7CEC8 / #8B938D / #39413C
- 薄荷绿 #A9E7CF ≤8%，每帧最多一处强调，画面与字幕互斥
- 米白 #EDE6D6 8–15%（字幕带/人话/喜剧），黑字 #101310；不加第三彩色
### 主视觉与工具人硬规则
- 主视觉默认=2D 白色等距线稿/排线（锚点 02/03）；灰白泥塑 3D 全片仅 1–2 个关键镜头且位置由用户拍板，未拍板前不做 3D
- 工具人=角色档案 v1 的 2D 手绘平涂+墨线（/Volumes/AddYoung_1T/视频制作/视觉设计/角色档案/齐刘海小孩-v1/，01-正面定稿.png），2D 分层关节 rig；禁止 3D 粘土小人/写实体积
- CRT 只在 s6.2、s7.1、s12.2 使用：窄边框（屏幕占机身宽 ≥82%）+ 右侧极简控制面板，无天线/底座/支架，屏内无文字，机内灰度/细扫描线/轻桶形/反光
- 禁用旧纸纹/牛皮纸/撕纸/墨迹/水印/实体印章（Stamp 停用）
- 主体素材必须来自真实图像/插画/建模资产；禁止用 SVG/CSS 几何图元从零画主体冒充插画；角色动作需有对应分件/姿势素材
### 特殊镜头铁律
- s1.6：从本句起点到下句起点关闭所有文字/Logo/字幕带/标注/频道栏
- s4.6：极简静默，深黑+原句整行一次对焦，无图像、无额外音效、原混音不动
- 1999 事故段：不用现场影像/不做事故重演，只用官方文字摘要+白色线框图标
### 字幕规则
- 米白字幕带黑粗体；同屏只高亮一个薄荷绿关键词
- 字幕文本一律不放标点符号（中英文都去掉；只在字幕显示层过滤，原文/脚本/音频/时间表不改；数字区间写“5到6”等）
- 竖屏 9:16 模板 A 39 句 / B 10 句 / C 3 句，字幕带固定底边 380px@1080×1920（190px@540×960）；s1.6 无字镜头不设字幕带
### 通用禁止
- 不花钱、不擅自调用 GPT 消耗点数、不装环境、不联网下载未授权素材、不发布、不 push
- 不编造事实/来源；时间只用 anchor_table.json + word_timestamps.json，不手写秒数
- 字体只用 OFL 白名单（样板中 mono 仍用本机 Menlo，正式工程需替换）；AI 生成须标注；发布必标“含有AI生成内容”
- 不修改锁定文件；不删除/移动/覆盖子工作树；不把示意图冒充质感样板

## 三、子工位状态表（共 8 个）

| 工位 | 职责 | 最新状态 | 最新 git 提交 | 下一步 | 阻塞 |
|---|---|---|---|---|---|
| 分镜与动效 | 分镜、动效、组件与成片制作 | 质感样板 v0.1/v0.2 被用户否决，暂停待用户拍板；状态待确认（工作区有未提交改动） | 118fa5e · docs: lock subtitle text rule (no punctuation in subtitle band; filter at display layer only)；标签 gp… | 暂停，等用户发话（用户表示考虑等 GPT 点数恢复再用；不勉强、不擅自生成）。重新开工前先定素材路线：AI 生成锚点风图像素材（或专业插画/建模）+ 2.5D 动效组装，禁止用 SVG 几何图元手画主体；并先读 docs/23 反面教材与 docs/16 v1.5；3D 仍只限… | 等待用户拍板 |
| 大纲 | 选题、结构与大纲 | 已有产物、待补回执；状态待确认（工作区有未提交改动；缺少 HANDOFF.md/state.json） | dfabcba · episode 2026-001: lock topic brief | 参考最近任务回执：拍板已闭合，可把本大纲交旁白稿工位：按 s1–s12 写成逐句旁白并挂锚点；旁白稿不得超出本大纲的证据与限定词，需要新细节时先补事实台账。 旁白稿开始前，优先补 D-02、D-19、D-12、D-03；D-06 已接受部分回答，不影响开工，可作为后续增强。 | 未提交改动待确认 |
| 素材搜集 | 素材搜集与许可台账 | 待补充；状态待确认（缺少 HANDOFF.md/state.json） | e395009 · docs: add glossary and require Chinese explanations for terms | 待补充（请该工位更新 HANDOFF.md） | 缺少规范回执 |
| 编剧 | 文案与旁白稿 | 已有产物、待补回执；状态待确认（工作区有未提交改动；缺少 HANDOFF.md/state.json） | dfabcba · episode 2026-001: lock topic brief | 待补充（请该工位更新 HANDOFF.md） | 未提交改动待确认 |
| 视觉设计 | 视觉风格与角色资产 | 待补充；状态待确认（缺少 HANDOFF.md/state.json） | e395009 · docs: add glossary and require Chinese explanations for terms | 待补充（请该工位更新 HANDOFF.md） | 缺少规范回执 |
| 调研-2 | 事实核查与来源台账 | 已有产物、待补回执；状态待确认（工作区有未提交改动；缺少 HANDOFF.md/state.json） | dfabcba · episode 2026-001: lock topic brief | 待补充（请该工位更新 HANDOFF.md） | 未提交改动待确认 |
| 配音制作 | 配音、时间轴与混音 | 待补充；状态待确认（缺少 HANDOFF.md/state.json） | e395009 · docs: add glossary and require Chinese explanations for terms | 待补充（请该工位更新 HANDOFF.md） | 缺少规范回执 |
| 音乐制作 | 配乐与音效 | 已有产物、待补回执；状态待确认（缺少 HANDOFF.md/state.json） | 2de788a · 建立布怕万一频道原创配乐规范并归档第三版参考小样 | 待补充（请该工位更新 HANDOFF.md） | 缺少规范回执 |

## 四、待拍板事项与已确认决策

- 分镜与动效版本人工复审确认（storyboard_motion=tentatively_approved，待用户确认）
- 30 秒风格小样人工确认（横屏 16:9 + 竖屏 9:16 包装版）（style_teaser 未记录）；当前说明：look-dev v0.1 与 v0.2 均被用户否决；项目暂停，等用户发话（考虑等 GPT 点数恢复，不得擅自生成）。方案：docs/15 0:00–0:31 共 8 镜（s1.1/s1.2/s1.3/s1.5/s1.6/s2.1/s2.2/s2.4）；开工前需用户确认素材路线、画面方向，并指定全片 1–2 个 3D 灰白泥塑关键镜头位置（或不指定=全片 2D 线稿）。
- 缺口组件人工验收后登记 components/catalog.json（components 未记录）
- 成片发布终审；人工确认并保留 AI 生成内容标识，禁止自动发布（publish=pending）
- 最新工位状态：2026-001 质感样板 v0.1/v0.2 被用户否决，暂停待用户拍板；需用户拍板后才能继续（下一步见下）
- 素材路线：AI 生成锚点风图像素材 + 2.5D 动效 / 专业插画 / 建模（用户暂停中，考虑等 GPT 点数恢复）
- 全片 1–2 个 3D 灰白泥塑关键镜头放哪几句（未指定前不做 3D）
- 分镜 v6 复审：按 2D 白色等距线稿新规则复核
- 30 秒小样的具体范围/素材，以及是否用 GPT 协助

### 已由用户拍板（记录，不再待定）
- 2026-12-27 · Q-013 艺人出场费“500万元以上”口径：按默认保留：第 14 版原句、audio/final 与屏幕标注方式均不变（Tech星球 2026-04-01 · 受访主办方内部人士说法 · 未经合同证实；不口播来源、不点名、不放肖像）。（跟进：总控仅记录，不改任何业务文件；成片/QA 阶段由分镜与动效核对标注仍在）
- 2026-12-27 · Q-014 伍德斯托克海报中国大陆版权：保留海报 Woodstock_poster_grid.jpg 与 Arnold Skolnick / Wikimedia Commons 署名；不重做 s2.4/s2.5；发布前仍须按 Q-014 复核中国大陆版权（必要时用户提供法务意见）后再进入发布终审。（跟进：发布前由总控派给调研-2/素材搜集核对版权与署名，分镜与动效 QA 复核画面署名；用户发布终审）
- 2026-12-27 · mono 字体 OFL 合规：按默认：正式工程用 OFL 白名单等宽字体（默认 IBM Plex Mono）替换本机 Menlo，并更新许可台账；标题/字幕现有 OFL 字体不变。（跟进：重启后派给分镜与动效替换字体，素材搜集/视觉设计更新许可台账）

## 五、当前风险和注意事项

- 工作区有未提交改动：分镜与动效（修改 0 / 未跟踪 2）
- 工作区有未提交改动：大纲（修改 0 / 未跟踪 2）
- 工作区有未提交改动：编剧（修改 0 / 未跟踪 5）
- 工作区有未提交改动：调研-2（修改 0 / 未跟踪 3）
- 缺少 HANDOFF.md/state.json 规范回执（状态待确认）：大纲、素材搜集、编剧、视觉设计、调研-2、配音制作、音乐制作
- 多处 state.json 阶段不一致（分镜与动效 stage=lookdev_rejected_waiting_user；主工作树 stage=storyboard）；以最新修改的 分镜与动效 为准，主工作树 state.json 可能未同步。
- 组件缺口：47 句主组件仍为缺口组件，待人工验收；5 句使用已批准组件（来源 component_gaps.md）
- 当前阶段阻塞：look-dev v0.1 与 v0.2 均被用户否决；项目暂停，等用户发话（考虑等 GPT 点数恢复，不得擅自生成）。方案：docs/15 0:00–0:31 共 8 镜（s1.1/s1.2/s1.3/s1.5/s1.6/s2.1/s2.2/s2.4）；开工前需用户确认素材路线、画面方向，并指定全片 1–2 个 3D 灰白泥塑关键镜头位置（或不指定=全片 2D 线稿）。
- 后续阶段仍有 8 项待完成（详见 project_state.json 的 remaining_stages）
- 文档不同步（以仓库实际状态为准，不覆盖旧文档）：docs/09-待决策问题.md 仍写决策 1–3、5–8 待确认（实际选题/脚本/音频已确认）；以 brief.json/state.json/总控台为准，不直接覆盖旧文档
- 文档不同步（以仓库实际状态为准，不覆盖旧文档）：AGENTS.md §6 仍写“未安装 Node.js、FFmpeg、Homebrew、Codex/Claude CLI”（实际分镜与动效子工作树已就绪 HyperFrames/Node/FFmpeg，见 docs/18）；以仓库实际状态为准
- 文档不同步（以仓库实际状态为准，不覆盖旧文档）：主工作树 docs/ 尚未同步分镜与动效子工作树的规范 15/16/17/18/19 等；读取时路径以 /Users/a1/orca/workspaces/视频制作/分镜与动效/ 为准
- 文档不同步（以仓库实际状态为准，不覆盖旧文档）：同名文档提示：主工作树 docs/21-旧主对话要点归档.md 与 分镜与动效/docs/21-质感样板v0.1记录.md 同名不同文，引用需带工作树前缀
- 锁定文件禁止修改：script.final.md、audio/final/、claims.json、四张视觉锚点；禁止自动发布、禁止 push。
- 各子工位完成派活后必须更新自己工作树根目录的 HANDOFF.md（或 state.json）并 git commit；总控只维护总控台文件。

## 六、关键事实、历史决策与建议

### 已知关键事实
- 分镜 v6：style_bible_version 0.3.0，52 句，185 个词级触发点，52 句逐字对齐，validate_storyboard.py PASS（仅余 47 条组件缺口提示）
- 组件缺口 12 类：8 个 P0 + 4 个 P1；47 句待人工验收，5 句使用已批准组件（TitleSmash 3 / QuoteCard 1 / EndCard 1）
- 30 秒小样方案（docs/15）：0:00–0:31 共 8 镜 s1.1/s1.2/s1.3/s1.5/s1.6/s2.1/s2.2/s2.4，音频取第 14 版混音 0:00–0:31
- 渲染环境（分镜与动效子工作树）：HyperFrames 0.10.75（Apache-2.0），Node v22.24.0，FFmpeg/FFprobe 9.1-tessus，Chrome headless-shell 158.0.8127.107，遥测禁用，冒烟 PASS（2s 1920×1080 30fps）
- 预览：previews/分镜v4动效预览-深黑网格等距3D.html、previews/分镜v4-竖屏9x16预览.html、previews/v6-timing.js
- GPT 修改版 v6 原样保留：备份 episodes/2026-001-音乐节票价刺客/versions/GPT修改版-v6/，git tag gpt-v6 = 87bd73b，外置盘 /Volumes/AddYoung_1T/视频制作/版本备份/GPT修改版-v6/
- 视觉方向纠偏：docs/16 v1.5；样板 v0.1/v0.2 记录在分镜与动效/docs/21、22，反面教材 docs/23 + docs/assets/review/ 4 张 webp
- 外置盘素材：/Volumes/AddYoung_1T/视频制作/素材库/2026-001-音乐节票价刺客/（中文素材清单.csv、图片、视频、许可记录）；许可台账 /Volumes/AddYoung_1T/视频制作/动效资产库/许可台账.md
- 外置盘视觉资产：/Volumes/AddYoung_1T/视频制作/视觉设计/（多轮试色、角色档案/齐刘海小孩-v1、布怕万一-视觉复核.html、风格锚点副本、质感样板-v0.1/v0.2）；风格锚点已复制到分镜与动效/docs/assets/style-anchors/
- 外置盘配音资产：/Volumes/AddYoung_1T/视频制作/配音/2026-001-音乐节票价刺客/（混音试听-14、版本备份/第14版、混音收尾操作手册.md）
- 工作分工迁移：分镜/规范/预览/组件工作已迁移至分镜与动效子工作树；主工作树不再承接草案改动（只维护总控台与已锁定定稿）
- 版权/口径要点：Woodstock 海报只用 Woodstock_poster_grid.jpg（署名 Arnold Skolnick / Wikimedia Commons，发布前按 Q-014 复核中国大陆版权）；s2.1 人群照片 CC BY-SA 3.0；s6.2 舞台照片 CC BY-SA 2.0；s12.2 Mixkit 1507 仅示意画面；Q-013 为单一受访者说法，保留“未经合同证实”
- 当前第 14 版音频分轨现状：外置盘 混音试听-14/重配版 已有 voice_full.wav（纯配音）、bed.wav（配乐床）、mix.wav/mp3（总混音），原配乐素材在 混音试听-06/score/；SFX 尚未加入，且尚未按每期分轨新规统一归档；不得改动已锁定 audio/final，待重启后派配音制作/音乐制作补齐归档
- git 远端 push 需先解决 GitHub 401

### 历史决策记录
- 2026-12-25：首期选题锁定《音乐节是怎么从“爱与和平”变成“票价刺客”的？》（brief.json + dfabcba）
- 2026-12-25~26：完成技术/流程调研 docs/00–13（HyperFrames 主 + Remotion 备选、GPT 编导/QA + DeepSeek 工程、Seed TTS 3.0、人工三道闸门、本地仓库编排）
- 2026-12-27：用户授权安装 HyperFrames 0.10.75（Apache-2.0），冒烟 PASS（docs/18）
- 2026-12-27：配色两轮候选均被否，最终锁定薄荷绿+米白，不加第三彩色（docs/16 §二·补）
- 2026-12-27：GPT-6.3 Astra 极致模式修订分镜 v6（87bd73b），消耗约 63% 点数（docs/19）；原样保留 tag gpt-v6
- 2026-12-27：用户视觉纠偏——主视觉=2D 白色等距线稿，3D 仅 1–2 个关键镜头，工具人保持 2D 手绘（docs/16 v1.5，ce75300）
- 2026-12-27：质感样板 v0.1/v0.2 均被用户否决，硬规则=代码只做动效合成、主体素材用真实图像/插画/建模（docs/23）
- 2026-12-27：字幕无标点规则锁定（118fa5e）
- 2026-12-27：用户表示“先算了吧，等 GPT 点数恢复了再用，不勉强你了”；项目暂停等用户发话
- 2026-12-27：总控台启用（主工作树 docs/20、PROJECT_STATUS.md、project_state.json、pipeline.json、collector、HANDOFF 模板）

### 下一步建议（来自归档，供参考）
- 新总控先与用户确认是否继续等待 GPT 点数/素材路线；用户发话前不生成任何新样板或视频
- 若继续：先做 ≤1 页素材路线方案（AI 生成锚点 02/03 风线稿图像素材 + 2.5D 动效，代码只做分层/视差/描线/字幕），用户确认后再做 30 秒小样（横屏+竖屏包装）
- 可先做的本地无风险准备：逐句素材清单与许可台账、无标点字幕派生表/过滤函数、12 组件规格、竖屏包装层骨架、QA 检查脚本
- 处理仓库卫生：确认总控台文件纳入版本管理；解决 GitHub 401 后在关键节点 push；同步主/子工作树状态但不要强制覆盖
- 发布前逐项过：版权复核、口径限定、字体许可、AI 标识、1999 严肃段、片尾八拍与第 14 版混音核对、竖屏安全区

## 七、最近更新时间

- 2026-12-27T06:08:37+08:00
- 子工位完成派活后，请更新各自工作树根目录的 `HANDOFF.md`（或 `state.json`）并 git commit；总控随后运行 `python3 scripts/collect_project_status.py` 刷新本文件。
