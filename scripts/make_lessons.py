# -*- coding: utf-8 -*-
"""批量生成课页：python3 scripts/make_lessons.py [--only 055,056]

对每课产出：
  docs/fig/<篇名>-声调线谱.svg      正图（带题、带落款）
  docs/fig/<篇名>-声调线谱-内嵌.svg 内嵌版（去题，页面用）
  docs/fig/<字>-字源.svg            三字字源（首字内嵌、余二入 fig）
  docs/lesson0NN.html               线上页（音轨留 <audio> 占位）
  课/第0NN课-<篇名>.html            源文（无音轨）
  课/第0NN课-<篇名>-配图提示词.txt
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from pinyin_tone_score import build as build_score  # noqa: E402
import tangshi_build as tb  # noqa: E402
import data_055_059 as d1  # noqa: E402
import data_060_064 as d2  # noqa: E402
import data_065_069 as d3  # noqa: E402
import data_070_074 as d4  # noqa: E402
import data_075_079 as d5  # noqa: E402
import data_080_084 as d6  # noqa: E402
import data_085_089 as d7  # noqa: E402
import data_090_094 as d8  # noqa: E402
import data_095_099 as d9  # noqa: E402

LESSONS = d1.L + d2.L + d3.L + d4.L + d5.L + d6.L + d7.L + d8.L + d9.L
FIG = os.path.join(ROOT, "docs", "fig")
KE = os.path.join(ROOT, "课")


def one(d):
    title = d["title"]
    figdir = FIG
    # 1. 线谱两版
    p_full = os.path.join(figdir, f"{title}-声调线谱.svg")
    p_emb = os.path.join(figdir, f"{title}-声调线谱-内嵌.svg")
    build_score(title, d["cn"], d["lines"], p_full)
    build_score(title, d["cn"], d["lines"], p_emb, embed=True)
    # 2. 字源三图
    paths = []
    for ch, t, parts, lines in d["zs"]:
        p = os.path.join(figdir, f"{ch}-字源.svg")
        open(p, "w", encoding="utf-8").write(tb.ziyuan_svg(ch, t, parts, lines))
        paths.append(p)
    # 3. 页面
    html = tb.page(d, p_emb, paths[0])
    open(os.path.join(ROOT, "docs", f"lesson{d['n']}.html"), "w", encoding="utf-8").write(html)
    # 4. 源文
    src = tb.source_page(d, p_emb, paths[0])
    open(os.path.join(KE, f"第{d['n']}课-{title}.html"), "w", encoding="utf-8").write(src)
    # 5. 提示词
    txt = (f"【口径】一课一主图 · 3:4 · 孩子可入画（侧脸或背影，不画正脸）。\n"
           f"【课号】第{d['n']}课 · {title}（唐 · {d['author']}）\n"
           f"【入册】docs/fig/主图-{d['n']}-{title}.jpg（裁底 8%、宽 1000、JPEG q86）\n\n"
           + d["par"]["prompt"][1] + "\n")
    open(os.path.join(KE, f"第{d['n']}课-{title}-配图提示词.txt"), "w", encoding="utf-8").write(txt)
    return len(html)


if __name__ == "__main__":
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    for d in LESSONS:
        if only and d["n"] not in only:
            continue
        n = one(d)
        print(f"{d['n']} {d['title']}  page {n/1024:.0f} KB")