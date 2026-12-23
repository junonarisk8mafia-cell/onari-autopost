# Facebook 英語版（世界の職人向け）12/24〜12/29 のリール3本。2026-12-23 Jun OK で予約済み
# 決まり（Jun 12/23）: 英語・世界の職人と働く人向け（フィリピンに絞らない）。切り口は「日本の現場で働く溶接工が見た、お金とニュース」
#   1枚目は毎本「Japanese welder here.」を入れる。週4本（リール3＋画像1）。リンクは本文に入れず最初のコメントに
# 作り方: 背景を用意 → python3 tools/reels_fb3_en.py → tools/out/ の mp4 と txt を video/files/ と video/schedule.json（facebook:true, fb_description）へ
#   for n in 044 047 058; do ffmpeg -ss 1 -i posts/done/$n.mp4 -frames:v 1 tools/bg/$n.png; done
#   固定用の画像は tools/fb_intro_en.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from make_reel_en import build
S = Path(__file__).resolve().parent.parent
BG = str(S / "tools" / "bg") + "/"
OUT = str(S / "tools" / "out") + "/"
Path(OUT).mkdir(parents=True, exist_ok=True)
MONEY, NEWS = "MONEY NEWS FROM A JAPANESE JOB SITE", "WORK NEWS FROM JAPAN"
FOLLOW = "A welder in Japan. Money and work news from the job site.\nFollow so you don't miss the next one."
TAGS = "#Welder #SkilledTrades #BlueCollar #Tradesman #Japan"
specs = [
 dict(id="fb3_01_food", bg=BG+"044.png", label=MONEY, out=OUT+"fb3_01_food.mp4", scenes=[
   dict(title="**1,620** food items\nget pricier in Japan\n**in January.**", size=100, dur=3, intro="Japanese welder here."),
   dict(title="Your lunch\n**costs more.**", size=100, dur=6.5, card=dict(
     title="Food price hikes in Japan (planned)",
     items=[("January: 1,620 items", "Last January: 60"),
            ("February: 1,725 items", "Last February: 721"),
            ("Jan to Apr: 4,144 items", "About 4x last year's pace"),
            ("Bread and staples stand out", "Costs: materials, fuel, packaging, shipping, labor")],
     source="Source: Teikoku Databank (Kyodo, Nov 30, 2026)")),
   dict(title="Food goes up\n**first.**", dur=4),
   dict(title="Food goes up\n**first.**", dur=3.5,
        q=["How will you save?", ["A Eat out less", "B Pack my lunch", "C Can't cut"], "Send this to a coworker"]),
 ], caption=f"""Japanese welder here. 👷
1,620 food items get pricier in Japan in January. 🍱

Teikoku Databank (Nov 30):
• 1,620 food items go up in January. Last January: 60
• 1,725 items in February. Last February: 721
• 4,144 items from January to April. About 4x last year's pace
• Bread and other staples stand out

Food goes up first. Is it the same where you work?

How will you save?
A) Eat out less  B) Pack my own lunch  C) Can't cut anything

Send this to a coworker. 👇

{FOLLOW}

Source: Teikoku Databank (Kyodo, Nov 30, 2026)
{TAGS} #CostOfLiving"""),

 dict(id="fb3_02_noworkers", bg=BG+"047.png", label=NEWS, out=OUT+"fb3_02_noworkers.mp4", scenes=[
   dict(title="Japan has the work.\n**It has no workers.**", size=100, dur=3, intro="Japanese welder here."),
   dict(title="Work, but\n**no workers.**", size=100, dur=6.5, card=dict(
     title="Japan, 2026",
     items=[("53 bankruptcies in November", "Linked to labor shortage. 2nd highest ever"),
            ("892 bankruptcies in November", "Most for a November since 2012"),
            ("Shipbuilding workers: about 76,000", "Over 90,000 in 2016"),
            ("Goal: about 2x more ships by 2035", "Government target")],
     source="Sources: Tokyo Shoko Research (Kyodo, Dec 8), Nikkan Kogyo Shimbun (May 11)")),
   dict(title="No people,\nno business.\n**Even with orders.**", size=100, dur=4),
   dict(title="No people,\nno business.\n**Even with orders.**", size=100, dur=3.5,
        q=["Is your site short on people?", ["A Very short", "B Just enough", "C We're fine"], "Send this to your crew"]),
 ], caption=f"""Japanese welder here. 👷
Japan has the work. It has no workers.

• November: 892 bankruptcies. The most for a November since 2012
• 53 were linked to labor shortage. The 2nd highest ever
• Shipbuilding workers: about 76,000. Over 90,000 in 2016
• Japan wants to build about 2x more ships by 2035

No people, no business. Even with orders.

Is your site short on people?
A) Very short  B) Just enough  C) We're fine

Send this to your crew. 👇

{FOLLOW}

Sources: Tokyo Shoko Research (Kyodo, Dec 8, 2026), Nikkan Kogyo Shimbun (May 11, 2026)
{TAGS} #LaborShortage"""),

 dict(id="fb3_03_robot", bg=BG+"058.png", label=NEWS, out=OUT+"fb3_03_robot.mp4", scenes=[
   dict(title="A robot that\n**welds ship walls.**", size=100, dur=3, intro="Japanese welder here."),
   dict(title="Robots are coming\n**to the job site.**", size=92, dur=6.5, card=dict(
     title="Kawasaki Heavy Industries (Japan)",
     items=[("A 4-legged robot that welds and paints", "Being developed for shipyards"),
            ("Magnets on its feet are being studied", "To stick to steel hull walls"),
            ("Goal: weld without aerial lifts", "It moves on the hull wall itself"),
            ("Now: testing welding settings", "No field results announced yet")],
     source="Source: MONOist (Nov 26, 2026)")),
   dict(title="The robot comes.\n**What does the\nwelder do?**", size=100, dur=4),
   dict(title="The robot comes.\n**What does the\nwelder do?**", size=100, dur=3.5,
        q=["A robot joins your site. You…", ["A Feel relieved", "B Lose work", "C Run it"], "Send this to your crew"]),
 ], caption=f"""Japanese welder here. 👷
A robot that welds ship walls. 🤖

Kawasaki Heavy Industries in Japan is developing one for shipyards (MONOist, Nov 26):
• A 4-legged robot that welds and paints
• Magnets on its feet are being studied, so it can stick to steel hull walls
• The goal: weld high on the hull without aerial lifts
• Right now it's at the testing stage. No field results announced yet

The robot comes. What does the welder do?

If a robot joins your site:
A) Relieved  B) I'll lose work  C) I'll be the one running it

Send this to your crew. 👇

{FOLLOW}

Source: MONOist (Nov 26, 2026)
{TAGS} #Robotics #Welding"""),
]
if __name__ == "__main__":
  for sp in specs:
    print(sp["id"], build(sp, OUT))
