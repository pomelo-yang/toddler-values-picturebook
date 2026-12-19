# -*- coding: utf-8 -*-
"""婴幼儿绘本渲染器：支持单页印刷版与对开跨页版，逐字拼音。

版式（layout）：
  single  单页版。每页一张插图 + 文字浮于插图上方。推荐 A5 装订印刷。
  spread  对开跨页版。两页横向并排，图在上文字在下。

纸张（paper）：A5 = 148x210mm，A4 = 210x297mm。
印刷（bleed_mm）：出血毫米数，印刷装订建议 3，屏幕预览用 0。

用法：
  python render_book.py --config book.json --work out [--layout single] [--paper A5] [--bleed 3]
配置里的 layout / paper / bleed_mm 作为默认值，命令行参数优先覆盖。
"""
import argparse
import json
import os
import re

from pypinyin import pinyin, Style

FAM = "'Microsoft YaHei','PingFang SC','Hiragino Sans GB',sans-serif"
FAM_PY = "'Arial','Microsoft YaHei',sans-serif"

# viewBox 数值按约 2.8346 px/mm 取值，保证与物理毫米等比
PAPERS = {
    "A5": {"w": 420, "h": 595, "mm_w": 148, "mm_h": 210},
    "A4": {"w": 595, "h": 842, "mm_w": 210, "mm_h": 297},
}
SPREAD_W, SPREAD_H, PAGE_W = 1684, 595, 842


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def char_width(ch, fs):
    if re.match(r"[\u4e00-\u9fff]", ch):
        return fs
    if ch in "，。！？、；：“”‘’（）":
        return fs
    if ch.isdigit():
        return fs * 0.56
    if ch == " ":
        return fs * 0.32
    if ch.isascii() and ch.isalpha():
        return fs * (0.72 if ch.isupper() else 0.56)
    return fs * 0.52


def line_pinyin(text):
    """返回与 text 等长的列表：汉字给带调拼音，其余为空串。按词组消解多音字。"""
    out = []
    # 逐字符调用，保证汉字与拼音一对一对齐；词组切分会把数字/标点合并导致错位
    for ch in text:
        if re.match(r"[\u4e00-\u9fff]", ch):
            out.append(pinyin(ch, style=Style.TONE)[0][0])
        else:
            out.append("")
    return out


def pinyin_line(text, x, y, fs=25, py_fs=11, color="#3A3226", py_color="#8A6E42",
                max_chars=None, gap_py=8, halo="#FFFFFF", with_pinyin=True):
    """渲染一行逐字拼音+汉字，返回 (svg, 行高)。
    halo 为描边色，用 paint-order 让描边在文字下层，保证浮在插图上仍可读、无需不透明底板。
    with_pinyin=False 时只渲染汉字（家长页、参考信息用），行高相应缩小。
    """
    chars = list(text)
    if max_chars:
        chars = chars[:max_chars]
    stroke = (f' stroke="{halo}" stroke-width="3" paint-order="stroke" stroke-linejoin="round"' if halo else "")
    py_stroke = (f' stroke="{halo}" stroke-width="2" paint-order="stroke" stroke-linejoin="round"' if halo else "")

    # 无拼音时整行一个文本节点，交给字体引擎排版，避免逐字符定位导致 Latin/数字重叠截断
    # 描边用细宽度 + 轻微字距，避免粗描边填满 Latin 字母间隙导致 WHO 等词糊成一团
    if not with_pinyin:
        line = "".join(chars)
        thin = (f' stroke="{halo}" stroke-width="1.2" paint-order="stroke" stroke-linejoin="round"' if halo else "")
        o = [f'<text x="{x:.1f}" y="{y + fs:.1f}" font-family="{FAM}" '
             f'font-size="{fs}" fill="{color}" letter-spacing="0.6"{thin}>{esc(line)}</text>']
        return "".join(o), fs + 8

    pys = line_pinyin("".join(chars))
    o = []
    cx = x
    for i, ch in enumerate(chars):
        w = char_width(ch, fs)
        py = pys[i] if i < len(pys) else ""
        if py:
            o.append(f'<text x="{cx + w/2:.1f}" y="{y:.1f}" font-family="{FAM_PY}" '
                     f'font-size="{py_fs}" fill="{py_color}" text-anchor="middle"{py_stroke}>{esc(py)}</text>')
        o.append(f'<text x="{cx + w/2:.1f}" y="{y + fs + gap_py:.1f}" font-family="{FAM}" '
                 f'font-size="{fs}" fill="{color}" text-anchor="middle"{stroke}>{esc(ch)}</text>')
        cx += w
    return "".join(o), fs + gap_py + 14


def img_tag(src, x, y, w, h, cid, rx=0, fit="slice"):
    clip = (f'<defs><clipPath id="{cid}"><rect x="{x:.1f}" y="{y:.1f}" '
            f'width="{w:.1f}" height="{h:.1f}" rx="{rx}"/></clipPath></defs>')
    return (clip + f'<image href="{esc(src)}" xlink:href="{esc(src)}" x="{x:.1f}" y="{y:.1f}" '
            f'width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="xMidYMid {fit}" '
            f'clip-path="url(#{cid})"/>')


def svg_open(w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">')


def load_pages(cfg):
    """统一页数组。新数据用 pages，旧数据用 spreads（left/right 展平）。"""
    if "pages" in cfg:
        return list(cfg["pages"])
    pages = []
    for sp in cfg.get("spreads", []):
        for side in ("left", "right"):
            if sp.get(side):
                pages.append(sp[side])
    return pages


def text_text(tag, x, y, fs, fill, anchor="start", weight="", halo="#FFFFFF"):
    """单行文字（封面/标题），带描边保证在插图上可读。"""
    stroke = (f' stroke="{halo}" stroke-width="4" paint-order="stroke" stroke-linejoin="round"' if halo else "")
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAM}" font-size="{fs}" '
            f'fill="{fill}" text-anchor="{anchor}" {weight}{stroke}>{esc(tag)}</text>')


def render_single(page, cfg, idx, art_dir, paper, bleed_px):
    """单页：插图满版，文字浮在插图空白处（描边可读，无遮挡底板）。"""
    P = PAPERS[paper]
    bw, bh = P["w"] + 2 * bleed_px, P["h"] + 2 * bleed_px
    bg = cfg.get("bg", "#FFF9EF")
    ink = cfg.get("ink", "#3A3226")
    ink2 = cfg.get("ink2", "#8A6E42")
    o = [svg_open(bw, bh)]
    o.append(f'<rect x="0" y="0" width="{bw:.1f}" height="{bh:.1f}" fill="{bg}"/>')

    kind = page.get("kind", "story")
    img = page.get("img")
    if not img and kind == "guide":
        img = cfg.get("guide_img") or ""
    # 插图满版，主体完整显示
    if img:
        o.append(img_tag(f"{art_dir}/{img}.jpg", 0, 0, bw, bh, f"bg_{idx}", fit="slice"))
    else:
        o.append(f'<rect x="0" y="0" width="{bw:.1f}" height="{bh:.1f}" '
                 f'fill="{cfg.get("accent", "#E07B54")}" opacity="0.10"/>')

    lines = page.get("lines", [])
    cx = bw / 2

    if kind == "cover":
        # 标题浮在画面上方空白区，副标题在下方，均用描边无需底板
        title_y = bh * 0.13
        for j, ln in enumerate(lines):
            fs = page.get("title_fs", 46) if j == 0 else 20
            o.append(text_text(ln, cx, title_y + j * (fs + 28), fs, ink,
                               anchor="middle", weight='font-weight="700"'))
        sub = page.get("sub", "")
        if sub:
            o.append(text_text(sub, cx, bh - bleed_px - 26, 13, ink, anchor="middle"))
        o.append("</svg>")
        return "".join(o)

    # 中文书眉编号标题（第X页·标题）默认不显示，需要时 page.show_title=true 或 cfg.show_title=true
    # 右下角数字页码默认显示，可用 page.show_num=false 关闭
    show_title = page.get("show_title", cfg.get("show_title", False))
    show_num = page.get("show_num", cfg.get("show_num", True))

    # 拼音规则：故事正文逐字注音；家长页、参考信息页默认不注音
    with_pinyin = page.get("with_pinyin", cfg.get("with_pinyin", kind != "guide"))

    # 文字落在插图空白区：默认画面下部；text_zone 可设 top/middle/bottom
    zone = page.get("text_zone", cfg.get("text_zone", "bottom"))
    n = len(lines)
    if with_pinyin:
        fs, py_fs, gap = (18, 9, 3) if n >= 6 else (26, 11, 6)
        lh = fs + 21
    else:
        fs, py_fs, gap = (19, 9, 8) if n >= 6 else (24, 9, 12)
        lh = fs + 8
    block_h = n * (lh + gap)
    has_title = bool(show_title and page.get("title"))
    if zone == "top":
        ty = bleed_px + 30 + (34 if has_title else 0)
    elif zone == "middle":
        ty = (bh - block_h) / 2 + (30 if has_title else 0)
    else:
        ty = bh - bleed_px - 24 - block_h
    ty = max(ty, bleed_px + 24)

    if show_title and page.get("title"):
        o.append(text_text(page["title"], bleed_px + 18, ty - 6, 15, ink,
                           weight='font-weight="600"'))
        ty += 30
    for ln in lines:
        svg, used = pinyin_line(ln, bleed_px + 18, ty, fs=fs, py_fs=py_fs, gap_py=7,
                                color=ink, py_color=ink2, halo="#FFFFFF",
                                with_pinyin=with_pinyin)
        o.append(svg)
        ty += used + gap
    num = page.get("num", "")
    if show_num and num:
        o.append(text_text(num, bw - bleed_px - 12, bh - bleed_px - 10, 12, ink,
                           anchor="end"))
    o.append("</svg>")
    return "".join(o)


def render_spread(spread, cfg, idx, art_dir):
    """对开跨页版（兼容旧版式）：两页 A4 横向并排，图在上文字在下。"""
    bg = cfg.get("bg", "#FFF9EF")
    ink = cfg.get("ink", "#3A3226")
    ink2 = cfg.get("ink2", "#8A6E42")
    accent = cfg.get("accent", "#E07B54")
    o = [svg_open(SPREAD_W, SPREAD_H)]
    o.append(f'<rect x="0" y="0" width="{SPREAD_W}" height="{SPREAD_H}" fill="{bg}"/>')
    o.append(f'<rect x="{PAGE_W-3}" y="0" width="6" height="{SPREAD_H}" fill="{ink2}" opacity="0.10"/>')

    for side, page in (("L", spread.get("left")), ("R", spread.get("right"))):
        if not page:
            continue
        px = 0 if side == "L" else PAGE_W
        o.append(f'<line x1="{px+PAGE_W/2:.1f}" y1="18" x2="{px+PAGE_W/2:.1f}" '
                 f'y2="{SPREAD_H-18}" stroke="{ink2}" stroke-width="1" opacity="0.18"/>')
        kind = page.get("kind", "story")
        if kind == "cover":
            src = f"{art_dir}/{page['img']}.jpg"
            o.append(img_tag(src, 0, 0, SPREAD_W, SPREAD_H, f"cover_{idx}"))
            o.append(f'<rect x="0" y="0" width="{SPREAD_W}" height="{SPREAD_H}" fill="{ink}" opacity="0.28"/>')
            cxp = SPREAD_W / 2
            for j, ln in enumerate(page.get("lines", [])):
                fs = page.get("title_fs", 62) if j == 0 else 24
                o.append(f'<text x="{cxp:.1f}" y="{150 + j*62:.1f}" font-family="{FAM}" '
                         f'font-size="{fs}" fill="#FFFFFF" font-weight="700" '
                         f'text-anchor="middle">{esc(ln)}</text>')
            o.append(f'<text x="{cxp:.1f}" y="{SPREAD_H-58}" font-family="{FAM}" font-size="19" '
                     f'fill="#FFFFFF" text-anchor="middle" opacity="0.92">{esc(page.get("sub", ""))}</text>')
            continue

        ix, iy = px + 55, 34
        iw, ih = PAGE_W - 110, 306
        is_guide = kind == "guide"
        nlines = len(page.get("lines", []))
        if page.get("img"):
            o.append(img_tag(f"{art_dir}/{page['img']}.jpg", ix, iy, iw, ih, f"img_{idx}_{side}", rx=18))
            img_bottom = iy + ih
        elif is_guide:
            o.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{SPREAD_H-68}" rx="18" '
                     f'fill="{accent}" opacity="0.07"/>')
            img_bottom = iy
        else:
            o.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="18" '
                     f'fill="{accent}" opacity="0.10"/>')
            img_bottom = iy + ih
        if page.get("title"):
            o.append(f'<text x="{ix+6}" y="{img_bottom+30}" font-family="{FAM}" font-size="15" '
                     f'fill="{ink2}">{esc(page["title"])}</text>')
        sp_with_py = page.get("with_pinyin", cfg.get("with_pinyin", not is_guide))
        if is_guide:
            fs, py_fs, gap, y0 = (22 if nlines <= 8 else 19), 11, 4, img_bottom + 74
        else:
            fs, py_fs, gap, y0 = 25, 12, 6, img_bottom + (62 if page.get("title") else 40)
        y = y0
        for ln in page.get("lines", []):
            svg, lh = pinyin_line(ln, ix + 6, y, fs=fs, py_fs=py_fs, color=ink, py_color=ink2,
                                  with_pinyin=sp_with_py)
            o.append(svg)
            y += lh + gap
        nx = px + (PAGE_W - 42 if side == "L" else 42)
        anch = "end" if side == "L" else "start"
        o.append(f'<text x="{nx}" y="{SPREAD_H-22}" font-family="{FAM}" font-size="13" '
                 f'fill="{ink2}" text-anchor="{anch}">{esc(page.get("num", ""))}</text>')
    o.append("</svg>")
    return "".join(o)


def build_print_html(svgs, mm_w, mm_h, single):
    parts = []
    for i, svg in enumerate(svgs):
        parts.append(f'<div class="pg">{svg}</div>')
    style = (f'@page{{size:{mm_w}mm {mm_h}mm;margin:0}}'
             'html,body{margin:0;padding:0;background:#fff}'
             f'.pg{{width:{mm_w}mm;height:{mm_h}mm;page-break-after:always;overflow:hidden}}'
             '.pg:last-child{page-break-after:auto}svg{display:block;width:100%;height:100%}')
    return ('<!DOCTYPE html><html><head><meta charset="UTF-8"><style>' + style +
            '</style></head><body>' + "".join(parts) + '</body></html>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--layout", choices=["single", "spread"], default=None)
    ap.add_argument("--paper", choices=["A4", "A5"], default=None)
    ap.add_argument("--bleed", type=float, default=None, help="出血毫米数，印刷装订用 3")
    a = ap.parse_args()
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    layout = a.layout or cfg.get("layout", "single")
    paper = a.paper or cfg.get("paper", "A5")
    bleed_mm = a.bleed if a.bleed is not None else cfg.get("bleed_mm", 0)
    work = os.path.abspath(a.work)
    os.makedirs(work, exist_ok=True)
    art = cfg.get("art_dir", "art")
    # art_dir 相对 config 文件解析，再转成相对 work 目录的路径，确保 print.html 能加载图片
    if not os.path.isabs(art):
        art_abs = os.path.join(os.path.dirname(os.path.abspath(a.config)), art)
    else:
        art_abs = art
    art = os.path.relpath(art_abs, work).replace("\\", "/")
    P = PAPERS[paper]
    scale = P["w"] / P["mm_w"]
    bleed_px = bleed_mm * scale

    svgs = []
    if layout == "single":
        pages = load_pages(cfg)
        for i, page in enumerate(pages):
            svg = render_single(page, cfg, i, art, paper, bleed_px)
            svgs.append(svg)
            with open(os.path.join(work, f"page_{i+1:02d}.svg"), "w", encoding="utf-8") as f:
                f.write(svg)
        mm_w, mm_h = P["mm_w"] + 2 * bleed_mm, P["mm_h"] + 2 * bleed_mm
    else:
        for i, sp in enumerate(cfg.get("spreads", [])):
            svg = render_spread(sp, cfg, i, art)
            svgs.append(svg)
            with open(os.path.join(work, f"spread_{i+1:02d}.svg"), "w", encoding="utf-8") as f:
                f.write(svg)
        mm_w, mm_h = 297, 210
    with open(os.path.join(work, "print.html"), "w", encoding="utf-8") as f:
        f.write(build_print_html(svgs, mm_w, mm_h, layout == "single"))
    print(f"layout={layout} paper={paper} bleed={bleed_mm}mm pages={len(svgs)}")
    print(f"print.html ok, @page {mm_w}x{mm_h}mm")


if __name__ == "__main__":
    main()
