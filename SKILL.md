---
name: toddler-values-picturebook
slug: toddler-values-picturebook
displayName: 婴幼儿培养绘本生成
description: 生成婴幼儿培养绘本 PDF，插画加逐字汉语拼音，覆盖 0-1、1-3、3-6 岁的性格、言语、行为、道德、礼仪、智慧及常见问题预防，支持 A5/A4 单页印刷版与跨页对开版。用户要求生成婴幼儿绘本、拼音读物、亲子共读 PDF、带拼音儿童故事书时使用。
summary: 插画加逐字拼音的婴幼儿绘本 PDF，A5 单页印刷与 A4 对开版，含角色一致性与自检。
agent_created: true
version: 1.0.2
author: WorkBuddy 用户
license: MIT
tags: [绘本, 婴幼儿, 拼音, PDF, 亲子共读]
iconUrl: https://skillhub-1388575217.cos.accelerate.myqcloud.com/skill-icons/uploads/867997/44358be5c8b347cfa2212675271a2707.png
---

# 婴幼儿培养绘本生成

生成插画加逐字拼音的 PDF 绘本。每页可读、拼音准确、角色跨页一致。

## 生成前必问（用户未说明时逐项确认）

| 项 | 选项 | 说明 |
|---|---|---|
| 版式 | 单页版 / 对开跨页版 | 单页版每页一图、文字浮于插图上，适合装订；对开版两页并排，适合屏幕 |
| 纸张 | A5 / A4 | 印刷装订默认 A5；不印刷均可 |
| 是否印刷 | 是 / 否 | 印刷时 `bleed_mm=3`，不印刷时 `bleed_mm=0` |

已明确的项跳过。默认：印刷为单页版 + A5 + bleed 3，屏幕为对开版 + A4 + bleed 0。

## 角色一致性（硬约束）

1. 先为每个角色生成设定参考图 `art/<角色>设定_ref.jpg`，每页插画生成时作为参考传入，避免形象漂移（如白熊变棕）。
2. 同一角色跨页的毛色、服装、配饰、身形保持一致。
3. 参考图超过 5MB 先压缩再用。

## 内容结构

- 总页数 ≥ 10（封面 1 + 故事页 + 家长页 1 至 2），分阶段 0-1 岁、1-3 岁、3-6 岁，主题覆盖性格、言语、行为、道德、礼仪、智慧、情绪管理。
- 每阶段覆盖常见问题与预防，家长页给共读提示与发展依据。
- 每页故事 2 至 4 行，每行 ≤ 10 字。发展依据标注来源，如教育部《3-6 岁儿童学习与发展指南》、WHO 早期发展原则。

## 数据与依赖

字段见 `references/data-schema.md`，模板 `assets/book-template.json`。核心字段 `layout`、`paper`、`bleed_mm`、`pages`。

依赖 Python 3.10 以上、`pypinyin`、`PyMuPDF`、Edge。装 `pip install pypinyin pymupdf`。

## 渲染流程

1. 按 data-schema 写 `book.json`，插画存 `art/`（jpg），遵守角色一致性。
2. 渲染 SVG 与打印 HTML，命令行参数覆盖 config 的 `layout`/`paper`/`bleed_mm`，输出 `out/page_XX.svg` 或 `spread_XX.svg` 与 `out/print.html`。

```bash
python scripts/render_book.py --config book.json --work out --layout single --paper A5 --bleed 3
```

3. Edge 导出 PDF，用全新 `--user-data-dir`，导出前删除旧 PDF。

```bash
msedge --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files \
  --user-data-dir=<fresh-dir> --print-to-pdf=<输出.pdf> --no-pdf-header-footer \
  file:///<abs-path>/out/print.html
```

## 版式与拼音

- 单页版（single）：插图满版，文字浮于空白处（默认下部），白色描边保证可读，不设半透明底板；拼音逐字在汉字上方。`text_zone`(top/middle/bottom) 调位置。中文书眉编号默认不显示，`show_title=true` 开启；数字页码默认显示，`show_num=false` 关闭。印刷装订推荐此版式。
- 对开跨页版（spread）：两页 A4 横向并排，图在上文字在下，中缝留白。适合屏幕浏览，不适合装订。
- 故事正文逐字注音。家长页（给家长的话、共读提示、发展依据、参考信息）默认不注音，`kind=guide` 自动判定，`with_pinyin` 可覆盖。无拼音时字号行距放大。
- 家长页无拼音行用整行文本节点，描边 1.2、字距 0.6。描边过粗会填满 Latin 字母间隙，导致 WHO 之类缩写显示不全。

## 交付前全盘自检（必做）

**每次交付前运行 `scripts/selfcheck.py`，FAIL 清零后方可交付。**

```bash
python scripts/selfcheck.py --config book.json --pdf out.pdf --work out_dir --bleed 3
```

`--bleed` 须与渲染时一致，默认取 config 的 `bleed_mm`。

检查页数、尺寸、插图、正文完整性、越界、拼音规则、标题页码开关。通过后仍需人工抽查含 Latin 缩写、数字、长句的页面，确认无重叠。

## 边界

故事与发展依据为示意内容，非医疗建议，家长页须标注。
