# 单期工程目录约定

```text
episodes/2026-001-音乐节是怎么诞生的/
├── brief.json              # 选题卡/目标/规格
├── sources/                # 来源快照（HTML/PDF/截图）
├── claims.json             # 主张-引文-链接-快照-核验人
├── script.md               # 带 [[sN]] 锚点的旁白稿（人可读）
├── script.json             # 结构化脚本（可选中间产物）
├── anchor_table.json       # 锚点 → TTS 时间戳（运行时绑定）
├── storyboard.json         # 分镜（renderer 无关；校验后才能渲染）
├── assets/
│   ├── ledger.json         # 素材许可台账
│   ├── images/             # 本期图片/SVG
│   └── audio/              # 本期 TTS/SFX/BGM（或引用公共库）
├── project/                # HyperFrames 或 Remotion 工程
├── review/
│   ├── issues.md           # 问题清单（按严重程度）
│   ├── fact_sheet.md       # 事实来源表
│   ├── sensitivity.md      # 敏感句/平台风险
│   ├── publish.md          # 标题/封面/简介/标签/AI 标识
│   └── contact_sheet.jpg   # 抽帧联系表
├── out/
│   ├── preview_720p.mp4
│   └── final_1080p.mp4
└── logs/
    ├── agent_runs.jsonl    # 每轮模型调用 Token/费用/耗时
    └── cost.json           # 本期成本汇总
```

## 示例文件

- `storyboard.example.json` — 4 段 30 秒 Teaser 的分镜结构示例（占位内容，不用于发布）
- `catalog.example.json` — 初始组件清单示例
- `claims.example.json` — claim 结构示例
- `anchor_table.example.json` — 锚点时间表示例
- `assets_ledger.example.json` — 素材许可台账示例

## 校验

```bash
python3 scripts/validate_storyboard.py templates/episode/storyboard.example.json \
  --catalog templates/episode/catalog.example.json \
  --claims templates/episode/claims.example.json \
  --assets templates/episode/assets_ledger.example.json \
  --anchors templates/episode/anchor_table.example.json
```

## 单期顺序

1. `brief.json` → 人选定题/角度；
2. `sources/` + `claims.json` → 事实调研/人工核验；
3. `script.md` → 人改稿/笑点/事实；
4. TTS → `audio/` + `anchor_table.json`；
5. `storyboard.json` → 校验通过；
6. `project/` → 组件/镜头实现 → 几何检查 → 渲染；
7. `review/` → 人工闸门 3 → 发布 → `logs/cost.json`。
