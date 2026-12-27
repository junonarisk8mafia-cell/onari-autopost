"""
Onari Auto Post - Instagram 自動投稿ボット（画像＋リール対応版）

posts/queue/ にある「画像(.jpg) か 動画(.mp4)」＋「キャプション(.txt)」のペアを
ファイル名順に1件ずつ、1日3回の枠（SLOTS）で Instagram に投稿し、投稿済みは posts/done/ へ移動する。
  - 008.jpg + 008.txt → 画像投稿
  - 009.mp4 + 009.txt → リール投稿（フィードにも表示）
  - フォルダ（カルーセル）は投稿しない。2026-12-11 Jun決定：リールのみ

必要な環境変数（GitHub の Secrets に登録）:
  IG_TOKEN    : Meta で発行したアクセストークン
  IG_USER_ID  : Instagram のユーザーID（数字）
自動で入るもの（GitHub Actions が用意）:
  GITHUB_REPOSITORY : "owner/repo"
"""

import os
import sys
import time
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

API_VERSION = os.environ.get("IG_API_VERSION", "v23.0")
BASE = f"https://graph.instagram.com/{API_VERSION}"

QUEUE = Path("posts/queue")
DONE = Path("posts/done")
LAST = Path("posts/last_posted.txt")
JST = timezone(timedelta(hours=9))
# 1日3本（2026-12 Jun決定）。投稿する時間（日本時間）。ここを書き換えれば時間が変わる
SLOTS = ["07:00", "12:00", "19:00"]  # 枠の始まり。起動は各 :07 ごろなので、出るのは 7:1x / 12:1x / 19:1x
LATE_LIMIT = timedelta(hours=3)  # 枠の時間から3時間を過ぎたら、その枠は飛ばす（遅れて変な時間に出さない）
SLOT_LOG = Path("posts/posted_slots.txt")  # 1行に「2026-12-30 07:00」。出した枠の記録

IMAGE_EXT = (".jpg", ".jpeg")
VIDEO_EXT = (".mp4",)


def find_next_post():
    """queue の中から、メディアとキャプションが揃っている一番若い番号を返す"""
    media = sorted(
        p for p in QUEUE.glob("*")
        if p.suffix.lower() in IMAGE_EXT + VIDEO_EXT
    )
    # 2026-12-11 Jun決定：カルーセルは投稿しない（リールのみ）。フォルダが置かれていても飛ばす
    for d in sorted(p for p in QUEUE.glob("*") if p.is_dir()):
        print(f"⚠️ カルーセル用フォルダ {d.name}/ は投稿しない（リールに変換してから queue に置くこと）")
    for m in media:
        caption_file = m.with_suffix(".txt")
        if caption_file.exists():
            return m, caption_file
        print(f"⚠️ キャプションがないのでスキップ: {m.name}")
    return None, None


def carousel_images(folder: Path):
    """カルーセル用フォルダの中の画像（ファイル名順・最大10枚）"""
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in IMAGE_EXT)[:10]


def public_url(path: Path) -> str:
    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    return f"https://raw.githubusercontent.com/{repo}/{branch}/{path.as_posix()}"


def create_container(user_id, token, media: Path, caption):
    data = {"caption": caption, "access_token": token}
    if media.suffix.lower() in VIDEO_EXT:
        data.update({"media_type": "REELS", "video_url": public_url(media), "share_to_feed": "true"})
    else:
        data.update({"image_url": public_url(media)})
    r = requests.post(f"{BASE}/{user_id}/media", data=data, timeout=60)
    if not r.ok:
        sys.exit(f"❌ 投稿の準備に失敗: {r.status_code} {r.text}")
    return r.json()["id"]


def create_carousel(user_id, token, folder: Path, caption):
    """1枚ずつ箱を作ってから、まとめてカルーセルの箱を作る"""
    children = []
    for img in carousel_images(folder):
        r = requests.post(
            f"{BASE}/{user_id}/media",
            data={"image_url": public_url(img), "is_carousel_item": "true", "access_token": token},
            timeout=60,
        )
        if not r.ok:
            sys.exit(f"❌ カルーセルの{img.name}の準備に失敗: {r.status_code} {r.text}")
        cid = r.json()["id"]
        wait_until_ready(cid, token, False)
        children.append(cid)
    r = requests.post(
        f"{BASE}/{user_id}/media",
        data={"media_type": "CAROUSEL", "children": ",".join(children),
              "caption": caption, "access_token": token},
        timeout=60,
    )
    if not r.ok:
        sys.exit(f"❌ カルーセルの準備に失敗: {r.status_code} {r.text}")
    return r.json()["id"]


def wait_until_ready(container_id, token, is_video):
    """Instagram 側で処理が終わるまで待つ（動画は時間がかかるので長めに待つ）"""
    tries, interval = (40, 10) if is_video else (10, 5)
    for _ in range(tries):
        r = requests.get(
            f"{BASE}/{container_id}",
            params={"fields": "status_code,status", "access_token": token},
            timeout=30,
        )
        status = r.json().get("status_code") if r.ok else None
        if status == "FINISHED":
            return
        if status == "ERROR":
            sys.exit(f"❌ Instagram 側で処理に失敗: {r.text}")
        time.sleep(interval)
    sys.exit("❌ 処理が時間内に終わらなかった")


def publish(user_id, token, container_id):
    r = requests.post(
        f"{BASE}/{user_id}/media_publish",
        data={"creation_id": container_id, "access_token": token},
        timeout=60,
    )
    if not r.ok:
        sys.exit(f"❌ 公開に失敗: {r.status_code} {r.text}")
    return r.json()["id"]


def current_slot(now):
    """今の時刻で出すべき枠（"HH:MM"）を返す。まだ枠の時間前か、3時間以上過ぎていれば None"""
    reached = None
    for hhmm in SLOTS:
        h, m = map(int, hhmm.split(":"))
        start = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if start <= now < start + LATE_LIMIT:
            reached = hhmm  # 一番新しく来た枠を使う（取りこぼした古い枠は出さない）
    return reached


def posted_slots():
    return set(SLOT_LOG.read_text().split("\n")) if SLOT_LOG.exists() else set()


def main():
    token = os.environ["IG_TOKEN"]
    user_id = os.environ["IG_USER_ID"]

    now = datetime.now(JST)
    today = now.strftime("%Y-%m-%d")
    force = os.environ.get("FORCE") == "1"  # どうしても今すぐ1本出したい時だけ
    slot = "force" if force else current_slot(now)
    if slot is None:
        print(f"🌙 いまは{now:%H:%M}。投稿の枠（{' / '.join(SLOTS)}、各3時間以内）の外なので何もしない")
        return
    key = f"{today} {slot}"
    if not force:
        skip = Path("posts/skip_dates.txt")
        if skip.exists() and today in skip.read_text().split():
            print(f"✋ {today} は Jun が手で投稿する日なので、botは休み")
            return
        if key in posted_slots():
            print(f"✅ {key} の枠はもう投稿済みなので、何もしない")
            return

    media, caption_file = find_next_post()
    if media is None:
        print("📭 投稿待ちのネタがないので、今日は何もしない")
        return

    is_carousel = media.is_dir()
    is_video = media.suffix.lower() in VIDEO_EXT
    caption = caption_file.read_text(encoding="utf-8").strip()
    kind = "カルーセル" if is_carousel else ("リール" if is_video else "画像")
    print(f"📤 投稿します（{kind}）: {media.name}")

    if is_carousel:
        container_id = create_carousel(user_id, token, media, caption)
    else:
        container_id = create_container(user_id, token, media, caption)
    wait_until_ready(container_id, token, is_video)
    media_id = publish(user_id, token, container_id)
    print(f"✅ 投稿完了！ media id: {media_id}")

    # Threads は専用の係（threads_post.py）が別の文章で投稿する。
    # Instagram と同じ中身を流すと伸びないので、ここでは投稿しない。

    DONE.mkdir(parents=True, exist_ok=True)
    shutil.move(str(media), DONE / media.name)
    shutil.move(str(caption_file), DONE / caption_file.name)
    # queue フォルダが空になって消えないように目印を置いておく
    (QUEUE / ".gitkeep").touch()
    LAST.write_text(today)
    with SLOT_LOG.open("a") as f:
        f.write(key + "\n")


if __name__ == "__main__":
    main()
