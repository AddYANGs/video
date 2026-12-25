# 来源清单（访问日期：2026-12-25）

> 说明：部分 OpenAI 官方页面（`developers.openai.com`）在自动抓取时返回 403，相关价格/规格通过搜索摘要与第三方汇总交叉核对；正式采购前请以你登录后的官方页面为准。

## 原始材料

1. DeepSeek 分享对话：<https://chat.deepseek.com/share/pz8c8f6uyrgucccs2s>
   - 正文存档：[source-shared-chat-transcript.md](source-shared-chat-transcript.md)
2. 分享内容 API（用于提取正文）：`https://chat.deepseek.com/api/v0/share/content?share_id=pz8c8f6uyrgucccs2s`

## OpenAI / GPT-6.3 Astra / Codex

3. OpenAI Model Release Notes：<https://help.openai.com/en/articles/9624314-model-release-notes>
   - 2026-12-11 GPT-6.3 Astra in the API；2026-11-17 GPT-6.2；2026-12-23 模型退役说明等。
4. OpenAI GPT-6.3 Astra 模型页：<https://developers.openai.com/api/docs/models/gpt-6.3-astra>
   - 搜索摘要：输入 $8/M、缓存 $0.40/M、缓存写入 $10/$20/M、输出 $40/M；>272K 长上下文 $16/$0.80/$60；Batch 半价；Fast 2x；上下文 1.05M、最大输出 128K；输入 text/image/audio，输出 text；不支持 `v1/audio/speech`。
   - `.md` 版本：<https://developers.openai.com/api/docs/models/gpt-6.3-astra.md>（抓取 403）
5. OpenAI API 定价：<https://developers.openai.com/api/docs/pricing>
   - 搜索摘要：Batch/Fast/长上下文/音频计费（20 tokens/s，含 2 倍音频系数）。
6. AWS Bedrock GPT-6.3 Astra 模型卡：<https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-6-3-astra.html>
   - 发布日 2026-12-11；Bedrock 上暂不支持音视频输入；价格 $8.80/$11/$0.44/$44（Bedrock 口径）。
7. 环球网：OpenAI 发布 GPT-6.3 Astra：<https://news.qq.com/rain/a/20261212A07XP000>
8. 搜狐/新浪：GPT-6.3 发布与免费额度：<https://news.sohu.com/a/1113792420_114986>
9. OpenAI Help：What is ChatGPT Plus? <https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus>
   - Plus 不含 API；API 单独计费；“Sign in with ChatGPT”可授权参与工具使用套餐额度。
10. OpenAI Help：Using Codex with your ChatGPT plan <https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan>
    - Codex 包含在 Free/Go/Plus/Pro/Business/Enterprise；共享额度；5h/周限额；数据训练说明；Codex CLI/IDE/Cloud/Desktop。
11. OpenAI Help：Understanding ChatGPT and Codex shared usage limits <https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits>
    - Plus 5h + 周；Pro 仅周；共享额度。
12. BenchLM：ChatGPT Pricing Plans 2026 <https://benchlm.ai/chatgpt/pricing-plans>
    - Plus $20；Pro 100/200/500；GPT-6.3 Astra 在 Codex 的 5h 估计 18–150 条；Codex 包含在 Free/Go/Plus/Pro/Business。
13. BenchLM：Codex Usage Limits <https://benchlm.ai/codex/usage-limits>
    - 汇总 OpenAI 公开规则；无固定 token 上限；额外 credits；Instant 不计入。
14. Codex CLI 非交互/CI：<https://www.w3cschool.cn/article/26777251.html>
    - `codex exec` 非交互；cron/CI 接入注意审批/认证。
15. OpenAI Codex CLI 更新日志：<https://learn.chatgpt.com/zh-Hans/docs/changelog>
    - 安装 `npm install -g @openai/codex@<version>`；2026 年版本。
16. Codex 排程任务：<https://learn.chatgpt.com/zh-Hant/docs/automations?surface=cli>
    - CLI 无调度 UI；可用 ChatGPT 网页/桌面端创建排程；CLI 可准备/测试。
17. 36Kr：OpenAI 封禁第三方中转/共享账号报道：<https://eu.36kr.com/en/p/4059618356089985>
    - 2026-11-20 新条款；第三方 API 网关/路由中间商需书面授权。

## DeepSeek

18. DeepSeek V4.1 Flash 官方公告：<https://www.deepseek.com/news/deepseek-v4-1-flash/>
    - 2026-09-10；`deepseek-flash`；552B MoE；多模态；API 定价（闲时/高峰）；WorkBuddy/CodeBuddy/OpenCode 合作。
19. 阿里云百炼 DeepSeek V4.1 Flash 价格：<https://www.alibabacloud.com/help/zh/model-studio/deepseek-v4-1-flash>
    - 闲时缓存命中 ¥0.02/M、输入 ¥1/M、输出 ¥4/M；高峰翻倍。
20. EcoVid 论文：<https://arxiv.org/abs/2611.40472> / HTML <https://arxiv.org/html/2611.40472v1>
    - 代码视频 Agent harness；Symbolic TTS Timing Binding、Geometry-Aware Feedback、Cache-Aware Context Management；Bench60；成本/质量/Token 数据。
21. EcoVid 代码：<https://github.com/yuriYanZeXuan/EcoVid>
    - MIT；Remotion/HyperFrames/Manim carrier；要求 Node 22+、Python 3.10+、FFmpeg。

## Remotion

22. Remotion License & Pricing：<https://www.remotion.dev/docs/license/pricing>
    - 个人/≤3 人免费；Creators $25/席/月；Automators $0.01/渲染、最低 $100/月；Enterprise $500/月起。
23. Remotion License FAQ：<https://www.remotion.dev/docs/license/faq>
    - 免费资格；公司总人数；自动化定义；AI Agent 不需要 seat；渲染定义；客户/外包人数聚合。
24. Remotion 5.0 License changes：<https://www.remotion.dev/docs/license/5-0-changes>
    - 创始人/承包商计入人数；Automators 必须上报使用量；自动账单。
25. Remotion Agent Skills：<https://www.remotion.dev/docs/agents/skills>
    - 官方 skills；支持 Claude Code、Codex、Grok Build、Kimi Code、OpenCode 等；`npx remotion skills add`。
26. Remotion Agent Plugins：<https://www.remotion.dev/docs/agents/plugins>
    - Claude Code、Codex、Grok Build、Copilot、Antigravity、Kimi Code、MiniMax Code 插件。
27. Remotion GitHub：<https://github.com/remotion-dev/remotion>
    - 2026-12 约 81k star；TypeScript；持续更新。
28. Remotion 5.0 迁移文档（搜索摘要）：<https://www.remotion.dev/docs/5-0-migration>
    - 2026-12 仍称 5.0 未发布（以官方为准）。

## HyperFrames

29. HyperFrames GitHub：<https://github.com/heygen-com/hyperframes>
    - Apache 2.0；2026-03 创建；11.3 万+ star；Node 22.19+、FFmpeg；HTML/CSS/GSAP/Lottie/Three/Anime/WAAPI；CLI/Studio/Lambda；19 个 Agent Skills；HeyGen 生产使用。
30. HyperFrames README：<https://raw.githubusercontent.com/heygen-com/hyperframes/main/README.md>
31. HyperFrames 安装文档：<https://hyper-frames.com/install>
    - Node.js、FFmpeg、Chrome；`npx hyperframes init`；`doctor`；skills。
32. HyperFrames CLI 文档：<https://hyperframes.heygen.com/packages/cli.md>
    - `init`、`preview`、`lint`、`render` 等。
33. HyperFrames 首页：<https://hyperframes.heygen.com/>
    - Node.js 22.19+ 和 FFmpeg。

## 开源参考项目

34. TK-koubo-video：<https://github.com/TouKenAI/TK-koubo-video>
    - MIT；基于 FredTalk 2.1；SKILL.md/DESIGN.md/组件库/门禁脚本/审看模板；不含私有配音桥/ASR/生图。
35. FredTalk：<https://github.com/njrhts2kvv-star/FredTalk>
    - MIT；口播视频 Skill、可检索动效库、Remotion 审看流程；约 641 star。
36. ManimFlow（theabbie）：<https://github.com/theabbie/ManimFlow>
37. ManimFlow（kanak8278）：<https://github.com/kanak8278/manim-flow>
38. manimvox PyPI：<https://pypi.org/project/manimvox/0.8.5/>
39. Pixelle-Video：<https://github.com/AIDC-AI/Pixelle-Video>
    - Apache 2.0；主题→脚本→AI 图片/视频→TTS→BGM→MP4；Ollama/ComfyUI/API 媒体模型；Windows 一键包。
40. Pixelle-Video README：<https://raw.githubusercontent.com/AIDC-AI/Pixelle-Video/main/README_EN.md>

## 配音 / 音频

41. 火山引擎豆包语音计费：<https://docs.volcengine.com/docs/doubao-voice/billing-instructions?lang=zh>
    - Seed TTS 3.0：¥1.5/万字符；资源包 20 万字 ¥30 等。
42. 火山引擎 Seed TTS 3.0 HTTP 单向流式：<https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-http-streaming?lang=zh>
    - `enable_subtitle` 字词级时间戳；`similarity_boost`；`model_id`；鉴权。
43. 火山引擎 Seed TTS 3.0 WebSocket 双向流式：<https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-websocket?lang=zh>
    - `alignment` 事件返回字词级时间戳。
44. 火山引擎语音合成文档：<https://docs.volcengine.com/docs/doubao-voice/speech-synthesis?lang=zh>
    - 音色复刻需授权样本；音色 ID。
45. 中证网：Seed TTS 3.0 发布报道：<https://jnzstatic.cs.com.cn/zzb/htmlInfo/139658.html>
    - 1 分钟中文配音约 ¥0.035。
46. ITHome：Seed TTS 3.0 登顶/标签：<https://it.ithome.com/archiver/1/035/618.htm>
    - 80+ 标签；情感/副语言/声音属性；方言。
47. 钛媒体：Seed Audio 1.5 与 TTS 3.0 实测：<https://www.tmtpost.com/8231109.html>
    - 价格对比 ElevenLabs v3 $0.10/千字符；MiniMax speech-2.8 $0.12–0.20/千字。
48. OrcaRouter：Seed TTS 3.0 标签/评测：<https://www.orcarouter.ai/zh-CN/blog/seed-tts-3-0-tops-controlled-voice-arena>
    - 82 标签：31 情绪、23 表达、28 声音。
49. OpenAI GPT-Audio-1.5 模型页：<https://developers.openai.com/zh-Hans/api/docs/models/gpt-audio-1.5>
    - 音频输入 $32/M、输出 $64/M；文本 $2.5/$10。

## 平台规则 / AI 标识

50. 《人工智能生成合成内容标识办法》：<https://www.gov.cn/zhengce/zhengceku/202503/content_7014286.htm>
    - 2025-09-01 施行；显式/隐式标识。
51. 中央网信办规范短视频内容标注答记者问：<https://jswx.gov.cn/yw/202605/t20260512_1329408.shtml>
    - 6 类必选标签；12 家平台；发布必经环节。
52. 地方网信办转载：<https://www.jxzfw.gov.cn/2026/0513/2026051370819.html>
53. 人民论坛：标签评论：<https://www.rmlt.com.cn/2026/0521/750856.shtml>
54. B 站“清朗·整治AI应用乱象”公告：<https://www.bilibili.com/opus/1202507670848798745>
    - AI 标识提级至一级页面；内容管控。
55. B 站视频内容标注阶段处置公告：<https://www.bilibili.com/opus/1208869908996161576>
    - 发布必经环节；6 类必选标签。
56. 科技日报：小红书 AI 治理主张：<https://www.stdaily.com/web/gdxw/2026-04/27/content_508976.html>
    - 真实性/原创价值；鼓励创意放大器；反对造假/低质生产；AI 参与需标识。
57. 腾讯新闻：抖音治理恶意营销号滥用 AI：<https://news.qq.com/rain/a/20261028A0AURJ00>
    - 低成本同质化、工业化量产、诱导互动。
58. 新浪科技：抖音生活服务 AIGC 创作规范：<https://finance.sina.cn/2026-12-04/detail-inkayqiq8660864.d.html>
    - AI 虚假体验治理；真实信息。

## 发布自动化

59. B 站开放平台：<https://open.bilibili.com/doc>
    - 账号授权、视频发布/删除/查询；身份认证/审核；4GB、≤4096×4096、≤120fps。
60. B 站开放平台接口结构：<https://open.bilibili.com/doc/4/1c4302da-8171-d036-5400-ca0dec077045>
61. 抖音开放平台：<https://developer.open-douyin.com/>
    - 应用创建/审核/权限；普通账号不能直接调用。
62. 抖音发布助手开源 skill（示例）：<https://github.com/YJLi-new/douyin-skill>
    - 官方 OpenAPI 直发；应用审核/权限/沙箱限制说明。

## 字体许可

63. 得意黑 Smiley Sans（OFL 1.1）：<https://github.com/taotieren/smiley-sans>（GitHub 镜像/发布仓库；以官方发布页为准）
64. 得意黑 OFL 说明：<https://www.appinn.com/smiley-sans/>
65. 思源字体许可：<https://www.siyuanziti.cn/html/7.html>
66. 霞鹜文楷 GB：<https://github.com/lxgw/LxgwWenKaiGB>
    - OFL 1.1；禁止单独出售字体文件；保留名称。

## 视频生成对比价（仅作参照）

67. 火山引擎：Seedance 2.0-fast 按次计费最低 0.6 元/秒（720p，限时优惠）：<https://www.volcengine.com/article/2686265>
68. 阿里云 HappyWan 价格：480P 0.3 元/秒、720P 0.6 元/秒（北京刊例价）：<https://help.aliyun.cn/zh/model-studio/happywan>、<https://developer.aliyun.com/article/1797876>
