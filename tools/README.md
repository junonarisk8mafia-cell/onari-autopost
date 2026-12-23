# tools

- `make_reel.py` … Instagram リール（1080x1920、BGMつき・ゆっくりズームで動く）を作る。流れは「つかみ → 数字カード → ひと言 → A/B/C 質問」。
- `reels_071_078.py` … 12/16〜22 の7本の中身（見本）。新しい週はこれをコピーして中身を書き換える。
  - 背景: 過去のリールの1秒目を書き出す → `ffmpeg -ss 1 -i posts/done/043.mp4 -frames:v 1 tools/bg/043.png`
  - 実行: `python3 tools/reels_071_078.py [番号...]` → `tools/out/` に mp4 と txt ができる → `posts/queue/` にコピー
- 作る前に `stats/PLAYBOOK.md` の「方針（2026-12-13）」を読む。軸は「ニュースかお金 × 溶接工の目線」。
- `make_bgm.py` … 自作のオリジナルBGM（著作権の心配なし）を3種類作る → `tools/audio/bgm_a〜c.m4a`。リールはこれを順番に使う。**BGMあり・動きありが標準**（spec に bgm を書かなくても自動で付く）。
  - 12/14 再生11を受けて、無音・静止の作りをやめた（当たり3本はBGMあり・ずっと動いていた）。
  - インスタのトレンド音源はAPIでは付けられない。付けるならアプリから手で投稿する。

## Facebook 英語版（2026-12-23〜）
- 相手: 英語で世界の職人と働く人（フィリピンに絞らない）。切り口は「日本の現場で働く溶接工が見た、お金とニュース」
- 1枚目は毎本「Japanese welder here.」。週4本（リール3＋画像1）。リンクは本文ではなく最初のコメントに
- リール: `tools/make_reel_en.py`（英語の文字・単語で改行）と `tools/reels_fb3_en.py`（台本の見本）。固定画像: `tools/fb_intro_en.py`
- 予約: できたファイルを `video/files/` に置き、`video/schedule.json` に date / file / facebook:true / youtube:false / fb_description を足す。19時台にbotが出す
- `video/files/` に .png / .jpg を置くと、botは画像の投稿として出す。ページへの固定（ピン留め）は手で
- 予約・投稿は Jun の OK のあと
