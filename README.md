# SAKUOLIA Design System v1.1

叡智が月影に宿るとき — When Wisdom Dwells in Moonlight

Sakuolia Works の全プロダクト（コーポレート / SAKUOLIA PHOTOGRAPH / FinScope / HIZUKE）に
共通する視覚言語を定義するリポジトリです。

## 納品物一覧

| ファイル | 役割 |
| --- | --- |
| `design-system.html` | **実装リファレンス（本編）**。原則・カラー・タイポグラフィ・レイアウト・コンポーネント・各サイト適用ガイド・アクセシビリティ |
| `tokens.css` | デザイントークンの単一情報源（CSSカスタムプロパティ）。新規開発はこれを参照する |
| `tokens.json` | 同トークンの機械可読版（W3C Design Tokens 形式）。ツール連携・コード生成用 |
| `brand-guideline.html` | ブランド基盤（ブランドストーリー・ロゴ・名刺）。v1.0 は前任スタジオ制作、v1.1 でロゴ修正を反映 |
| `sakuolia-moon-navy.svg` / `sakuolia-moon-white.svg` | シンボルマーク正規版（明面用ネイビー / 夜面用ホワイト） |
| `sakuolia-moon-small-navy.svg` / `sakuolia-moon-small-white.svg` | 簡略版（72px / 25mm 未満の表示用。輪郭弧＋ノードのみ） |
| `meishi-template.html` | 名刺テンプレート（ブラウザで編集し `Ctrl/Cmd+P` で入稿PDF化） |
| `SAKUOLIA Template.pptx` | プレゼンテーションテンプレート |

## ロゴ構成規定（v1.1 改定）

シンボル「星座のクレセント」は次の要素のみで構成する。

- **19ノード**（塗り円）。両先端は小ノードで終端する
- **輪郭＝円弧**。隣接ノードを結ぶ円弧で、外側輪郭は半径 583.9・内側輪郭は
  半径 519.4 の円にフィットする（viewBox 1704×1733 基準）
- **弦＝直線 52 本**。ノード間を結ぶ接続線で、うち 19 本は輪郭の隣接ノード間で
  円弧と対になり、弧と弦のあいだにレンズ状の隙間をつくる
- 線幅 4.4（viewBox 基準）・単色（#0B1220 / #FFFFFF）のみ。変形・回転・着色・
  ノードや線の増減・開口部の向きの変更（常に右上）は不可
- 表示幅 72px / 25mm 未満は簡略版（small）を使用。下限 24px / 8mm

> v1.0 の規定にあった「曲線・円弧要素なし」は誤記でした。原画のとおり
> **両輪郭は円弧**です（弦 52 本のトレース自体は正確でした。v1.1 で円弧を
> 追加し、SVG・HTML 埋め込み・PPTX をすべて修正済み）。

## カラートークン

朔の夜 `#0B1220`（基調 60–70%）/ 深夜 `#131C30` / 月影 `#3A4160` /
月光の銀 `#C9D2E3` / 月光 `#F5F7FB` / 月暈の金 `#C7A96B`（<5%）/
鋼青 `#46608C`（リンク・操作）/ 焼込みの橙 `#D96A20`（HIZUKE 系プロダクト専用）

セマンティック層・夜面テーマ・プロダクト別アクセントの定義は `tokens.css` を参照。

## タイポグラフィ

- Web は Google Fonts：**Zen Old Mincho**（Display）/ **Zen Kaku Gothic New**（UI・本文）/
  **IBM Plex Mono**（数値・日付・コード）
- Adobe Fonts が利用できる環境では 源ノ明朝 / 源ノ角ゴシック を同格の代替として認める
- 入稿 PDF は環境依存を避けるため Noto CJK で固定。指定書体での入稿が必要な場合は
  対応フォントを埋め込んだ PDF を別途書き出せます
- HIZUKE の日付スタンプ（7 セグメント）は DSEG7 Classic（SIL OFL・セルフホスト）を指定

## 補足

- QR コードは https://www.sakuolia.jp を指します
- 更新履歴：v1.0 ブランド基盤（前任スタジオ）／ v1.1（2026-07-10）ロゴ輪郭の円弧化、
  トークン外部化（tokens.css / tokens.json）、実装リファレンス（design-system.html）追加
