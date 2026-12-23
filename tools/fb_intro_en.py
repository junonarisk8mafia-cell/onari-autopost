# Facebook ページに固定する自己紹介の画像（1080x1350）。python3 tools/fb_intro_en.py → tools/out/fb3_00_intro.png
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from PIL import Image, ImageDraw, ImageFont
from make_reel_en import BLACK, BOLD, ORANGE, TEAL, draw_title
T = Path(__file__).resolve().parent
(T / "out").mkdir(exist_ok=True)
W, H, TOP = 1080, 1350, 430
src = Image.open(T / "ref" / "yosetsu_kun_ref1.png").convert("RGBA")
im = Image.new("RGBA", (W, H), (10, 16, 30, 255)); im.paste(src, (0, TOP))
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
for y in range(TOP, TOP + 90): od.line([(0, y), (W, y)], fill=(10, 16, 30, int(255 * (1 - (y - TOP) / 90))))
for y in range(H - 300, H): od.line([(0, y), (W, y)], fill=(0, 0, 0, int(230 * (y - (H - 300)) / 300)))
im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
d.rectangle([0, 50, W, 118], fill=TEAL)
f = ImageFont.truetype(BOLD, 40); t = "DEBT WELDER JAPAN"; d.text(((W - d.textlength(t, font=f)) / 2, 60), t, font=f, fill="white")
draw_title(d, "Japanese welder here.\n**Money & work news**\nfrom the job site.", 150, 86)
f2 = ImageFont.truetype(BOLD, 46); f3 = ImageFont.truetype(BLACK, 52)
y = H - 235
for tx, ff, col in [("Prices • Wages • Jobs • Robots", f2, "white"), ("Straight from a shipyard in Japan.", f2, "white"), ("Follow for 4 posts a week.", f3, ORANGE)]:
    d.text(((W - d.textlength(tx, font=ff)) / 2, y), tx, font=ff, fill=col, stroke_width=4, stroke_fill=(0, 0, 0)); y += 70
im.convert("RGB").save(T / "out" / "fb3_00_intro.png")
