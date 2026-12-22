# 婴幼儿培养绘本生成 Skill

根据主题生成 0-6 岁插画加逐字汉语拼音的婴幼儿绘本 PDF。支持 A5 单页印刷版和 A4 对开版，插画以水彩为主并融合水墨、油画、版画与连环画，内置角色一致性约束、官方资料来源、模糊需求参考选项与交付前全盘自检。

## 能力

- 细分 0-1、1-2、2-3、3-4、4-5、5-6 岁六档。主题含性格、言语、行为、道德、礼仪、智慧、情绪管理。
- 插画多元混合：水彩为主（≥50%），古诗用留白水墨，风景人物用西式油画，民俗用版画，动作对话用连环画；各媒介对比度与线条强度向水彩主调靠拢，避免单页跳脱；排除日系漫画影响。
- 资料参照国家智慧教育公共服务平台终身学习中心与学习强国，发展依据取国家卫健委、教育部正式文件。
- 用户输入模糊时，基于官方选项库给出分龄、主题、画风等参考选项与待确认问题。
- 单页版每页一图，文字浮在插图空白处，带白色描边保证可读，不设不透明底板。
- 故事正文逐字注音。给家长的话、共读提示和发展依据默认不注音。
- 角色设定图作为插图生成参考，降低跨页形象漂移风险。
- 右下角数字页码默认显示。中文书眉编号标题默认隐藏。
- 交付前自动检查页数、尺寸、插图、文字完整性、拼音规则、越界和笔画宽度。

## 生成前确认

用户未明确时，逐项询问版式、纸张和是否印刷。

| 项 | 选项 | 建议 |
|---|---|---|
| 版式 | 单页版或对开跨页版 | 印刷装订用单页版 |
| 纸张 | A5 或 A4 | 印刷装订用 A5 |
| 是否印刷 | 是或否 | 印刷用 3mm 出血 |

## 安装

在新会话中发给 WorkBuddy：

```text
请安装 toddler-values-picturebook 技能
```

也可下载发布包 zip，在技能页签选择添加技能并上传。

## 依赖

- Python 3.10 及以上
- pypinyin
- PyMuPDF
- Microsoft Edge

```bash
python -m pip install pypinyin pymupdf
```

## 使用

1. 需求模糊时先跑 `python scripts/match_options.py --brief "<用户描述>"`，把参考选项交用户确认。
2. 复制 `assets/book-template.json` 为 `book.json`，替换标题、年龄段、主题、来源和页面文字。
3. 为每个角色生成设定图，存为 `art/<角色>设定_ref.jpg`。
4. 生成逐页插画提示词 `python scripts/art_prompt.py --config book.json --out art_prompts.json`，按提示词生成插图存为 `art/<img>.jpg`，并传入对应角色设定图。
5. 渲染 SVG 与打印 HTML。

```bash
python scripts/render_book.py --config book.json --work out --layout single --paper A5 --bleed 3
```

6. 用 Edge 导出 PDF。使用全新用户数据目录，导出前删除旧 PDF。

```bash
msedge --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files \
  --user-data-dir=<fresh-dir> \
  --print-to-pdf=<输出.pdf> --no-pdf-header-footer \
  file:///<abs-path>/out/print.html
```

7. 全盘自检。FAIL 未清零不得交付。

```bash
python scripts/selfcheck.py --config book.json --pdf <输出.pdf> --work out
```

## 文件结构

```text
SKILL.md                  工作流与硬约束
README.md                 安装与使用说明
CHANGELOG.md              版本变更
install.md                一句话安装提示
requirements.txt          Python 依赖
assets/book-template.json 可直接复制的绘本数据模板
assets/option-bank.json   模糊需求参考选项库
references/data-schema.md 字段规范
references/art-style.md   多元混合画风规范
references/age-stages.md  0-6 岁分龄规范
references/authoritative-sources.md 官方资料来源与版权边界
scripts/match_options.py 模糊输入比对与选项生成
scripts/art_prompt.py     逐页画风提示词生成
scripts/render_book.py    SVG 与打印 HTML 渲染器
scripts/selfcheck.py      PDF 全盘自检
```

## 演示效果

工程车系列共读样例，按共读顺序排列。

1. [工程车帮帮队](examples/%E5%B7%A5%E7%A8%8B%E8%BD%A6%E5%B8%AE%E5%B8%AE%E9%98%9F.pdf) 五车登场，建立角色图谱与协作框架
2. [挖挖慢慢来](examples/%E6%8C%96%E6%8C%96%E6%85%A2%E6%85%A2%E6%9D%A5.pdf) 同一世界观聚焦单主角，收回到个人专注

[系列合订版](examples/%E5%B7%A5%E7%A8%8B%E8%BD%A6%E7%B3%BB%E5%88%97-%E5%85%B1%E8%AF%BB%E7%89%88.pdf) 30 页，含 01/02 书签。

排序理由：先认清五辆车再进入单主角故事，角色识别压力递减；主题从协作递进到专注。孩子若特别迷挖掘机，可反过来先读《挖挖慢慢来》做兴趣入口。

## 边界

故事与发展依据为示意内容，不提供医疗或诊断建议。家长页需显式标注这一点。
