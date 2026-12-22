# -*- coding: utf-8 -*-
"""从 book.json 生成逐页插画提示词，落实多元混合画风与角色一致性。

用法：
  python scripts/art_prompt.py --config book.json [--out art_prompts.json]
"""
import argparse
import json
import os
import re

STYLE = {
    "watercolor": {
        "name": "水彩",
        "prompt": "soft transparent watercolor illustration, bright yet delicate colors, gentle washes, visible cold-press paper texture, soft edges, warm gentle light, generous breathing space",
    },
    "ink": {
        "name": "水墨／国画",
        "prompt": "Chinese ink wash painting, xuan paper texture, expressive brush strokes, large negative space, subtle light color wash, poetic atmosphere, strong Chinese cultural feel, no heavy black mass",
    },
    "oil": {
        "name": "油画／西式画法",
        "prompt": "light luminous impressionist oil painting, thin painterly brushwork, soft diffused sunlight, warm pale golden palette, gentle low contrast, airy bright atmosphere, soft edges",
    },
    "print": {
        "name": "版画／木刻",
        "prompt": "gentle soft-toned woodblock print, delicate fine carved lines in warm sepia brown, pale two-color overprint, low contrast, handmade paper texture, folk art simplicity",
    },
    "comic": {
        "name": "连环画／漫画风",
        "prompt": "Chinese lianhuanhua light ink line drawing, concise gentle lines, expressive face and gesture, clear storytelling moment, dynamic pose, subtle warm wash",
    },
}
HARMONY = ("Visual harmony: keep contrast, line weight and warm color temperature "
           "consistent with the dominant soft watercolor tone of the whole book. ")
NEG = ("no Japanese anime style, no cel shading, no chibi, no giant anime eyes, "
       "no 3D render, no photorealism, no plastic look, no oversaturation, "
       "no heavy black ink outlines, no high contrast, no dark heavy shadows, "
       "no horror, no adult content, no text, no letters, no pinyin, "
       "no watermark, no signature, no border frame")
ZONE = {
    "bottom": "keep the lower 25% of the canvas calm and lightly textured for overlaid text",
    "top": "keep the upper 25% of the canvas calm and lightly textured for overlaid text",
    "middle": "keep the central band calm and lightly textured for overlaid text",
}


def load_pages(cfg):
    if "pages" in cfg:
        return list(cfg["pages"])
    out = []
    for sp in cfg.get("spreads", []):
        for side in ("left", "right"):
            if sp.get(side):
                out.append(sp[side])
    return out


def pick_style(text, idx, total, theme):
    if idx == 0:
        return "watercolor"
    t = (text or "") + " " + (theme or "")
    if any(k in t for k in ("古诗", "诗词", "节气", "水墨", "国画", "传统", "中秋", "春节", "端午")):
        return "ink" if idx % 2 == 0 else "watercolor"
    if any(k in t for k in ("民俗", "年画", "木刻", "版画", "丰收")):
        return "print"
    if any(k in t for k in ("生气", "跺脚", "推", "跑", "抢", "说", "问", "笑", "帮忙", "一起")):
        return "comic" if idx % 3 == 0 else "watercolor"
    if any(k in t for k in ("风景", "湖", "山", "花", "树", "妈妈", "爸爸", "阳光")):
        return "oil" if idx % 4 == 0 else "watercolor"
    return "watercolor"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    cfg = json.load(open(a.config, encoding="utf-8"))
    pages = load_pages(cfg)
    mix = cfg.get("art_mix", {})
    chars = cfg.get("characters", [])
    ref_line = ""
    if chars:
        refs = "; ".join(f"{c.get('name','character')} reference art/{c.get('ref', c.get('name','角色')+'设定_ref.jpg')}"
                         for c in chars if isinstance(c, dict))
        ref_line = f"Character consistency: strictly follow {refs}; keep face, fur/skin color, outfit and accessories identical across all painting styles. "
    else:
        ref_line = "Character consistency: pass art/<角色>设定_ref.jpg as reference; keep face, color, outfit and accessories identical across all pages and styles. "

    items = []
    counts = {}
    for i, p in enumerate(pages):
        body = " ".join(p.get("lines", [])) + " " + p.get("title", "")
        style = p.get("art_style") or pick_style(body, i, len(pages), cfg.get("theme", ""))
        if style not in STYLE:
            style = "watercolor"
        counts[style] = counts.get(style, 0) + 1
        zone = p.get("blank_zone", cfg.get("blank_zone", "bottom"))
        prompt = (f"Children's picture book illustration for age {cfg.get('age_band', cfg.get('stage','0-6'))}, "
                  f"scene: {body.strip() or p.get('kind','story')}. "
                  f"Medium: {STYLE[style]['prompt']}. "
                  f"Composition: {ZONE.get(zone, ZONE['bottom'])}. "
                  + HARMONY + ref_line + "Warm, age-appropriate, gentle storytelling. " + NEG)
        items.append({
            "page": i + 1,
            "img": p.get("img", ""),
            "kind": p.get("kind", "story"),
            "style": style,
            "style_name": STYLE[style]["name"],
            "blank_zone": zone,
            "prompt": prompt,
        })

    total = len(pages) or 1
    wc = counts.get("watercolor", 0) / total
    warnings = []
    if wc < 0.5:
        warnings.append(f"水彩占比 {wc:.0%} 低于 50%，需提高 watercolor 页数")
    if len(counts) < 3 and total >= 10:
        warnings.append(f"画风种类 {len(counts)} 少于 3 种，建议补充水墨／油画／版画／连环画")
    if mix.get("min_watercolor_ratio") and wc < float(mix["min_watercolor_ratio"]):
        warnings.append("水彩占比低于 art_mix.min_watercolor_ratio")

    out = {
        "title": cfg.get("title", ""),
        "style_counts": counts,
        "watercolor_ratio": round(wc, 3),
        "warnings": warnings,
        "pages": items,
    }
    text = json.dumps(out, ensure_ascii=False, indent=2)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
