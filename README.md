# 婴幼儿培养绘本生成 Skill

<p align="center">
  <img src="assets/icon.png" alt="图标" width="120">
</p>

根据主题生成插画加逐字汉语拼音的婴幼儿绘本 PDF。支持 A5 单页印刷版和 A4 对开版，内置角色一致性约束、家长页规则与交付前全盘自检。

SkillHub 页面：https://skillhub.cn/skills/toddler-values-picturebook

## 能力

- 覆盖 0 至 1 岁、1 至 3 岁、3 至 6 岁。主题含性格、言语、行为、道德、礼仪、智慧、情绪管理。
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

1. 复制 `assets/book-template.json` 为 `book.json`，替换标题、年龄段、主题和页面文字。
2. 为每个角色生成设定图，存为 `art/<角色>设定_ref.jpg`。
3. 生成每页插图，存为 `art/<img>.jpg`，生成时传入对应角色设定图。
4. 渲染 SVG 与打印 HTML。

```bash
python scripts/render_book.py --config book.json --work out --layout single --paper A5 --bleed 3
```

5. 用 Edge 导出 PDF。使用全新用户数据目录，导出前删除旧 PDF。

```bash
msedge --headless=new --disable-gpu --no-sandbox --allow-file-access-from-files \
  --user-data-dir=<fresh-dir> \
  --print-to-pdf=<输出.pdf> --no-pdf-header-footer \
  file:///<abs-path>/out/print.html
```

6. 全盘自检。FAIL 未清零不得交付。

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
assets/icon.png          技能图标
references/data-schema.md 字段规范
scripts/render_book.py    SVG 与打印 HTML 渲染器
scripts/selfcheck.py      PDF 全盘自检
```

## 边界

故事与发展依据为示意内容，不提供医疗或诊断建议。家长页需显式标注这一点。
