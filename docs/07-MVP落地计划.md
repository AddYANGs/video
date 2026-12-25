# 07 · MVP 落地计划：3–4 周做出第一条 Golden Sample

> 目标：不是“搭一个完美的自动化平台”，而是**先用最低成本做出一条你自己愿意发出去的 3–4 分钟样片**，并沉淀风格圣经、组件库、分镜 Schema、QA 规则和真实成本数据。  
> 样片建议：**《音乐节是怎么诞生的》**（理由见 §2）。  
> 当前环境：Apple M5 Max / 64GB；系统盘仅剩约 1.9 GB；未安装 Node/FFmpeg/Homebrew/Codex CLI（详见 §1）。

## 0. 先决条件（开工前 30 分钟）

1. **读完 [09-待决策问题](09-待决策问题.md) 并回复 4 个关键选择**；
2. **腾空间**：把项目/素材/渲染输出放外置盘（`/Volumes/三星1T` 约 413 GB、`/Volumes/致态2T` 约 665 GB 可用），或清理系统盘；至少留 50–100 GB；
3. **账号/预算**：
   - ChatGPT Plus（$20/月，用于 Codex 交互式打磨）或 API key；
   - OpenAI API 充值 $20–50（自动化/溢出）；
   - DeepSeek API ¥50（工程执行）；
   - 火山引擎 Seed TTS 3.0（¥30 资源包）；
   - 一个可商用 BGM/音效库（或先用免费可商用素材，保留许可记录）；
4. **不要**在这个阶段买显卡/服务器/Pro 500/第三方中转。

## 1. 环境搭建（Day 0–1）

### 1.1 现状

| 项目 | 现状 | 需要的版本/动作 |
|---|---|---|
| 系统盘 | 约 1.9 GB 可用 | 清理或使用外置盘 |
| Node.js | 未安装 | **Node 22.19+**（HyperFrames 要求）；Remotion 4.x 也建议 22 LTS |
| FFmpeg | 未安装 | FFmpeg 7+（含 ffprobe） |
| Python | 3.9.6 | 项目脚本可用 3.9+；EcoVid 等需要 3.10+，建议装 3.12 |
| Homebrew | 未安装 | 可选；也可以直接用官方安装包/uv/fnm |
| Codex CLI | 未安装 | `npm install -g @openai/codex@latest` |
| 浏览器 | 已装 Chrome（有 Chrome Apps） | HyperFrames/Remotion 渲染需要 headless Chrome（CLI 会处理） |
| 外置盘 | 已挂载 | 建议工程/素材/渲染产物放外置盘 |

### 1.2 参考命令（以官方文档为准；macOS）

```bash
# 0) 外置盘建项目目录（示例）
mkdir -p "/Volumes/三星1T/视频工程"

# 1) 可选：安装 Homebrew（如果不想用官方安装包）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2) Node 22 + FFmpeg
#    方式 A：Homebrew
brew install node@22 ffmpeg
#    方式 B：官网安装包 / fnm / volta（任选其一，确保 node -v >= 22.19、ffmpeg -version 可用）

# 3) Python 3.12 + uv（项目脚本/未来的 EcoVid 参考实现）
curl -LsSf https://astral.sh/uv/install.sh | sh
uv python install 3.12

# 4) Codex CLI（ChatGPT 登录）
npm install -g @openai/codex@latest
codex --version
codex   # 首次按提示登录 ChatGPT

# 5) HyperFrames 初始化 + 自检
npx hyperframes init first-install --non-interactive --skip-skills
cd first-install
npx hyperframes doctor
npx hyperframes preview      # 浏览器预览
npx hyperframes render       # 渲染 MP4

# 6) 安装 HyperFrames Agent Skills（给 Codex 用）
npx skills add heygen-com/hyperframes --all

# 7) 可选：Remotion A/B
cd ..
npx create-video@latest --skills
# 或已有项目：npx remotion skills add
```

> 版本提示：HyperFrames 文档（2026-12）要求 Node.js 22.19+ 与 FFmpeg；`npx hyperframes init` 支持 `--non-interactive --skip-skills`。Codex CLI 包名 `@openai/codex`。命令可能随版本变化，执行前以官方页面为准。

### 1.3 环境验收

- [ ] `node -v` ≥ 22.19，`npm -v` 可用；
- [ ] `ffmpeg -version`、`ffprobe -version` 可用；
- [ ] `python3 --version` 可用（3.9+；如装了 3.12 更好）；
- [ ] `codex --version` 可用，`codex` 登录成功；
- [ ] HyperFrames 示例能 preview + render 出一个 MP4；
- [ ] 外置盘可写，剩余 ≥50 GB；
- [ ] `.env` 已配置（不要提交 git）：`OPENAI_API_KEY`、`DEEPSEEK_API_KEY`、`VOLC_ACCESS_KEY`/`VOLC_SECRET_KEY`（以火山引擎实际鉴权为准）。

## 2. 为什么先做《音乐节是怎么诞生的》

| 维度 | 音乐节 | 登味自检手册 |
|---|---|---|
| 事实/来源 | 高（历史、商业、票房、事故、法规都有资料） | 中（依赖观点/社会观察，容易主观） |
| 可视化 | 高（时间轴、地图、票价曲线、钱流图、赞助商、 lineup） | 中（清单/打字机/伪对话，变化少） |
| 黑色幽默 | 高（乌托邦 vs 生意、泥地/厕所/票价） | 高，但容易冒犯 |
| 平台风险 | 低（注意史实与事故表述） | 中（性别/年龄/群体刻板印象） |
| 组件复用 | 高（时间轴/地图/数据/钱流/票根/伪 UI） | 中（清单/雷达/伪对话） |
| 适合当第一条 | **推荐** | 建议第二期，看第一期反馈再做 |

**样片目标规格**：16:9、1920×1080、30fps、3:30–4:30、10–12 个语义段、8–10 个组件、全部事实有来源、发布时标注“含有AI生成内容”。

## 3. 4 周计划

### Week 0 / 第 1 周：风格标杆 + 30 秒 Teaser

**目标**：证明“这套风格和工具链能跑出你愿意看的东西”，而不是先做全自动。

| 天 | 任务 | 产出/验收 |
|---|---|---|
| D1 | 环境搭建；选样片；建仓库骨架（`style-bible/`、`components/`、`episodes/2026-001-.../`）；写 `AGENTS.md` 初稿 | 环境验收通过；空工程能渲染 5 秒测试片 |
| D2 | 写 **风格圣经 v0.1**（配色/字体/版式/动效/声音/幽默规则）；定 8 个初始组件 | `style-bible/DESIGN.md`、`VOICE.md`、`HUMOR.md` |
| D3 | 调研：只做“音乐节历史 + 商业模式”两段；建 `sources/` + `claims.json`；人工核 10–15 条关键事实 | 每条 claim 有 URL/引文/快照 |
| D4 | 写 **30 秒 Teaser 脚本**（约 130 字，4–5 个镜头）；人工改笑点/节奏 | `script.md`（带 anchors）+ 人工批注 |
| D5 | Seed TTS 合成 + 字词时间戳；建 `anchor_table.json` | 音频/时间戳可播放/可查 |
| D6 | 手工做 5 个核心组件（`TitleSmash`/`Timeline`/`QuoteCard`/`Stamp`/`EndCard`），用 Teaser 验证风格 | 30 秒 Teaser 渲染 1080p |
| D7 | 复盘：风格是否像同一频道？哪些组件要改？记录 Token/耗时/人工时间 | `retro.md` + 更新风格圣经/组件库 |

**验收**：

- 30 秒 Teaser 画面风格统一（配色/字体/动效/音效）；
- 旁白有 1 个钩子 + 1 个反转/吐槽；
- 你愿意把这个 Teaser 发给朋友看；
- 没有明显文字溢出/错字/音画不同步。

### 第 2 周：完整样片（3:30–4:30）

| 天 | 任务 | 产出/验收 |
|---|---|---|
| D8–D9 | 完成全片调研/claims；人工核事实；定 10–12 段结构 | `claims.json`、`script.md` 定稿 |
| D10 | TTS 全片 + 对齐；生成 `anchor_table.json`；BGM/SFX 选型 | 音频 + 时间戳 + 许可记录 |
| D11 | 写 `storyboard.json`（每句 → 组件/props/笑点）；校验 Schema | Schema 校验通过；无“未入库组件” |
| D12–D13 | Codex/DeepSeek 在 HyperFrames 工程中实现其余组件/镜头；跑几何检查，自动修 ≤5 轮 | 低清预览通过；无重叠/出框 |
| D14 | 正式渲染 1080p30；生成待审包（contact sheet + 问题清单 + 来源表 + 敏感句 + 发布清单） | `review/` 完整；`out/final.mp4` |
| D15 | **人工闸门 3**：只处理问题清单 + 抽看关键段；局部返修；定标题/封面 | 发布版；成本/人工时间记录 |
| D16 | 人工发布（B 站）；标注“含有AI生成内容”；简介放参考资料；记录初始数据 | 发布链接 + 数据快照 |

**验收**：

- 成片 3:30–4:30，10–12 段，8–10 个组件；
- 事实 100% 有来源；敏感句有人工确认；
- 布局缺陷 0（或人工可接受）；
- 人工投入：选题 10min + 脚本/事实 40–60min + 审片 15–25min（不含搭建）；
- 单条 API 成本（混合方案）≤ $3–4；记录真实账单。

### 第 3 周：第二期 + 复用/自动化

**目标**：证明“不是一次性手工活”。

- 选第二题（建议《登味自检手册》或《电梯关门键》）；
- 复用至少 70% 组件；只新增 1–2 个组件；
- 把重复步骤脚本化：`validate_storyboard.py`、`build_review_pack.py`、成本日志、TTS 调用封装；
- 让 Codex/DeepSeek 按 SKILL 走完整流程（你只看候选/改稿/审片）；
- 目标：第二期人工时间比第一期下降 30–50%。

**验收**：第二期发布；组件库/风格圣经/AGENTS.md 更新；第二期单条成本/人工时间 ≤ 第一期。

### 第 4 周：流程固化与决策

- 整理 `AGENTS.md`（总规范）、`SKILL.md`（单期制作）、`DESIGN.md`、`SOURCES.md`；
- 统计前 2 期：Token/费用/渲染耗时/人工分钟/返修次数/数据表现；
- 决定：
  - 继续周更还是尝试双周更/日更；
  - 是否升级 Pro 100 或纯 API；
  - 是否做竖屏 cutdown；
  - 是否把 Remotion 加入（或 A/B）；
  - 是否上 Coze/Dify 做外层调度（大概率还不需要）；
- 写下一季选题池（8–12 个）。

## 4. 第一周每日清单（可直接照做）

- [ ] D1：腾空间；装 Node 22.19+、FFmpeg、Python 3.12/uv；装 Codex CLI；HyperFrames 示例渲染成功；
- [ ] D1：建 `style-bible/`、`components/`、`episodes/2026-001-音乐节/`；写 `AGENTS.md` 草稿；
- [ ] D2：定配色/字体（得意黑 + 思源黑体 + 霞鹜文楷）/网格/动效/SFX；写 `DESIGN.md`/`VOICE.md`/`HUMOR.md`；
- [ ] D3：调研 10–15 条关键事实；建 `claims.json` + `sources/` 快照；
- [ ] D4：写 30 秒 Teaser（4–5 个 anchors）；人工改 2 遍；标注 1 个反转/吐槽；
- [ ] D5：Seed TTS 合成；保存字词时间戳；生成 `anchor_table.json`；
- [ ] D6：做 5 个组件；渲染 Teaser 1080p；检查文字溢出/音画同步；
- [ ] D7：复盘；记录 Token/耗时/人工分钟；更新风格圣经；决定 Week 2 是否继续。

## 5. 验收指标（建议）

| 指标 | 目标（MVP） | 说明 |
|---|---|---|
| 成片时长 | 3:30–4:30 | 横屏 B 站母版 |
| 语义段/镜头数 | 10–12 段 | 每段 1 个主组件 |
| 组件复用率 | ≥70%（第二期起） | 新增组件需人工批准 |
| 事实来源覆盖 | 100% | 每个数字/历史事件有 claim |
| 布局缺陷 | 0（自动检查） | 重叠/出框/遮挡/低对比/小字 |
| 单条 API 成本 | 混合 ≤ $3–4 | 90 秒基准约 $1；3–4 分钟约 $2–4 |
| 渲染耗时 | 1080p30 ≤ 15 分钟 | M5 Max 64GB；视复杂度 |
| 人工时间 | 第一期 ≤ 4–6 小时（含搭建）；稳定后 30–60 分钟/期 | 搭建期不能按 5% 要求 |
| 发布合规 | 100% | AI 标识/来源/许可/敏感句 |
| 发布后数据 | 记录基线 | 完播率/互动/涨粉/评论关键词 |

## 6. 预算建议（第一个月）

| 项目 | 预算 | 备注 |
|---|---:|---|
| ChatGPT Plus | $20 | Codex 交互式打磨；也可先只用 API |
| OpenAI API | $20–50 | 自动化/溢出/视频 QA |
| DeepSeek API | ¥50 | 工程执行；闲时价极低，能用很久 |
| Seed TTS | ¥30 | 20 万字资源包，够很久 |
| BGM/音效 | ¥0–300 | 先用可商用免费素材；重要片再买 |
| 外置盘 | 已有 | 三星 1T / 致态 2T |
| Remotion 授权 | $0 或 $100/月 | 先 HyperFrames；若 ≥4 人且选 Remotion 再算 |
| **合计** | **约 ¥500–900** | 不含你的时间 |

## 7. 风险与止损

- **如果 30 秒 Teaser 风格不成立**（第 1 周结束）：不要继续堆功能；先改风格圣经/组件/旁白，或换题；这比做完 4 分钟再推倒重来便宜得多。
- **如果 AI 写码反复失败**：先退回“组件固定 + Agent 只填 props”，不要让它每期写全新视觉；或者先用 Remotion A/B。
- **如果事实/尺度风险高**：换题；不要用“黑色幽默”给不实信息/冒犯群体找借口。
- **如果额度/成本超预期**：用 DeepSeek 做工程执行、Batch 做草稿、抽帧 QA 替代整片视频 QA；记录数据后再决定 Pro/API。
- **如果平台限流/AI 标识问题**：检查标识、原创度、标题党；必要时改成人工出镜/更强个人风格；不要批量铺号。

## 8. 开始之后的第一条命令

等你确认 09 的决策并装好环境后，第一步不是让 AI 写整片，而是：

```bash
# 在空工程里先跑通“最小闭环”
npx hyperframes init smoke-test --non-interactive
cd smoke-test
npx hyperframes render
```

先证明“环境能出 MP4”，再进入风格与内容。**不要在环境没跑通前开始让 Agent 写 4 分钟脚本。**
