# 绘本数据格式（book.json）

模板 `assets/book-template.json` 自带起稿样例。只提供 `spreads`（含 left/right）时展平为逐页。

## 顶层字段

| 字段 | 说明 |
|---|---|
| title | 必填，绘本标题 |
| stage / theme | 选填，年龄段、主题 |
| art_dir | 插画目录，相对 book.json，默认 `art` |
| layout | `single` 单页 / `spread` 对开跨页，默认 `single` |
| paper | `A5` 148×210mm / `A4` 210×297mm，默认 `A5`；对开版固定 A4 |
| bleed_mm | 出血，印刷装订用 3，屏幕预览用 0，默认 0 |
| bg / ink / ink2 / accent | 配色十六进制，默认 `bg=#FFF9EF`、`ink=#3A3226`、`ink2=#8A6E42`、`accent=#E07B54` |
| guide_img | 选填，家长页未指定插图时沿用的图片名 |
| pages | 必填，页面数组 |

## pages 单条

| 字段 | 说明 |
|---|---|
| kind | `cover` 封面 / `story` 故事页 / `guide` 家长页 |
| img | 插画文件名（不含扩展名，固定 jpg），对应 `art/<img>.jpg` |
| title | 页标题 |
| lines | 文字行，逐字渲染拼音，每行 ≤ 10 字 |
| num | 页码，显示右下角 |
| title_fs / sub | 封面标题字号与副标题，仅 cover 用 |
| text_zone | `top`/`middle`/`bottom`（默认 bottom），文字浮于空白处 |
| show_title | 中文书眉编号标题，默认 false，仅封面保留书名 |
| show_num | 右下角数字页码，默认 true |
| with_pinyin | 该页注音，故事页默认 true，guide 页默认 false |

单页 A5 viewBox 420×595 输出 148×210mm，A4 viewBox 595×842 输出 210×297mm。`bleed_mm` 等量扩展到 viewBox 与 @page，印刷时安全区内缩。
