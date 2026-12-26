#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""项目总控台状态收集器（仅 Python 3.9 标准库）。

扫描：
  - 主工作树（本脚本所在仓库根目录）
  - 子工作树目录：默认 <主工作树>/../../workspaces/<项目目录名>/
    （当前即 /Users/a1/orca/workspaces/视频制作/，可用环境变量 ORCA_WORKSPACES_DIR 覆盖）

读取每个子工作树的：
  - HANDOFF.md（优先）
  - state.json 或 episodes/*/state.json
  - episodes/*/tasks/*result*.md（只用于提取“下一步”提示）
  - git 分支 / 最新提交 / 标签 / 工作区状态
  - 主工作树的 pipeline.json 与 audio/final/manifest.json（锁定文件哈希校验）

输出（覆盖写入主工作树根目录）：
  - PROJECT_STATUS.md
  - project_state.json

不写死任何工位名称；新增子工作树目录会被自动纳入。读不到的文件优雅跳过。
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent

ENV_WORKSPACES = os.environ.get("ORCA_WORKSPACES_DIR", "").strip()
if ENV_WORKSPACES:
    WORKSPACES_DIR = Path(ENV_WORKSPACES).expanduser()
else:
    WORKSPACES_DIR = ROOT.parent.parent / "workspaces" / ROOT.name

STALE_HOURS = 72
GIT_TIMEOUT = 15

STATUS_LABELS = {
    "storyboard": "分镜与动效（已提交，待用户复审）",
    "lookdev_rejected_waiting_user": "质感样板 v0.1/v0.2 被用户否决，暂停待用户拍板",
    "waiting_user": "等待用户拍板",
    "rejected": "方案被否决，等待用户拍板",
    "teaser": "30 秒小样制作中",
    "audio": "配音与音乐",
    "publish": "发布阶段",
    "components": "组件实现",
    "qa": "QA",
}

APPROVAL_LABELS = {
    "approved": "已通过",
    "tentatively_approved": "暂定通过（待确认）",
    "pending": "待定",
    "rejected": "已否决",
}

HANDOFF_FIELDS = [
    "工位",
    "更新时间",
    "状态",
    "当前目标",
    "已完成",
    "产物路径",
    "已确认决策",
    "待拍板",
    "风险",
    "下一步",
    "最新提交",
]

HANDOFF_RE = re.compile(
    r"^\s*[-*]?\s*(?:#{1,4}\s*)?(" + "|".join(HANDOFF_FIELDS) + r")\s*[:：]\s*(.*)$"
)
HEADING_RE = re.compile(r"^\s*#{1,4}\s+(.*)$")


# ---------------------------------------------------------------- 基础工具


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        try:
            return path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return ""


def read_json(path: Path) -> Optional[Any]:
    if not path.is_file():
        return None
    try:
        return json.loads(read_text(path))
    except Exception:
        return None


def run_git(path: Path, *args: str) -> str:
    try:
        proc = subprocess.run(
            ["git", "-C", str(path), "-c", "core.quotepath=false", *args],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT,
        )
        if proc.returncode != 0:
            return ""
        return proc.stdout.decode("utf-8", errors="replace").strip()
    except Exception:
        return ""


def split_items(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        out: List[str] = []
        for item in value:
            out.extend(split_items(item))
        return out
    text = str(value).strip()
    if not text or text in ("无", "暂无", "没有", "-", "—"):
        return []
    parts = re.split(r"[\n；;]+", text)
    result = []
    for part in parts:
        item = part.strip(" -·\t")
        if item and item not in ("无", "暂无", "没有"):
            result.append(item)
    return result


def shorten(text: Any, limit: int = 180) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) > limit:
        s = s[: limit - 1] + "…"
    return s


def md_cell(text: Any, limit: int = 180) -> str:
    s = shorten(text, limit)
    s = s.replace("|", "\\|")
    return s


def dedupe(items: List[str]) -> List[str]:
    seen = set()
    out = []
    for item in items:
        key = item.strip()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(key)
    return out


def parse_time(value: str) -> Optional[datetime]:
    if not value:
        return None
    text = value.strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(text[: len(fmt) + 2], fmt)
            return dt.replace(tzinfo=timezone.utc)
        except Exception:
            pass
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


# ---------------------------------------------------------------- 解析文档


def parse_routing(root: Path) -> Dict[str, str]:
    """从 docs/20 的任务路由表读取 工位 -> 职责，避免在脚本里写死工位名。"""
    text = read_text(root / "docs" / "20-项目总控台使用说明.md")
    mapping: Dict[str, str] = {}
    if not text:
        return mapping
    header: Optional[List[str]] = None
    idx_name = idx_role = -1
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if header is None:
                if "工位" in cells and "职责" in cells:
                    header = cells
                    idx_name = cells.index("工位")
                    idx_role = cells.index("职责")
                continue
            if all(re.fullmatch(r":?-{2,}:?", c.replace(" ", "")) or c == "" for c in cells):
                continue
            if len(cells) > max(idx_name, idx_role) and idx_name >= 0 and idx_role >= 0:
                name = cells[idx_name].strip().strip("`")
                role = cells[idx_role].strip()
                if name and role:
                    mapping[name] = role
        else:
            header = None
            idx_name = idx_role = -1
    return mapping


def parse_handoff(path: Path) -> Dict[str, str]:
    text = read_text(path)
    if not text:
        return {}
    data: Dict[str, str] = {}
    current: Optional[str] = None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = HANDOFF_RE.match(line)
        if m:
            current = m.group(1)
            val = m.group(2).strip()
            if val:
                data[current] = val
            else:
                data.setdefault(current, "")
            continue
        hm = HEADING_RE.match(line)
        if hm:
            heading = hm.group(1).strip()
            current = heading if heading in HANDOFF_FIELDS else None
            continue
        if current and line.strip():
            existing = data.get(current, "")
            data[current] = (existing + "\n" + line.strip()).strip() if existing else line.strip()
    return data


def stage_label(stage: str) -> str:
    if not stage:
        return "未记录"
    key = stage.strip()
    if key in STATUS_LABELS:
        return STATUS_LABELS[key]
    lowered = key.lower()
    if "waiting_user" in lowered or "pending_user" in lowered:
        base = STATUS_LABELS.get(key, key.replace("_", " "))
        return base if base != key else f"{key.replace('_', ' ')}（等待用户拍板）"
    if "rejected" in lowered:
        return f"{key.replace('_', ' ')}（被否决，等待用户拍板）"
    return key.replace("_", " ")


def load_states(path: Path) -> List[Dict[str, Any]]:
    candidates: List[Path] = []
    root_state = path / "state.json"
    if root_state.is_file():
        candidates.append(root_state)
    episodes_dir = path / "episodes"
    if episodes_dir.is_dir():
        for p in sorted(episodes_dir.glob("*/state.json")):
            if p.is_file():
                candidates.append(p)
    states = []
    for p in candidates:
        data = read_json(p)
        if not isinstance(data, dict):
            continue
        try:
            mtime = p.stat().st_mtime
        except Exception:
            mtime = 0.0
        states.append(
            {
                "path": p,
                "rel": str(p.relative_to(path)),
                "mtime": mtime,
                "data": data,
            }
        )
    states.sort(key=lambda s: s["mtime"], reverse=True)
    return states


def latest_result_hint(path: Path) -> str:
    episodes_dir = path / "episodes"
    if not episodes_dir.is_dir():
        return ""
    files = [p for p in episodes_dir.glob("*/tasks/*result*.md") if p.is_file()]
    if not files:
        return ""
    try:
        files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    except Exception:
        pass
    text = read_text(files[0])
    if not text:
        return ""
    lines = text.splitlines()
    idx = None
    for i, line in enumerate(lines):
        if HEADING_RE.match(line) and "下一步" in line:
            idx = i + 1
            break
    if idx is None:
        for i, line in enumerate(lines):
            if "下一步" in line and ":" in line or "下一步" in line and "：" in line:
                idx = i
                break
    if idx is None:
        return ""
    collected: List[str] = []
    for line in lines[idx:]:
        s = line.strip()
        if not s:
            if collected:
                break
            continue
        if HEADING_RE.match(line) and collected:
            break
        s = re.sub(r"^[-*]\s*", "", s)
        s = re.sub(r"^\d+[.、]\s*", "", s)
        if s:
            collected.append(s)
        if len(collected) >= 2:
            break
    return shorten(" ".join(collected), 220)


def discover_artifacts(path: Path) -> List[str]:
    arts: List[str] = []
    episodes_dir = path / "episodes"
    notable = [
        "brief.json",
        "outline.md",
        "script.final.md",
        "script.md",
        "claims.json",
        "storyboard.json",
        "storyboard.review.md",
        "component_gaps.md",
        "state.json",
        "audio/final/manifest.json",
        "audio/final/anchor_table.json",
        "audio/final/mix.mp3",
    ]
    if episodes_dir.is_dir():
        for ep in sorted([d for d in episodes_dir.iterdir() if d.is_dir()]):
            for rel in notable:
                target = ep / rel
                if target.exists():
                    arts.append(str(target.relative_to(path)))
            for extra in ("previews", "lookdev", "audio/final"):
                target = ep / extra
                if target.is_dir():
                    arts.append(str(target.relative_to(path)) + "/")
    for top in ("style-bible", "components"):
        base = path / top
        if base.is_dir():
            arts.append(top + "/")
            seen_dirs = set()
            count = 0
            for p in sorted(base.rglob("*")):
                if p.is_file() and p.suffix in (".md", ".json"):
                    rel = str(p.relative_to(path))
                    if rel not in arts:
                        arts.append(rel)
                        count += 1
                if p.is_dir() and len(p.relative_to(base).parts) == 1:
                    rel_dir = str(p.relative_to(path)) + "/"
                    if rel_dir not in seen_dirs:
                        arts.append(rel_dir)
                        seen_dirs.add(rel_dir)
                if count >= 20:
                    break
    return dedupe(arts)


# ---------------------------------------------------------------- git 信息


def git_is_ancestor(path: Path, commit: str, ref: str = "HEAD") -> bool:
    try:
        proc = subprocess.run(
            ["git", "-C", str(path), "merge-base", "--is-ancestor", commit, ref],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=GIT_TIMEOUT,
        )
        return proc.returncode == 0
    except Exception:
        return False


def git_info(path: Path) -> Dict[str, Any]:
    branch = run_git(path, "rev-parse", "--abbrev-ref", "HEAD")
    head = run_git(path, "rev-parse", "--short", "HEAD")
    subject = run_git(path, "log", "-1", "--format=%s")
    commit_time = run_git(path, "log", "-1", "--format=%cI")
    porcelain = run_git(path, "status", "--porcelain")
    lines = [ln for ln in porcelain.splitlines() if ln.strip()]
    untracked: List[str] = []
    modified: List[str] = []
    for ln in lines:
        code = ln[:2]
        rel = ln[3:].strip()
        if rel.startswith('"') and rel.endswith('"'):
            rel = rel[1:-1]
        if code == "??":
            untracked.append(rel)
        else:
            modified.append(rel)
    ahead = behind = 0
    ab = run_git(path, "rev-list", "--left-right", "--count", "@{u}...HEAD")
    if ab and "\t" in ab:
        try:
            left, right = ab.split("\t")[:2]
            behind = int(left)
            ahead = int(right)
        except Exception:
            pass
    tags: Dict[str, str] = {}
    tag_names = run_git(path, "tag", "--list").splitlines()
    for t in tag_names[:30]:
        t = t.strip()
        if not t:
            continue
        h = run_git(path, "rev-list", "-n", "1", t)
        if h and git_is_ancestor(path, h.strip()):
            tags[t] = h[:7]
    return {
        "branch": branch,
        "head": head,
        "subject": subject,
        "commit_time": commit_time,
        "dirty": bool(lines),
        "untracked": untracked,
        "modified": modified,
        "ahead": ahead,
        "behind": behind,
        "tags": tags,
        "is_git": bool(branch or head),
    }


def commit_epoch(commit_time: str) -> Optional[float]:
    dt = parse_time(commit_time)
    return dt.timestamp() if dt else None


# ---------------------------------------------------------------- 采集子工作树


def discover_worktree_paths(root: Path) -> List[Path]:
    paths: List[Path] = []
    if not WORKSPACES_DIR.is_dir():
        return paths
    try:
        for child in sorted(WORKSPACES_DIR.iterdir()):
            if not child.is_dir():
                continue
            if (child / ".git").exists() or (child / "AGENTS.md").is_file():
                paths.append(child)
    except Exception:
        pass
    return paths


def collect_worktree(path: Path, is_main: bool, routing: Dict[str, str]) -> Dict[str, Any]:
    name = path.name if not is_main else "主工作树"
    g = git_info(path)
    states = load_states(path)
    handoff_path = path / "HANDOFF.md"
    handoff = parse_handoff(handoff_path) if handoff_path.is_file() else {}
    artifacts = discover_artifacts(path)
    state = states[0] if states else None

    pending: List[str] = []
    risks: List[str] = []
    flags: List[str] = []
    summary_parts: List[str] = []
    next_action = ""
    status_base = ""
    blocking = "无"
    updated_at = ""
    source = "git"
    approval_map: Dict[str, str] = {}
    stage = ""
    episode_id = ""

    if handoff:
        source = "HANDOFF.md"
        status_base = handoff.get("状态") or "状态待确认"
        goal = handoff.get("当前目标") or ""
        done = handoff.get("已完成") or ""
        if goal:
            summary_parts.append(goal)
        if done:
            summary_parts.append(done)
        pending = split_items(handoff.get("待拍板"))
        risks = split_items(handoff.get("风险"))
        next_action = handoff.get("下一步") or ""
        updated_at = handoff.get("更新时间") or ""
        artifacts = dedupe(artifacts + split_items(handoff.get("产物路径")))
        hc = handoff.get("最新提交") or ""
        if hc and g["head"] and hc.strip() not in ("未提交", "待补充", "无") and g["head"] not in hc:
            flags.append("回执与 git 提交不一致")
        if pending:
            blocking = "待人工拍板"
    elif state:
        source = state["rel"]
        st = state["data"]
        stage = str(st.get("stage") or "")
        episode_id = str(st.get("episode_id") or "")
        status_base = stage_label(stage)
        updated_at = str(st.get("updated_at") or "")
        approvals = st.get("approvals")
        if isinstance(approvals, dict):
            for k, v in approvals.items():
                approval_map[str(k)] = str(v)
            appr_text = "、".join(
                f"{k}={APPROVAL_LABELS.get(str(v), str(v))}" for k, v in approvals.items()
            )
            summary_parts.append(f"审批状态：{appr_text}")
        summary = f"{episode_id} 阶段：{status_base}" if episode_id else f"阶段：{status_base}"
        if summary_parts:
            summary += "；" + "；".join(summary_parts)
        next_action = str(st.get("next_task") or "")
        if not next_action:
            remaining = st.get("remaining_stages")
            if isinstance(remaining, list) and remaining:
                next_action = str(remaining[0])
        if isinstance(approvals, dict):
            for k, v in approvals.items():
                vs = str(v)
                if vs == "approved":
                    continue
                if vs == "tentatively_approved":
                    pending.append(f"{k} 暂定通过，待用户复审确认")
                elif vs == "pending":
                    pending.append(f"{k} 待人工终审/确认")
                else:
                    pending.append(f"{k}={vs}")
        if "waiting_user" in stage or "rejected" in stage or "暂停" in next_action or "等用户" in next_action:
            blocking = "等待用户拍板"
        state_artifacts = st.get("artifacts")
        if isinstance(state_artifacts, dict):
            for v in state_artifacts.values():
                artifacts.extend(split_items(v))
    else:
        source = "git"
        status_base = "已有产物、待补回执" if artifacts else "待补充"

    if is_main:
        responsibility = "项目总控台（维护总览、派活、收摘要、刷新总控台）"
    else:
        responsibility = routing.get(name, "待补充（见 docs/20 路由表）")

    # 通用：未提交改动
    if g["dirty"]:
        flags.append("工作区有未提交改动")
        sample = (g["modified"] + g["untracked"])[:5]
        risks.append(
            f"工作区有未提交改动：修改 {len(g['modified'])} / 未跟踪 {len(g['untracked'])} 项"
            + (f"（{'、'.join(sample)}）" if sample else "")
        )
        if blocking == "无":
            blocking = "未提交改动待确认"

    # 通用：缺少回执
    if not handoff and not state and not is_main:
        flags.append("缺少 HANDOFF.md/state.json")
        risks.append("缺少 HANDOFF.md 与 state.json 回执，状态待确认")
        pending.append("缺少 HANDOFF.md/state.json 回执，需补规范回执")
        if blocking == "无":
            blocking = "缺少规范回执"

    # 通用：是否长时间未更新
    newest_ts: Optional[float] = None
    for candidate in (handoff_path, state["path"] if state else None):
        if candidate is not None and candidate.is_file():
            try:
                ts = candidate.stat().st_mtime
                if newest_ts is None or ts > newest_ts:
                    newest_ts = ts
            except Exception:
                pass
    if newest_ts is None:
        newest_ts = commit_epoch(g.get("commit_time", ""))
    if newest_ts is not None:
        age_hours = (datetime.now().timestamp() - newest_ts) / 3600.0
        if age_hours > STALE_HOURS:
            flags.append(f"超过 {STALE_HOURS} 小时未更新")
            risks.append(f"最近更新时间约 {int(age_hours)} 小时前（超过 {STALE_HOURS} 小时）")

    # 通用：摘要兜底
    if handoff or state:
        summary = "；".join(
            [p for p in ([f"{episode_id} 阶段：{status_base}" if episode_id else ""] if state else []) + summary_parts if p]
        )
        if not summary:
            summary = status_base
    else:
        if artifacts:
            summary = f"工作树内有产物 {len(artifacts)} 项：{'、'.join(artifacts[:4])}；无 HANDOFF/state 回执，详情待补充。"
        else:
            summary = "工作树内未发现本期 HANDOFF/state/产物记录，状态待补充。"
    if not summary:
        summary = "待补充"
    if not next_action:
        hint = latest_result_hint(path)
        if hint:
            next_action = f"参考最近任务回执：{hint}"
        else:
            next_action = "待补充（请该工位更新 HANDOFF.md）"
    if not updated_at:
        updated_at = g.get("commit_time", "") or ""

    # 最终状态文本
    status_text = status_base
    if flags:
        if "状态待确认" in status_text:
            if not all(f in status_text for f in flags):
                status_text += "（" + "；".join(flags) + "）"
        else:
            status_text = f"{status_text}；状态待确认（{'；'.join(flags)}）"

    pending = dedupe(pending)
    risks = dedupe(risks)
    artifacts = dedupe(artifacts)

    return {
        "name": name,
        "path": str(path),
        "branch": g["branch"],
        "head": g["head"],
        "head_subject": g["subject"],
        "commit_time": g["commit_time"],
        "tags": g["tags"],
        "responsibility": responsibility,
        "status": status_text,
        "status_base": status_base,
        "updated_at": updated_at,
        "summary": shorten(summary, 400),
        "artifacts": artifacts,
        "pending": pending,
        "risks": risks,
        "next_action": shorten(next_action, 400),
        "blocking": blocking,
        "dirty": g["dirty"],
        "modified_count": len(g["modified"]),
        "untracked_count": len(g["untracked"]),
        "source": source,
        "is_main": is_main,
        "episode_id": episode_id,
        "stage": stage,
        "approval_map": approval_map,
    }


# ---------------------------------------------------------------- 校验与汇总


def verify_locked_files(root: Path) -> Dict[str, Any]:
    manifests = sorted(root.glob("episodes/*/audio/final/manifest.json"))
    if not manifests:
        return {"checked": False, "ok": None, "files": [], "note": "未找到 audio/final/manifest.json"}
    manifest_path = manifests[-1]
    data = read_json(manifest_path)
    if not isinstance(data, dict):
        return {"checked": False, "ok": None, "files": [], "note": "manifest.json 无法解析"}
    try:
        episode_dir = manifest_path.parents[2]
    except Exception:
        episode_dir = root
    files_info = data.get("files")
    results: List[Dict[str, Any]] = []
    all_ok = True
    any_checked = False
    if isinstance(files_info, dict):
        for key, info in files_info.items():
            if not isinstance(info, dict):
                continue
            rel = info.get("path")
            expected = info.get("sha256")
            if not rel or not expected:
                continue
            fp = Path(str(rel))
            if not fp.is_absolute():
                fp = episode_dir / str(rel)
            entry: Dict[str, Any] = {
                "name": str(key),
                "path": str(fp),
                "expected": str(expected),
                "exists": fp.is_file(),
            }
            if not fp.is_file():
                entry["status"] = "missing"
                any_checked = True
                # 明确被 .gitignore / 本地归档的文件缺失只记录，不算篡改
                if info.get("git_tracked") is False:
                    entry["ignored_missing"] = True
                    entry["status"] = "missing_local_archive"
                else:
                    all_ok = False
            else:
                try:
                    h = hashlib.sha256(fp.read_bytes()).hexdigest()
                    entry["actual"] = h
                    entry["match"] = h == str(expected)
                    entry["status"] = "ok" if entry["match"] else "mismatch"
                    any_checked = True
                    if not entry["match"]:
                        all_ok = False
                except Exception:
                    entry["status"] = "unreadable"
                    any_checked = True
                    all_ok = False
            results.append(entry)
    return {
        "checked": any_checked,
        "ok": all_ok if any_checked else None,
        "manifest": str(manifest_path),
        "version": data.get("version"),
        "status": data.get("status"),
        "duration_sec": data.get("duration_sec"),
        "line_count": data.get("line_count"),
        "files": results,
    }


def component_gap_stats(paths: List[Path]) -> Optional[Dict[str, Any]]:
    for path in paths:
        if not path:
            continue
        for p in sorted(path.glob("episodes/*/component_gaps.md")):
            text = read_text(p)
            if not text:
                continue
            m_pending = re.search(r"(\d+)\s*句(?:使用)?待验收", text)
            m_approved = re.search(r"(\d+)\s*句使用已批准组件", text)
            if m_pending or m_approved:
                return {
                    "path": str(p),
                    "pending_components": int(m_pending.group(1)) if m_pending else None,
                    "approved_components": int(m_approved.group(1)) if m_approved else None,
                    "note": shorten(
                        next((ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")), ""),
                        160,
                    ),
                }
    return None


def collect_all() -> Dict[str, Any]:
    now = datetime.now().astimezone()
    routing = parse_routing(ROOT)
    main_info = collect_worktree(ROOT, True, routing)
    sub_paths = discover_worktree_paths(ROOT)
    worktrees = [collect_worktree(p, False, routing) for p in sub_paths]

    pipeline = read_json(ROOT / "pipeline.json")
    if not isinstance(pipeline, dict):
        pipeline = {}
    archive_pending = [
        str(x).strip()
        for x in (pipeline.get("archive_pending_decisions") or [])
        if str(x).strip()
    ]
    doc_sync_notes = [
        str(x).strip()
        for x in (pipeline.get("doc_sync_notes") or [])
        if str(x).strip()
    ]
    confirmed_decisions = pipeline.get("confirmed_decisions")
    if not isinstance(confirmed_decisions, list):
        confirmed_decisions = []

    # 收集所有 state.json（主工作树 + 子工作树）用于判定最新状态 / 阶段不一致
    all_states: List[Dict[str, Any]] = []
    for p in [ROOT] + sub_paths:
        wt_name = p.name if p != ROOT else "主工作树"
        for s in load_states(p):
            all_states.append(
                {
                    "worktree": wt_name,
                    "path": s["path"],
                    "rel": s["rel"],
                    "mtime": s["mtime"],
                    "data": s["data"],
                }
            )
    all_states.sort(key=lambda s: s["mtime"], reverse=True)
    latest_state = all_states[0] if all_states else None

    main_state_entry = next((s for s in all_states if s["worktree"] == "主工作树"), None)
    latest_data = latest_state["data"] if latest_state else {}
    main_data = main_state_entry["data"] if main_state_entry else {}

    approvals: Dict[str, str] = {}
    if isinstance(main_data.get("approvals"), dict):
        for k, v in main_data["approvals"].items():
            approvals[str(k)] = str(v)
    if isinstance(latest_data.get("approvals"), dict):
        for k, v in latest_data["approvals"].items():
            approvals[str(k)] = str(v)

    episode_id = str(latest_data.get("episode_id") or main_data.get("episode_id") or "")
    current_state_stage = str(latest_data.get("stage") or main_data.get("stage") or "")
    stage_text = stage_label(current_state_stage)

    # 当前 pipeline 阶段推断
    pipeline_stage_id = pipeline.get("current_stage_id") or ""
    lowered_stage = current_state_stage.lower()
    if "lookdev" in lowered_stage or "teaser" in lowered_stage:
        pipeline_stage_id = "teaser_30s"
    elif "storyboard" in lowered_stage:
        pipeline_stage_id = "storyboard_motion"
    elif "script" in lowered_stage:
        pipeline_stage_id = "fact_script"
    elif "topic" in lowered_stage:
        pipeline_stage_id = "topic"
    elif "audio" in lowered_stage or "mix" in lowered_stage:
        pipeline_stage_id = "audio_music"
    elif "component" in lowered_stage:
        pipeline_stage_id = "components"
    elif "qa" in lowered_stage:
        pipeline_stage_id = "qa"
    elif "publish" in lowered_stage:
        pipeline_stage_id = "publish"

    stages = pipeline.get("stages") if isinstance(pipeline.get("stages"), list) else []
    stage_by_id = {
        str(s.get("id")): s for s in stages if isinstance(s, dict) and s.get("id")
    }
    current_stage_obj = stage_by_id.get(pipeline_stage_id) or {}
    current_stage_name = str(current_stage_obj.get("name") or pipeline_stage_id or "未记录")
    episode_label = episode_id or "当前项目"
    if latest_state and latest_state.get("path"):
        try:
            parent_name = Path(latest_state["path"]).parent.name
            if parent_name and parent_name != "episodes":
                episode_label = parent_name
        except Exception:
            pass
    current_stage = f"{episode_label} · {current_stage_name}：{stage_text}"

    next_action = str(latest_data.get("next_task") or "")
    if not next_action:
        next_action = str(current_stage_obj.get("notes") or "待补充")
    if not next_action:
        next_action = "待补充"

    # 待用户拍板事项
    pending_decisions: List[str] = []
    gates = pipeline.get("gates") if isinstance(pipeline.get("gates"), list) else []
    gate_status: List[Dict[str, Any]] = []
    for gate in gates:
        if not isinstance(gate, dict):
            continue
        key = str(gate.get("approval_key") or "")
        val = approvals.get(key, "未记录")
        passed = val == "approved"
        gate_entry = {
            "id": gate.get("id"),
            "stage_id": gate.get("stage_id"),
            "approval_key": key,
            "description": gate.get("description"),
            "required": gate.get("required", True),
            "approval": val,
            "passed": passed,
        }
        gate_status.append(gate_entry)
        if passed:
            continue
        desc = str(gate.get("description") or gate.get("id") or key)
        stage_obj = stage_by_id.get(str(gate.get("stage_id"))) or {}
        note = str(stage_obj.get("notes") or "").strip() if stage_obj.get("status") in ("blocked", "pending") else ""
        note = re.sub(r"^当前阻塞[：:]\s*", "", note)
        if val == "tentatively_approved":
            text = f"{desc}（{key}=tentatively_approved，待用户确认）"
        elif val == "未记录":
            text = f"{desc}（{key} 未记录）"
        else:
            text = f"{desc}（{key}={val}）"
        if note:
            text += f"；当前说明：{note}"
        pending_decisions.append(text)

    if "waiting_user" in lowered_stage or "rejected" in lowered_stage:
        pending_decisions.append(
            f"最新工位状态：{episode_id} {stage_text}；需用户拍板后才能继续（下一步见下）"
        )
    gate_keys = {str(g.get("approval_key") or "") for g in gates if isinstance(g, dict)}
    for wt in worktrees:
        for item in wt["pending"]:
            if any(word in item for word in ("回执", "未提交", "状态待确认", "待补充")):
                continue
            if any(k and k in item for k in gate_keys):
                continue
            text = f"{wt['name']}：{item}"
            if text not in pending_decisions:
                pending_decisions.append(text)
    for item in archive_pending:
        if item not in pending_decisions:
            pending_decisions.append(item)
    pending_decisions = dedupe(pending_decisions)

    # 风险
    risks: List[str] = []
    locked = verify_locked_files(ROOT)
    if locked.get("checked") and locked.get("ok") is False:
        bad = [
            f"{f.get('name')}({f.get('status')})"
            for f in locked.get("files", [])
            if f.get("status") in ("mismatch", "missing", "unreadable")
            and not f.get("ignored_missing")
        ]
        risks.append(f"锁定文件哈希校验异常：{'、'.join(bad) or '未知'}；请立即停下核对 manifest")
    missing_receipt: List[str] = []
    for wt in worktrees:
        if wt["dirty"]:
            detail = f"修改 {wt['modified_count']} / 未跟踪 {wt['untracked_count']}"
            risks.append(f"工作区有未提交改动：{wt['name']}（{detail}）")
        if not wt["is_main"] and "缺少 HANDOFF.md/state.json" in wt["status"]:
            missing_receipt.append(wt["name"])
    if missing_receipt:
        risks.append("缺少 HANDOFF.md/state.json 规范回执（状态待确认）：" + "、".join(missing_receipt))
    # 多处 state 阶段不一致
    stage_by_wt: List[Tuple[str, str]] = []
    for s in all_states:
        st = str(s["data"].get("stage") or "")
        if st:
            stage_by_wt.append((s["worktree"], st))
    distinct_stages = {st for _, st in stage_by_wt}
    if len(distinct_stages) > 1:
        detail = "；".join(f"{name} stage={st}" for name, st in stage_by_wt)
        latest_wt = latest_state["worktree"] if latest_state else ""
        risks.append(
            f"多处 state.json 阶段不一致（{detail}）；以最新修改的 {latest_wt} 为准，主工作树 state.json 可能未同步。"
        )

    gap_stats = component_gap_stats(
        [Path(latest_state["path"]).parents[2] if latest_state else ROOT, ROOT]
    )
    if gap_stats:
        parts = []
        if gap_stats.get("pending_components") is not None:
            parts.append(f"{gap_stats['pending_components']} 句主组件仍为缺口组件，待人工验收")
        if gap_stats.get("approved_components") is not None:
            parts.append(f"{gap_stats['approved_components']} 句使用已批准组件")
        if parts:
            risks.append("组件缺口：" + "；".join(parts) + "（来源 component_gaps.md）")

    if current_stage_obj.get("status") == "blocked":
        note = re.sub(r"^当前阻塞[：:]\s*", "", str(current_stage_obj.get("notes") or "").strip())
        if note:
            risks.append(f"当前阶段阻塞：{note}")

    remaining = latest_data.get("remaining_stages")
    if isinstance(remaining, list):
        risks.append("后续阶段仍有 " + str(len(remaining)) + " 项待完成（详见 project_state.json 的 remaining_stages）")

    for note in doc_sync_notes:
        risks.append(f"文档不同步（以仓库实际状态为准，不覆盖旧文档）：{note}")

    risks.append("锁定文件禁止修改：script.final.md、audio/final/、claims.json、四张视觉锚点；禁止自动发布、禁止 push。")
    risks.append("各子工位完成派活后必须更新自己工作树根目录的 HANDOFF.md（或 state.json）并 git commit；总控只维护总控台文件。")
    risks = dedupe(risks)

    # pipeline 输出
    pipeline_out = {
        "source": "pipeline.json",
        "version": pipeline.get("version"),
        "updated_at": pipeline.get("updated_at"),
        "principles": pipeline.get("principles", []),
        "stage_mapping_note": pipeline.get("stage_mapping_note"),
        "confirmed_decisions": confirmed_decisions,
        "current_stage_id": pipeline_stage_id,
        "stages": [],
        "gates": gate_status,
        "approvals": approvals,
    }
    for st in stages:
        if not isinstance(st, dict):
            continue
        entry = dict(st)
        runtime_status = str(st.get("status") or "pending")
        if st.get("id") == pipeline_stage_id and (
            "waiting_user" in lowered_stage or "rejected" in lowered_stage
        ):
            runtime_status = "blocked"
        entry["runtime_status"] = runtime_status
        if st.get("approval_key"):
            entry["approval"] = approvals.get(str(st.get("approval_key")), "未记录")
        pipeline_out["stages"].append(entry)

    # 输出 worktrees（仅子工作树）
    worktrees_out = []
    for wt in worktrees:
        worktrees_out.append(
            {
                "name": wt["name"],
                "path": wt["path"],
                "branch": wt["branch"],
                "head": wt["head"],
                "head_subject": wt["head_subject"],
                "commit_time": wt["commit_time"],
                "tags": wt["tags"],
                "responsibility": wt["responsibility"],
                "status": wt["status"],
                "summary": wt["summary"],
                "artifacts": wt["artifacts"],
                "pending": wt["pending"],
                "risks": wt["risks"],
                "next_action": wt["next_action"],
                "blocking": wt["blocking"],
                "dirty": wt["dirty"],
                "modified_count": wt["modified_count"],
                "untracked_count": wt["untracked_count"],
                "source": wt["source"],
                "updated_at": wt["updated_at"],
            }
        )

    result = {
        "updated_at": now.isoformat(timespec="seconds"),
        "project": "视频制作",
        "episode": episode_label,
        "episode_id": episode_id,
        "archive_source": "docs/21-旧主对话要点归档.md",
        "project_goal": pipeline.get("project_goal"),
        "episode_baseline": pipeline.get("episode_baseline"),
        "stage_mapping_note": pipeline.get("stage_mapping_note"),
        "locked_baseline": pipeline.get("locked_baseline"),
        "known_facts": pipeline.get("known_facts", []),
        "decision_log": pipeline.get("decision_log", []),
        "doc_sync_notes": doc_sync_notes,
        "next_step_recommendations": pipeline.get("next_step_recommendations", []),
        "confirmed_decisions": confirmed_decisions,
        "current_stage": current_stage,
        "current_stage_id": pipeline_stage_id,
        "next_action": next_action,
        "pending_decisions": pending_decisions,
        "risks": risks,
        "approvals": approvals,
        "remaining_stages": remaining if isinstance(remaining, list) else [],
        "main_worktree": {
            "name": main_info["name"],
            "path": main_info["path"],
            "branch": main_info["branch"],
            "head": main_info["head"],
            "head_subject": main_info["head_subject"],
            "head_note": "生成时 HEAD；提交总控台文件后会变化，以 git log -1 为准",
            "status": main_info["status"],
            "dirty": main_info["dirty"],
            "source": main_info["source"],
            "summary": main_info["summary"],
            "artifacts": main_info["artifacts"],
        },
        "worktrees": worktrees_out,
        "pipeline": pipeline_out,
        "locked_files": locked,
        "component_gaps": gap_stats,
        "scan": {
            "main_worktree": str(ROOT),
            "workspaces_dir": str(WORKSPACES_DIR),
            "worktree_count": len(worktrees_out),
            "state_files": [
                {
                    "worktree": s["worktree"],
                    "path": str(s["path"]),
                    "stage": s["data"].get("stage"),
                    "updated_at": s["data"].get("updated_at"),
                }
                for s in all_states
            ],
        },
    }
    return result


# ---------------------------------------------------------------- Markdown


def render_markdown(state: Dict[str, Any]) -> str:
    updated = state.get("updated_at", "")
    lines: List[str] = []
    lines.append("# 项目总控台 · PROJECT_STATUS")
    lines.append("")
    lines.append("> 本文件由 `scripts/collect_project_status.py` 自动生成；总控维护，子工位不要直接修改。")
    lines.append(f"> 最近更新时间：{updated}")
    lines.append(
        f"> 扫描范围：主工作树 `{state['main_worktree']['path']}` + 子工作树目录 `{state['scan']['workspaces_dir']}`（共 {len(state['worktrees'])} 个子工作树）"
    )
    lines.append("> 已合并 `docs/21-旧主对话要点归档.md` 中仍然有效的内容；过时或与仓库冲突项未覆盖，见风险清单与总控汇报。")
    lines.append("")

    lines.append("## 一、项目目标与当前阶段")
    lines.append("")
    if state.get("project_goal"):
        lines.append(f"- 项目目标：{state['project_goal']}")
    baseline = state.get("episode_baseline") or {}
    if isinstance(baseline, dict) and baseline:
        fmt = baseline.get("format") or ""
        count = baseline.get("line_count")
        dur = baseline.get("duration_sec")
        detail = "，".join(
            x for x in [
                fmt,
                f"{count} 句" if count is not None else "",
                f"总时长 {dur}s" if dur is not None else "",
            ] if x
        )
        lines.append(f"- 首期：{baseline.get('episode') or state.get('episode')}（{detail}）")
    lines.append(f"- 当前项目/期数：{state.get('episode') or '2026-001'}")
    lines.append(f"- 当前阶段：{state.get('current_stage')}")
    if state.get("stage_mapping_note"):
        lines.append(f"- 阶段映射说明：{state['stage_mapping_note']}")
    lines.append(f"- 下一步：{state.get('next_action')}")
    approvals = state.get("approvals") or {}
    if approvals:
        appr = "、".join(
            f"{k}={APPROVAL_LABELS.get(str(v), str(v))}" for k, v in approvals.items()
        )
        lines.append(f"- 审批状态：{appr}")
    gates = state.get("pipeline", {}).get("gates", [])
    if gates:
        gate_text = "；".join(
            f"{'✅' if g.get('passed') else '⏳'} {g.get('description')}（{g.get('approval')}）"
            for g in gates
        )
        lines.append(f"- 人工闸门：{gate_text}")
    mw = state.get("main_worktree", {})
    lines.append(
        f"- 主工作树：分支 `{mw.get('branch') or '?'}`，状态：{'有未提交改动' if mw.get('dirty') else '干净'}（主工作树 HEAD 以 `git log -1` 为准，避免生成文件自引用）"
    )
    locked = state.get("locked_files") or {}
    if locked.get("checked") and locked.get("ok") is True:
        lines.append(
            f"- 锁定文件校验：通过（manifest {locked.get('version') or '?'} / {locked.get('status') or '?'}；script.final、claims、audio/final 等哈希一致）"
        )
    elif locked.get("checked") and locked.get("ok") is False:
        lines.append("- 锁定文件校验：**异常**（详见风险与 project_state.json）")
    else:
        lines.append("- 锁定文件校验：未执行（缺少可读 manifest）")
    lines.append("")

    lines.append("## 二、当前基线（锁定文件与硬规则）")
    lines.append("")
    lb = state.get("locked_baseline") or {}
    if isinstance(lb, dict) and lb:
        lines.append("### 锁定文件与依据")
        for key, label in (
            ("script", "定稿脚本"),
            ("audio", "定稿音频"),
            ("claims", "事实台账"),
            ("style_anchors", "视觉锚点"),
        ):
            if lb.get(key):
                lines.append(f"- {label}：{lb[key]}")
        for key, title in (
            ("palette", "锁定色板"),
            ("visual_rules", "主视觉与工具人硬规则"),
            ("special_shots", "特殊镜头铁律"),
            ("subtitle_rules", "字幕规则"),
            ("prohibitions", "通用禁止"),
        ):
            items = lb.get(key)
            if isinstance(items, list) and items:
                lines.append(f"### {title}")
                for item in items:
                    lines.append(f"- {item}")
    else:
        lines.append("- 暂无")
    lines.append("")

    lines.append(f"## 三、子工位状态表（共 {len(state['worktrees'])} 个）")
    lines.append("")
    lines.append("| 工位 | 职责 | 最新状态 | 最新 git 提交 | 下一步 | 阻塞 |")
    lines.append("|---|---|---|---|---|---|")
    for wt in state["worktrees"]:
        tags = wt.get("tags") or {}
        tag_text = ""
        if tags:
            tag_text = "；标签 " + "、".join(f"{k}→{v}" for k, v in list(tags.items())[:3])
        commit_text = f"{wt.get('head') or '?'} · {wt.get('head_subject') or ''}{tag_text}"
        lines.append(
            "| {name} | {role} | {status} | {commit} | {next} | {blocking} |".format(
                name=md_cell(wt.get("name"), 30),
                role=md_cell(wt.get("responsibility"), 60),
                status=md_cell(wt.get("status"), 120),
                commit=md_cell(commit_text, 110),
                next=md_cell(wt.get("next_action"), 140),
                blocking=md_cell(wt.get("blocking"), 60),
            )
        )
    lines.append("")

    lines.append("## 四、待拍板事项与已确认决策")
    lines.append("")
    pending = state.get("pending_decisions") or []
    if pending:
        for item in pending:
            lines.append(f"- {item}")
    else:
        lines.append("- 暂无")
    lines.append("")
    confirmed = state.get("confirmed_decisions") or []
    if confirmed:
        lines.append("### 已由用户拍板（记录，不再待定）")
        for item in confirmed:
            if isinstance(item, dict):
                date = item.get("date") or ""
                name = item.get("item") or ""
                decision = item.get("decision") or ""
                owner = item.get("owner") or ""
                text = f"{date} · {name}：{decision}"
                if owner:
                    text += f"（跟进：{owner}）"
                lines.append(f"- {text}")
            else:
                lines.append(f"- {item}")
        lines.append("")

    lines.append("## 五、当前风险和注意事项")
    lines.append("")
    risks = state.get("risks") or []
    if risks:
        for item in risks:
            lines.append(f"- {item}")
    else:
        lines.append("- 暂无")
    lines.append("")

    lines.append("## 六、关键事实、历史决策与建议")
    lines.append("")
    known_facts = state.get("known_facts") or []
    decision_log = state.get("decision_log") or []
    recommendations = state.get("next_step_recommendations") or []
    if known_facts:
        lines.append("### 已知关键事实")
        for item in known_facts:
            lines.append(f"- {item}")
        lines.append("")
    if decision_log:
        lines.append("### 历史决策记录")
        for item in decision_log:
            lines.append(f"- {item}")
        lines.append("")
    if recommendations:
        lines.append("### 下一步建议（来自归档，供参考）")
        for item in recommendations:
            lines.append(f"- {item}")
        lines.append("")
    if not (known_facts or decision_log or recommendations):
        lines.append("- 暂无")
        lines.append("")

    lines.append("## 七、最近更新时间")
    lines.append("")
    lines.append(f"- {updated}")
    lines.append("- 子工位完成派活后，请更新各自工作树根目录的 `HANDOFF.md`（或 `state.json`）并 git commit；总控随后运行 `python3 scripts/collect_project_status.py` 刷新本文件。")
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- main


def main() -> int:
    state = collect_all()
    status_path = ROOT / "PROJECT_STATUS.md"
    state_path = ROOT / "project_state.json"
    try:
        state_path.write_text(
            json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        status_path.write_text(render_markdown(state), encoding="utf-8")
    except Exception as exc:  # pragma: no cover
        print(f"[collect_project_status] 写入失败：{exc}", file=sys.stderr)
        return 1
    print(
        "[collect_project_status] 已刷新：\n"
        f"  - {status_path}\n"
        f"  - {state_path}\n"
        f"  当前阶段：{state.get('current_stage')}\n"
        f"  子工作树：{len(state.get('worktrees', []))} 个；待拍板：{len(state.get('pending_decisions', []))} 项；风险：{len(state.get('risks', []))} 项"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
