# -*- coding: utf-8 -*-
"""全量重装：make_lessons → 回填音轨 → 回填主图 → 守门自检。

make_lessons.py 会整页重写 055 起的课页，音轨 base64 与 <figure class="fig"> 主图
都会被清空。凡重跑过 make_lessons，必须紧接着跑本脚本，否则线上会出现
“页面在、但点了没声音/没图”的静默故障（v1.6.0 踩过一次）。

用法：
    python3 scripts/rebuild_all.py            # 全量
    python3 scripts/rebuild_all.py --lessons 95,96
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/user/.doubao/agent_mode/workspace/.user_skills/daokedao-poem-audio/scripts")
import poem_audio as pa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import data_055_059, data_060_064, data_065_069, data_070_074  # noqa: E402
import data_075_079, data_080_084  # noqa: E402
try:
    import data_085_089, data_090_094, data_095_099  # noqa: E402
    _L = data_055_059.L + data_060_064.L + data_065_069.L + data_070_074.L + \
        data_075_079.L + data_080_084.L + data_085_089.L + data_090_094.L + data_095_099.L
except ImportError:
    _L = data_055_059.L + data_060_064.L + data_065_069.L + data_070_074.L + \
        data_075_079.L + data_080_084.L

META = {d["n"]: (d["title"], d["par"]["prompt"][0]) for d in _L}
H2 = "<h2>这首诗在说什么</h2>"


def embed_audio(c):
    g = glob.glob(f"音频/第{c}课-*-跟读.mp3")
    if not g:
        return f"{c} 无 mp3"
    page = f"docs/lesson{c}.html"
    pa.embed(page, g[0])
    return f"{c} 音轨 {os.path.getsize(page)//1024}KB"


def fill_fig(c):
    if c not in META:
        return f"{c} 无元数据"
    title, short = META[c]
    img = f"docs/fig/主图-{c}-{title}.jpg"
    if not os.path.exists(img):
        return f"{c} 待图"
    alt = f"{title} · {short}"
    fig_doc = (f'  <figure class="fig"><img class="svgfig" src="fig/主图-{c}-{title}.jpg" '
               f'alt="{alt}"><figcaption>{alt}</figcaption></figure>\n\n')
    fig_src = fig_doc.replace('src="fig/', 'src="../docs/fig/')
    done = []
    for path, fig in ((f"docs/lesson{c}.html", fig_doc), (f"课/第{c}课-{title}.html", fig_src)):
        if not os.path.exists(path):
            continue
        s = open(path, encoding="utf-8").read()
        if re.search(r'fig/主图-', s):
            continue
        if H2 not in s:
            done.append(f"{path} 缺锚点")
            continue
        open(path, "w", encoding="utf-8").write(s.replace(H2, fig + H2, 1))
        done.append(os.path.basename(path))
    return f"{c} 主图 {'/'.join(done) if done else '已在' }"


def audit():
    bad = []
    for f in sorted(glob.glob("docs/lesson0*.html")):
        s = open(f, encoding="utf-8").read()
        if "data:audio/mpeg;base64" not in s:
            bad.append(f)
        if '{"' in s or "{{" in s or "__PACKAGE__" in s:
            bad.append(f + "(占位符)")
    return bad


if __name__ == "__main__":
    only = None
    if "--lessons" in sys.argv:
        only = [f"{int(x):03d}" for x in sys.argv[sys.argv.index("--lessons") + 1].split(",")]
    for c in (only or sorted(META)):
        print(embed_audio(c))
        print(fill_fig(c))
    bad = audit()
    print("守门：", "全部通过" if not bad else bad)
    sys.exit(1 if bad else 0)