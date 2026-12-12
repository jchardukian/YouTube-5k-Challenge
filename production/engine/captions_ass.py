#!/usr/bin/env python3
"""Word-timed captions as an ASS file, burned in by ffmpeg/libass (replaces per-frame PIL captions).

  python3 captions_ass.py WORDS.json OUT.ass --format short|long [--width 1080 --height 1920]
  ffmpeg -i in.mp4 -vf "ass=OUT.ass:fontsdir=/usr/share/fonts/opentype/inter" ... out.mp4

WORDS.json: [{"w": "Percy", "s": 0.31, "e": 0.62}, ...]  (seconds; from ElevenLabs timestamps or forced alignment)

Formats:
  short: TikTok-style, 2-4 word chunks, centred low, white with black outline, the spoken word in gold and
         slightly larger. Matches the look of the old PIL captions.
  long:  no burned-in running captions (long-form ships a standard SRT track instead, see to_srt);
         this mode writes only the SRT next to OUT.
"""
import json
import os
import sys

GOLD = "&H0040D6FF&"   # ASS colours are &HAABBGGRR
WHITE = "&H00FFFFFF&"


def ts(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def srt_ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def chunks(words, max_words=3, max_gap=0.35, max_chars=16):
    cur = []
    for w in words:
        if cur and (len(cur) >= max_words or w["s"] - cur[-1]["e"] > max_gap or cur[-1]["w"][-1] in ".?!,…"
                    or len(" ".join(x["w"] for x in cur + [w])) > max_chars):
            yield cur
            cur = []
        cur.append(w)
    if cur:
        yield cur


def to_ass(words, W, H, size=92):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Black,{size},{WHITE},{WHITE},&H00000000&,&H64000000&,0,0,0,0,100,100,0,0,1,7,3,2,60,60,{int(H * 0.22)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    chs = list(chunks(words))
    for ci, ch in enumerate(chs):
        end_chunk = ch[-1]["e"] + 0.12
        if ci + 1 < len(chs):  # never overlap the next chunk (stacked lines)
            end_chunk = min(end_chunk, chs[ci + 1][0]["s"])
        for i, w in enumerate(ch):
            s = w["s"]
            e = ch[i + 1]["s"] if i + 1 < len(ch) else end_chunk
            parts = []
            for j, x in enumerate(ch):
                t = x["w"].upper().replace("{", "(").replace("}", ")")
                parts.append(r"{\c" + GOLD + r"\fscx108\fscy108}" + t + r"{\c" + WHITE + r"\fscx100\fscy100}" if j == i else t)
            pop = r"{\fad(40,0)}" if i == 0 else ""
            ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    return head + "\n".join(ev) + "\n"


def to_srt(words, max_chars=42):
    lines, cur = [], []
    for w in words:
        if cur and (len(" ".join(x["w"] for x in cur + [w])) > max_chars or w["s"] - cur[-1]["e"] > 0.6):
            lines.append(cur)
            cur = []
        cur.append(w)
        if w["w"][-1] in ".?!":
            lines.append(cur)
            cur = []
    if cur:
        lines.append(cur)
    out = []
    for n, l in enumerate(lines, 1):
        out.append(f"{n}\n{srt_ts(l[0]['s'])} --> {srt_ts(l[-1]['e'] + 0.2)}\n{' '.join(x['w'] for x in l)}\n")
    return "\n".join(out)


def main():
    a = sys.argv[1:]
    words = json.load(open(a[0]))
    out = a[1]
    fmt = a[a.index("--format") + 1] if "--format" in a else "short"
    W = int(a[a.index("--width") + 1]) if "--width" in a else 1080
    H = int(a[a.index("--height") + 1]) if "--height" in a else 1920
    if fmt == "short":
        open(out, "w").write(to_ass(words, W, H))
    open(os.path.splitext(out)[0] + ".srt", "w").write(to_srt(words))
    print(out)


if __name__ == "__main__":
    main()
