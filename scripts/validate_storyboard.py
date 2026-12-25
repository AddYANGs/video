#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
轻量分镜校验器（标准库，Python 3.9+）

校验内容：
1. 顶层必填字段 / publish.ai_label
2. segments 基本结构、anchor 格式与顺序唯一性
3. 若提供 --catalog：component 存在且 status=approved（可用 --allow-beta 放宽）
4. 若提供 --claims：fact_refs 都能解析，且 claim 有 source_url/verified_by
5. 若提供 --assets：asset_refs 都能解析，且 license 非空
6. 若提供 --anchors：每个 anchor 都存在于 anchor_table.json

用法：
  python3 scripts/validate_storyboard.py episodes/2026-001/storyboard.json \
      --catalog components/catalog.json \
      --claims episodes/2026-001/claims.json \
      --assets episodes/2026-001/assets/ledger.json \
      --anchors episodes/2026-001/anchor_table.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys

ANCHOR_RE = re.compile(r"^\[\[[A-Za-z0-9_:.-]+\]\]$")
SEG_ID_RE = re.compile(r"^s[0-9]+$")
CLAIM_ID_RE = re.compile(r"^C-[0-9]+$")
VALID_ROLES = {"hook", "context", "evidence", "mechanism", "joke", "turn", "checklist", "outro"}
VALID_LABELS = {
    "含有AI生成内容",
    "含有虚构演绎内容",
    "含有营销信息",
    "内容为转载",
    "内容为个人观点",
    "无需标注",
}


def load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard")
    ap.add_argument("--catalog")
    ap.add_argument("--claims")
    ap.add_argument("--assets")
    ap.add_argument("--anchors")
    ap.add_argument("--allow-beta", action="store_true")
    args = ap.parse_args()

    errors = []
    warnings = []

    try:
        sb = load(args.storyboard)
    except Exception as e:
        print(f"FAIL: cannot read storyboard: {e}")
        return 1

    required_top = [
        "episode_id", "title", "platform", "aspect_ratio", "resolution", "fps",
        "language", "style_bible_version", "voice", "segments", "publish",
    ]
    for k in required_top:
        if k not in sb:
            errors.append(f"missing top-level field: {k}")

    publish = sb.get("publish") or {}
    if publish.get("ai_label") != "含有AI生成内容":
        errors.append("publish.ai_label must be '含有AI生成内容'")
    for lbl in publish.get("extra_labels", []) or []:
        if lbl not in VALID_LABELS:
            errors.append(f"invalid extra label: {lbl}")

    voice = sb.get("voice") or {}
    if voice.get("provider") == "seed-tts-3.0" and voice.get("clone_authorized") is False:
        warnings.append("voice.clone_authorized is false but provider is seed-tts-3.0 (ok if using built-in voice)")

    segments = sb.get("segments") or []
    if not segments:
        errors.append("segments is empty")

    catalog = None
    if args.catalog:
        catalog = load(args.catalog)
        if isinstance(catalog, dict):
            catalog = catalog.get("components", catalog)
        if not isinstance(catalog, list):
            errors.append("catalog must be a list or {'components': [...]}")
            catalog = []

    claims = None
    if args.claims:
        raw = load(args.claims)
        claims = {c["claim_id"]: c for c in (raw.get("claims", raw) if isinstance(raw, dict) else raw)}

    assets = None
    if args.assets:
        raw = load(args.assets)
        assets = {a["asset_id"]: a for a in (raw.get("assets", raw) if isinstance(raw, dict) else raw)}

    anchors = None
    if args.anchors:
        raw = load(args.anchors)
        anchors = set(raw.keys()) if isinstance(raw, dict) else {a["anchor"] for a in raw}

    seen_anchors = set()
    seen_seg_ids = set()

    for i, seg in enumerate(segments):
        sid = seg.get("segment_id")
        anchor = seg.get("anchor")
        prefix = f"segment[{i}] {sid or '?'}"
        if not sid or not SEG_ID_RE.match(sid):
            errors.append(f"{prefix}: invalid segment_id")
        if sid in seen_seg_ids:
            errors.append(f"{prefix}: duplicate segment_id")
        seen_seg_ids.add(sid)

        if not anchor or not ANCHOR_RE.match(anchor):
            errors.append(f"{prefix}: invalid anchor {anchor!r}")
        elif anchor in seen_anchors:
            errors.append(f"{prefix}: duplicate anchor {anchor}")
        seen_anchors.add(anchor)

        if anchors is not None and anchor not in anchors:
            errors.append(f"{prefix}: anchor {anchor} missing in anchor_table")

        if seg.get("role") not in VALID_ROLES:
            errors.append(f"{prefix}: invalid role {seg.get('role')!r}")
        if not seg.get("narration"):
            errors.append(f"{prefix}: empty narration")

        visual = seg.get("visual") or {}
        comp = visual.get("component")
        if not comp:
            errors.append(f"{prefix}: missing visual.component")
        if not visual.get("component_version"):
            errors.append(f"{prefix}: missing visual.component_version")
        if visual.get("gap") is True:
            warnings.append(f"{prefix}: marked as component gap (needs human decision)")

        if catalog is not None and comp:
            match = next((c for c in catalog if c.get("id") == comp), None)
            if not match:
                errors.append(f"{prefix}: component {comp!r} not in catalog")
            else:
                status = match.get("status")
                if status != "approved" and not (args.allow_beta and status == "beta"):
                    errors.append(f"{prefix}: component {comp!r} status={status!r} (need approved)")

        if claims is not None:
            for ref in visual.get("fact_refs", []) or []:
                if not CLAIM_ID_RE.match(str(ref)):
                    errors.append(f"{prefix}: invalid fact_ref {ref!r}")
                elif ref not in claims:
                    errors.append(f"{prefix}: fact_ref {ref} not found in claims")
                else:
                    c = claims[ref]
                    if not c.get("source_url"):
                        errors.append(f"{prefix}: claim {ref} missing source_url")
                    if c.get("verified_by") == "pending":
                        warnings.append(f"{prefix}: claim {ref} still pending verification")

        if assets is not None:
            for ref in visual.get("asset_refs", []) or []:
                if ref not in assets:
                    errors.append(f"{prefix}: asset_ref {ref} not found")
                elif not assets[ref].get("license"):
                    errors.append(f"{prefix}: asset {ref} missing license")

    # 数字/日期类叙事宜有 fact_refs（启发式，只警告）
    for seg in segments:
        nar = seg.get("narration", "")
        if re.search(r"\d", nar):
            refs = (seg.get("visual") or {}).get("fact_refs") or []
            if not refs:
                warnings.append(f"segment {seg.get('segment_id')}: narration has digits but no fact_refs")

    print(f"storyboard: {args.storyboard}")
    print(f"segments: {len(segments)}")
    if warnings:
        print(f"\nWARNINGS ({len(warnings)}):")
        for w in warnings:
            print("  -", w)
    if errors:
        print(f"\nERRORS ({len(errors)}):")
        for e in errors:
            print("  -", e)
        print("\nFAIL")
        return 1
    print("\nPASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
