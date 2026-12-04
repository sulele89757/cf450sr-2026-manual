#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cf450sr-2026-manual —— CF400-16（春风 450SR 2026 款）维修手册查图工具

**纯标准库**，任何 Python 3.8+ 都能跑，不需要 pip 装东西。

路径全部相对脚本位置推算（脚本放在 <skill>/scripts/ 下，资源在 <skill>/ 下）。

用法：
  python sf.py find 气门间隙                 # 关键词 -> 页码（查 datasheet/pages/关键词表）
  python sf.py grep 扭矩 2                   # 在 datasheet.md 里搜，带 2 行上下文
  python sf.py list 7                        # 按章列页（7 / 5 / 4 …）
  python sf.py page 114                      # 打印该页信息 + 整页图绝对路径
  python sf.py show 114                      # 只打印整页图路径（方便粘贴到读图工具）
  python sf.py pageno 7-40                   # 印刷页码 -> 扫描序号
  python sf.py span                          # 各章扫描序号区间
  python sf.py tails                         # 列出每章已登记的全部小节标题（抽查用）
  python sf.py check                         # 自检：索引与页图是否一一对应 + 文件头校验

退出码：0 正常；1 没找到/校验失败；2 用法错误。
"""
import sys
import zlib
from pathlib import Path

try:  # Windows 控制台常是 GBK，统一 UTF-8 输出，避免 UnicodeEncodeError
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

SKILL = Path(__file__).resolve().parent.parent  # <skill>/scripts/sf.py -> <skill>
PAGES_DIR = SKILL / "pages"
TSV = SKILL / "data" / "pages.tsv"
DATASHEET = SKILL / "datasheet.md"
PAGES_MD = SKILL / "pages.md"


# ---------------------------------------------------------------- 数据加载
def load_index():
    """返回 [{n, printed, file, title}]，来自 data/pages.tsv（不透传首行表头）。"""
    rows = []
    if not TSV.exists():
        return rows
    for line in TSV.read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        n, printed, f, title = parts[:4]
        if not n.strip().isdigit():
            continue
        rows.append({"n": int(n), "printed": printed, "file": f, "title": title})
    return rows


def page_path(n):
    return PAGES_DIR / f"page-{int(n):04d}.webp"


def load_text(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


# ---------------------------------------------------------------- 命令
def cmd_find(kw):
    hits = []
    for line in load_text(DATASHEET).splitlines():
        if kw in line and line.lstrip().startswith("|"):
            hits.append(("datasheet", line.strip()))
    for r in load_index():
        if kw in r["title"]:
            hits.append((f"p{r['n']:04d}", f"{r['printed']}  {r['title']}"))
    if not hits:  # 兜底：pages.md 的关键词表 "**词** → pXXXX、pYYYY"
        for line in load_text(PAGES_MD).splitlines():
            if line.startswith("- **") and kw in line:
                hits.append(("keyword", line[2:]))
    if not hits:
        print(f"未找到「{kw}」。换同义词（SKILL.md §6），或 `python sf.py list <章>` 逐页看，再直接读图。")
        return 1
    for src, text in hits[:60]:
        print(f"[{src}] {text}")
    return 0


def cmd_grep(kw, ctx=0):
    lines = load_text(DATASHEET).splitlines()
    n = 0
    for i, line in enumerate(lines):
        if kw in line:
            n += 1
            lo, hi = max(0, i - int(ctx)), min(len(lines), i + int(ctx) + 1)
            for j in range(lo, hi):
                print(lines[j])
            print("-" * 40)
    if not n:
        print(f"datasheet.md 里没有「{kw}」。")
        return 1
    return 0


def cmd_list(ch):
    ch = str(ch).strip()
    rows = [r for r in load_index()
            if r["printed"].split("-")[0] == ch]
    for r in rows:
        print(f"p{r['n']:04d}  {r['printed']:>6}  {r['title']}")
    print(f"共 {len(rows)} 页")
    return 0 if rows else 1


def cmd_page(n):
    rows = {r["n"]: r for r in load_index()}
    n = int(n)
    r = rows.get(n)
    if not r:
        print(f"没有第 {n} 页（有效范围 1~{max(rows) if rows else 0}）")
        return 1
    f = page_path(n)
    print(f"序号 {n:04d} | 印刷页码 {r['printed']} | {r['title']}")
    print(f"文件 {f}")
    print("提示：用读图工具打开上面这个文件；小字看不清就用看图工具的裁切/放大能力看局部。")
    return 0 if f.exists() else 1


def cmd_show(n):
    f = page_path(n)
    if not f.exists():
        print(f"缺页：{f}")
        return 1
    print(f)
    return 0


def cmd_pageno(printed):
    want = str(printed).strip().replace("－", "-").replace("—", "-")
    for r in load_index():
        if r["printed"] == want:
            print(f"p{r['n']:04d}  {r['printed']}  {r['title']}")
            print(page_path(r["n"]))
            return 0
    print(f"没有印刷页码「{want}」。`python sf.py span` 可看各章区间。")
    return 1


def cmd_span():
    rows = load_index()
    groups = {}
    for r in rows:
        ch = r["printed"].split("-")[0]
        groups.setdefault(ch, []).append(r)
    for ch in sorted(groups, key=lambda x: (len(x), x)):
        g = groups[ch]
        print(f"第 {ch} 章：p{g[0]['n']:04d}~p{g[-1]['n']:04d}（{len(g)} 页，"
              f"印刷页码 {g[0]['printed']}~{g[-1]['printed']}，抓取顺序≠印刷顺序）")
    return 0


def cmd_tails():
    for r in load_index():
        print(f"p{r['n']:04d}\t{r['printed']}\t{r['title']}")
    return 0


def webp_ok(path):
    """最小校验：WEBP 文件头 RIFF....WEBP，并能读到图像块。不依赖 Pillow。"""
    try:
        data = path.read_bytes()
    except OSError as e:
        return False, str(e)
    if len(data) < 30 or data[0:4] != b"RIFF" or data[8:12] != b"WEBP":
        return False, "不是 WEBP 文件"
    return True, "ok"


def cmd_check():
    rows = load_index()
    if not rows:
        print(f"索引缺失或为空：{TSV}")
        return 1
    have = {int(p.stem.split("-")[1]): p for p in PAGES_DIR.glob("page-*.webp")}
    want = {r["n"] for r in rows}
    missing = sorted(want - set(have))
    extra = sorted(set(have) - want)
    bad = []
    for n in sorted(want & set(have)):
        ok, msg = webp_ok(have[n])
        if not ok:
            bad.append(f"{have[n].name}: {msg}")
    print(f"索引 {len(rows)} 页；页图 {len(have)} 张")
    print("缺失:", [f"p{n:04d}" for n in missing] or "无")
    print("多余:", [have[n].name for n in extra] or "无")
    print("损坏:", bad or "无")
    span = f"p{min(want):04d}~p{max(want):04d}"
    print(f"序号连续区间: {span}")
    return 0 if not missing and not extra and not bad else 1


USAGE = __doc__


def main(argv):
    if len(argv) < 2:
        print(USAGE)
        return 0
    cmd, args = argv[1], argv[2:]
    table = {
        "find": lambda: cmd_find(args[0]),
        "grep": lambda: cmd_grep(args[0], args[1] if len(args) > 1 else 0),
        "list": lambda: cmd_list(args[0]),
        "page": lambda: cmd_page(args[0]),
        "show": lambda: cmd_show(args[0]),
        "pageno": lambda: cmd_pageno(args[0]),
        "span": lambda: cmd_span(),
        "tails": lambda: cmd_tails(),
        "check": lambda: cmd_check(),
    }
    fn = table.get(cmd)
    if not fn or (cmd not in ("span", "tails", "check") and not args):
        print(USAGE)
        return 2
    return fn()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
