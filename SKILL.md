---
name: toddler-values-picturebook
slug: toddler-values-picturebook
displayName: 婴幼儿培养绘本生成
description: 根据主题生成婴幼儿培养绘本 PDF。插画 + 逐字汉语拼音文字，覆盖 0-1 岁、1-3 岁、3-6 岁的性格、言语、行为、道德、礼仪、智慧等主题及常见问题预防。支持 A5/A4 单页印刷版与跨页对开版。当用户要求生成婴幼儿绘本、拼音读物、亲子共读 PDF、带拼音的儿童故事书时使用。
summary: 生成插画加逐字汉语拼音的婴幼儿绘本 PDF，适配 A5 单页印刷版与 A4 对开版，内置角色一致性约束和交付前全盘自检。
agent_created: true
version: 1.0.1
author: WorkBuddy 用户
license: MIT
tags: [绘本, 婴幼儿, 拼音, PDF, 亲子共读]
iconUrl: https://skillhub-1388575217.cos.accelerate.myqcloud.com/skill-icons/uploads/867997/44358be5c8b347cfa2212675271a2707.png
---

# 婴幼儿培养绘本生成

生成插画 + 逐字拼音文字的 PDF 绘本。每页内容可读、拼音准确、角色跨页一致。

## 生成前必问（三项，用户未说明时逐项确认）

| 项 | 选项 | 说明 |
|---|---|---|
| 版式 | 单页版 / 对开跨页版 | 单页版每页一张插图、文字浮于插图上，适合装订印刷；对开版两页并排，适合屏幕翻看 |
| 纸张 | A5 / A4 | 需要印刷装订默认 A5；不印刷时 A4、A5 均可 |
| 是否印刷 | 是 / 否 | 印刷时出血 `bleed_mm=3`；不印刷时 `bleed_mm=0` |

用户已明确其中某项则跳过该项，只问未定项。默认推荐：印刷装订 = 单页版 + A5 + bleed 3mm；屏幕阅读 = 对开跨页版 + A4 + bleed 0。

## 角色一致性（硬约束）

1. 先为每个角色生成设定参考图，存 `art/<角色>设定_ref.jpg`。
2. 生成每一页插画时把相关角色的设定图作为参考一并传入，避免主体形象漂移（如白熊变棕熊）。
3. 同一角色在不同页的毛色、服装、配饰、 proportions 必须一致。
4. 参考图超过 5MB 先压缩再使用。

## 内容结构

- 总页数 ≥ 10（封面 1 + 故事页 + 家长页 1-2）。
- 分阶段：0-1 岁、1-3 岁、3-6 岁。
- 主题维度：性格、言语、行为、道德、礼仪、智慧、情绪管理。
- 每阶段覆盖常见问题与预防方法，家长页给出共读提示与发展依据。
- 每页故事文字 2-4 行，每行 ≤ 10 字，适合朗读。
- 引用发展依据时标注来源（如教育部《3-6 岁儿童学习与发展指南》、WHO 早期发展原则）。

## 数据格式

见 `references/data-schema.md`。核心字段：`layout`(single/spread)、`paper`(A5/A4)、`bleed_mm`、`pages` 数组（每页 kind/img/title/lines/num）。`assets/book-template.json` 为可直接复制的起稿模板。

## 依赖

- Python 3.10 及以上
- `pypinyin`，用于逐字带调拼音
- `PyMuPDF`，用于交付前 PDF 全盘自检
- 本机 Microsoft Edge，用于 HTML 转 PDF

```bash
python -m pip install pypinyin pymupdf
```

## 渲染流程

1. 按 `references/data-schema.md` 写 `book.json`，插画存 `art/` 目录（jpg）。
2. 生成每页插画，遵守角色一致性约束。
3. 渲染 SVG 与打印 HTML：

```bash
python scripts/render_book.py --config book.json --work out \
  --layout single --paper A5 --bleed 3
```

命令行参数覆盖 config 内的 `layout`/`paper`/`bleed_mm`。输出 `out/page_XX.svg` 或 `out/spread_XX.svg` 与 `out/print.html`。

4. 导出 PDF（Edge headless）：

```bash
msedge --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files \
  --user-data-dir=<fresh-dir> \
  --print-to-pdf=<输出.pdf> --no-pdf-header-footer \
  file:///<abs-path>/out/print.html
```

用全新 `--user-data-dir`，导出前删除旧 PDF。

## 版式说明

- **单页版（single）**：A5 竖版 148×210mm。插图满版铺满整页；文字直接浮现在画面空白处（默认下部），用白色描边保证可读，不使用遮挡插图主体的半透明底板；逐字拼音在汉字上方。文字位置可用 `text_zone`（top/middle/bottom）调整。封面标题浮在画面上方空白区，副标题在下方。故事页与家长页的中文书眉编号（第X页·标题）默认不显示，需要时设 `show_title=true`（page 或顶层）；右下角数字页码默认显示，用 `show_num=false` 关闭。每页一张插图。印刷装订推荐此版式。
- **对开跨页版（spread）**：两页 A4 横向并排（1684×595），图在上文字在下，中缝留白。适合屏幕浏览，不适合装订。

## 拼音规则

- 故事正文逐字注音（拼音在汉字上方）。
- 给家长的话、共读提示、发展依据、参考信息等家长页默认不注音，只显示汉字。单页版由 `kind=guide` 自动判定；也可用 `with_pinyin` 在 page 或顶层显式覆盖。
- 无拼音时字号与行距自动放大，保证成人阅读段落在插图空白处完整可读。
- 家长页无拼音行用整行文本节点交给字体引擎排版，描边宽度 1.2、字距 0.6。描边过粗（如 3px）会填满 Latin 字母间隙，导致 WHO 之类缩写糊成一团显示不全。页码单个数字不受此限。

## 导出核验（交付前必做全盘自检）

**每次交付前运行 `scripts/selfcheck.py`，FAIL 未清零不得交付。** 用户明确要求所有绘本交付前做全盘自我审查。

```bash
python scripts/selfcheck.py --config book.json --pdf out.pdf --work out_dir
```

自动检查：页数、页面尺寸、每页插图、正文逐字符完整性（可发现 WHO 之类 Latin 词被截断/重叠）、文字越界、拼音规则（家长页无拼音）、中文编号标题开关、数字页码开关。

自检通过后，仍需人工抽查含 Latin 缩写、数字、长句的页面渲染图，确认视觉无重叠。逐字符定位拼音时 Latin 宽度系数偏小会导致字母相互重叠（如 WHO 显示不全）；家长页无拼音时用整行文本节点交给字体引擎排版，可根治此类问题。

## 边界

故事与发展依据为示意内容，非医疗或诊断建议。家长页需显式标注这一点。
