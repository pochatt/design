"""プレゼンテーションの型を組む。

    pip install python-pptx && python3 tools/build-pptx.py [ir|ibd]

ir  = SAKUOLIA Template.pptx      決算説明・調査報告(見本は pptx_slides.py)
ibd = SAKUOLIA Template IBD.pptx  買収スキームの提案書(見本は pptx_ibd.py)
どちらも付けなければ、両方を組む。

マスター・レイアウト・配色・表の書式と、見本のスライドをすべてここで書く。
PowerPoint で直接直したものは、次に実行すると消える。型そのものを直すときは、ここを直す。
色は tokens.css、マークは sakuolia-moon-*.svg と同じ形を使う。
"""
import copy, re, sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE as CT, XL_LABEL_POSITION as LP, XL_LEGEND_POSITION as LG, XL_TICK_LABEL_POSITION as TL, XL_TICK_MARK as TM
from pptx.enum.dml import MSO_LINE, MSO_THEME_COLOR as T
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE as S
from pptx.enum.text import MSO_ANCHOR as A, PP_ALIGN as P
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FONT = "BIZ UDPゴシック"
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
# 配色。accent1〜4 はグラフの系列の順。白地・色覚の見え方の差を確かめた並び
COLORS = dict(dk1="1B2233", lt1="FFFFFF", dk2="002244", lt2="F5F7FB", accent1="1F5A96", accent2="B8862F",
              accent3="14917F", accent4="B0503A", accent5="9AA5BD", accent6="DDE3EE", hlink="46608C", folHlink="5A6478")
INK, WHITE, NIGHT, PALE = T.TEXT_1, T.BACKGROUND_1, T.TEXT_2, T.BACKGROUND_2
BLUE, GOLD, TEAL, BRICK, GRAY, LINE, STEEL, MUTE = (T.ACCENT_1, T.ACCENT_2, T.ACCENT_3, T.ACCENT_4, T.ACCENT_5, T.ACCENT_6,
                                                   T.HYPERLINK, T.FOLLOWED_HYPERLINK)
W, H, MX = 13.333, 7.5, 0.6
CW = W - MX * 2
TOP, BOTTOM = 1.7, 6.42  # 本文の上端と下端
emu = lambda inch: int(round(inch * 914400))


# ---------------------------------------------------------------- マーク(SVG の path を PowerPoint の図形にする)
def moon(name, x, y, size, color, sid=90):
    """円弧だけの SVG path を、色を変えられる図形(custGeom)に写す。"""
    import math
    d = re.search(r' d="([^"]+)"', (ROOT / f"sakuolia-moon-{name}navy.svg").read_text()).group(1)
    tok = re.findall(r"[MAZ]|-?\d*\.?\d+", d)
    out, i, cur, start = [], 0, None, None
    pt = lambda x, y: f'<a:pt x="{round(x * 100)}" y="{round(y * 100)}"/>'
    while i < len(tok):
        c = tok[i]
        if c == "M":
            cur = start = (float(tok[i + 1]), float(tok[i + 2])); i += 3
            out.append(f"<a:moveTo>{pt(*cur)}</a:moveTo>")
        elif c == "Z":
            out.append("<a:close/>"); cur = start; i += 1
        elif c == "A":
            rx, ry, rot, big, sweep, x2, y2 = (float(v) for v in tok[i + 1:i + 8]); i += 8
            # W3C SVG 実装ノートの式で中心と角度を出し、30度ごとに三次ベジェへ
            f = math.radians(rot); co, si = math.cos(f), math.sin(f); x1, y1 = cur
            u, v = co * (x1 - x2) / 2 + si * (y1 - y2) / 2, -si * (x1 - x2) / 2 + co * (y1 - y2) / 2
            k = max(1.0, u * u / rx / rx + v * v / ry / ry) ** .5; rx, ry = rx * k, ry * k
            q = max(0.0, (rx * rx * ry * ry - rx * rx * v * v - ry * ry * u * u) / (rx * rx * v * v + ry * ry * u * u)) ** .5
            q = -q if big == sweep else q
            cxp, cyp = q * rx * v / ry, -q * ry * u / rx
            cx, cy = co * cxp - si * cyp + (x1 + x2) / 2, si * cxp + co * cyp + (y1 + y2) / 2
            a1 = math.atan2((v - cyp) / ry, (u - cxp) / rx); a2 = math.atan2((-v - cyp) / ry, (-u - cxp) / rx)
            da = a2 - a1
            if sweep and da < 0: da += 2 * math.pi
            if not sweep and da > 0: da -= 2 * math.pi
            n = max(1, math.ceil(abs(da) / math.radians(30))); s = da / n; h = 4 / 3 * math.tan(s / 4)
            P_ = lambda a, dx=0, dy=0: (cx + co * rx * (math.cos(a) + dx) - si * ry * (math.sin(a) + dy),
                                        cy + si * rx * (math.cos(a) + dx) + co * ry * (math.sin(a) + dy))
            for j in range(n):
                a, b = a1 + s * j, a1 + s * (j + 1)
                out.append("<a:cubicBezTo>" + pt(*P_(a, -h * math.sin(a), h * math.cos(a))) + pt(*P_(b, h * math.sin(b), -h * math.cos(b))) + pt(*P_(b)) + "</a:cubicBezTo>")
            cur = (x2, y2)
        else:
            raise ValueError(f"知らない path の命令: {c}")
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="マーク 三すじの月" descr="SAKUOLIA のマーク「三すじの月」"/><p:cNvSpPr><a:spLocks noChangeAspect="1"/></p:cNvSpPr><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(size)}" cy="{emu(size)}"/></a:xfrm><a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst><a:path w="100000" h="100000">{"".join(out)}</a:path></a:pathLst></a:custGeom><a:solidFill><a:schemeClr val="{color}"/></a:solidFill><a:ln><a:noFill/></a:ln></p:spPr></p:sp>')


# ---------------------------------------------------------------- レイアウトの部品
def lvl(n, size, color="tx1", bold=0, ind=0, hang=0, bu="", before=0, spc=115, algn="l"):
    b = f'<a:buFont typeface="Arial"/><a:buChar char="{bu}"/>' if bu else "<a:buNone/>"
    clr = f'<a:buClr><a:schemeClr val="accent1"/></a:buClr>' if bu else ""
    return (f'<a:lvl{n}pPr marL="{emu(ind + hang)}" indent="{-emu(hang)}" algn="{algn}" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
            f'<a:lnSpc><a:spcPct val="{spc}000"/></a:lnSpc><a:spcBef><a:spcPts val="{before * 100}"/></a:spcBef>{clr}{b}'
            f'<a:defRPr sz="{int(size * 100)}" b="{bold}" kern="1200"><a:solidFill><a:schemeClr val="{color}"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl{n}pPr>')


def ph(idx, type_, name, box, prompt, style="", anchor="t", sid=None, inset=0):
    x, y, w, h = box
    t = f' type="{type_}"' if type_ else ""
    i = f' idx="{idx}"' if idx else ""
    lst = f"<a:lstStyle>{style}</a:lstStyle>" if style else "<a:lstStyle/>"
    paras = "".join(f'<a:p><a:pPr lvl="{n}"/><a:r><a:rPr lang="ja-JP" altLang="en-US"/><a:t>{s}</a:t></a:r></a:p>' for n, s in enumerate(prompt.split("|")))
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid or 20 + idx}" name="{name}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph{t}{i} {"hasCustomPrompt=" + chr(34) + "1" + chr(34) if type_ != "sldNum" else ""}/></p:nvPr></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm></p:spPr>'
            f'<p:txBody><a:bodyPr lIns="{inset}" tIns="{inset}" rIns="{inset}" bIns="{inset}" anchor="{anchor}"><a:normAutofit/></a:bodyPr>{lst}{paras}</p:txBody></p:sp>')


def label(sid, name, box, text, size, color, algn="l", field=""):
    x, y, w, h = box
    run = (f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="{field}">' if field else "<a:r>") + \
          f'<a:rPr lang="ja-JP" altLang="en-US" sz="{int(size * 100)}"><a:solidFill><a:schemeClr val="{color}"/></a:solidFill></a:rPr><a:t>{text}</a:t>' + ("</a:fld>" if field else "</a:r>")
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{name}"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="{algn}"/>{run}</a:p></p:txBody></p:sp>')


TITLE = lambda: ph(0, "title", "結論", (MX, 0.68, CW, 0.86), "このページの結論を、一文で書く（2行まで）", sid=2)
TOPIC = lambda: ph(13, "body", "話題", (MX, 0.4, CW - 2, 0.26), "話題（例：決算ハイライト）", lvl(1, 12, "hlink", 1, spc=100), "ctr")
NOTE = lambda: ph(16, "body", "出所と注", (MX, 6.5, CW, 0.44), "（注）　定義・対象・集計の方法|", lvl(1, 10, "folHlink", spc=105) + lvl(2, 10, "folHlink", spc=105), "b")
CAP = lambda idx, x, w, y=TOP: ph(idx, "body", f"図表の題 {idx}", (x, y, w, 0.3), "図表0　何の、いつの、どの単位の数字か", lvl(1, 13, "tx2", 1, spc=100), "ctr")
BODY = lambda idx, box, s1=16, name="本文": ph(idx, "body", name, box, "要点を短く書く|根拠や内訳|補足", lvl(1, s1, hang=.2, bu="•", before=9) + lvl(2, s1 - 2, "folHlink", ind=.2, hang=.2, bu="–", before=4) + lvl(3, 12, "folHlink", ind=.4, hang=.18, bu="·", before=3))
CHART = lambda idx, box: ph(idx, "chart", f"グラフ {idx}", box, "グラフを入れる", lvl(1, 12, "folHlink"))
TABLE = lambda idx, box: ph(idx, "tbl", f"表 {idx}", box, "表を入れる", lvl(1, 12, "folHlink"))
SIDE = 8.0  # 図表＋示唆の、図の幅
MOON_C, WHITE_C = "accent6", "bg1"

LAYOUTS = [
    ("表紙", "title", "bg2n", lambda: moon("", 8.35, 1.55, 4.1, "bg1") +
     ph(0, "ctrTitle", "題", (0.9, 2.05, 7.0, 1.65), "資料の題（2行まで）", lvl(1, 36, "bg1", 1, spc=112), "b", 2) +
     ph(1, "subTitle", "副題", (0.9, 3.9, 7.0, 0.8), "副題・対象の期間", lvl(1, 18, "accent6", spc=120), "t", 3) +
     ph(14, "body", "日付", (0.9, 5.65, 7.0, 0.34), "YYYY年M月D日", lvl(1, 14, "bg1", spc=100), "ctr") +
     ph(15, "body", "名義", (0.9, 6.0, 7.0, 0.62), "社名・部署（上場会社は証券コードと市場も）", lvl(1, 14, "bg1", spc=115), "t")),
    ("章扉", "secHead", "bg2n", lambda: moon("small-", 0.9, 0.85, 0.62, "bg1") +
     ph(0, "title", "章の題", (0.9, 2.75, 10.5, 1.0), "章の題", lvl(1, 34, "bg1", 1, spc=110), "t", 2) +
     ph(1, "body", "章で答える問い", (0.9, 3.85, 10.5, 1.4), "この章で答える問いを、一文で書く", lvl(1, 18, "accent6", spc=130), "t", 3)),
    ("本文", "obj", None, lambda: TOPIC() + TITLE() + BODY(1, (MX, TOP, CW, BOTTOM - TOP), 18) + NOTE()),
    ("題のみ", "titleOnly", None, lambda: TOPIC() + TITLE() + NOTE()),
    ("図表と示唆", None, None, lambda: TOPIC() + TITLE() + CAP(14, MX, SIDE) + CHART(15, (MX, TOP + .35, SIDE, BOTTOM - TOP - .35)) + BODY(1, (MX + SIDE + .5, TOP + .35, CW - SIDE - .5, BOTTOM - TOP - .35), 16, "示唆") + NOTE()),
    ("図表を大きく", None, None, lambda: TOPIC() + TITLE() + CAP(14, MX, CW) + CHART(15, (MX, TOP + .35, CW, BOTTOM - TOP - .35)) + NOTE()),
    ("図表を2つ", None, None, lambda: TOPIC() + TITLE() + "".join(CAP(14 + 3 * k, x, 5.82) + CHART(15 + 3 * k, (x, TOP + .35, 5.82, BOTTOM - TOP - .35)) for k, x in enumerate((MX, MX + 6.313))).replace('id="37"', 'id="47"') + NOTE()),
    ("数表", None, None, lambda: TOPIC() + TITLE() + CAP(14, MX, CW) + TABLE(15, (MX, TOP + .35, CW, BOTTOM - TOP - .35)) + NOTE()),
    ("2段組", "twoObj", None, lambda: TOPIC() + TITLE() + BODY(1, (MX, TOP, 5.82, BOTTOM - TOP), 16, "左") + BODY(2, (MX + 6.313, TOP, 5.82, BOTTOM - TOP), 16, "右") + NOTE()),
    ("注意書き", None, None, lambda: ph(0, "title", "題", (MX, 0.68, CW, 0.5), "ご注意", sid=2) + ph(1, "body", "文章", (MX, 1.55, 10.4, 5.2), "免責や注意の文章", lvl(1, 14, before=10, spc=135))),
    ("裏表紙", None, "bg2n", lambda: moon("small-", 5.92, 1.75, 1.5, "bg1") +
     ph(0, "title", "結び", (1.5, 3.7, W - 3, 0.6), "社名", lvl(1, 24, "bg1", 1, algn="ctr"), "ctr", 2) +
     ph(1, "body", "連絡先", (1.5, 4.45, W - 3, 1.3), "部署・電話・メール・URL", lvl(1, 14, "accent6", spc=140, algn="ctr"), "t", 3)),
]


def build_master(prs, footer):
    m = prs.slide_master
    theme = next(r.target_part for r in m.part.rels.values() if r.reltype.endswith("/theme"))
    x = theme.blob.decode("utf8")
    clr = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in COLORS.items())
    x = re.sub(r"<a:clrScheme.*?</a:clrScheme>", f'<a:clrScheme name="SAKUOLIA">{clr}</a:clrScheme>', x, flags=re.S)
    f = f'<a:latin typeface="{FONT}"/><a:ea typeface="{FONT}"/><a:cs typeface=""/><a:font script="Jpan" typeface="{FONT}"/>'
    x = re.sub(r"<a:fontScheme.*?</a:fontScheme>", f'<a:fontScheme name="SAKUOLIA"><a:majorFont>{f}</a:majorFont><a:minorFont>{f}</a:minorFont></a:fontScheme>', x, flags=re.S)
    # 図形・線の既定の見た目。影や立体は付けない
    flat = '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3
    x = re.sub(r"<a:effectStyleLst>.*?</a:effectStyleLst>", f"<a:effectStyleLst>{flat}</a:effectStyleLst>", x, flags=re.S)
    dflt = ('<a:objectDefaults><a:spDef><a:spPr><a:solidFill><a:schemeClr val="bg2"/></a:solidFill><a:ln w="9525"><a:solidFill><a:schemeClr val="accent5"/></a:solidFill></a:ln></a:spPr>'
            '<a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle><a:defPPr algn="ctr"><a:defRPr sz="1400"><a:solidFill><a:schemeClr val="tx1"/></a:solidFill></a:defRPr></a:defPPr></a:lstStyle></a:spDef>'
            '<a:lnDef><a:spPr><a:ln w="12700"><a:solidFill><a:schemeClr val="hlink"/></a:solidFill></a:ln></a:spPr><a:bodyPr/><a:lstStyle/></a:lnDef></a:objectDefaults>')
    x = re.sub(r"<a:objectDefaults\s*/>|<a:objectDefaults>.*?</a:objectDefaults>", dflt, x, flags=re.S)
    x = re.sub(r'(<a:theme [^>]*?)name="[^"]*"', r'\1name="SAKUOLIA"', x)
    theme._blob = x.encode("utf8")

    tree = (f'<p:cSld {NS}><p:bg><p:bgPr><a:solidFill><a:schemeClr val="bg1"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
            + ph(0, "title", "結論", (MX, 0.68, CW, 0.86), "このページの結論を、一文で書く", sid=2).replace(' hasCustomPrompt="1"', "")
            + ph(1, "body", "本文", (MX, TOP, CW, BOTTOM - TOP), "要点|根拠や内訳|補足", sid=3).replace(' hasCustomPrompt="1"', "")
            + moon("small-", MX, 7.02, 0.32, "tx2", 7) + label(8, "名義", (MX + .42, 7.02, 6, .32), footer, 10, "folHlink")
            + label(9, "ページ番号", (W - MX - 1, 7.02, 1, .32), "‹#›", 11, "folHlink", "r", "slidenum") + "</p:spTree></p:cSld>")
    el = m._element
    el.replace(el.find(qn("p:cSld")), parse_xml(tree))
    tx = (f'<p:txStyles {NS}><p:titleStyle>{lvl(1, 24, "tx2", 1, spc=112).replace("+mn-", "+mj-")}</p:titleStyle><p:bodyStyle>'
          + lvl(1, 18, hang=.2, bu="•", before=9) + lvl(2, 16, "folHlink", ind=.2, hang=.2, bu="–", before=4) + lvl(3, 14, "folHlink", ind=.4, hang=.18, bu="·", before=3)
          + "".join(lvl(n, 12, "folHlink", ind=.6, hang=.18, bu="·", before=3) for n in (4, 5)) + "</p:bodyStyle><p:otherStyle>"
          + "".join(lvl(n, 14) for n in range(1, 6)) + "</p:otherStyle></p:txStyles>")
    el.replace(el.find(qn("p:txStyles")), parse_xml(tx))
    for h in el.findall(qn("p:hf")): el.remove(h)
    # ガイド線: 左右の余白、本文の上下
    g = "".join(f'<p15:guide id="{i}" {o}pos="{round(v * 288)}" userDrawn="1"><p15:clr><a:srgbClr val="9AA5BD"/></p15:clr></p15:guide>' for i, (o, v) in
                enumerate((("", MX), ("", W - MX), ('orient="horz" ', TOP), ('orient="horz" ', BOTTOM)), 1))
    ext = parse_xml(f'<p:extLst {NS}><p:ext uri="{{27BBF7A9-308A-43DC-89C8-2F10F3537804}}"><p15:sldGuideLst xmlns:p15="http://schemas.microsoft.com/office/powerpoint/2012/main">{g}</p15:sldGuideLst></p:ext></p:extLst>')
    for e in el.findall(qn("p:extLst")): el.remove(e)
    el.append(ext)

    lays = list(prs.slide_layouts)
    assert len(lays) == len(LAYOUTS)
    for lay, (name, typ, bg, body) in zip(lays, LAYOUTS):
        b = '<p:bg><p:bgPr><a:solidFill><a:schemeClr val="tx2"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>' if bg else ""
        xml = (f'<p:sldLayout {NS} {"type=" + chr(34) + typ + chr(34) if typ else ""} preserve="1" {"userDrawn=" + chr(34) + "1" + chr(34) if not typ else ""} {"showMasterSp=" + chr(34) + "0" + chr(34) if bg else ""}><p:cSld name="{name}">{b}<p:spTree>'
               f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>{body()}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
        new, old = parse_xml(xml), lay._element
        for k in list(old): old.remove(k)
        for k in list(old.attrib): del old.attrib[k]
        for k, v in new.attrib.items(): old.set(k, v)
        for k in list(new): old.append(k)


STYLE_ID = "{5A4B554F-4C49-4120-8000-000000000001}"
def build_table_style(prs):
    """表を挿入すると、はじめからこの見た目になる。縦線なし、横の細線だけ、見出しは濃紺の下線。"""
    ln = lambda side, w, c: f'<a:{side}><a:ln w="{w}" cmpd="sng"><a:solidFill><a:schemeClr val="{c}"/></a:solidFill></a:ln></a:{side}>'
    no = lambda side: f"<a:{side}><a:ln><a:noFill/></a:ln></a:{side}>"
    part = lambda tag, bold, clr, borders, fill="": (f'<a:{tag}><a:tcTxStyle{" b=" + chr(34) + "on" + chr(34) if bold else ""}><a:fontRef idx="minor"><a:prstClr val="black"/></a:fontRef><a:schemeClr val="{clr}"/></a:tcTxStyle>'
                                                     f'<a:tcStyle><a:tcBdr>{borders}</a:tcBdr>{fill or "<a:fill><a:noFill/></a:fill>"}</a:tcStyle></a:{tag}>')
    x = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{STYLE_ID}"><a:tblStyle styleId="{STYLE_ID}" styleName="SAKUOLIA 数表">'
         + part("wholeTbl", 0, "tx1", no("left") + no("right") + ln("top", 12700, "tx2") + ln("bottom", 12700, "tx2") + ln("insideH", 6350, "accent6") + no("insideV"))
         + part("band1H", 0, "tx1", "", '<a:fill><a:solidFill><a:schemeClr val="bg2"/></a:solidFill></a:fill>')
         + part("lastCol", 1, "tx1", "") + part("firstCol", 1, "tx1", "")
         + part("lastRow", 1, "tx1", ln("top", 12700, "tx2")) + part("firstRow", 1, "tx2", ln("bottom", 12700, "tx2")) + "</a:tblStyle></a:tblStyleLst>")
    p = next(r.target_part for r in prs.part.rels.values() if r.reltype.endswith("/tableStyles"))
    p._blob = x.encode("utf8")


# ---------------------------------------------------------------- スライドの部品
class Deck:
    def __init__(self, footer="© SAKUOLIA Works", title="SAKUOLIA プレゼンテーションの型 v3.0", subject="決算説明・調査報告"):
        self.meta = title, subject
        self.prs = Presentation(); p = self.prs
        p.slide_width, p.slide_height = Emu(12192000), Emu(6858000)
        for rid, r in list(p.part.rels.items()):
            if r.reltype.endswith("/printerSettings"): p.part.drop_rel(rid)
        build_master(p, footer); build_table_style(p)
        self.lay = {l.name: l for l in p.slide_layouts}; self.sections = []

    def section(self, name): self.sections.append((name, []))

    def slide(self, layout, title, topic=None, note=None, cap=None, cap2=None, body=None, body2=None, extra=None, notes=""):
        s = self.prs.slides.add_slide(self.lay[layout]); self.s = s
        self.sections[-1][1].append(s.slide_id)
        fill = {0: title, 13: topic, 16: note, 14: cap, 17: cap2, 1: body, 2: body2, **(extra or {})}
        for h in list(s.placeholders):
            v = fill.get(h.placeholder_format.idx)
            if v is None:
                if h.placeholder_format.type is not None and h.placeholder_format.idx in (15, 18): continue
                h._element.getparent().remove(h._element); continue
            self.write(h.text_frame, v)
        if notes: s.notes_slide.notes_text_frame.text = notes
        return s

    def write(self, tf, v):
        """文字列、または [文字列 | (段, 文字列)] を流し込む。**太字** が使える。"""
        for n, it in enumerate(v if isinstance(v, list) else v.split("\n") if isinstance(v, str) else [v]):
            level, text = it if isinstance(it, tuple) else (0, it)
            p = tf.paragraphs[0] if n == 0 else tf.add_paragraph(); p.level = level
            self.runs(p, text)

    @staticmethod
    def runs(p, text, **st):
        for k, piece in enumerate(re.split(r"\*\*", text)):
            if not piece: continue
            r = p.add_run(); r.text = piece
            if k % 2: r.font.bold = True
            for a, v in st.items():
                if a == "color": r.font.color.theme_color = v
                else: setattr(r.font, a, v)

    def take(self, idx):
        """グラフ・表の枠を取り除き、その場所と大きさを返す。"""
        h = next(h for h in self.s.placeholders if h.placeholder_format.idx == idx)
        b = [v / 914400 for v in (h.left, h.top, h.width, h.height)]
        return h, b

    def text(self, box, text, size=14, color=INK, bold=False, align=P.LEFT, anchor=A.TOP, spc=1.15, name=None, before=0):
        t = self.s.shapes.add_textbox(*(Inches(v) for v in box)); f = t.text_frame; f.word_wrap = True; f.vertical_anchor = anchor
        f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
        if name: t.name = name
        for n, line in enumerate(text.split("\n")):
            p = f.paragraphs[0] if n == 0 else f.add_paragraph(); p.alignment = align; p.line_spacing = spc
            if n and before: p.space_before = Pt(before)
            self.runs(p, line, size=Pt(size), color=color, **({"bold": True} if bold else {}))
        return t

    def box(self, box, fill=PALE, line=None, text=None, size=14, color=INK, bold=False, align=P.CENTER, shape=S.RECTANGLE, name=None, pad=.12, anchor=A.MIDDLE):
        s = self.s.shapes.add_shape(shape, *(Inches(v) for v in box)); st = s._element.find(qn("p:style"))
        if st is not None: s._element.remove(st)
        if name: s.name = name
        if fill is None: s.fill.background()
        else: s.fill.solid(); s.fill.fore_color.theme_color = fill
        if line is None: s.line.fill.background()
        else: s.line.color.theme_color = line; s.line.width = Pt(1)
        f = s.text_frame; f.word_wrap = True; f.vertical_anchor = anchor
        f.margin_left = f.margin_right = Inches(pad); f.margin_top = f.margin_bottom = Inches(min(pad, .06))
        if text:
            for n, l in enumerate(text.split("\n")):
                p = f.paragraphs[0] if n == 0 else f.add_paragraph(); p.alignment = align; p.line_spacing = 1.12
                self.runs(p, l, size=Pt(size), color=color, **({"bold": True} if bold else {}))
        return s

    def line(self, x1, y1, x2, y2, color=STEEL, w=1.25, arrow=False, dash=False, a=None, b=None):
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *(Inches(v) for v in (x1, y1, x2, y2)))
        st = c._element.find(qn("p:style"))
        if st is not None: c._element.remove(st)
        c.line.color.theme_color = color; c.line.width = Pt(w)
        if dash: c.line.dash_style = MSO_LINE.DASH
        if a: c.begin_connect(*a)
        if b: c.end_connect(*b)
        if arrow: c.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd {NS} type="triangle" w="med" len="med"/>'))
        return c

    # ---- 表
    def table(self, rows, widths, box, size=13, align=None, head=True, last=False, bold_rows=(), colors=None, first=True, head_size=None):
        x, y, w, h = box; k = w / sum(widths)
        g = self.s.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h)); g.name = "表"
        t = g.table; pr = t._tbl.tblPr
        pr.find(qn("a:tableStyleId")).text = STYLE_ID
        t.first_row, t.last_row, t.horz_banding, t.first_col = head, last, False, first
        for c, cw in zip(t.columns, widths): c.width = Inches(cw * k)
        top = min(.5, h / len(rows)) if head else 0  # 見出しの行は低く、残りを等分
        for n, r in enumerate(t.rows): r.height = Inches(top if head and n == 0 else (h - top) / (len(rows) - bool(head)))
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                c = t.cell(i, j); c.vertical_anchor = A.MIDDLE
                c.margin_left = c.margin_right = Inches(.1); c.margin_top = c.margin_bottom = Inches(.04)
                al = (align or ["l"] + ["r"] * (len(row) - 1))[j]
                for n, l in enumerate(str(v).split("\n")):
                    p = c.text_frame.paragraphs[0] if n == 0 else c.text_frame.add_paragraph()
                    p.alignment = {"l": P.LEFT, "r": P.RIGHT, "c": P.CENTER}[al]; p.line_spacing = 1.15
                    st = dict(size=Pt((head_size or size - 1) if i == 0 and head else size))
                    if i in bold_rows or (head and i == 0): st["bold"] = True
                    if head and i == 0: st["color"] = NIGHT
                    if colors and (i, j) in colors: st["color"] = colors[i, j]
                    self.runs(p, l, **st)
        return t

    # ---- グラフ
    def chart(self, kind, cats, series, idx=None, box=None, colors=None, labels=True, legend=None, fmt="#,##0", gap=70, overlap=None, lo=None, hi=None,
              dash=(), label_series=None, size=12, axis=False, point_colors=None, alt="", major=None, lpos=None):
        d = CategoryChartData(number_format=fmt); d.categories = cats
        for n, v in series: d.add_series(n, v)
        if idx is not None:
            h, box = self.take(idx); h._element.getparent().remove(h._element)
        g = self.s.shapes.add_chart(kind, *(Inches(v) for v in box), d); c = g.chart
        g.name = "グラフ"; g._element.nvGraphicFramePr.cNvPr.set("descr", alt)
        c.has_title = False; c.font.size = Pt(size); c.font.color.theme_color = INK
        legend = len(series) > 1 if legend is None else legend
        c.has_legend = legend
        if legend: c.legend.position = LG.TOP; c.legend.include_in_layout = False; c.legend.font.size = Pt(size)
        line = kind in (CT.LINE, CT.LINE_MARKERS); pl = c.plots[0]
        if not line:
            pl.gap_width = gap
            if overlap is not None: pl.overlap = overlap
        va, ca = c.value_axis, c.category_axis
        va.has_major_gridlines = axis; va.visible = axis; va.major_tick_mark = TM.NONE; ca.major_tick_mark = TM.NONE
        if axis:
            va.major_gridlines.format.line.color.theme_color = LINE; va.major_gridlines.format.line.width = Pt(.75)
            va.format.line.fill.background(); va.tick_labels.font.size = Pt(size); va.tick_labels.font.color.theme_color = MUTE; va.tick_labels.number_format = fmt; va.tick_labels.number_format_is_linked = False
            if major: va.major_unit = major
        ca.format.line.color.theme_color = GRAY; ca.tick_labels.font.size = Pt(size); ca.tick_label_position = TL.LOW
        ca.has_major_gridlines = False
        if lo is not None: va.minimum_scale = lo
        if hi is not None: va.maximum_scale = hi
        for i, s in enumerate(pl.series):
            col = (colors or [BLUE, GOLD, TEAL, BRICK])[i]
            if line:
                s.smooth = False; s.format.line.width = Pt(2.5)
                s.format.line.color.theme_color = col
                if i in dash: s.format.line.dash_style = MSO_LINE.SQUARE_DOT
                s.marker.style = None
                from pptx.enum.chart import XL_MARKER_STYLE as MS
                s.marker.style = MS.NONE
            elif col is None: s.format.fill.background(); s.format.line.fill.background()
            else: s.format.fill.solid(); s.format.fill.fore_color.theme_color = col; s.invert_if_negative = False
            for j, pc in ((point_colors or {}).get(i) or {}).items():
                q = s.points[j].format; q.fill.solid(); q.fill.fore_color.theme_color = pc
            if labels and not line and col is not None and (label_series is None or i in label_series):
                dl = s.data_labels; dl.show_value = True; dl.number_format = fmt; dl.number_format_is_linked = False; dl.font.size = Pt(size)
                stacked = kind in (CT.COLUMN_STACKED, CT.BAR_STACKED)
                dl.position = lpos or (LP.CENTER if stacked else LP.OUTSIDE_END)
                dl.font.color.theme_color = WHITE if stacked and col in (BLUE, NIGHT, TEAL, BRICK) else INK
        return c

    def end_label(self, chart, si, pi, text, color, pos=LP.RIGHT, size=12):
        dl = chart.plots[0].series[si].points[pi].data_label; dl.position = pos; f = dl.text_frame
        self.runs(f.paragraphs[0], text, size=Pt(size), bold=True, color=color)

    def save(self, path):
        ids = "".join(f'<p14:section name="{n}" id="{{{i + 1:08X}-5A4B-4F4C-8000-000000000000}}"><p14:sldIdLst>' + "".join(f'<p14:sldId id="{v}"/>' for v in v_) + "</p14:sldIdLst></p14:section>" for i, (n, v_) in enumerate(self.sections))
        el = self.prs.part._element
        for e in el.findall(qn("p:extLst")): el.remove(e)
        el.append(parse_xml(f'<p:extLst {NS}><p:ext uri="{{521415D9-36F7-43E2-AB2F-B90AF26B5E84}}"><p14:sectionLst xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main">{ids}</p14:sectionLst></p:ext></p:extLst>'))
        import datetime
        c = self.prs.core_properties
        c.title, c.author, c.subject, c.language, c.last_modified_by, c.keywords, c.comments = self.meta[0], "SAKUOLIA Works", self.meta[1], "ja-JP", "SAKUOLIA Works", "", ""
        c.created = c.modified = datetime.datetime(2026, 12, 28)
        self.prs.save(path)


if __name__ == "__main__":
    import pptx_ibd, pptx_slides
    for key, name, mod, kw in (("ir", "SAKUOLIA Template.pptx", pptx_slides, {}),
                               ("ibd", "SAKUOLIA Template IBD.pptx", pptx_ibd,
                                dict(footer="厳秘　株式会社〇〇 投資銀行本部", title="SAKUOLIA プレゼンテーションの型 v3.0 買収スキームの提案書", subject="買収スキームの提案"))):
        if sys.argv[1:] and key not in sys.argv[1:]: continue
        d = Deck(**kw); mod.fill(d); d.save(ROOT / name)
        print(f"{name}: {len(d.prs.slides)}枚")
