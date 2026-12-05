---
name: daokedao-poem-audio
description: 《润泽说 道可道》蒙学诗的吟诵／跟读音轨流水线——报题（诗名·朝代·作者）分离合成、电平统一、底乐配平、base64 内嵌进 HTML、成片校验。用户要给某一首诗出「吟诵音频」「跟读音频」「加诗名作者报题」「音频点不动／没声音」「音频乱、像乱码」时使用。
---

# 蒙学诗音轨流水线

配套脚本：`scripts/poem_audio.py`（六步一条命令走完）。诗歌工程在
`/home/user/Doubao/chats/38458486221466626/唐诗蒙学/`，底乐在 `音频/底乐-*.wav`。

## 六步

| 步 | 命令 | 动作 |
| --- | --- | --- |
| 1 | `poem_audio.py fetch <aka_url> 报题.wav` | TTS 返回的 aka 链接落成 44.1k 单声道 wav |
| 2 | `poem_audio.py stitch 报题.wav 正文.wav 含题.wav` | 报题 + 0.9 秒静音 + 正文，电平先配平 |
| 3 | `poem_audio.py mix 含题.wav 底乐.wav 配乐.wav` | 底乐压到人声 1/9，加前后留白、限峰 −1.4 dB |
| 4 | `poem_audio.py norm 配乐.wav 成.wav` | 全局统一到 RMS 2700，与吟诵轨齐平 |
| 5 | `poem_audio.py embed 页面.html 跟读.mp3 吟诵.mp3` | 两条轨 base64 内嵌，脱离网络与跨域 |
| 6 | `poem_audio.py verify 页面.html` | 解出内嵌音频 ffprobe 复核，时长/可解码 |

报题的 TTS 文本只有一句：`诗名，朝代，作者`（如「静夜思，唐，李白。」），
吟诵不报题、直接入诗。TTS 用 `text_to_audio_plus`，duration 给 6 秒、说明里写
「只报这一句，说完即止」；给 10 秒它会拖出十几秒空白。

## 五条铁律（都是踩过的坑）

1. `alimiter` 一定带 `level=false`。默认 `level=true` 会把峰值拉回 0 dB，直接削波，
   听着像「乱码」。判据：成片峰值必须 ≤ −1.4 dBFS。
2. 报题单独合成再拼。整段长文本（尤其四句诗连报题）容易触发内容审核，会连错四次。
3. 手机端页面**必须内嵌 base64**。GitHub Pages 经代理后 Range 请求返回 200 全量、
   没有 206，移动端播放器就是「点了没反应」。
4. 改页面文案禁用全局字符串替换。曾把 `跟读` 全替成 `跟读（含题目与作者）」，
   连 src 里的文件名一起改了，五课全部 404。
5. 每条音轨过 ASR 复核。用 `mediakit-cli video asr-subtitles --audio-url <wav> --language cmn-Hans-CN`
   再 `mediakit-cli shared query-task --task-id <id>`，确认念的是「静夜思，唐，李白」而不是别的。

## 底乐配表（一课一件，不固定）

春晓＝竹笛远山、静夜思＝古筝夜月、登鹳雀楼＝古琴散板、鹿柴＝箫声空山、相思＝古筝夜月。
新课按诗境另择，同一底乐不连用超过三课。

## 交付

每课两轨（跟读、吟诵）+ 页面内嵌 + 独立 aka 链接；改完必须
`embed → verify` 再推，推送后等 Pages 构建 `built`，再取一次线上页面确认
`<audio` 里是 `data:audio/mpeg;base64`。

## 吟唱定腔（以《静夜思》为准，全 99 课同一副嗓子）

**目标不是"念诗"，是"唱诗"**：一字一音、音高自成曲调、句末长拖。念出来的叫吟诵，唱出来的才叫吟唱。

### 生成

`text_to_audio_plus`，提示词照抄：

> 安静的室内，无伴奏。一位男声，用古琴琴歌的调子把这四句唱出来，一字一音，音高起伏自成曲调，句末尾拖长，句间停两秒：……

TTS 出来的音高常在 170–240 Hz，偏女偏高，**必须降调**：

```bash
ffmpeg -i 原.wav -af "rubberband=pitch=0.65" 降.wav   # ratio = 目标/实测，目标 115 Hz
```

`rubberband=pitch=r:formant=preserved:pitchq=quality`：只改音高不改时长，`formant=preserved` 保住共振峰，压到 115 Hz 也不糊（去掉它、降幅超过 0.7 就会像 008 首版那样咬字全乱）。

**真正的判据是 ASR，不是 voicemark。** voicemark 会锁到次谐波：008 源 150.7 Hz 被读成 78.9 Hz，按它算降调比必错。做法是先 ASR 一句，再据此定 pitch；改完再 ASR 一次复核。

### 三条门槛

1. 基频 115 Hz 上下（《静夜思》实测 115.4，音高跨度 102–136）。
2. 语速 1.0–1.2 秒/字：五绝二十字 20–24 秒。只做轻微 `stretch`（≥0.75 倍），更慢就重录。
3. 一首尽量一段；触发审核才退"两句一段"，两段各自 pitchto 到同一个目标基频再拼，否则诗中会换人。

### 作废

- 0.9 / 0.5 倍速硬拉（声染，像慢放）
- 逐句一录（音色漂移，96–142 Hz 乱跳）
- 只用"极慢念"的提示词（出来是吟诵，不是吟唱）
- `audio_to_audio_plus` 拿《静夜思》做参考去唱新诗（实测输出 220 Hz 女声，参考失效）
