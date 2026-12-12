#!/usr/bin/env python3
"""同步 nxcmcc 索引仓库的上游元数据，并重新生成 README 表格。

单一真相源：data/repos.json
  - 人工维护字段：category / order / upstream / why / scenario / notes
  - 自动刷新字段：upstream_stars / license / lang / archived / ahead_by /
                  upstream_pushed / my_pushed

用法：
  python3 scripts/sync.py            # 拉取 + 写回 data/repos.json 与 README.md
  python3 scripts/sync.py --offline  # 不调 API，仅用本地数据重渲染 README
  python3 scripts/sync.py --check    # 只检查是否需要更新，有差异退出码 1

依赖：仅 Python 3.9+ 标准库。匿名调用限 60 次/小时，建议设置 GITHUB_TOKEN。
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path

# 某些环境（如 TUN 模式代理）IPv6 路径不可达，而 socket 默认会优先尝试 IPv6，
# 导致连接挂到超时。这里保留全部候选地址，仅把 IPv4 排到前面。
_real_getaddrinfo = socket.getaddrinfo


def _getaddrinfo_ipv4_first(host, port, family=0, type=0, proto=0, flags=0):
    infos = _real_getaddrinfo(host, port, family, type, proto, flags)
    return sorted(infos, key=lambda info: info[0] != socket.AF_INET)


socket.getaddrinfo = _getaddrinfo_ipv4_first

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "repos.json"
README_FILE = ROOT / "README.md"
API = "https://api.github.com"
OWNER = "nxcmcc"
UA = "nxcmcc-index-sync/1.0"
FORK_OWNER = OWNER  # 本账号的 fork 归属

CATEGORY_ORDER = ["推理服务", "微调与算子", "RAG与应用平台", "Agent框架", "模型与工具链", "推理集群", "归档"]
ARCHIVE_CATEGORY = "归档"


# --------------------------------------------------------------------------- API

def _token() -> str:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""


def api_get(path: str, *, retries: int = 4, quiet_404: bool = True):
    """GET {API}{path}，返回解析后的 JSON；404 返回 None；限流自动退避重试。"""
    headers = {"Accept": "application/vnd.github+json", "User-Agent": UA}
    token = _token()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for attempt in range(1, retries + 1):
        req = urllib.request.Request(API + path, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and quiet_404:
                return None
            if exc.code in (403, 429, 500, 502, 503, 504) and attempt < retries:
                wait = 2 ** attempt * 3
                print(f"  ! HTTP {exc.code} on {path}, retry in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise SystemExit(f"API 失败 {path}: HTTP {exc.code} {exc.reason}")
        except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:
            # 包含 RemoteDisconnected / 连接重置 / 超时：多数是代理或链路抖动，值得重试
            if attempt < retries:
                wait = 2 ** attempt * 3
                print(f"  ! {type(exc).__name__} on {path}, retry in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise SystemExit(f"网络错误 {path}: {exc}")
    return None


def refresh_entry(entry: dict) -> list[str]:
    """刷新单条记录，返回变更说明列表。"""
    name = entry["name"]
    changes: list[str] = []

    upstream = api_get(f"/repos/{entry['upstream']}")
    if not upstream:
        changes.append(f"{name}: 上游 {entry['upstream']} 不可访问，已跳过")
        return changes

    fields = {
        "upstream_stars": upstream.get("stargazers_count", 0),
        "license": (upstream.get("license") or {}).get("spdx_id") or "NOASSERTION",
        "lang": upstream.get("language"),
        "archived": bool(upstream.get("archived")),
        "upstream_pushed": (upstream.get("pushed_at") or "")[:10],
    }
    for key, value in fields.items():
        if entry.get(key) != value:
            changes.append(f"{name}.{key}: {entry.get(key)} -> {value}")
            entry[key] = value

    fork = api_get(f"/repos/{FORK_OWNER}/{name}")
    if fork:
        my_pushed = (fork.get("pushed_at") or "")[:10]
        if entry.get("my_pushed") != my_pushed:
            entry["my_pushed"] = my_pushed

        # fork 相对上游的领先/落后提交数。
        # ahead_by 是唯一能证明"我改过"的指标，会渲染进表格；
        # behind_by 只入库不渲染（fork 的定位是固定版本，落后属正常）。
        base = upstream.get("default_branch", "main")
        head = fork.get("default_branch", "main")
        cmp_data = api_get(
            f"/repos/{entry['upstream']}/compare/{base}...{FORK_OWNER}:{head}",
        )
        ahead = int((cmp_data or {}).get("ahead_by") or 0)
        if entry.get("ahead_by") != ahead:
            changes.append(f"{name}.ahead_by: {entry.get('ahead_by')} -> {ahead}")
            entry["ahead_by"] = ahead
        entry["behind_by"] = int((cmp_data or {}).get("behind_by") or 0)

    return changes


# ---------------------------------------------------------------------- rendering

def human_stars(count) -> str:
    if not isinstance(count, int):
        return "—"
    if count >= 1000:
        return f"{count / 1000:.1f}k"
    return str(count)


LICENSE_ALIASES = {
    "NOASSERTION": "自定义/附加条款",
    "NONE": "无许可文件",
}


def human_license(spdx) -> str:
    if not spdx:
        return "—"
    return LICENSE_ALIASES.get(spdx, spdx)


def esc(text: str) -> str:
    return (text or "—").replace("|", "\\|").replace("\n", " ")


# 能力标签：仅从公开文档推断，非实测结论。带 * 表示部分支持。
CAP_LABELS = [
    ("private", "私域"),
    ("fullstack", "全栈"),
    ("api", "API"),
    ("compress", "压缩"),
]


def cap_tags(entry: dict) -> str:
    caps = entry.get("caps") or {}
    if not caps:
        return "—"
    tags = []
    for key, label in CAP_LABELS:
        value = caps.get(key)
        if value in (True, "partial"):
            tags.append(label + ("*" if value == "partial" else ""))
    return " · ".join(tags) if tags else "—"


def render_row(entry: dict) -> str:
    project = f"[{entry['name']}]({entry['url']})"
    upstream = f"[{entry['upstream']}]({entry['upstream_url']}) ⭐{human_stars(entry.get('upstream_stars'))}"

    if entry.get("ahead_by"):
        upstream += f" · +{entry['ahead_by']} 提交"
    if entry.get("archived"):
        upstream += " · 🗄 已归档"

    row = (
        f"| {project} | {upstream} | {human_license(entry.get('license'))} "
        f"| {esc(entry.get('why'))} | {cap_tags(entry)} |"
    )
    if PUBLISH_SCENARIO:
        row += f" {esc(entry.get('scenario'))} |"
    return row


# 渲染开关：实践笔记（scenario）涉及真实案例与业务数据，**默认不公开**。
# 如需公开，改为 True 并确认字段内容已脱敏 —— 这是唯一的开关，不要绕过。
PUBLISH_SCENARIO = False

TABLE_HEADER = (
    "| 项目 | 上游 | 许可证 | 为什么收录 | 能力 |\n"
    "|---|---|---|---|---|"
)
TABLE_HEADER_WITH_SCENARIO = (
    "| 项目 | 上游 | 许可证 | 为什么收录 | 能力 | 实践 |\n"
    "|---|---|---|---|---|---|"
)

ARCHIVE_HEADER = "| 项目 | 说明 |\n|---|---|"


def build_block(category: str, entries: list[dict]) -> str:
    if not entries:
        return "（暂无条目）"
    if category == ARCHIVE_CATEGORY:
        rows = [f"| [{e['name']}]({e['url']}) | {esc(e.get('why'))} |" for e in entries]
        return "\n".join([ARCHIVE_HEADER, *rows])
    return "\n".join([TABLE_HEADER_WITH_SCENARIO if PUBLISH_SCENARIO else TABLE_HEADER,
                     *(render_row(e) for e in entries)])


def build_footer(entries: list[dict]) -> str:
    active = sum(1 for e in entries if e["category"] != ARCHIVE_CATEGORY)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f"<sub>Last updated: {today} · {active} indexed projects</sub>"


# ------------------------------------------------------------------------ README

BLOCK_RE = r"(<!-- sync:{key} -->)(.*?)(<!-- sync:end -->)"


def rewrite_readme(text: str, entries: list[dict]) -> str:
    grouped: "OrderedDict[str, list[dict]]" = OrderedDict()
    for entry in sorted(entries, key=lambda e: (CATEGORY_ORDER.index(e["category"])
                                                if e["category"] in CATEGORY_ORDER else 99,
                                                e.get("order", 99))):
        grouped.setdefault(entry["category"], []).append(entry)

    builders = {cat: (lambda c: lambda: build_block(c, grouped.get(c, [])))(cat)
                for cat in CATEGORY_ORDER}
    builders["footer"] = lambda: build_footer(entries)

    out = text
    for key, builder in builders.items():
        pattern = re.compile(BLOCK_RE.format(key=re.escape(key)), re.S)
        if not pattern.search(out):
            print(f"  ! README 缺少标记 <!-- sync:{key} -->，已跳过", file=sys.stderr)
            continue
        body = "\n" + builder() + "\n"
        out = pattern.sub(lambda m: f"{m.group(1)}{body}{m.group(3)}", out, count=1)
    return out


# --------------------------------------------------------------------------- main

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--offline", action="store_true", help="不调用 API，仅重渲染 README")
    parser.add_argument("--check", action="store_true", help="有差异则退出码 1，不写文件")
    args = parser.parse_args()

    entries: list[dict] = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    changes: list[str] = []

    if not args.offline:
        if not _token():
            print("! 未设置 GITHUB_TOKEN，使用匿名调用（60 次/小时上限）", file=sys.stderr)
        for idx, entry in enumerate(entries, 1):
            print(f"[{idx}/{len(entries)}] {entry['name']}", file=sys.stderr)
            changes.extend(refresh_entry(entry))
            time.sleep(0.15)

    new_data = json.dumps(entries, ensure_ascii=False, indent=2) + "\n"
    old_data = DATA_FILE.read_text(encoding="utf-8")
    new_readme = rewrite_readme(README_FILE.read_text(encoding="utf-8"), entries)
    old_readme = README_FILE.read_text(encoding="utf-8")

    dirty = []
    if new_data != old_data:
        dirty.append("data/repos.json")
    if new_readme != old_readme:
        dirty.append("README.md")

    if args.check:
        if dirty:
            print(f"需要更新：{', '.join(dirty)}")
            for line in changes[:30]:
                print(f"  - {line}")
            return 1
        print("已是最新，无需更新")
        return 0

    if not dirty:
        print("已是最新，无需更新")
        return 0

    DATA_FILE.write_text(new_data, encoding="utf-8")
    README_FILE.write_text(new_readme, encoding="utf-8")
    print(f"已更新：{', '.join(dirty)}")
    for line in changes[:30]:
        print(f"  - {line}")
    if len(changes) > 30:
        print(f"  ... 另有 {len(changes) - 30} 项变更")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
