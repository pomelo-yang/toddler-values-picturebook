---
name: toddler-values-picturebook
slug: toddler-values-picturebook
displayName: 婴幼儿培养绘本生成
description: 生成 0-6 岁分龄培养绘本 PDF，插画加逐字汉语拼音，水彩为主融合水墨、油画、版画与连环画，资料参照国家智慧教育平台与学习强国，模糊需求提供参考选项。用户要求生成婴幼儿绘本、拼音读物、亲子共读 PDF、带拼音儿童故事书时使用。
summary: 0-6 岁分龄绘本 PDF，多元混合画风、逐字拼音、角色一致性与全盘自检。
agent_created: true
version: 1.0.5
author: WorkBuddy 用户
license: MIT
tags: [绘本, 婴幼儿, 拼音, PDF, 亲子共读, 水彩, 水墨, 0-6岁]
iconUrl: https://skillhub-1388575217.cos.accelerate.myqcloud.com/skill-icons/uploads/867997/44358be5c8b347cfa2212675271a2707.png
---

# 婴幼儿培养绘本生成

生成 0-6 岁插画加逐字拼音的 PDF 绘本。每页可读、拼音准确、角色跨页一致、画风多元统一。

## 生成前澄清

输入模糊时先跑 `python scripts/match_options.py --brief "<用户描述>"`，向用户展示 3 至 5 个带出处标注的参考选项供选择，不臆测关键字段。选项库基于官方指南与国家级平台栏目整理。另确认版式、纸张与是否印刷，已明确的跳过。默认：印刷为单页 A5 + bleed 3，屏幕为对开 A4 + bleed 0。

## 资料来源（官方优先）

取国家智慧教育公共服务平台终身学习中心 https://lifelong.smartedu.cn/home 与学习强国 https://www.xuexi.cn/ 的主题、发展要点与共读提示。发展依据基线取国家卫健委《婴幼儿早期发展服务指南（试行）》（0-3 岁）与教育部《3-6 岁儿童学习与发展指南》（3-6 岁）。细则见 `references/authoritative-sources.md`。只作主题与依据参考，故事与画面须二次创作，禁止照搬平台作品；登记到 `book.json` 的 `sources`，无法核验写「未核验」。

## 分龄与篇幅

按 0-1、1-2、2-3、3-4、4-5、5-6 六档控制篇幅、句式与主题，详见 `references/age-stages.md`。总页数 ≥10（封面 1 + 故事页 + 家长页 1 至 2），故事页每行 ≤10 字，0-1 岁 ≤6 字、1-2 岁 ≤8 字。

## 多元混合画风（硬约束）

以水彩为主（≥50%，封面固定），融合水墨／国画（古诗配图、留白意境、中国味）、油画／西式画法（风景人物、排除日系漫画影响）、版画／木刻（民俗节庆）、连环画（线条简练、表情动作带故事感）。一本 ≥10 页至少 3 种画风。禁日系大眼萌系、赛璐璐平涂、日式 Q 版、3D 渲染、照片写实。画风细则、提示词片段与负面词见 `references/art-style.md`。各媒介对比度与线条强度须向水彩主调靠拢，避免单页跳脱，细则见 `art-style.md`。插画本身不含任何文字、拼音、页码或水印。

生成逐页提示词：`python scripts/art_prompt.py --config book.json --out art_prompts.json`

## 角色一致性（硬约束）

先为每个角色生成设定参考图 `art/<角色>设定_ref.jpg`，每页生成时作为参考传入。切换画风时五官、毛色、服装、配饰保持一致。参考图超过 5MB 先压缩再用。

## 数据与依赖

字段见 `references/data-schema.md`，模板 `assets/book-template.json`。核心字段 `layout`、`paper`、`bleed_mm`、`art_style`、`blank_zone`、`pages`。依赖 Python 3.10 以上、`pypinyin`、`PyMuPDF`、Edge。装 `pip install pypinyin pymupdf`。

## 渲染流程

1. 按 data-schema 写 `book.json`，插画存 `art/`（jpg），遵守画风与角色一致性。
2. 渲染 SVG 与打印 HTML，命令行优先覆盖 config。

```bash
python scripts/render_book.py --config book.json --work out --layout single --paper A5 --bleed 3
```

3. Edge 导出 PDF，用全新 `--user-data-dir`，导出前删旧 PDF。

```bash
msedge --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files \
  --user-data-dir=<fresh-dir> --print-to-pdf=<输出.pdf> --no-pdf-header-footer \
  file:///<abs-path>/out/print.html
```

## 版式与拼音

- 单页版（single）：插图满版，文字浮于空白处（`blank_zone` 与 `text_zone` 对齐，默认下部），白色描边保证可读，不设半透明底板；拼音逐字在汉字上方。中文书眉编号默认不显示，`show_title=true` 开启；数字页码默认显示，`show_num=false` 关闭。印刷装订推荐此版式。
- 对开跨页版（spread）：两页 A4 横向并排，图在上文字在下，中缝留白。适合屏幕，不适合装订。
- 故事正文逐字注音。家长页默认不注音，`kind=guide` 自动判定，`with_pinyin` 可覆盖。无拼音行用整行文本节点，描边 1.2、字距 0.6，避免 WHO 之类 Latin 缩写被粗描边粘连截断。

## 交付前全盘自检（必做）

```bash
python scripts/selfcheck.py --config book.json --pdf out.pdf --work out_dir --bleed 3
```

FAIL 清零方可交付。`--bleed` 与渲染时一致，默认取 config 的 `bleed_mm`。检查页数、尺寸、插图、正文完整性、越界、拼音规则、标题页码开关。通过后人工抽查 Latin 缩写、数字与长句页面，核对画风配比、角色一致性与文字空白区。

## 边界

故事与发展依据为示意内容，非医疗建议，家长页须标注。选项库为官方依据整理的静态参考集，实时统计需另行接入数据源。

## 演示效果

工程车系列共读样例，按共读顺序排列。

1. [工程车帮帮队](https://github.com/pomelo-yang/toddler-values-picturebook/blob/main/examples/%E5%B7%A5%E7%A8%8B%E8%BD%A6%E5%B8%AE%E5%B8%AE%E9%98%9F.pdf) 五车登场，建立角色图谱与协作框架
2. [挖挖慢慢来](https://github.com/pomelo-yang/toddler-values-picturebook/blob/main/examples/%E6%8C%96%E6%8C%96%E6%85%A2%E6%85%A2%E6%9D%A5.pdf) 同一世界观聚焦单主角，收回到个人专注
3. [系列合订版](https://github.com/pomelo-yang/toddler-values-picturebook/blob/main/examples/%E5%B7%A5%E7%A8%8B%E8%BD%A6%E7%B3%BB%E5%88%97-%E5%85%B1%E8%AF%BB%E7%89%88.pdf) 30 页，含 01/02 书签
