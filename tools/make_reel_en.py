"""Build a 1080x1920 reel (hook -> card -> punch -> question) in the style of 069."""
import json, subprocess, sys, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
TEAL = (18, 160, 145)
ORANGE = (255, 140, 26)
NAVY = (14, 24, 40)
RED = (220, 40, 40)
GRAY = (110, 110, 110)


def font(path, size):
    return ImageFont.truetype(path, size, index=0)


def background(src):
    im = Image.open(src).convert("RGB").resize((W, H))
    top = Image.new("RGB", (W, H), NAVY)
    # cover old title area: solid to y=720, fade out by y=980
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for y in range(H):
        if y < 720:
            a = 255
        elif y < 980:
            a = int(255 * (980 - y) / 260)
        else:
            a = 0
        md.line([(0, y), (W, y)], fill=a)
    blurred = im.filter(ImageFilter.GaussianBlur(30))
    dark = Image.blend(blurred, top, 0.75)
    return Image.composite(dark, im, mask)


def rich_lines(text):
    """'**x**' marks orange (may span lines). returns list of list of (str, highlighted)."""
    out, hl = [], False
    for line in text.split("\n"):
        segs = []
        for i, p in enumerate(line.split("**")):
            if i > 0:
                hl = not hl
            if p:
                segs.append((p, hl))
        out.append(segs)
    return out


def draw_title(d, text, y0, size=112):
    f = font(BLACK, size)
    lines = rich_lines(text)
    # shrink to fit
    while True:
        widths = [sum(d.textlength(s, font=f) for s, _ in l) for l in lines]
        if max(widths) <= W - 100 or size <= 60:
            break
        size -= 4
        f = font(BLACK, size)
    lh = int(size * 1.32)
    y = y0
    for l, w in zip(lines, widths):
        x = (W - w) / 2
        for s, hl in l:
            d.text((x, y), s, font=f, fill=ORANGE if hl else "white",
                   stroke_width=6, stroke_fill=(0, 0, 0))
            x += d.textlength(s, font=f)
        y += lh
    return y


def band(d, label):
    d.rectangle([0, 150, W, 228], fill=TEAL)
    f = font(BOLD, 44)
    w = d.textlength(label, font=f)
    d.text(((W - w) / 2, 160), label, font=f, fill="white")


def watermark(d):
    f = font(BOLD, 30)
    t = "Debt Welder Japan"
    w = d.textlength(t, font=f)
    d.text((W - w - 36, H - 80), t, font=f, fill="white", stroke_width=3, stroke_fill=(0, 0, 0))


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w) if cur else w
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def card(base, d, title, items, source, y0):
    x0, x1 = 48, W - 48
    ft, fi, fs, fsrc = font(BLACK, 50), font(BOLD, 42), font(BOLD, 31), font(BOLD, 29)
    # measure
    layout = []
    y = y0 + 40
    tl = wrap(d, title, ft, x1 - x0 - 90)
    y += len(tl) * 66 + 24
    for main, sub in items:
        ml = wrap(d, main, fi, x1 - x0 - 120)
        sl = wrap(d, sub, fs, x1 - x0 - 120) if sub else []
        layout.append((y, ml, sl))
        y += len(ml) * 58 + len(sl) * 44 + 26
    y += 10
    src_y = y + 14
    srcl = wrap(d, source, fsrc, x1 - x0 - 80)
    y1 = src_y + len(srcl) * 40 + 24
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 10, x1, y1 + 10], 28, fill=(0, 0, 0, 120))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle([x0, y0, x1, y1], 28, fill="white")
    d.rectangle([x0, y0 + 40, x0 + 14, y0 + 40 + len(tl) * 66], fill=RED)
    ty = y0 + 36
    for l in tl:
        d.text((x0 + 44, ty), l, font=ft, fill=(20, 20, 20))
        ty += 66
    for (yy, ml, sl) in layout:
        d.text((x0 + 44, yy + 4), "•", font=fi, fill=RED)
        for l in ml:
            d.text((x0 + 90, yy), l, font=fi, fill=(20, 20, 20))
            yy += 58
        for l in sl:
            d.text((x0 + 90, yy), l, font=fs, fill=GRAY)
            yy += 44
    d.line([x0 + 30, src_y - 6, x1 - 30, src_y - 6], fill=(220, 220, 220), width=2)
    for l in srcl:
        d.text((x0 + 44, src_y), l, font=fsrc, fill=GRAY)
        src_y += 40


def question_box(d, q, opts, cta):
    x0, x1, y0, y1 = 60, W - 60, 1420, 1790
    d.rounded_rectangle([x0, y0, x1, y1], 28, fill="white")
    fq, fo, fc = font(BLACK, 50), font(BLACK, 46), font(BOLD, 38)
    w = d.textlength(q, font=fq)
    d.text(((W - w) / 2, y0 + 44), q, font=fq, fill=(20, 20, 20))
    o = "   ".join(opts)
    while d.textlength(o, font=fo) > x1 - x0 - 60:
        fo = font(BLACK, fo.size - 2)
    w = d.textlength(o, font=fo)
    d.text(((W - w) / 2, y0 + 150), o, font=fo, fill=RED)
    w = d.textlength(cta, font=fc)
    d.text(((W - w) / 2, y0 + 262), cta, font=fc, fill=TEAL)


def scene(bg, label, title, title_y=300, title_size=112, card_spec=None, q=None, intro=None):
    im = bg.copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    band(d, label)
    if intro:
        fi = font(BOLD, 60)
        tw = d.textlength(intro, font=fi)
        x0 = (W - tw) / 2
        d.rounded_rectangle([x0 - 30, 262, x0 + tw + 30, 352], radius=45, fill=(0, 0, 0, 200))
        d.text((x0, 272), intro, font=fi, fill=ORANGE)
        title_y = max(title_y, 400)
    ty = draw_title(d, title, title_y, title_size)
    if card_spec:
        card(im, d, card_spec["title"], card_spec["items"], card_spec["source"], max(ty + 40, 560))
    if q:
        question_box(d, *q)
    watermark(d)
    return im.convert("RGB")


def build(spec, outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    bg = background(spec["bg"])
    files = []
    for i, s in enumerate(spec["scenes"]):
        im = scene(bg, spec["label"], s["title"], s.get("title_y", 300), s.get("size", 112),
                   s.get("card"), tuple(s["q"]) if s.get("q") else None, s.get("intro"))
        p = out / f"{spec['id']}_{i}.png"
        im.save(p)
        files.append((p, s["dur"]))
    # ffmpeg: 各シーンをゆっくりズーム（動き）＋クロスフェード＋BGM（12/14〜 無音・静止をやめた）
    total = sum(d for _, d in files) + 0.4
    args = ["ffmpeg", "-v", "error", "-y"]
    for p, dur in files:
        args += ["-loop", "1", "-t", str(dur + 0.4), "-framerate", "30", "-i", str(p)]
    # 標準はBGMあり（2026-12-14 Jun決定）。指定がなければ自作BGM3曲から番号で選ぶ
    bgm = spec.get("bgm")
    if bgm is None:
        audio = Path(__file__).resolve().parent / "audio"
        num = int(re.sub(r"\D", "", str(spec["id"])) or 0)
        bgm = audio / ["bgm_a.m4a", "bgm_b.m4a", "bgm_c.m4a"][num % 3]
    if bgm and spec.get("silent") is not True:
        args += ["-stream_loop", "-1", "-i", str(bgm)]
    else:
        args += ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo"]
    fc = []
    for i, (p, dur) in enumerate(files):
        n = int(round((dur + 0.4) * 30))
        z = "1+0.0010*on" if i % 2 == 0 else f"1.08-0.0010*on"  # 交互にズームイン/アウト
        fc.append(f"[{i}:v]scale=2160:3840,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d={n}:s={W}x{H}:fps=30,setsar=1[z{i}]")
    prev, off = "z0", 0
    for i in range(1, len(files)):
        off += files[i - 1][1]
        lab = f"v{i}"
        fc.append(f"[{prev}][z{i}]xfade=transition=fade:duration=0.4:offset={off:.2f}[{lab}]")
        prev = lab
    fc.append(f"[{prev}]format=yuv420p[vout]")
    fc.append(f"[{len(files)}:a]atrim=0:{total:.2f},afade=t=out:st={total-1.2:.2f}:d=1.2,volume=0.9[aout]")
    mp4 = Path(spec["out"])
    args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", "30",
             "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(mp4)]
    subprocess.run(args, check=True)
    Path(spec["out"]).with_suffix(".txt").write_text(spec["caption"].strip() + "\n", encoding="utf-8")
    return [str(p) for p, _ in files]


if __name__ == "__main__":
    specs = json.load(open(sys.argv[1], encoding="utf-8"))
    only = sys.argv[3:] if len(sys.argv) > 3 else None
    for sp in specs:
        if only and sp["id"] not in only:
            continue
        print(sp["id"], build(sp, sys.argv[2]))
