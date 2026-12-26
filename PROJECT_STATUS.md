# 项目总控台 · PROJECT_STATUS

> 本文件由 `scripts/collect_project_status.py` 自动生成；总控维护，子工位不要直接修改。
> 最近更新时间：2026-12-27T05:39:58+08:00
> 扫描范围：主工作树 `/Users/a1/orca/projects/视频制作` + 子工作树目录 `/Users/a1/orca/workspaces/视频制作`（共 8 个子工作树）

## 一、项目当前阶段

- 当前项目/期数：2026-001-音乐节票价刺客
- 当前阶段：2026-001-音乐节票价刺客 · 30秒小样：质感样板 v0.1/v0.2 被用户否决，暂停待用户拍板
- 下一步：暂停，等用户发话（用户表示考虑等 GPT 点数恢复再用；不勉强、不擅自生成）。重新开工前先定素材路线：AI 生成锚点风图像素材（或专业插画/建模）+ 2.5D 动效组装，禁止用 SVG 几何图元手画主体；并先读 docs/23 反面教材与 docs/16 v1.5；3D 仍只限用户拍板的 1–2 个关键镜头。
- 审批状态：topic=已通过、script=已通过、audio=已通过、publish=待定、storyboard_motion=暂定通过（待确认）
- 人工闸门：✅ 选题角度与 brief 人工确认（approved）；✅ 事实台账 + 定稿脚本人工确认（锁定后不得修改）（approved）；⏳ 分镜与动效版本人工复审确认（tentatively_approved）；✅ 旁白与混音试听人工确认（第 14 版已通过）（approved）；⏳ 30 秒风格小样人工确认（横屏 16:9 + 竖屏 9:16 包装版）（未记录）；⏳ 缺口组件人工验收后登记 components/catalog.json（未记录）；⏳ 成片发布终审；人工确认并保留 AI 生成内容标识，禁止自动发布（pending）
- 主工作树：分支 `weever`，HEAD `fca03bd`（docs: add project control desk (status, pipeline, collector, handoff template, usage guide)），状态：干净
- 锁定文件校验：通过（manifest v14 / approved_final；script.final、claims、audio/final 等哈希一致）

## 二、子工位状态表（共 8 个）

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

## 三、当前待用户拍板的事项

- 分镜与动效版本人工复审确认（storyboard_motion=tentatively_approved，待用户确认）
- 30 秒风格小样人工确认（横屏 16:9 + 竖屏 9:16 包装版）（style_teaser 未记录）；当前说明：look-dev v0.1 与 v0.2 均被用户否决；需用户确认素材路线、画面方向，并指定全片 1–2 个 3D 灰白泥塑关键镜头位置（或不指定=全片 2D 线稿）。
- 缺口组件人工验收后登记 components/catalog.json（components 未记录）
- 成片发布终审；人工确认并保留 AI 生成内容标识，禁止自动发布（publish=pending）
- 最新工位状态：2026-001 质感样板 v0.1/v0.2 被用户否决，暂停待用户拍板；需用户拍板后才能继续（下一步见下）

## 四、当前风险和注意事项

- 工作区有未提交改动：分镜与动效（修改 0 / 未跟踪 2）
- 工作区有未提交改动：大纲（修改 0 / 未跟踪 2）
- 工作区有未提交改动：编剧（修改 0 / 未跟踪 5）
- 工作区有未提交改动：调研-2（修改 0 / 未跟踪 3）
- 缺少 HANDOFF.md/state.json 规范回执（状态待确认）：大纲、素材搜集、编剧、视觉设计、调研-2、配音制作、音乐制作
- 多处 state.json 阶段不一致（分镜与动效 stage=lookdev_rejected_waiting_user；主工作树 stage=storyboard）；以最新修改的 分镜与动效 为准，主工作树 state.json 可能未同步。
- 组件缺口：47 句主组件仍为缺口组件，待人工验收；5 句使用已批准组件（来源 component_gaps.md）
- 当前阶段阻塞：look-dev v0.1 与 v0.2 均被用户否决；需用户确认素材路线、画面方向，并指定全片 1–2 个 3D 灰白泥塑关键镜头位置（或不指定=全片 2D 线稿）。
- 后续阶段仍有 8 项待完成（详见 project_state.json 的 remaining_stages）
- 锁定文件禁止修改：script.final.md、audio/final/、claims.json、四张视觉锚点；禁止自动发布、禁止 push。
- 各子工位完成派活后必须更新自己工作树根目录的 HANDOFF.md（或 state.json）并 git commit；总控只维护总控台文件。

## 五、最近更新时间

- 2026-12-27T05:39:58+08:00
- 子工位完成派活后，请更新各自工作树根目录的 `HANDOFF.md`（或 `state.json`）并 git commit；总控随后运行 `python3 scripts/collect_project_status.py` 刷新本文件。
