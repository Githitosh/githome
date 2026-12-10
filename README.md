作成日時：2026-12-10 11:15（日本時間）／更新日時：2026-12-10 13:32（日本時間）

# githome — X・SNS アプリの紹介

Githito のイベント予定帳と、GitHub で公開されている X・SNS のアプリ8つを、3.2秒の紹介動画でテンキーのように 3×3 に並べたページです。
動画か名前を押すと、そのアプリのホームページが開きます。GitHub のページは動画の下に小さく書いています。キーボードの 1〜9 でも選べます。

**サイト：https://githitosh.github.io/githome/**
（初回だけ、リポジトリの Settings → Pages で「Deploy from a branch」「main」「/ (root)」を選んで保存してください）

## 並び

| キー | アプリ | 使うSNS | ホームページ（画面を押すと開く） | GitHub |
|---|---|---|---|---|
| 1 | イベント予定帳（Githito 作） | X | https://githitosh.github.io/event/ | Githitosh/event |
| 2 | Postiz（予約投稿） | X・Bluesky・Mastodon など | https://postiz.com/ | gitroomhq/postiz-app |
| 3 | X のおすすめアルゴリズム | X | https://x.com/ | xai-org/x-algorithm |
| 4 | Bluesky 公式アプリ | Bluesky | https://bsky.app/ | bluesky-social/social-app |
| 5 | Klearsky | Bluesky | https://klearsky.pages.dev/ | mimonelu/klearsky |
| 6 | Misskey | Misskey（ActivityPub） | https://misskey-hub.net/ | misskey-dev/misskey |
| 7 | Mastodon | Mastodon（ActivityPub） | https://joinmastodon.org/ | mastodon/mastodon |
| 8 | Phanpy | Mastodon | https://phanpy.social/ | cheeaun/phanpy |
| 9 | Ice Cubes | Mastodon | App Store（専用のホームページがないため） | Dimillian/IceCubesApp |

3 は公開されたコードで専用のページがないため、X のホームページに飛びます。

2〜9 は Githito が作ったものではありません。説明は 2026-12-10 時点の各リポジトリと公式サイトの紹介をもとにしています。
どれも各SNSが公開している仕組み（公式の API やプロトコル）を使うもの、または X 自身が公開したコードを選びました。

## 紹介動画

- 3.2秒・縦 1080×1920・30fps・音なし。TL 縦動画と同じ3カット
  （0〜0.8秒：ことば一つ → 0.97〜1.9秒：初めの2行 → 2.07秒〜：全文。間は0.17秒のフェード）。
- 文字は極太ゴシックに濃い縁取りと影。色と背景は内容ごとに変えています（背景は外部の画像やサービスを使わず、プログラムの中で描いています。各アプリのロゴは使っていません）。
- `videos/NN-id.mp4` はページ用（540×960）、`videos/1080/NN-id.mp4` は投稿用（1080×1920）、`videos/NN-id.jpg` は最初に出す絵。

## 入れ替え・作り直し

1. `items.json` を書き換える（`word` がカット1のことば、`lines` が3行、`fill`・`edge` が文字と縁の色、`theme` が背景、`url` がホームページ（画面を押すと開く・動画の下に出す URL）、`repo` が GitHub、`owner` が動画に出す GitHub の名前、`short` がテンキーに出す短い名前）。
2. 動画：`python3 tools/make_videos.py`（1本だけなら `python3 tools/make_videos.py postiz`）
3. ページ：`python3 tools/build_page.py`

必要なもの：Python 3、Pillow、numpy、scipy、ffmpeg、Noto Sans / Serif CJK フォント。
ページは1ファイルで完結し、外部のフォント・スクリプト・API は使いません。
