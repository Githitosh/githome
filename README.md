作成日時：2026-12-10 11:15（日本時間）

# githome — Githito のページ集

GitHub で公開しているページ（`event/` など）を、3.2秒の紹介動画でテンキーのように 3×3 に並べたページです。
動画かその下のリンクを押すと、そのページが開きます。キーボードの 1〜9 でも選べます。

**サイト：https://githitosh.github.io/githome/**
（初回だけ、リポジトリの Settings → Pages で「Deploy from a branch」「main」「/ (root)」を選んで保存してください）

## 並び

| キー | ページ | リンク |
|---|---|---|
| 1 | イベント予定帳 | https://githitosh.github.io/event/ |
| 2 | 駅・バス時刻 | https://githitosh.github.io/ekibus/ |
| 3 | News Shorts | https://githitosh.github.io/news_data/ |
| 4 | news_movies | https://githitosh.github.io/news_movies/ |
| 5 | Humor clips | https://githitosh.github.io/test/ |
| 6 | Reply News（休止中） | https://githitosh.github.io/reply-news/ |
| 7 | bitFlyer bot | https://github.com/Githitosh/coin1 |
| 8 | xpost | https://github.com/Githitosh/xpost |
| 9 | イベント予定帳 アプリ版（開発は中止） | https://github.com/Githitosh/app_event |

## 紹介動画

- 3.2秒・縦 1080×1920・30fps・音なし。TL 縦動画と同じ3カット
  （0〜0.8秒：ことば一つ → 0.97〜1.9秒：初めの2行 → 2.07秒〜：全文。間は0.17秒のフェード）。
- 文字は極太ゴシックに濃い縁取りと影。色と背景は内容ごとに変えています（背景は外部の画像やサービスを使わず、プログラムの中で描いています）。
- `videos/NN-id.mp4` はページ用（540×960）、`videos/1080/NN-id.mp4` は投稿用（1080×1920）、`videos/NN-id.jpg` は最初に出す絵。

## 入れ替え・作り直し

1. `items.json` を書き換える（`word` がカット1のことば、`lines` が3行、`fill`・`edge` が文字と縁の色、`theme` が背景）。
2. 動画：`python3 tools/make_videos.py`（1本だけなら `python3 tools/make_videos.py event`）
3. ページ：`python3 tools/build_page.py`

必要なもの：Python 3、Pillow、numpy、scipy、ffmpeg、Noto Sans / Serif CJK フォント。
ページは1ファイルで完結し、外部のフォント・スクリプト・API は使いません。
