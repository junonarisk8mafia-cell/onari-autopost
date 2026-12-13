# tools

- `make_reel.py` … Instagram リール（1080x1920、無音）を作る。流れは「つかみ → 数字カード → ひと言 → A/B/C 質問」。
- `reels_072_078.py` … 12/16〜22 の7本の中身（見本）。新しい週はこれをコピーして中身を書き換える。
  - 背景: 過去のリールの1秒目を書き出す → `ffmpeg -ss 1 -i posts/done/043.mp4 -frames:v 1 tools/bg/043.png`
  - 実行: `python3 tools/reels_072_078.py [番号...]` → `tools/out/` に mp4 と txt ができる → `posts/queue/` にコピー
- 作る前に `stats/PLAYBOOK.md` の「方針（2026-12-13）」を読む。軸は「ニュースかお金 × 溶接工の目線」。
