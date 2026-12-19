# 绘本数据格式（book.json）

## 顶层字段

| 字段 | 类型 | 默认 | 说明 |
|---|---|---|---|
| title | string | 必填 | 绘本标题 |
| stage | string | 选填 | 年龄段，如 `1-3 岁` |
| theme | string | 选填 | 主题，如 `情绪行为` |
| art_dir | string | `art` | 插画目录，相对 book.json 所在目录 |
| layout | string | `single` | `single` 单页版 / `spread` 对开跨页版 |
| paper | string | `A5` | `A5` 148×210mm / `A4` 210×297mm（对开版固定 A4） |
| bleed_mm | number | `0` | 出血毫米。印刷装订用 3，屏幕预览用 0 |
| bg / ink / ink2 / accent | string | 见下 | 配色，十六进制色值 |
| guide_img | string | 选填 | 家长页未指定插图时沿用的图片名 |
| pages | array | 必填 | 页面数组，单页版使用 |

兼容旧数据：只提供 `spreads`（含 left/right）时，渲染器自动展平为逐页。

默认配色：`bg=#FFF9EF`、`ink=#3A3226`、`ink2=#8A6E42`、`accent=#E07B54`。

## pages 数组

每页一个对象：

| 字段 | 类型 | 说明 |
|---|---|---|
| kind | string | `cover` 封面 / `story` 故事页 / `guide` 家长页 |
| img | string | 插画文件名（不含扩展名，固定 jpg），对应 `art/<img>.jpg` |
| title | string | 页标题，显示在文字底板顶部 |
| lines | array | 文字行，逐字渲染拼音，每行 ≤ 10 字 |
| num | string | 页码，显示在右下角 |
| title_fs | number | 封面标题字号，仅 cover 用 |
| sub | string | 封面副标题，仅 cover 用 |
| text_zone | string | 文字区位置 `top`/`middle`/`bottom`（默认 bottom）。文字浮在画面空白处，不遮挡主体 |
| show_title | bool | 是否显示中文书眉编号标题（第X页·标题），默认 `false`。仅封面保留书名 |
| show_num | bool | 是否显示右下角数字页码，默认 `true` |
| with_pinyin | bool | 该页是否注音。故事页默认 `true`，`kind=guide` 家长页默认 `false`。给家长的话、参考信息不注音 |

## 版式与页面尺寸

- 单页版 A5：viewBox 420×595，输出 148×210mm。
- 单页版 A4：viewBox 595×842，输出 210×297mm。
- `bleed_mm` 会等量扩展到 viewBox 与 @page 尺寸，印刷时图文安全区自动内缩。

## 单页版排版规则

- 封面：插图满版铺满，标题浮在画面上方空白区，副标题浮在下方，均用描边保证可读。
- 故事页：插图满版铺满，文字直接浮现在画面空白处（默认下部），用描边保证可读，不设不透明底板遮挡插图主体。
- 家长页：同故事页，行数 ≥ 6 时自动缩小字号。
- 拼音：逐字渲染在汉字正上方，带声调；标点不渲染拼音。

## 交付前自检

生成 PDF 后必须运行 `scripts/selfcheck.py`（见 SKILL.md），检查页数/尺寸/插图/正文完整性/越界/拼音规则/标题页码开关，FAIL 清零后才交付。

## 角色一致性

为每个角色生成 `art/<角色>设定_ref.jpg`。生成每一页插画时，把相关角色的设定图作为参考传入图像生成工具。同一角色跨页毛色、服装、配饰保持一致。
