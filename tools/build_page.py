#!/usr/bin/env python3
"""items.json から index.html を作る。  使い方: python3 tools/build_page.py
外部のフォント・スクリプト・API は使わない（1ファイルで完結）。"""
import datetime, html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "items.json"), encoding="utf-8"))
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
stamp = now.strftime("%Y-%m-%d %H:%M")


def gh(url):
    """GitHub の表示名：「owner/repo」。"""
    return url.split("github.com/", 1)[1].rstrip("/")


cells, rows = [], []
for it in data["items"]:
    n = f"{it['key']:02d}-{it['id']}"
    e = html.escape
    # 画面と名前はホームページへ。GitHub は下に小さく。
    cells.append(f"""    <li class="key" style="--c:{it['fill']}">
      <a class="screen" href="{e(it['url'])}" aria-label="{it['key']}. {e(it['name'])}のホームページを開く">
        <video src="videos/{n}.mp4" poster="videos/{n}.jpg" muted loop playsinline autoplay preload="auto"></video>
        <span class="num" aria-hidden="true">{it['key']}</span>
      </a>
      <a class="link" href="{e(it['url'])}" data-key="{it['key']}" title="{e(it['desc'])}">{e(it.get('short', it['name']))}<span aria-hidden="true"> ↗</span></a>
      <a class="gh" href="{e(it['repo'])}">GitHub: {e(gh(it['repo']))}</a>
    </li>""")
    rows.append(f"""    <li style="--c:{it['fill']}"><span class="n">{it['key']}</span><div>
      <a class="t" href="{e(it['url'])}">{e(it['name'])}</a>
      <p>{e(it['desc'])}</p>
      <p class="u"><a href="{e(it['url'])}">{e(it['url'])}</a></p>
      <p class="u">GitHub: <a href="{e(it['repo'])}">{e(it['repo'])}</a> ・ <a href="videos/1080/{n}.mp4" download>紹介動画（1080×1920）</a></p>
    </div></li>""")

page = f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>githome — X・SNS アプリの紹介</title>
<meta name="description" content="Githito のイベント予定帳と、GitHub で公開されている X・SNS のアプリ8つを、3.2秒の紹介動画で9つ並べたページです。">
<meta name="theme-color" content="#0B0C10">
<meta property="og:title" content="githome — X・SNS アプリの紹介">
<meta property="og:description" content="イベント予定帳と、X・SNS のオープンソースアプリを3.2秒の動画で9つ">
<meta property="og:image" content="https://githitosh.github.io/githome/videos/01-event.jpg">
<style>
  :root {{ color-scheme: dark; --bg:#0B0C10; --panel:#15171D; --line:#2A2D36; --text:#F2F2F4; --mute:#9A9DA8;
          --side:12px; --g:10px; --p:10px; --kp:6px; --L:42px; --head:96px; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; background: var(--bg); color: var(--text); }}
  body {{ font: 15px/1.6 system-ui, -apple-system, "Hiragino Sans", "Noto Sans JP", "Noto Sans CJK JP", sans-serif;
         padding: 0 var(--side) max(24px, env(safe-area-inset-bottom)); }}
  header {{ height: calc(var(--head) - 8px); display: flex; flex-direction: column; justify-content: flex-end;
            max-width: 980px; margin: 0 auto; padding: 0 4px 10px; align-items: center; text-align: center; }}
  .stamp {{ margin: 0; font-size: 12px; color: var(--mute); }}
  h1 {{ margin: 0; font-size: 24px; line-height: 1.3; letter-spacing: .02em; }}
  h1 small {{ font-size: 13px; font-weight: 500; color: var(--mute); margin-left: 8px; }}
  /* テンキー：9つの画面がいつも一画面に入る大きさ（--cw は動画の幅） */
  ol.pad {{
    --cw: min(calc((100vw - 2 * var(--side) - 2 * var(--p) - 2 * var(--g) - 6 * var(--kp) - 6px) / 3),
              max(72px, calc(((100vh - var(--head) - 2 * var(--p) - 2 * var(--g) - 12px) / 3 - var(--L) - 2 * var(--kp) - 2px) * 9 / 16)));
    list-style: none; margin: 0 auto; padding: var(--p); display: grid; gap: var(--g); width: max-content;
    grid-template-columns: repeat(3, calc(var(--cw) + 2 * var(--kp) + 2px));
    background: #101217; border: 1px solid var(--line); border-radius: 22px; }}
  @supports (height: 100svh) {{
    ol.pad {{ --cw: min(calc((100vw - 2 * var(--side) - 2 * var(--p) - 2 * var(--g) - 6 * var(--kp) - 6px) / 3),
                       max(72px, calc(((100svh - var(--head) - 2 * var(--p) - 2 * var(--g) - 12px) / 3 - var(--L) - 2 * var(--kp) - 2px) * 9 / 16))); }}
  }}
  .key {{ display: flex; flex-direction: column; min-width: 0; height: calc(var(--cw) * 16 / 9 + var(--L) + 2 * var(--kp) + 2px);
          background: var(--panel); border: 1px solid var(--line); border-radius: 14px; padding: var(--kp);
          box-shadow: 0 3px 0 #07080B; transition: transform .08s, box-shadow .08s, border-color .15s; }}
  .key:hover, .key:focus-within, .key.on {{ border-color: var(--c); }}
  .key.on {{ transform: translateY(2px); box-shadow: 0 1px 0 #07080B; }}
  .screen {{ position: relative; display: block; width: var(--cw); height: calc(var(--cw) * 16 / 9);
             border-radius: 9px; overflow: hidden; background: #000; }}
  .screen video {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
  .num {{ position: absolute; top: 6px; right: 6px; min-width: 22px; height: 22px; padding: 0 5px;
          border-radius: 7px; background: rgba(0,0,0,.62); border: 1px solid var(--c); color: var(--c);
          font: 700 13px/20px ui-monospace, "SF Mono", Menlo, monospace; text-align: center; }}
  .link {{ display: block; margin-top: 5px; color: var(--c); font-weight: 700; font-size: 13px; line-height: 1.35;
           text-decoration: none; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .link:hover, .link:focus-visible {{ text-decoration: underline; }}
  .gh {{ display: block; margin-top: 1px; font-size: 10px; line-height: 1.4; color: var(--mute); text-decoration: none;
         white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .gh:hover, .gh:focus-visible {{ text-decoration: underline; }}
  section, footer {{ max-width: 760px; margin: 0 auto; padding: 0 4px; }}
  section h2 {{ font-size: 16px; margin: 28px 0 4px; }}
  .lead {{ margin: 0 0 6px; color: var(--mute); font-size: 13px; }}
  ul.list {{ list-style: none; margin: 0; padding: 0; }}
  ul.list li {{ display: flex; gap: 12px; padding: 12px 0; border-top: 1px solid var(--line); }}
  ul.list .n {{ flex: none; width: 28px; height: 28px; border-radius: 8px; border: 1px solid var(--c); color: var(--c);
               font: 700 14px/26px ui-monospace, "SF Mono", Menlo, monospace; text-align: center; }}
  ul.list .t {{ color: var(--c); font-weight: 700; text-decoration: none; }}
  ul.list p {{ margin: 2px 0 0; font-size: 13px; color: var(--text); }}
  ul.list p.u {{ font-size: 12px; color: var(--mute); overflow-wrap: anywhere; }}
  ul.list p.u a {{ color: var(--mute); }}
  footer {{ padding-top: 18px; font-size: 12px; color: var(--mute); }}
  footer a {{ color: var(--mute); }}
  @media (max-width: 560px) {{
    :root {{ --side:6px; --g:6px; --p:6px; --kp:4px; --L:38px; --head:84px; }}
    ol.pad {{ border-radius: 16px; }}
    .key {{ border-radius: 11px; }}
    .screen {{ border-radius: 7px; }}
    .num {{ top: 4px; right: 4px; min-width: 18px; height: 18px; font-size: 11px; line-height: 16px; border-radius: 5px; padding: 0 3px; }}
    .link {{ font-size: 12px; margin-top: 4px; }}
    .gh {{ font-size: 9px; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ .key {{ transition: none; }} }}
</style>
</head>
<body>
<header>
  <p class="stamp">更新日時：{stamp}（日本時間）</p>
  <h1>githome<small>X・SNS アプリの紹介</small></h1>
</header>
<main>
  <ol class="pad" aria-label="9つのアプリ（テンキーの並び）">
{chr(10).join(cells)}
  </ol>
</main>
<section>
  <h2>アプリの一覧</h2>
  <p class="lead">1 は Githito のイベント予定帳（X の投稿から予定を作るページ）。2〜9 は GitHub で公開されている、X や SNS を使うアプリです。動画か名前を押すと、そのアプリのホームページが開きます（GitHub のページは下の小さなリンクから）。キーボードの 1〜9 でも選べます。</p>
  <p class="lead">2〜9 の説明は {data['checked']} 時点の各リポジトリと公式サイトの紹介をもとにしています。3 は公開されたコードなので、X のホームページに飛びます。9 は専用のホームページがないため App Store に飛びます。どれも Githito が作ったものではありません。</p>
  <ul class="list">
{chr(10).join(rows)}
  </ul>
</section>
<footer>
  <p>GitHub <a href="https://github.com/{data['account']}">@{data['account']}</a> ・ 紹介動画は各3.2秒・音なし</p>
</footer>
<script>
  // 動きを減らす設定のときは自動再生しない
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) {{
    document.querySelectorAll('video').forEach(v => {{ v.removeAttribute('autoplay'); v.pause(); }});
  }} else {{
    document.querySelectorAll('video').forEach(v => {{ const p = v.play(); if (p) p.catch(() => {{}}); }});
  }}
  // テンキー：1〜9 でそのキーのリンクへ移る（Enter で開く）
  document.addEventListener('keydown', e => {{
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key;
    if (!/^[1-9]$/.test(k)) return;
    const a = document.querySelector('.link[data-key="' + k + '"]');
    if (!a) return;
    const cell = a.closest('.key'); cell.classList.add('on');
    setTimeout(() => cell.classList.remove('on'), 160);
    a.focus();
  }});
</script>
</body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
print("index.html", stamp)
