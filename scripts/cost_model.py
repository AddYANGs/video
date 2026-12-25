#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 代码视频流水线成本估算（2026-12-25 价格）

用法：
    python3 scripts/cost_model.py
    python3 scripts/cost_model.py --duration 180 --complexity 1.2
    python3 scripts/cost_model.py --episodes-per-month 8 --gpt-write-mult 1.0

说明：
- 基准 Token 结构来自 EcoVid 论文（2026-11，Remotion，60 个中英题目平均）：
  90 秒教育讲解视频：总 Token 243K = 未缓存输入 56K + 缓存输入 161K + 输出 25.9K，平均 13.3 次调用。
- 这里按视频时长线性缩放（再乘 complexity），用于量级估算，不是精确账单。
- GPT-6.3 Astra 标准价：输入 $8/M、缓存输入 $0.40/M、输出 $40/M、30 分钟缓存写入 $10/M；
  超过 272K 输入触发长上下文（$16/$0.80/$60）；Batch 半价；Fast 2 倍。
- 缓存写入量没有公开的逐任务数据，用 gpt_write_mult 表示“缓存写入 Token 相对未缓存输入的倍数”，
  默认给出 0 / 1 / 2 三档作为低/中/高。
- DeepSeek V4.1 Flash 官方价（人民币）：闲时缓存命中 ¥0.02/M、输入 ¥1/M、输出 ¥4/M；高峰翻倍。
- Seed TTS 3.0：约 ¥1.5/万字符；按 250–300 字/分钟约 ¥0.04–0.08/分钟，这里默认 ¥0.06/分钟。
- 汇率按 1 USD = 7.2 CNY 估算。
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass

USD_CNY = 7.2

# 90 秒基准 Token 结构（EcoVid Table 9，Remotion，Ours）
BASE = {
    "total": 243_000,
    "uncached": 56_000,
    "cached": 161_000,
    "output": 25_900,
    "calls": 13.3,
}
BASE_SECONDS = 90.0

PRICES = {
    # USD / 1M tokens
    "gpt63": {
        "input": 8.0,
        "cached": 0.40,
        "output": 40.0,
        "cache_write": 10.0,  # 30-minute cache write
        "long_input": 16.0,
        "long_cached": 0.80,
        "long_output": 60.0,
    },
    # CNY / 1M tokens, off-peak / peak
    "deepseek_offpeak": {"input": 1.0, "cached": 0.02, "output": 4.0, "cache_write": 0.0},
    "deepseek_peak": {"input": 2.0, "cached": 0.04, "output": 8.0, "cache_write": 0.0},
    # CNY / 1M tokens (not used by default; EcoVid baseline for reference)
    "qwen38_medium": {"input": 1.6, "cached": 0.16, "output": 6.4, "cache_write": 0.0},
}

# Hybrid profile: GPT handles the "critical" share (script / research / QA)
# Fractions are of the 90s baseline token components.
GPT_SHARE_DEFAULT = {
    "uncached": 25_000 / 56_000,
    "cached": 80_000 / 161_000,
    "output": 12_000 / 25_900,
}


@dataclass
class TokenProfile:
    uncached: float
    cached: float
    output: float
    calls: float

    @property
    def total(self) -> float:
        return self.uncached + self.cached + self.output


def scaled_profile(duration_sec: float, complexity: float) -> TokenProfile:
    scale = (duration_sec / BASE_SECONDS) * complexity
    return TokenProfile(
        uncached=BASE["uncached"] * scale,
        cached=BASE["cached"] * scale,
        output=BASE["output"] * scale,
        calls=BASE["calls"] * scale,
    )


def cost_model(
    profile: TokenProfile,
    prices: dict,
    write_mult: float = 0.0,
    long_context: bool = False,
) -> float:
    """Return cost in the currency of `prices` (USD for gpt63, CNY for deepseek)."""
    in_price = prices.get("long_input", prices["input"]) if long_context else prices["input"]
    cached_price = prices.get("long_cached", prices["cached"]) if long_context else prices["cached"]
    out_price = prices.get("long_output", prices["output"]) if long_context else prices["output"]
    cost = (
        profile.uncached * in_price
        + profile.cached * cached_price
        + profile.output * out_price
        + (profile.uncached * write_mult) * prices.get("cache_write", 0.0)
    ) / 1_000_000.0
    return cost


def split_profile(profile: TokenProfile, shares: dict) -> tuple[TokenProfile, TokenProfile]:
    gpt = TokenProfile(
        uncached=profile.uncached * shares["uncached"],
        cached=profile.cached * shares["cached"],
        output=profile.output * shares["output"],
        calls=profile.calls * 0.45,
    )
    ds = TokenProfile(
        uncached=profile.uncached - gpt.uncached,
        cached=profile.cached - gpt.cached,
        output=profile.output - gpt.output,
        calls=profile.calls - gpt.calls,
    )
    return gpt, ds


def fmt_usd(x: float) -> str:
    return f"${x:,.2f}" if x >= 0.01 else f"${x:.4f}"


def fmt_cny(x: float) -> str:
    return f"¥{x:,.2f}" if x >= 0.01 else f"¥{x:.4f}"


def episode_costs(duration_sec: float, complexity: float, write_mult: float):
    profile = scaled_profile(duration_sec, complexity)
    results = {}

    # GPT only: low/mid/high over write_mult 0 / write_mult / 2*write_mult
    gpt_costs = []
    for mult in (0.0, write_mult, write_mult * 2.0):
        gpt_costs.append(cost_model(profile, PRICES["gpt63"], write_mult=mult))
    results["gpt_only"] = gpt_costs

    # Hybrid: GPT for critical, DeepSeek off-peak for engineering
    gpt_prof, ds_prof = split_profile(profile, GPT_SHARE_DEFAULT)
    hybrid_costs_usd = []
    for mult in (0.0, write_mult, write_mult * 2.0):
        gpt_cost = cost_model(gpt_prof, PRICES["gpt63"], write_mult=mult)
        ds_cost_cny = cost_model(ds_prof, PRICES["deepseek_offpeak"])
        hybrid_costs_usd.append(gpt_cost + ds_cost_cny / USD_CNY)
    results["hybrid"] = hybrid_costs_usd

    # DeepSeek only (off-peak)
    ds_off = cost_model(profile, PRICES["deepseek_offpeak"])
    ds_peak = cost_model(profile, PRICES["deepseek_peak"])
    results["deepseek"] = (ds_off, ds_peak)

    # Video QA / keyframe QA (not included in above)
    video_tokens = (404 * 2 + 20) * duration_sec  # 2fps frames + audio
    keyframe_tokens = 404 * 9
    results["video_qa_usd"] = video_tokens * PRICES["gpt63"]["input"] / 1_000_000
    results["keyframe_qa_usd"] = keyframe_tokens * PRICES["gpt63"]["input"] / 1_000_000

    # TTS: ~0.06 CNY/min
    results["tts_cny"] = duration_sec / 60.0 * 0.06
    results["profile"] = profile
    return results


def print_section(title: str):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def main():
    ap = argparse.ArgumentParser(description="AI 代码视频成本估算")
    ap.add_argument("--duration", type=float, default=None, help="单条时长（秒）")
    ap.add_argument("--complexity", type=float, default=1.0, help="复杂度系数，默认 1.0")
    ap.add_argument("--gpt-write-mult", type=float, default=1.0,
                    help="缓存写入 Token / 未缓存输入 Token，默认 1.0（低档=0，高档=2x）")
    ap.add_argument("--episodes-per-month", type=int, default=30,
                    help="每月条数，默认 30（用于月度表）")
    ap.add_argument("--tts-per-minute", type=float, default=0.06, help="TTS 元/分钟，默认 0.06")
    args = ap.parse_args()

    durations = [args.duration] if args.duration else [90, 180, 300]

    print("\n价格与假设（2026-12-25）")
    print("-" * 78)
    print("GPT-6.3 Astra 标准 API：输入 $8/M、缓存输入 $0.40/M、输出 $40/M、30分钟缓存写入 $10/M")
    print("  >272K 输入触发长上下文：输入 $16/M、缓存输入 $0.80/M、输出 $60/M；Batch 半价；Fast 2x")
    print("DeepSeek V4.1 Flash：闲时 缓存命中 ¥0.02/M、输入 ¥1/M、输出 ¥4/M；高峰 2x")
    print("Seed TTS 3.0：约 ¥1.5/万字符（约 ¥0.035–0.08/分钟）")
    print("基准 Token 结构（EcoVid 90s）：总 243K = 未缓存输入 56K + 缓存输入 161K + 输出 25.9K，13.3 次调用")
    print("缓存写入倍数：低 0 / 中 %.2f / 高 %.2f（相对未缓存输入）" % (args.gpt_write_mult, args.gpt_write_mult * 2))
    print("汇率：1 USD = %.1f CNY" % USD_CNY)
    print("注意：这是量级估算；实际请以账单与自测 Token 为准。")

    print_section("1) 单条成本（含缓存写入低/中/高三档）")
    print(f"{'时长':>6} {'模式':<14} {'低':>12} {'中':>12} {'高':>12} {'说明'}")
    print("-" * 78)
    for d in durations:
        r = episode_costs(d, args.complexity, args.gpt_write_mult)
        low, mid, high = r["gpt_only"]
        print(f"{int(d):>4}s {'全 GPT-6.3':<14} {fmt_usd(low):>12} {fmt_usd(mid):>12} {fmt_usd(high):>12} API 标准价")
        low, mid, high = r["hybrid"]
        print(f"{int(d):>4}s {'混合(GPT+DS)':<14} {fmt_usd(low):>12} {fmt_usd(mid):>12} {fmt_usd(high):>12} GPT 关键段 + DS 工程")
        off, peak = r["deepseek"]
        print(f"{int(d):>4}s {'全 DeepSeek':<14} {fmt_cny(off):>12} {fmt_cny(peak):>12} {'':>12} 闲时 / 高峰")
        print(f"{'':>6} 配音 TTS: {fmt_cny(r['tts_cny'])}（约）；视频 QA: {fmt_usd(r['video_qa_usd'])}；关键帧 QA: {fmt_usd(r['keyframe_qa_usd'])}")
        print("-" * 78)

    example_d = args.duration or 90
    print_section(f"2) 成本构成（以 {int(example_d)} 秒、混合方案、缓存写入中档为例）")
    p = scaled_profile(example_d, args.complexity)
    gpt_prof, ds_prof = split_profile(p, GPT_SHARE_DEFAULT)
    gpt_cost = cost_model(gpt_prof, PRICES["gpt63"], write_mult=args.gpt_write_mult)
    ds_cost = cost_model(ds_prof, PRICES["deepseek_offpeak"])
    print(f"GPT 部分：未缓存 {gpt_prof.uncached/1000:.1f}K × $8/M + 缓存 {gpt_prof.cached/1000:.1f}K × $0.40/M + 输出 {gpt_prof.output/1000:.1f}K × $40/M + 缓存写入 {gpt_prof.uncached*args.gpt_write_mult/1000:.1f}K × $10/M")
    print(f"        = {fmt_usd(gpt_cost)}")
    print(f"DS 部分：未缓存 {ds_prof.uncached/1000:.1f}K × ¥1/M + 缓存 {ds_prof.cached/1000:.1f}K × ¥0.02/M + 输出 {ds_prof.output/1000:.1f}K × ¥4/M")
    print(f"        = {fmt_cny(ds_cost)}（≈ {fmt_usd(ds_cost/USD_CNY)}）")
    tts_cny = example_d / 60.0 * 0.06
    print(f"合计：{fmt_usd(gpt_cost + ds_cost/USD_CNY)} / 条（另加 TTS ≈ {fmt_cny(tts_cny)}、关键帧 QA ≈ $0.03）")

    print_section("3) 月度成本（按 %d 条/月，缓存写入中档）" % args.episodes_per_month)
    print(f"{'时长':>6} {'模式':<14} {'单条':>12} {'月度':>14} {'备注'}")
    print("-" * 78)
    for d in durations:
        r = episode_costs(d, args.complexity, args.gpt_write_mult)
        mid = r["gpt_only"][1]
        print(f"{int(d):>4}s {'全 GPT-6.3':<14} {fmt_usd(mid):>12} {fmt_usd(mid*args.episodes_per_month):>14} API")
        mid = r["hybrid"][1]
        print(f"{int(d):>4}s {'混合(GPT+DS)':<14} {fmt_usd(mid):>12} {fmt_usd(mid*args.episodes_per_month):>14} API")
        off, _ = r["deepseek"]
        print(f"{int(d):>4}s {'全 DeepSeek':<14} {fmt_cny(off):>12} {fmt_cny(off*args.episodes_per_month):>14} API 闲时")
        print("-" * 78)

    print_section("4) 订阅 vs API：Codex Plus 产能估算（仅 GPT-6.3 调用）")
    print("Plus $20/月：5 小时窗口估计 18–150 条本地消息（GPT-6.3 Astra），另有周限额，且与 ChatGPT 共享额度。")
    print("这里把“每期调用次数”近似为“消息数”，只做量级参考。")
    print(f"{'时长':>6} {'调用/条':>8} {'条/5h（低–高）':>20} {'5h 最多条数（低/高）':>24}")
    print("-" * 78)
    for d in durations:
        calls = scaled_profile(d, args.complexity).calls
        lo = 18.0 / calls
        hi = 150.0 / calls
        print(f"{int(d):>4}s {calls:>8.1f} {lo:>8.2f} – {hi:<8.2f} {lo:>14.2f} / {hi:<6.2f}")
    print("提示：Pro 100（$100/月）目前无 5 小时限额、保留周限额；若实测月 API 费 > $100 或需要无人值守，再评估 Pro。")
    print("提示：ChatGPT Plus 不包含 API；API 与订阅分开计费。第三方中转/共享账号被禁止。")

    print_section("5) API 月费 vs 订阅的直观比较（仅按单条 API 成本）")
    for plan_name, plan_cost in [("Plus $20", 20.0), ("Pro 100 $100", 100.0)]:
        print(f"\n{plan_name}：")
        for d in durations:
            r = episode_costs(d, args.complexity, args.gpt_write_mult)
            mid = r["hybrid"][1]
            monthly = mid * args.episodes_per_month
            verdict = "API 更省" if monthly < plan_cost else "订阅更省（若不超额度）"
            print(f"  {int(d)}s × {args.episodes_per_month} 条/月：混合 API ≈ {fmt_usd(monthly)}；{plan_name} = ${plan_cost:.0f}/月 → {verdict}")
    print("\n注意：以上没有把订阅的交互式打磨/研究价值、额度限制、ChatGPT 使用折算进去；仅作决策起点。")

    if args.duration:
        r = episode_costs(args.duration, args.complexity, args.gpt_write_mult)
        print_section("6) 自定义参数结果")
        print(f"duration={args.duration}s, complexity={args.complexity}, episodes/month={args.episodes_per_month}")
        print(f"GPT-only low/mid/high: {[fmt_usd(x) for x in r['gpt_only']]}")
        print(f"Hybrid low/mid/high: {[fmt_usd(x) for x in r['hybrid']]}")
        print(f"DeepSeek off/peak: {fmt_cny(r['deepseek'][0])} / {fmt_cny(r['deepseek'][1])}")
        print(f"Video QA: {fmt_usd(r['video_qa_usd'])}, keyframes QA: {fmt_usd(r['keyframe_qa_usd'])}, TTS: {fmt_cny(r['tts_cny'])}")


if __name__ == "__main__":
    main()
