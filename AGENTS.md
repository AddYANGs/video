# AGENTS.md（项目总规范 · 草稿）

> 给 Codex / Claude Code / 其他 AI Agent 的项目入口说明。  
> 当前阶段：**研究 + 待决策**，尚未开始正式制作。请先读 `docs/00-执行摘要.md` 与 `docs/09-待决策问题.md`。

## 1. 项目一句话

做一条「差评君 × 回形针」风格的二维动效科普频道：**代码做视频（HyperFrames/Remotion）+ GPT-6.3 编导/QA + DeepSeek 工程执行 + Seed TTS 3.0 配音 + 人工三道闸门**；目标是稳定周更、风格统一、95% AI + 5% 人工（稳定后）。

## 2. 当前推荐栈（默认，待用户确认）

- 画幅/时长：B 站横屏 16:9，3–5 分钟，周更 1–2 条；
- 渲染：HyperFrames 主（Apache 2.0、HTML/CSS/GSAP、Agent Skills），Remotion 备选（注意 ≥4 人授权）；
- 编导/QA：GPT-6.3 Astra（Codex Plus/Pro 或 API）；
- 工程执行：DeepSeek V4.1 Flash（`deepseek-flash`，闲时极便宜）；
- 配音：Seed TTS 3.0（82 标签、字词时间戳、可授权克隆）；
- 编排：本地仓库 + AGENTS.md/SKILL + 脚本；不先上 n8n/Coze；
- 人工：选题角度 / 脚本+笑点+事实 / 成片发布 三道闸门；
- 发布：先人工；必选“含有AI生成内容”。

## 3. 关键事实（不要重复踩坑）

- GPT-6.3 Astra API 标准价：输入 $8/M、缓存输入 $0.40/M、输出 $40/M、缓存写入 $10/M（30min）；>272K 长上下文 $16/$0.80/$60；Batch 半价；Fast 2x；输出仅文本。
- **ChatGPT Plus 不含 API**；Codex 含在 ChatGPT 订阅；Plus 5h + 周限额，且与 ChatGPT 共享额度；Pro 100 $100 无 5h 限额。
- Remotion 个人/≤3 人免费；≥4 人需公司授权（Creators $25/人/月；Automators $0.01/渲染、最低 $100/月）；HyperFrames Apache 2.0。
- Seed TTS 3.0：约 ¥0.035–0.08/分钟；`enable_subtitle` 返回字词级时间戳；克隆需授权。
- 平台要求 AI 标识；抖音/小红书/B 站治理低质 AI 量产/虚假体验；不要批量铺号。
- 详细证据见 `docs/02-事实核查.md` 与 `research/sources.md`。

## 4. 目录

- `docs/`：研究文档（00 摘要、01 原对话、02 事实核查、03 技术选型、04 架构、05 成本、06 风格、07 MVP、08 合规、09 待决策、10 主 AI 与子 AI 协作、11 执行细节问答、12 术语表）
- `research/`：原对话存档、来源清单
- `schemas/storyboard.schema.json`：分镜契约
- `scripts/cost_model.py`：成本估算
- `scripts/validate_storyboard.py`：分镜校验
- `scripts/sync.sh`：关键节点 pull / push 辅助脚本
- `.gitignore`：忽略密钥、依赖、渲染输出等
- `templates/episode/`：单期目录约定与示例
- [频道音乐风格规范](style-bible/music/README.md)：配乐前必读并试听第三版基准。全曲须原创，等剧本、完整旁白及字词级时间戳齐备再制作与混音。
- `components/`、`episodes/`：待建

## 5. 工作规则

1. **先读再动**：先读 `docs/00`、`docs/04`、`docs/09` 和相关阶段文件；不要凭空发明风格/组件/事实。
2. **不花钱、不发布、不装环境**：未经用户明确确认，不要购买订阅/API、不要发布视频、不要在本机安装软件或改动系统。
3. **不编造事实/来源**：任何数字/日期/人名/历史事件必须进 `claims.json`，有真实 URL/引文/快照；玩笑不能当事实；敏感题先标风险。
4. **组件库优先**：只能在 `components/catalog.json` 的 `approved` 组件里选；缺组件报告 `gap`，不自由发明新视觉；新组件需人工验收。
5. **锚点驱动**：旁白一句一个 `[[sN]]`；渲染时用 `anchor_table.json` 绑定时间，禁止手算帧/写死秒数。
6. **renderer 无关**：内容/分镜/设计 token 与 HyperFrames/Remotion 代码分离；不要把事实/文案写死在渲染代码里。
7. **QA 优先于渲染**：类型/lint → 8Hz 几何检查（重叠/出框/遮挡/低对比/小字）→ 抽帧 → 渲染；能文本检查的不要用截图。
8. **上下文/成本**：固定前缀、增量编辑、epoch 压缩（每 4 轮、保留最近 2 轮）；单次请求 <272K；非实时用 Batch/DeepSeek；记录 Token/费用。
9. **合规**：字体只用 OFL 白名单；BGM/图片/音效有许可台账；发布必选“含有AI生成内容”；不做低质量产/虚假体验。
10. **交付**：每次交付写清改了什么、验证了什么、还剩什么风险；不要只说“完成了”。
11. **Git 同步按关键节点**：开工前先 `pull --rebase`；只在关键里程碑完成后 `commit + push`，不要每句修改/每次试错都提交；冲突时停下来报告，不强制覆盖。
12. **素材优先动态影像**：分镜默认优先短视频片段（公有领域/CC/授权/官方 B-roll/自拍），静态照片仅兜底；每个素材记录来源/许可/是否示意；非真实影像标“示意画面，非真实事件”；不随意剪现代影视/流媒体片段、不移水印；AI 生成素材需标注。
13. **沟通用中文 + 解释英文术语**：对用户说明时以中文为主；英文术语首次出现时括号注明中文和用途，例如“Teaser（风格试片/30秒样板片）”“Schema（数据格式规范）”“Worktree（工作树）”；不要堆未解释的缩写。完整对照见 `docs/12-术语表.md`。

## 6. 环境现状（2026-12-25）

- Apple M5 Max / 64GB；系统盘仅剩约 1.9 GB；外置盘可用（三星 1T 约 413 GB、致态 2T 约 665 GB）。
- 未安装：Node.js、FFmpeg、Homebrew、Codex/Claude CLI；Python 3.9.6。
- 环境搭建步骤见 `docs/07-MVP落地计划.md`；先解决磁盘空间与 Node 22.19+/FFmpeg，再开始写工程。

## 7. 下一步

等用户在 `docs/09-待决策问题.md` 中确认 4 个关键项（平台/时长、渲染引擎、模型边界、首个样片）后：
1. 完善 `style-bible/`，建 `components/`、`episodes/2026-001-音乐节是怎么诞生的/`；
2. 先跑通 HyperFrames 最小闭环（环境 smoke test）；
3. 做 30 秒 Teaser；
4. 再扩展为 3–5 分钟 Golden Sample。

## 8. Git 同步规则（关键节点）

### 开工前（每次换机器/新会话）

```bash
./scripts/sync.sh pull
```

- 先拉取远程最新内容；如果有未提交改动，先判断/处理，不要直接覆盖；
- 同一时间尽量只在一台机器上编辑同一个仓库；换机器前先 `push`，换机器后先 `pull`。

### 只在关键节点提交并推送

符合以下任一节点时，才 `commit + push`：

1. **选题确定**：`brief.json` / 选题角度定稿；
2. **事实台账 + 脚本定稿**：`claims.json` / `script.md` / `script.json` 通过人工闸门 2；
3. **分镜/组件契约定稿**：`storyboard.json` 定稿，或 `components/catalog.json` 有新增/废弃组件；
4. **30 秒 Teaser 或成片通过人工审查**：渲染版本确定（大视频文件不入库，只提交代码/工程/元数据）；
5. **流程/规范/脚本规则变更**：`AGENTS.md`、`style-bible/`、`scripts/` 等发生结构性改动。

以下情况**不要**提交/推送：

- 单句文案修改、试错、自动修复循环中间态；
- 渲染临时文件、缓存、`node_modules/`、大视频/音频文件（除非用户明确要求归档）；
- 还没有通过人工闸门的半成品（可以保留在工作区）。

### 用法

```bash
# 查看状态
./scripts/sync.sh status

# 开工前拉取（rebase）
./scripts/sync.sh pull

# 关键节点提交并推送
./scripts/sync.sh push "episode 2026-001: lock script"
```

### 提交前检查

- `git status` 里没有 `.env`、API key、token、私人素材；
- 没有把构建产物/大渲染文件加进来；
- 提交信息写清楚改了哪个阶段/哪一期；
- 如果远程有冲突：停下来报告，手工 `git pull --rebase` 解决；**不要 `git push --force`**。
