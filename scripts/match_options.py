# -*- coding: utf-8 -*-
"""模糊输入比对：基于官方依据整理的选项库，输出分龄、主题、画风与待确认问题。

用法：
  python scripts/match_options.py --brief "给三岁孩子做个生气主题的绘本"
  python scripts/match_options.py --brief-file brief.txt [--top 4]
"""
import argparse
import json
import os
import re
import sys

BANK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "option-bank.json")


def score_item(text, item):
    hits = [k for k in item.get("keywords", []) if k and k.lower() in text.lower()]
    return len(hits), hits


def parse_age(text):
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:岁|周岁)", text)
    if m:
        return float(m.group(1))
    m = re.search(r"(\d+)\s*个?月", text)
    if m:
        return float(m.group(1)) / 12.0
    cn = {"半岁": 0.5, "一岁": 1, "两岁": 2, "三岁": 3, "四岁": 4, "五岁": 5, "六岁": 6}
    for k, v in cn.items():
        if k in text:
            return v
    return None


def rank(text, items, top):
    out = []
    for it in items:
        s, hits = score_item(text, it)
        if s:
            row = dict(it)
            row["score"] = s
            row["matched"] = hits
            out.append(row)
    out.sort(key=lambda x: (-x["score"], x["id"]))
    return out[:top]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief", default="")
    ap.add_argument("--brief-file", default=None)
    ap.add_argument("--top", type=int, default=4)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    text = a.brief
    if a.brief_file:
        text += "\n" + open(a.brief_file, encoding="utf-8").read()
    text = text.strip()
    if not text:
        sys.exit("请提供 --brief 或 --brief-file")

    bank = json.load(open(BANK, encoding="utf-8"))
    age = parse_age(text)
    stages = rank(text, bank["stages"], a.top)
    if age is not None and not any(abs((s["age_min"] + s["age_max"]) / 2 - age) <= 0.6 for s in stages):
        for s in bank["stages"]:
            if s["age_min"] <= age < s["age_max"] or (age == 6 and s["id"] == "5-6"):
                stages.insert(0, dict(s, score=2, matched=[f"{age}岁"]))
                stages = stages[:a.top]
                break

    themes = rank(text, bank["themes"], a.top)
    issues = rank(text, bank["issues"], a.top)
    art_styles = rank(text, bank["art_styles"], len(bank["art_styles"]))
    # 已命中的字段不再反问，避免与识别结果自相矛盾
    skip = set()
    if age is not None:
        skip.add("age")
    if themes:
        skip.add("theme")
    if issues:
        skip.add("issue")
    if art_styles:
        skip.add("art_mix")
    result = {
        "input": text,
        "detected_age_years": age,
        "stages": stages,
        "themes": themes,
        "issues": issues,
        "art_styles": art_styles,
        "clarification_questions": [q["question"] for q in bank["ambiguous_fields"]
                                    if q["id"] not in skip],
        "sources": bank["sources"],
        "note": "选项库来自官方发展指南与国家级教育平台栏目，用于澄清与参考，非实时大数据统计。"
    }
    ready = bool(stages and themes)
    result["ready_to_draft"] = ready
    out = json.dumps(result, ensure_ascii=False, indent=2)
    if a.json:
        open(a.json, "w", encoding="utf-8").write(out)
    print(out)


if __name__ == "__main__":
    main()
