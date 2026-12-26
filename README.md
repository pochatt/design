# SAKUOLIA Design System v2.0

叡智が月影に宿るとき — When Wisdom Dwells in Moonlight

SAKUOLIA Works の十二のサイト（www / PHOTO / FinScope / 返済ごよみ / CBDC / 声明くらべ / Zenith / HIZUKE / KernDown / LETTER / 書架 / Mirato）に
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

`tokens.css` と `components.css` は LETTER（`design/`）と書架（`app/assets/css/`）が、`tokens.css` は KernDown（`assets/`）も
コピーを持っています。ここを直しても自動では届かないので、反映するときはファイルを差し替えます。

## 納品物一覧

| ファイル | 役割 |
| --- | --- |
| `design-system.html` | **実装リファレンス（本編）**。原則・カラー・タイポグラフィ・レイアウト・コンポーネント・各サイト適用ガイド・アクセシビリティ |
| `tokens.css` | デザイントークンの単一情報源（CSSカスタムプロパティ）。新規開発はこれを参照する |
| `tokens.json` | 同トークンの機械可読版（W3C Design Tokens 形式）。ツール連携・コード生成用 |
| `components.css` | 共有コンポーネントCSS（ボタン・カード・タグ・リスト・フォーム等）。`tokens.css` の後に読み込む |
| `meishi.css` | 名刺コンポーネントCSS。`meishi-template.html` と `brand-guideline.html` が共用する |
| `tools/verify-tokens.mjs` | 検証スクリプト。`tokens.css` ⇔ `tokens.json` の同値性と WCAG コントラスト基準を機械検証する（`node tools/verify-tokens.mjs`） |
| `brand-guideline.html` | ブランド基盤（ブランドストーリー・ロゴ・名刺）。v1.0 は前任スタジオ制作、v1.1 でロゴ修正、v1.2 で参照を tokens.css / SVG に一元化、v2.0 でワードマークを差し替え |
| `sakuolia-wordmark-navy.svg` / `sakuolia-wordmark-white.svg` | ワードマーク「SAKUOLIA Works」（明面用 / 夜面用。`corporate` の写し） |
| `shared/chrome.css` | 共通ヘッダー・フッターの CSS（`corporate` の写し） |
| `tools/sync-shared.mjs` | 上の写しを作り直すスクリプト |
| `sakuolia-moon-navy.svg` / `sakuolia-moon-white.svg` | シンボルマーク正規版（明面用ネイビー / 夜面用ホワイト） |
| `sakuolia-moon-small-navy.svg` / `sakuolia-moon-small-white.svg` | 簡略版（120px / 40mm 未満の表示用。輪郭弧＋ノードのみ） |
| `meishi-template.html` | 名刺テンプレート（ブラウザで編集し `Ctrl/Cmd+P` で入稿PDF化） |
| `SAKUOLIA Template.pptx` | プレゼンテーションテンプレート |

## ロゴ構成規定（v1.3 改定）

シンボル「星座のクレセント」は次の要素のみで構成する。

- **19ノード**（塗り円）。半径は3段階 — 主要 21.0・中間 19.5・終端 13.0
  （簡略版は各2倍）。両先端は小ノードで終端する
- **輪郭＝円弧**。隣接ノードを結ぶ円弧で、外側輪郭は半径 583.9・内側輪郭は
  半径 519.4 の円にフィットする（座標系は viewBox `242 253 1211 1228`）
- **ストランド 35 本**（直線の弦 11・円弧 19・緩い自由曲線 5）。糸掛け細工のように
  ノードのピンへ巻き付いて終端し、輪郭の隣接ノード間では弧と弦が対になって
  レンズ状の隙間をつくる。先端部では輪郭に沿う扇状の弧が重なる
- 線幅 7.0（viewBox 基準・原画実測値）・単色（#002244 / #FFFFFF）のみ。
  変形・回転・着色・ノードや線の増減・開口部の向きの変更（常に右上）は不可
- クリアスペース＝シンボル高さの 25% を四方に確保。v1.3 で SVG への余白の
  焼き込みを廃止したため、余白はレイアウト側で確保する
- 表示幅 120px / 40mm 未満は簡略版（small）を使用。下限 24px / 8mm

> v1.0 のトレースは輪郭が直線化されていたほか、内部ストランドの構成も原画と
> 異なっていました。v1.1 では原画（1704×1733）からシンボル全体を再トレースし
> （インク一致率 約98%・過剰描画 0.7% 未満）、SVG・HTML 埋め込み・PPTX を
> すべて差し替えています。マスターデータは `sakuolia-moon-navy.svg` です。
>
> v1.3 ではトレース値を清書し、マスターを「作図」に昇格しました——ノード半径の
> 3段階正規化、矢高（サジッタ）が線幅の半分以下の擬似直線弧3本の直線化、
> viewBox のインク実体へのタイトクロップ（1704×1733 → 1211×1228）。
> インクの変化はいずれも線幅の半分未満で、視覚上は同一です。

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

- **Zen の組**：Zen Old Mincho（見出し）＋ Zen Kaku Gothic New（本文）。書架・KernDown・LETTER・Zenith
- **Noto の組**：Noto Serif JP（見出し）＋ Noto Sans JP（本文）。FinScope・返済ごよみ・CBDC（www は本文も Noto Serif JP）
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
（仕上がり 91×55mm）になります。ブラウザ印刷はトンボ（`@page marks`）非対応の
ため、トンボが必要な場合は印刷所の面付けに委ねてください。

## 補足

- QR コードは https://www.sakuolia.jp を指します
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
