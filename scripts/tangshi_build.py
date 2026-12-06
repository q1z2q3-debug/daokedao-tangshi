# -*- coding: utf-8 -*-
"""《润泽说 道可道之唐诗》课页装配器（055 起通用）。

给定的数据（scripts/data_055_064.py）→ 线谱 SVG（两版）＋字源 SVG（三字）＋
docs/lessonNNN.html ＋ 课/第NNN课-篇名.html ＋ 提示词 txt。
页面 head 一律取 docs/lesson030.html 的 <body 之前整段，正文按 054 的体例拼。
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ZS_CSS = """<defs><style>
      .paper{fill:#f7f4ec}
      .glyph{fill:#1f2328;font-family:"Noto Serif CJK SC","Songti SC",serif}
      .lab{fill:#5b5f66;font-family:"Noto Serif CJK SC","Songti SC",serif;font-size:20px;letter-spacing:2px}
      .cap{fill:#2b2f36;font-family:"Noto Serif CJK SC","Songti SC",serif;font-size:26px;letter-spacing:4px}
      .cap2{fill:#5b5f66;font-family:"Noto Serif CJK SC","Songti SC",serif;font-size:19px;letter-spacing:1.5px}
      .thin{fill:none;stroke:#a89e8c;stroke-width:2}
    </style></defs>"""


def ziyuan_svg(ch, title, parts, lines):
    """一字一图：左部件卡、右大字、下四行说明。parts=[(部件,标注), ...] 1~3 个。"""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 700" role="img" aria-label="{ch}字字源图">',
         ZS_CSS,
         '<rect class="paper" width="1000" height="700"/>',
         f'  <text class="cap" x="60" y="64" font-size="26" text-anchor="start" letter-spacing="4">{title}</text>',
         '  <line class="thin" x1="60" y1="86" x2="940" y2="86"/>']
    x0 = 92 if len(parts) == 2 else (72 if len(parts) == 3 else 200)
    for i, (p, lab) in enumerate(parts):
        x = x0 + i * 180
        o.append(f'  <rect x="{x}" y="170" width="116" height="116" rx="10" fill="none" stroke="#c9bfa9" stroke-width="2"/>')
        o.append(f'  <text class="glyph" x="{x+58}" y="250" font-size="64" text-anchor="middle">{p}</text>')
        o.append(f'  <text class="lab" x="{x+58}" y="322" font-size="18" text-anchor="middle" letter-spacing="1">{lab}</text>')
        if i < len(parts) - 1:
            o.append(f'  <text class="lab" x="{x+148:.1f}" y="248" font-size="30" text-anchor="middle">＋</text>')
    o.append('  <text class="lab" x="600" y="250" font-size="54" text-anchor="middle">＝</text>')
    o.append(f'  <text class="glyph" x="800" y="370" font-size="210" text-anchor="middle">{ch}</text>')
    ys = [548, 584, 644, 680]
    for y, t in zip(ys, lines):
        o.append(f'  <text class="cap2" x="60" y="{y}" font-size="20" text-anchor="start" letter-spacing="1.5">{t}</text>')
    o.append('</svg>')
    return "\n".join(o)


def head():
    s = open(os.path.join(ROOT, "docs/lesson030.html"), encoding="utf-8").read()
    return s[:s.index("<body")]


def wrap2svg(path, cls):
    """读 SVG 去掉 XML 头，补 class。"""
    s = open(path, encoding="utf-8").read()
    s = re.sub(r'^<\?xml[^>]*\?>\s*', '', s)
    return s.replace("<svg ", f'<svg class="{cls}" ', 1)


def page(d, score_path, zs_path):
    cn = d["cn"]
    tags = "".join(f'<span class="tag">{t}</span>' for t in d["tags"])
    kid = d["kid"]
    what = "\n".join(f"  <p>{p}</p>" for p in kid["what"])
    steps = "\n".join(f'    <li><b>{a}</b>{b}</li>' for a, b in kid["steps"])
    zis = "\n".join(f'    <div class="zibox"><span class="z">{c}</span><span class="s">{s}</span></div>'
                    for c, s in kid["zi"])
    par = d["par"]
    why = "\n".join(f"  <p>{p}</p>" for p in par["why"])
    struct = "\n".join(f'  <tr><td class="k">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in par["struct"])
    liu = "\n".join(f'  <tr><td class="k">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in par["liujue"])
    diao = "\n".join(f'  <tr><td class="k">{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in par["diao"])
    qs = "\n".join(f'  <li>{q}<span class="ans">要点：{a}</span></li>' for q, a in par["questions"])
    cuo = "\n".join(f"  <p>{c}</p>" for c in par["cuo"])
    zyp = "\n".join(f"  <p>{p}</p>" for p in par["ziyuan"])
    if par.get("tili"):
        t_t, t_ps = par["tili"]
        tili = (f"  <h2>这一课的体例</h2>\n  <h3>{t_t}</h3>\n"
                + "\n".join(f"  <p>{p}</p>" for p in t_ps))
    else:
        tili = ""
    fig = (f'  <figure class="fig"><img class="svgfig" src="fig/{d["img"]}" alt="{d["title"]} · {d["imgcap"]}">'
           f'<figcaption>{d["title"]} · {d["imgcap"]}</figcaption></figure>\n') if d.get("img") else ""
    body = f'''<body class="v-kid"><div class="page">

<div class="top"><span>润泽说 道可道之唐诗 · 蒙学</span><span>第{cn}课</span></div>
<h1>{d["title"]}</h1>
<div class="byline">唐 · {d["author"]}　｜　{d["form"]}</div>
<div class="tags">{tags}</div>

<div class="tabs">
  <button data-v="kid" class="on">儿童版</button>
  <button data-v="parent">家长版</button>
  <button data-v="both">对读</button>
  <button data-v="kid" onclick="window.print()">打印</button>
</div>

<div class="wrap2">

<section class="v-kid kid">
  <div class="kk">儿 童 版</div>
  <div class="poem scorebox">
{wrap2svg(score_path, "tonefig")}
<div class="biglink"><a href="fig/{d["title"]}-声调线谱.svg" target="_blank" rel="noopener">全句一张 ↗</a></div>
<div class="audiorow"><audio controls preload="metadata" src=""></audio><div class="audlab">跟 读 · 一 句 一 停 ， 留 给 你 跟</div></div>
  </div>

{fig}
  <h2>这首诗在说什么</h2>
{what}

  <h2>现在做三件事</h2>
  <ul class="steps">
{steps}
  </ul>

  <h2>问你一句</h2>
  <p>{kid["ask"][0]}</p>
  <p>{kid["ask"][1]}</p>

  <h2>认三个字</h2>
  <div class="zirow">
{zis}
  </div>

  <h2>你来画</h2>
  <div class="draw">{kid["draw"]}</div>
</section>

<section class="v-parent par">
  <div class="pp">家 长 版 · 讲 义</div>

  <h2>为什么第{d["ord"]}首是它</h2>
{why}

{tili}
  <h2>结构：{par["structname"]}</h2>
  <table>
  <thead><tr><th>句</th><th>写什么</th><th>作用</th></tr></thead>
  <tbody>
{struct}
  </tbody></table>
  <p>{par["structnote"]}</p>

  <h2>六觉谱</h2>
  <table>
  <thead><tr><th>觉</th><th>诗中落点</th><th>怎么带</th></tr></thead>
  <tbody>
{liu}
  </tbody></table>

  <h2>调型与念法</h2>
  <table>
  <thead><tr><th>句</th><th>平仄</th><th>怎么念</th></tr></thead>
  <tbody>
{diao}
  </tbody></table>
  <p>{par["yun"]}</p>

  <h2>四问与答案要点</h2>
  <ol>
{qs}
  </ol>

  <h2>诗眼</h2>
  <p>{par["shiyan"]}</p>

  <h2>字源</h2>
  <div class="gloss">
{zyp}
  </div>
  <figure class="fig">
{wrap2svg(zs_path, "svgfig")}
  </figure>

  <h2>易错三处</h2>
{cuo}

  <h2>生活一练</h2>
  <p>{par["lian"]}</p>

  <h2>主图提示词（3:4）</h2>
  <div class="pl"><h3>{par["prompt"][0]}</h3><div class="meta">一课一主图 · 3:4 · 供后续生图</div><pre>{par["prompt"][1]}</pre></div>
</section>

</div>

<div class="foot">润泽说 道可道之唐诗 · 蒙学读本 · 第{cn}课 · {d["title"]}</div>
</div>
<script>
document.querySelectorAll('.tabs button[data-v]').forEach(b=>{{
  b.addEventListener('click',()=>{{
    const v=b.dataset.v;
    if(b.hasAttribute('onclick'))return;
    document.body.className='v-'+v;
    document.querySelectorAll('.tabs button').forEach(x=>x.classList.remove('on'));
    b.classList.add('on');
  }});
}});
</script>
</body></html>'''
    return head() + body


def source_page(d, score_embed_path, zs_embed_path):
    """源文版：无音轨，图走 ../docs/fig/。"""
    s = page(d, score_embed_path, zs_embed_path)
    s = re.sub(r'<div class="audiorow">.*?</div></div>', '</div>', s, flags=re.S)
    s = s.replace('src="fig/', 'src="../docs/fig/').replace('href="fig/', 'href="../docs/fig/')
    return s