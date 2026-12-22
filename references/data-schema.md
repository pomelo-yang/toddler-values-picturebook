# 绘本数据格式（book.json）

模板 `assets/book-template.json` 自带起稿样例。只提供 `spreads`（含 left/right）时展平为逐页。

## 顶层字段

| 字段 | 说明 |
|---|---|
| title | 必填，绘本标题 |
| stage / age_band / theme | 选填，年龄段、细分年龄段（0-1、1-2、2-3、3-4、4-5、5-6 岁）、主题 |
| art_dir | 插画目录，相对 book.json，默认 `art` |
| layout | `single` 单页 / `spread` 对开跨页，默认 `single` |
| paper | `A5` 148×210mm / `A4` 210×297mm，默认 `A5`；对开版固定 A4 |
| bleed_mm | 出血，印刷装订用 3，屏幕预览用 0，默认 0 |
| blank_zone | 全局文字空白区 `top`/`middle`/`bottom`，默认 `bottom` |
| art_mix | 画风配比约束，`primary`、`min_watercolor_ratio`、`min_styles` |
| characters | 角色设定数组，每项 `name` 与 `ref`（如 `豆豆设定_ref.jpg`） |
| sources | 资料来源数组，每项 `id`、`title`、`url` |
| bg / ink / ink2 / accent | 配色十六进制，默认 `bg=#FFF9EF`、`ink=#3A3226`、`ink2=#8A6E42`、`accent=#E07B54` |
| guide_img | 选填，家长页未指定插图时沿用的图片名 |
| pages | 必填，页面数组 |

## pages 单条

| 字段 | 说明 |
|---|---|
| kind | `cover` 封面 / `story` 故事页 / `guide` 家长页 |
| img | 插画文件名（不含扩展名，固定 jpg），对应 `art/<img>.jpg` |
| art_style | 画风代码 `watercolor`/`ink`/`oil`/`print`/`comic`，详见 `references/art-style.md` |
| blank_zone | 覆盖全局文字空白区，插画主体须避开 |
| lines | 文字行，逐字渲染拼音，每行 ≤ 10 字 |
| title | 页标题 |
| num | 页码，显示右下角 |
| title_fs / sub | 封面标题字号与副标题，仅 cover 用 |
| text_zone | `top`/`middle`/`bottom`（默认 bottom），文字浮于空白处 |
| show_title | 中文书眉编号标题，默认 false，仅封面保留书名 |
| show_num | 右下角数字页码，默认 true |
| with_pinyin | 该页注音，故事页默认 true，guide 页默认 false |

单页 A5 viewBox 420×595 输出 148×210mm，A4 viewBox 595×842 输出 210×297mm。`bleed_mm` 等量扩展到 viewBox 与 @page，印刷时安全区内缩。
