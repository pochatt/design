# SAKUOLIA Design System v3.0

叡智が月影に宿るとき — When Wisdom Dwells in Moonlight

SAKUOLIA Works の十二のサイト（www / Photo / FinScope / 返済ごよみ / CBDC / 声明くらべ / Zenith / HIZUKE / KernDown / Letter / 書架 / Mirato）に
共通する決まりと、サイトごとに変えてよいところをまとめたリポジトリです。

## 原本がどこにあるか

| もの | 原本 |
| --- | --- |
| 色・書体・余白、ボタンなどの部品、ロゴマーク、名刺、資料の型 | このリポジトリ |
| ヘッダー・フッター・Works メニュー・404・アイコン・ワードマークとサイトの名前 | `corporate` リポジトリの `shared/` |

`shared/chrome.css`、`sakuolia-wordmark-*.svg`、`design-system.html` の中のヘッダー・フッター・名前は、
`corporate` の写しです。直接直さず、`corporate` と `finscope` を隣に置いて写し直します。

```
node tools/sync-shared.mjs          # 写す
node tools/sync-shared.mjs --check  # ずれを報告するだけ
```

`tokens.css` と `components.css` は Letter（`design/`）と書架（`app/assets/css/`）が、`tokens.css` は KernDown（`assets/`）も
コピーを持っています。Letter の `design/` には、マークの SVG のコピーもあります。ここを直しても自動では届かないので、反映するときはファイルを差し替えます。
書架は、夜面の図の配色と、書き出す PDF の表紙も同じ値を持つので、夜の色を替えるときは一度にそろえます。
書架のアプリアイコンと、印刷所へ出す紙版の表紙だけは、前の色 #0B1220 のままです（2026-12-28 時点）。

マークの SVG はこのリポジトリが原本で、`corporate` の `shared/logo/moon.svg`（簡略版）・`moon-tiny.svg`（極小版）・`src/moon.js`（正規版）は
色だけを `currentColor` にした写しです。形を直すときは両方を直し、`npm run icons -- www` と `npm run shared` で配ります。
ずれは `node tools/sync-shared.mjs --check` が見つけます。

## 納品物一覧

| ファイル | 役割 |
| --- | --- |
| `design-system.html` | **実装リファレンス（本編）**。原則・カラー・タイポグラフィ・レイアウト・コンポーネント・各サイト適用ガイド・アクセシビリティ |
| `tokens.css` | デザイントークンの単一情報源（CSSカスタムプロパティ）。新規開発はこれを参照する |
| `tokens.json` | 同トークンの機械可読版（W3C Design Tokens 形式）。ツール連携・コード生成用 |
| `components.css` | 共有コンポーネントCSS（ボタン・カード・タグ・リスト・フォーム等）。`tokens.css` の後に読み込む |
| `meishi.css` | 名刺コンポーネントCSS。`meishi-template.html` と `brand-guideline.html` が共用する |
| `tools/verify-tokens.mjs` | 検証スクリプト。`tokens.css` ⇔ `tokens.json` の同値性と WCAG コントラスト基準を機械検証する（`node tools/verify-tokens.mjs`） |
| `brand-guideline.html` | ブランド基盤（ブランドストーリー・ロゴ・名刺） |
| `sakuolia-wordmark-navy.svg` / `sakuolia-wordmark-white.svg` | ワードマーク「SAKUOLIA Works」（明面用 / 夜面用。`corporate` の写し） |
| `shared/chrome.css` | 共通ヘッダー・フッターの CSS（`corporate` の写し） |
| `tools/sync-shared.mjs` | 上の写しを作り直すスクリプト |
| `sakuolia-moon-navy.svg` / `sakuolia-moon-white.svg` | シンボルマーク正規版（明面用ネイビー / 夜面用ホワイト） |
| `sakuolia-moon-small-navy.svg` / `sakuolia-moon-small-white.svg` | 簡略版（24〜119px / 8〜40mm。糸を太くした版） |
| `sakuolia-moon-tiny-navy.svg` / `sakuolia-moon-tiny-white.svg` | 極小版（16〜23px。糸を2本に減らした版。画面だけ） |
| `meishi-template.html` | 名刺テンプレート（ブラウザで編集し `Ctrl/Cmd+P` で入稿PDF化） |
| `SAKUOLIA Template.pptx` | プレゼンテーションの型。決算説明（IR）と調査報告に使える30枚の見本と、11のレイアウト。数字はすべて架空 |
| `SAKUOLIA Template IBD.pptx` | 同じ型で組んだ、買収スキームの提案書の見本。23枚。会社も数字もすべて架空 |
| `template-preview.webp` / `template-ibd-preview.webp` | 上の2つの見本の一覧（design-system.html で表示） |
| `archive/` | 過去の版。いまは使わない（旧マーク「星座のクレセント」など） |

## ロゴ構成規定（v3.0）

シンボルは「**三すじの月**」。細い糸を三本だけ張ると、そのあいだに、描いていない月が見える。

- **一つの円、二つの極**。三本の糸は、円の両端にある同じ二点から出て、同じ二点へ帰る。糸の端の太さはゼロ
- **糸＝半楕円と半楕円のあいだ**。円の半径を 1 として、糸の外側の縁の横半径と太さで決まる（右を正とする）

| 版 | 傾き | 右の糸（外・太さ） | 中の糸（外・太さ） | 左の糸（外・太さ） | 使う大きさ |
| --- | --- | --- | --- | --- | --- |
| 正規版 `sakuolia-moon-*` | 24° | 1・0.15 | 0.68・0.05 | −1・0.022 | 120px / 40mm 以上 |
| 簡略版 `sakuolia-moon-small-*` | 28° | 1・0.27 | 0.52・0.14 | −1・0.13 | 24〜119px / 8〜40mm |
| 極小版 `sakuolia-moon-tiny-*` | 28° | 1・0.44 | なし | −1・0.17 | 16〜23px（画面だけ） |

- 単色（#002244 / #FFFFFF）のみ。色を分けない、円の中を塗らない、影や光を付けない。
  www の詩の節だけは、背景として淡く敷く（#8FA6CC、不透明度 42%）
- 変形・反転・回転は不可。太い糸は常に右下。糸を足したり、版を混ぜたりしない
- クリアスペース＝シンボル高さの 25% を四方に確保（SVG に余白は含まれない）。共通ヘッダーのように名前と並べるときは、共通部品の間隔に従う
- アイコンは、朔の夜の地に白。ホーム画面用は簡略版、タブ用は極小版

> v2.0 までのマーク「星座のクレセント」は [`archive/v2.0/`](archive/v2.0/) に、当時の規定と一緒に残してあります。

## プレゼンテーションの型

どちらも `tools/build-pptx.py`（配色・レイアウト・表の書式）から組みます。見本のページは、決算説明・調査報告が `tools/pptx_slides.py`、
買収スキームの提案書が `tools/pptx_ibd.py` です。

```
pip install python-pptx && python3 tools/build-pptx.py [ir|ibd]   # 付けなければ両方
```

- 型を直すときは、これらを直して組み直す。PowerPoint で直接直した分は、組み直すと消える
- 書体は BIZ UDPゴシック。色と書体はテーマに入っているので、図形やグラフは、テーマの色から選ぶ
- 見本の数字は架空だが、ページのあいだで計算は合わせてある。一つ直したら、つながる数字も直す
- 提案書の数字は、`pptx_ibd.py` のはじめにある「計算」から出す。株価や価格を変えて組み直すと、表とグラフの数字がそろって変わる。
  題や説明の文に書いた数字は、読み直して合わせる。制度と税務の記述は 2026年12月に確かめたもので、使う前に専門家の確認が要る
- 決算説明・調査報告の最後の2枚（使い方）は、配る前に消す。「ご注意」の文面は見本なので、使う前に法務の担当に確かめる

## カラートークン

朔の夜 `#002244`/ 深夜 `#0B3157` / 月影 `#3A4160` /
月光の銀 `#C9D2E3` / 月光 `#F5F7FB` / 月暈の金 `#C7A96B`（<5%）/
鋼青 `#46608C`（リンク・操作）/ 焼込みの橙 `#D96A20`（印刷・図版の日付）

上記8色に加え、テキスト・罫線の実務色として**支色6色**を v1.2 で命名した
（宵墨 / 薄暮 / 淡月 / 月白 / 薄月 / 宵闇。値は従来のセマンティック値と同一）。

v2.0 で、各サイトの実装から**実装色8色**を取り込みました：藍 `#003366` / 古金 `#8C6F3D` /
灯金 `#E3CB98` / 火日 `#FF9A2E` / 焦がし `#B05C08` / 常磐 `#00463C` / 若葉 `#E6F5C8` / 生成 `#F3F0E6`。

文字・枠線・ボタンに使うアクセントは `--accent-text`（明面＝古金、夜面＝灯金）です。`--accent`（月暈の金）は
白地で 2.25:1 しかないので、罫線や印だけに使います。

フォーカスリング（`--focus-ring`）はテーマで解決する——**明面＝鋼青／夜面＝金**。
金は明面上で 2.1:1 しかなく WCAG 1.4.11（非テキストコントラスト 3:1）を
満たさないため、v1.2 で明面の解決値を是正した。

セマンティック層・夜面テーマ・プロダクト別アクセントの定義は `tokens.css` を参照。

## タイポグラフィ

- **Zen の組**：Zen Old Mincho（見出し）＋ Zen Kaku Gothic New（本文）。書架・KernDown・Letter（Photo と HIZUKE は本文も Zen Old Mincho）
- **Noto の組**：Noto Serif JP（見出し）＋ Noto Sans JP（本文）。FinScope・返済ごよみ・CBDC・Zenith（www は本文も Noto Serif JP）
- 声明くらべだけは、Space Grotesk・Inter と Noto Sans JP の独自の組
- 新しいサイトはどちらかの組を選び、混ぜない。コードや日付には IBM Plex Mono も使える
- ワードマークとサイトの名前は書体ではなく SVG。v1.4 の Zen Kurenaido（`--font-logotype`）は互換のためだけに残す
- Adobe Fonts が利用できる環境では 源ノ明朝 / 源ノ角ゴシック を同格の代替として認める
- 名刺の入稿 PDF はブラウザ印刷で生成し、Zen Old Mincho / Zen Kaku Gothic New
  （Google Fonts）が埋め込まれる。オフラインではローカルフォント（Yu Mincho 等）に
  フォールバックし体裁が変わるため、**入稿PDFの書き出しは必ずネットワーク接続下で行う**
- HIZUKE の日付スタンプ（7 セグメント）は DSEG7 Classic（SIL OFL・セルフホスト）を指定

## 検証

トークンを変更・追加したら必ず実行する：

```
node tools/verify-tokens.mjs
```

`tokens.css` ⇔ `tokens.json` の同値性と、実装リファレンスに
記載した WCAG コントラスト比（テキスト AA/AAA・非テキスト 3:1）を機械検証します。

## 名刺の入稿について

`meishi-template.html` をブラウザで開き、文字を書き換えて `Ctrl/Cmd+P`
（背景のグラフィックON・余白なし）で **塗り足し3mm込みの 97×61mm PDF**
（仕上がり 91×55mm）になります。裏は白紙（基本・片面刷り）と、月と詩（両面刷り）から選べます。
月は一枚に一つだけなので、裏に月を置くと、表の月は外れます。ブラウザ印刷はトンボ（`@page marks`）非対応の
ため、トンボが必要な場合は印刷所の面付けに委ねてください。

## 補足

- 名刺の紺は、特色1色で刷るのがいちばんきれい。発注の前に、実際の紙で1枚試し刷りをする
- 名刺に QR コードは入れない（住所が短く、手で打てる）。前の名刺は `archive/meishi-v2/` にある
- 更新履歴：
  - v1.0 ブランド基盤（前任スタジオ）
  - v1.1（2026-07-10）ロゴを原画から全面再トレース、トークン外部化
    （tokens.css / tokens.json）、実装リファレンス（design-system.html）追加
  - v1.2（2026-07-11）参照の一元化と検証体制の整備——フォーカスリングをテーマ解決に
    是正（明面＝鋼青／夜面＝金、WCAG 1.4.11 準拠）、支色6色を命名、components.css /
    meishi.css へコンポーネントを外部化、brand-guideline のインライントークンと
    base64 ロゴを撤去、tokens.json の DTCG 準拠修正、verify-tokens.mjs 追加、
    ロゴ最小サイズ規定への整合（名刺・フッターを簡略版に）、名刺印刷仕様の記述を是正
  - v1.3（2026-07-11）ロゴマスターの合理化——ノード半径を3段階（21 / 19.5 / 13）に
    正規化、擬似直線弧3本を直線化（弦11・弧19・曲線5）、viewBox をインク実体に
    タイトクロップ（クリアスペースは規定側で担保）、簡略版への切替閾値を
    72px / 25mm → 120px / 40mm に是正、ロックアップのシンボルを簡略版に変更
  - v1.4（2026-07-11）SAKUOLIA ワードマーク専用書体 Zen Kurenaido を追加
    （`--font-logotype` / `font.family.logotype`）。ロゴマークとの横組み
    ロックアップ・名刺ウォーターマーク（表裏）・design-system.html の
    ロゴタイプ見本に適用。本文・見出し・ブランドラベルの書体は変更なし
  - v2.0（2026-12-22）作り直した十のサイトに合わせて改訂。ワードマークを鉛筆風の SVG に変更、
    共通ヘッダー・フッターを収録、実装色8色と `--accent-text` などを追加、夜の3色を黒寄りから紺へ変更（#0B1220 → #002244 など）、
    `.btn-primary` を追加し `.btn-accent` を白地で読める色に是正、原則を「白い紙に、夜を置く」に改定。
    `SAKUOLIA Template.pptx` も同じ紺に変更
  - v3.0（2026-12-28）シンボルを「星座のクレセント」から「三すじの月」に変更（正規・簡略・極小の3版。旧マークは `archive/v2.0/`）。
    名刺・ガイドライン・全サイトのヘッダーとフッター・www のアイコンも差し替え。サイトの名前（Photo・Letter）、書体の組、
    最初の画面、言語の切り替えなどの記述を、公開中のサイトに合わせて修正。トークンの値は v2.0 から変えていない。
    PPTX は、決算説明（IR）と調査報告に使える型へ作り直し、買収スキームの提案書の見本を加えた。書架の夜の色も #002244 にそろえた。
    名刺を作り直し（横書き、裏は白紙が基本）、前の名刺を `archive/meishi-v2/` へ移した
