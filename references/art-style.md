# 多元混合画风规范

插画采用多元混合，以水彩为主，融合水墨、油画、版画与连环画表现手法。目标是在同一本绘本内形成统一角色、丰富媒介、清晰故事感。

## 画风代码与用法

| 代码 | 名称 | 建议占比 | 适用场景 | 视觉要点 |
|---|---|---|---|---|
| `watercolor` | 水彩 | 主导，≥50% | 封面、日常、情绪、亲子、自然 | 色彩明快细腻，透明叠色，柔和边缘，自然水痕与纸纹，暖调低对比，留白透气 |
| `ink` | 水墨／国画 | 约15% | 古诗配图、节气、传统故事、山水意境 | 大面积留白，墨色浓淡干湿，淡彩点染，意境足，中国味，宣纸肌理 |
| `oil` | 油画／西式画法 | 约10% | 风景、人物、光影场景 | 模仿西方古典与印象派笔触，自然光，厚涂肌理，柔和明暗，立体感 |
| `print` | 版画／木刻 | 约5% | 民俗、节庆、传统器械、丰收 | 黑白或套色，刀刻痕迹，粗放线条，朴素印刷肌理 |
| `comic` | 连环画／漫画风 | 约10% | 动作、对话、冲突、表情转折 | 线条简练，人物表情与动作带故事感，中国连环画白描与分镜感，单幅定格瞬间 |

## 分配规则

1. 封面固定 `watercolor`。
2. 古诗、节气、传统题材优先 `ink`；风景与人物场景可用 `oil`；民俗节庆可用 `print`；动作与对话页可用 `comic`；其余默认 `watercolor`。
3. 一本 ≥10 页至少包含 3 种画风，`watercolor` 占比 ≥50%。画风切换随页面语义，不随机混搭。
4. 同一角色的五官、毛色、服装、配饰跨画风严格一致。画风只改变媒介、笔触、光影与留白，不改变角色身份。每页生成时仍须传入角色设定参考图 `art/<角色>设定_ref.jpg`。

## 视觉协调与对比度约束（硬约束）

多元混合的前提是整本视觉统一。画风切换只改变媒介、笔触、光影与留白，不把单页做成高对比重色块。各媒介的对比度、线条强度与色温须向水彩主调靠拢：

| 媒介 | 需避免的跳脱表现 | 协调做法 |
|---|---|---|
| 版画／木刻 | 墨黑粗线、高对比、强黑白反差 | 浅棕细刻线，赭红与米白淡套色，低对比纸纹 |
| 油画／西式画法 | 深暗背景、厚重阴影、深褐重调 | 明亮薄涂，柔光暖金调，轻笔触低对比 |
| 连环画 | 浓黑勾边、硬朗粗线 | 简练淡彩白描，线宽轻柔，表情动作仍清晰 |
| 水墨／国画 | 大面积焦墨压重 | 留白为主，浓淡相宜，淡彩点染 |

交付前人工抽查所有非水彩页，与相邻水彩页并排比对。出现单页明显跳脱时重生成该页，不得直接交付。

## 画面与文字的约束

1. 每页插画预留文字空白区，字段 `blank_zone` 取 `bottom`（默认）、`top`、`middle`。主体避开该区域，文字浮于空白处并带白色描边，不设半透明底板。
2. 插画本身不含任何文字、拼音、页码、标题、水印、签名、边框字。中文全部由渲染器以真实文本叠加。
3. 正负面提示词可用 `scripts/art_prompt.py` 从 `book.json` 自动生成。

## 全局负面约束

禁用日系漫画影响，包括大眼萌系、赛璐璐平涂、日式 Q 版、日系校服与建筑语汇、夸张 eye highlight。禁用 3D 渲染、塑料感、照片写实、过度饱和、恐怖惊悚、成人化形象、密集噪点。避免一页内堆叠三种以上媒介。

## 提示词片段参考

- `watercolor`：soft transparent watercolor illustration, bright yet delicate colors, gentle washes, visible cold-press paper texture, soft edges, warm gentle light, generous breathing space
- `ink`：Chinese ink wash painting, xuan paper texture, expressive brush strokes, large negative space, subtle light color wash, poetic atmosphere
- `oil`：Western oil painting, visible brushwork, natural light, soft chiaroscuro, classical composition, warm muted palette
- `print`：gentle soft-toned woodblock print, delicate fine carved lines in warm sepia brown, pale two-color overprint, low contrast, handmade paper texture, folk art simplicity
- `comic`：Chinese lianhuanhua light ink line drawing, concise gentle lines, expressive face and gesture, clear storytelling moment, dynamic pose
- 通用协调句：`Visual harmony: keep contrast, line weight and warm color temperature consistent with the dominant soft watercolor tone of the whole book.`
- 通用负面：`no Japanese anime style, no cel shading, no chibi, no giant anime eyes, no 3D render, no photorealism, no heavy black ink outlines, no high contrast, no dark heavy shadows, no text, no letters, no watermark, no signature, no border frame`
