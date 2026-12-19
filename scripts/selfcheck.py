# -*- coding: utf-8 -*-
"""绘本交付前全盘自检：页数、尺寸、插图、文字完整性、越界、拼音规则。

用法：
  python selfcheck.py --config book.json --pdf out.pdf [--work out_dir] [--json report.json] [--bleed 3]

检查项（FAIL 必须修复后才能交付）：
  1. 页数 == pages 数量；单页尺寸符合 paper 加出血（A5 148x210 / A4 210x297，出血每边 bleed_mm）
  2. 每页含 >=1 张插图（image xobject）
  3. 文本层包含 config 每一行正文的全部字符（截断/缺字检测，如 WHO 只剩 WH）
  4. 所有文字节点在页面安全区内，无越界
  5. 拼音规则：guide 页无拼音节点，story 页有拼音节点
  6. 中文书眉编号标题不出现（show_title 默认关）；数字页码按 show_num 规则存在
"""
import argparse
import json
import os
import re
import sys

try:
    import fitz
except ImportError:
    sys.exit("selfcheck 需要 PyMuPDF(fitz)，请用 WorkBuddy 默认 python 环境运行")

PAPERS = {"A5": (148, 210), "A4": (210, 297)}
PY_RE = re.compile(r"[a-zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜü]+")


def load_pages(cfg):
    if "pages" in cfg:
        return list(cfg["pages"])
    pages = []
    for sp in cfg.get("spreads", []):
        for side in ("left", "right"):
            if sp.get(side):
                pages.append(sp[side])
    return pages


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--bleed", type=float, default=None, help="出血毫米数，须与渲染时一致；默认取 config 的 bleed_mm")
    a = ap.parse_args()

    cfg = json.load(open(a.config, encoding="utf-8"))
    pages = load_pages(cfg)
    layout = cfg.get("layout", "single")
    paper = cfg.get("paper", "A5")
    doc = fitz.open(a.pdf)

    results = []
    fails = 0

    def check(page_no, name, ok, detail=""):
        nonlocal fails
        if not ok:
            fails += 1
        results.append({"page": page_no, "item": name, "ok": bool(ok), "detail": detail})

    # 页数
    expected = len(pages) if layout == "single" else len(pages) // 2
    check(0, "页数", len(doc) == expected, f"PDF={len(doc)} 期望={expected}")

    # 尺寸（仅单页版逐页校验）。出血向四边扩展，期望尺寸为净尺寸加 2×bleed_mm
    if layout == "single":
        emw, emh = PAPERS.get(paper, (148, 210))
        bleed = a.bleed if a.bleed is not None else float(cfg.get("bleed_mm", 0) or 0)
        emw += 2 * bleed
        emh += 2 * bleed
        for i, p in enumerate(doc):
            w = round(p.rect.width * 25.4 / 72)
            h = round(p.rect.height * 25.4 / 72)
            check(i + 1, "页面尺寸", abs(w - emw) <= 1 and abs(h - emh) <= 1,
                  f"实际 {w}x{h}mm 期望 {emw}x{emh}mm")

    # 逐页文本与图片
    for i, page in enumerate(pages):
        pdf_idx = i if layout == "single" else min(i // 2, len(doc) - 1)
        p = doc[pdf_idx]
        text = p.get_text()
        plain = re.sub(r"\s+", "", text)

        # 插图
        check(i + 1, "插图", len(p.get_images(full=True)) >= 1,
              f"图像数={len(p.get_images(full=True))}")

        # 正文完整性：逐字符比对（忽略空白）
        if layout == "single":
            for ln in page.get("lines", []):
                for ch in re.sub(r"\s+", "", ln):
                    if ch not in plain:
                        check(i + 1, "文字完整性", False, f"缺字符 {ch!r} 于 {ln!r}")
                        break

        # Latin 词完整性：正文中 >=2 位拉丁字母的token必须完整出现在文本层
        # 可发现 WHO 被描边粘连成 WH/O 或逐字符错位导致的缺字
        for ln in page.get("lines", []):
            for tok in re.findall(r"[A-Za-z]{2,}", ln):
                if tok not in text:
                    check(i + 1, "Latin词完整", False, f"缺词 {tok!r} 于 {ln!r}")

        # 描边宽度：无拼音页的正文字号行描边 <=1.5，避免粗描边填满 Latin 字母间隙
        # 只查与正文行文本匹配的 text 节点，排除页码/标题
        if layout == "single" and a.work and page.get("kind") == "guide":
            svgf = os.path.join(a.work, f"page_{i+1:02d}.svg")
            if os.path.exists(svgf):
                svg = open(svgf, encoding="utf-8").read()
                bad = []
                for ln in page.get("lines", []):
                    m = re.search(r'stroke-width="([\d.]+)"[^>]*>' + re.escape(ln) + r"<", svg)
                    if m and float(m.group(1)) > 1.5:
                        bad.append((ln, m.group(1)))
                check(i + 1, "家长页正文描边宽度", not bad, f"过粗描边={bad}")

        # 越界
        for w in p.get_text("words"):
            x0, y0, x1, y1 = w[:4]
            if x0 < -1 or y0 < -1 or x1 > p.rect.width + 1 or y1 > p.rect.height + 1:
                check(i + 1, "文字越界", False, f"{w[4]!r} at ({x0:.0f},{y0:.0f},{x1:.0f},{y1:.0f})")

        # 拼音规则（单页版，封面无正文拼音，跳过）
        if layout == "single" and a.work and page.get("kind", "story") != "cover":
            svgf = os.path.join(a.work, f"page_{i+1:02d}.svg")
            if os.path.exists(svgf):
                svg = open(svgf, encoding="utf-8").read()
                has_py = "Arial" in svg
                want_py = page.get("with_pinyin", cfg.get("with_pinyin", page.get("kind", "story") != "guide"))
                check(i + 1, "拼音规则", has_py == want_py,
                      f"实际有拼音={has_py} 期望={want_py}")

        # 中文书眉编号标题（默认不显示）
        if layout == "single":
            for ln in page.get("lines", []):
                pass
            if not page.get("show_title", cfg.get("show_title", False)) and page.get("title"):
                title = page["title"]
                if title in text:
                    check(i + 1, "中文编号标题", False, f"不应显示却出现: {title}")

    # 数字页码规则（默认显示）
    show_num_default = cfg.get("show_num", True)
    for i, page in enumerate(pages):
        if layout != "single":
            break
        pdf_idx = i
        num = page.get("num")
        if not num:
            continue
        p = doc[pdf_idx]
        show_num = page.get("show_num", show_num_default)
        words = [w[4] for w in p.get_text("words")]
        present = num in words
        if show_num and not present:
            check(i + 1, "数字页码", False, f"应显示 {num} 但文本层未找到")

    # 输出
    report = {"pdf": os.path.abspath(a.pdf), "pages": len(doc), "expected_pages": expected,
              "fails": fails, "checks": results}
    if a.json:
        json.dump(report, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print(f"自检: pages={len(doc)} fails={fails} checks={len(results)}")
    for r in results:
        if not r["ok"]:
            print(f"  FAIL p{r['page']} {r['item']}: {r['detail']}")
    if fails:
        sys.exit(1)
    print("全盘自检通过")


if __name__ == "__main__":
    main()
