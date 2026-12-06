# -*- coding: utf-8 -*-
"""055 起批量拼装跟读音轨：题两报 → 逐句（2.2s）→ 连读（0.5s）→ 留白。

用法：python3 scripts/pipe_batch.py
数据在 LESSONS 里：课号、(题wav)、(句块wav列表)、底乐名、输出名。
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pydub import AudioSegment, silence  # noqa: E402
import poem_audio as pa  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTS = "/tmp/tts"
OUT = os.path.join(ROOT, "音频")

LESSONS = [
    ("055", "宿建德江", ["055a", "055b"], "竹笛远山"),
    ("056", "独坐敬亭山", ["056a", "056b"], "古筝夜月"),
    ("057", "乌衣巷", ["057a", "057b"], "箫声空山"),
    ("058", "秋思", ["058a", "058b"], "古琴散板"),
    ("059", "竹枝词", ["059a", "059b"], "竹笛远山"),
    ("060", "浪淘沙", ["060a", "060b"], "古筝夜月"),
    ("061", "望岳", ["061a", "061b", "061c", "061d"], "箫声空山"),
    ("062", "绝句江碧鸟逾白", ["062a", "062b"], "竹笛远山"),
    ("063", "春望", ["063a", "063b", "063c", "063d"], "古琴散板"),
    ("064", "题都城南庄", ["064a", "064b"], "古筝夜月"),
    ("065", "凉州词", ["065a", "065b"], "箫声空山"),
    ("066", "从军行", ["066a", "066b"], "竹笛远山"),
    ("067", "塞下曲其三", ["067a", "067b"], "古琴散板"),
    ("068", "终南望余雪", ["068a", "068b"], "箫声空山"),
    ("069", "山中送别", ["069a", "069b"], "古筝夜月"),
    ("070", "送别", ["070a", "070b", "070c"], "古琴散板"),
    ("071", "杂诗", ["071a", "071b"], "箫声空山"),
    ("072", "辛夷坞", ["072a", "072b"], "古筝夜月"),
    ("073", "田园乐其六", ["073a", "073b"], "竹笛远山"),
    ("074", "山居秋暝", ["074a", "074b", "074c", "074d"], "古琴散板"),
    ("075", "使至塞上", ["075a", "075b", "075c", "075d"], "箫声空山"),
    ("076", "淮上与友人别", ["076a", "076b"], "竹笛远山"),
    ("077", "春雪", ["077a", "077b"], "古琴散板"),
    ("078", "晚春", ["078a", "078b"], "古筝夜月"),
    ("079", "金缕衣", ["079a", "079b"], "箫声空山"),
    ("080", "秋词", ["080a", "080b"], "竹笛远山"),
    ("081", "题菊花", ["081a", "081b"], "古琴散板"),
    ("082", "菊花", ["082a", "082b"], "古筝夜月"),
    ("083", "大林寺桃花", ["083a", "083b"], "箫声空山"),
    ("084", "白云泉", ["084a", "084b"], "竹笛远山"),
    ("085", "遗爱寺", ['085a', '085b'], "箫声空山"),
    ("086", "村夜", ['086a', '086b'], "古琴散板"),
    ("087", "夜雪", ['087a', '087b'], "古筝夜月"),
    ("088", "钱塘湖春行", ['088a', '088b', '088c', '088d'], "竹笛远山"),
    ("089", "农家", ['089a', '089b'], "箫声空山"),
    ("090", "蜂", ['090a', '090b'], "古琴散板"),
    ("091", "雪", ['091a', '091b'], "古筝夜月"),
    ("092", "小松", ['092a', '092b'], "竹笛远山"),
    ("093", "社日", ['093a', '093b'], "箫声空山"),
    ("094", "雨晴", ['094a', '094b'], "古琴散板"),
    ("095", "溪居即事", ["095a", "095b"], "古琴散板"),
    ("096", "牧童", ["096a", "096b"], "竹笛远山"),
    ("097", "巴女谣", ["097a", "097b"], "古筝夜月"),
    ("098", "剑客", ["098a", "098b"], "箫声空山"),
    ("099", "登幽州台歌", ["099a", "099b"], "古琴散板"),
]


def split2(path):
    """把两句一块切成两句。切不出两句就均分兜底。"""
    a = AudioSegment.from_wav(path)
    chunks = silence.split_on_silence(a, min_silence_len=230, silence_thresh=-38, keep_silence=100)
    chunks = [c for c in chunks if len(c) > 450]
    if len(chunks) == 2:
        return chunks
    if len(chunks) > 2:
        mid = len(a) // 2
        best = min(chunks, key=lambda c: abs(chunks.index(c)))
        # 合并到最接近中点的切点
        acc, cut = 0, mid
        for c in chunks:
            acc += len(c)
            if abs(acc - mid) < abs(cut - mid):
                cut = acc
        return [a[:cut], a[cut:]]
    return [a[:len(a) // 2], a[len(a) // 2:]]


def db(x):
    return 10 ** (x / 20.0)


def build(code, title, blocks, bgm):
    intro = AudioSegment.from_wav(os.path.join(TTS, code + "t.wav"))
    sents = []
    for b in blocks:
        sents += [s.apply_gain(-20 - s.dBFS) if s.dBFS < -20 else s for s in split2(os.path.join(TTS, b + ".wav"))]
    # 统一到 -20 dBFS，句尾补 0.12 静音
    norm = []
    for s in sents:
        s = s.apply_gain(-20 - s.dBFS)
        norm.append(s + AudioSegment.silent(duration=120))
    sents = norm

    def gap(sec):
        return AudioSegment.silent(duration=int(sec * 1000))

    intro = intro.apply_gain(-20 - intro.dBFS)
    # 报题两遍
    head = gap(0.2) + intro + gap(0.9) + intro + gap(1.2)
    body = None
    for s in sents:
        body = s if body is None else body + gap(2.2) + s
    cont = None
    for s in sents:
        cont = s if cont is None else cont + gap(0.5) + s
    whole = head + body + gap(1.2) + cont + gap(2.6)
    tmp = os.path.join(OUT, f"_v{code}.wav")
    whole.export(tmp, format="wav")

    # 混底乐 → norm
    mixw = os.path.join(OUT, f"_m{code}.wav")
    pa.mix(tmp, os.path.join(OUT, f"底乐-{bgm}.wav"), mixw)
    final = os.path.join(OUT, f"第{code}课-{title}-跟读-配乐.wav")
    pa.norm(mixw, final)
    mp3 = os.path.join(OUT, f"第{code}课-{title}-跟读.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", final, "-ar", "44100",
                    "-ac", "1", "-b:a", "64k", mp3], check=True)
    for f in (tmp, mixw):
        os.remove(f)
    print(f"{code} {title}  {pa.dur(final):.1f}s  mp3 {os.path.getsize(mp3)/1024:.0f} KB  {bgm}")
    return mp3


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    _tail = LESSONS[40:]
    for code, title, blocks, bgm in _tail:
        if only and code not in only:
            continue
        build(code, title, blocks, bgm)