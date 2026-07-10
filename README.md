# SAKUOLIA Design System v1.3 — 納品構成

叡智が月影に宿るとき — When Wisdom Dwells in Moonlight

## v1.3 改訂内容（ご指摘への対応）

1. **名刺をブランドガイドライン内に統合**
   `00_BrandGuideline/brand-guideline.html` に「05 — Business Card」節を新設し、
   表・裏の名刺デザインをHTMLコンポーネントとして直接埋め込みました。ガイドライン
   単体で名刺の見本と展開ルールを確認できます。編集用の単独テンプレートも
   `02_BusinessCard/meishi-template.html` に同梱しています。
2. **名刺レイアウトの崩れ・見切れを解消**
   崩れの主因は、WeasyPrintがフレックス配置とWebフォント（Google Fonts）を
   解決できず要素位置がずれていたことでした。対策として、
   (a) 全要素を絶対座標に変更、(b) 氏名・英字・所属の縦位置を余白ベースで再設計、
   (c) 入稿PDFはローカルの Noto Serif/Sans CJK JP で組版してメトリクスを固定。
   全要素がトリム内（右端 最大85.4mm ≦ 91mm、下端 最大49.5mm ≦ 55mm）に収まり、
   氏名・肩書・所属・連絡先・QRが重ならないことを画素単位で検証済みです。
3. **ロゴ：端点付近の小ノードを削除**
   原画の先端は大ノード（半径約12px）で終端しており、その近傍にあった小ノード
   （上：半径7.3px、下：半径約6.5px）は原案由来ではないため削除しました。
   結果、ノードは19点、両先端は単一の大ノードで終端します（座標は実測値のまま）。
   円弧の二重線は v1.2 で解消済み（両輪郭ともノード間直線）。

## フォルダ構成

```
00_BrandGuideline/  brand-guideline.html
                    — カラー / タイポ / ロゴ / コンポーネント / 名刺 を一望できる
                      自己完結ガイドライン（ロゴ・QRは埋め込み済み）
01_Logo/
  master/           標準（19ノード・直線のみ）。表示幅 25mm / 72px 以上
  small-use/        小サイズ用（座標同一・線量増量、白抜き0.15mm確保）
02_BusinessCard/    meishi-template.html — 汎用テンプレート（文字を直接編集可）
                    sakuolia-meishi_91x55_tombow.pdf — 入稿見本（トンボ・塗り足し3mm）
                    preview-omote.png / preview-ura.png
03_Presentation/    SAKUOLIA_Template.pptx — 7型テンプレート
04_Web/             tokens.css — Webの単一情報源
```

## ロゴ構成規定

- シンボルは **19ノード＋直線のみ**。曲線・円弧要素なし。両先端は大ノードで終端
- 両輪郭＝隣接ノードを結ぶ直線／内部＝各ノードから最近傍への接続線
- 単色（#0B1220 / #FFFFFF）のみ。変形・回転・ノードや線の増減不可
- 表示幅 25mm / 72px 未満は small-use を使用（最小 8mm / 24px）

## カラートークン

朔の夜 #0B1220（基調60–70%）/ 深夜 #131C30 / 月影 #3A4160 / 月光の銀 #C9D2E3 /
月光 #F5F7FB / 月暈の金 #C7A96B（<5%）/ 鋼青 #46608C / 焼込みの橙 #D96A20（ツール専用）

## 補足

- ブラウザ表示は Zen Old Mincho / Zen Kaku Gothic New（Webフォント）。入稿PDFは
  環境依存を避けるため Noto CJK で固定しています。指定書体での入稿が必要な場合は
  対応フォントを埋め込んだPDFを別途書き出せますのでお知らせください。
- QRコードは https://www.sakuolia.jp を指します。
