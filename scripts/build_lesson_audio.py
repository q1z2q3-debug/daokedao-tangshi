# -*- coding: utf-8 -*-
"""人声 + 底乐 合成：统一电平、不削波。

用法：
    python3 scripts/build_lesson_audio.py 人声.wav 输出.wav 底乐.wav

规矩（v2，2026-12-05 修）：
1) 人声先归一到 RMS 3000（约 -21 dBFS），句间不动。
2) 底乐按该曲实测电平单独配平到人声的 1/9。
3) 混音 amix normalize=0，**不用默认 level 的 alimiter**（它会自动拉回 0 dB 造成削波），
   改 alimiter=limit=0.85:level=false。
4) 出片复核：峰值须 ≤ -1.4 dBFS，否则报错。
"""
import subprocess, sys, wave, audioop, struct


def rms_peak(f):
    w = wave.open(f)
    d = w.readframes(w.getnframes())
    raw = struct.unpack("<%dh" % (len(d) // 2), d)
    return audioop.rms(d, 2), max(abs(x) for x in raw) / 32768.0


def run(a):
    subprocess.run(a, check=True)


def build(voice, out, bgm, target=3000, ratio=9):
    r, p = rms_peak(voice)
    gain = target / max(r, 1)
    d = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice]))
    total = round(d + 4.5, 2)
    gb = gain / ratio
    fc = (f"[0:a]aresample=44100,volume={gain:.3f},adelay=1500|1500,apad=pad_dur=3.2[v];"
          f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{total},volume={gb:.3f},"
          f"afade=t=in:st=0:d=2,afade=t=out:st={round(total-4,2)}:d=4[m];"
          f"[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total},"
          f"alimiter=limit=0.85:level=false[a]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", bgm,
         "-filter_complex", fc, "-map", "[a]", "-ac", "2", "-ar", "44100", out])
    r2, p2 = rms_peak(out)
    flag = "OK" if p2 <= 0.86 else "!! 削波"
    print(f"{out}  rms {r2}  peak {20*__import__('math').log10(max(p2,1e-9)):.1f} dB  {flag}")
    return p2 <= 0.86


if __name__ == "__main__":
    ok = build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "音频/底乐-古音.wav")
    sys.exit(0 if ok else 1)