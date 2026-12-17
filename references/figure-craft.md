# 科研系列图制图学习笔记

本文件记录从公开期刊制图规范中提炼、并用自建样例验证过的技巧。它不是题目额外的硬性规定；正式案例给出的 `style.json`、`case.json` 和 `task.md` 始终优先。

## 1. 公开规范摘要

| 来源 | 版面尺寸 | 字体与线条 | 其他要点 |
|---|---|---|---|
| [Nature research figure guide](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) | 单栏 89 mm，双栏 183 mm；常见 120 mm 中间宽度；最大高度约 170 mm | 最终字号 5–7 pt | 面板按字母顺序排列，减少无效留白；可访问性与避免彩色文字 |
| [Science author instructions](https://www.science.org/content/page/instructions-authors-new-research-articles) / [Science figure guide](https://www.science.org/cms/asset/7a6d912b-09dd-4fda-9ece-d07a47edb813/sciadv_guide_to_preparing_figures_2026.pdf) | 常见宽度 57、121、184 mm | 默认约 8 pt，最小 6 pt；最小线宽约 0.28 pt | 优先矢量文件；避免同一图内字号变化过大；不浪费版面 |
| [Cell Press / Immunity figure guidance](https://www.cell.com/pb-assets/journals/research/immunity/Immunity_Perspective_Guidelines-1618331437850.pdf) | 单栏 85 mm，双栏 174 mm | Helvetica 或 Arial，6–8 pt；线宽 0.5–1.5 pt | 标题和面板标签层级清楚；优先矢量 |

这些数值不统一，说明正式提交时不能把单一期刊尺寸当成全部案例的规则。`assets/canvas.json` 中保留了 `journal_profiles`，具体案例未指定期刊时使用 180 mm 通用双栏基线。

## 2. 可以直接复用的技巧

### 2.1 先建样式令牌，再开始画

把颜色、字体、字号、线宽、圆角、边距和间距集中写在 JSON 中。所有图从同一份令牌生成，避免逐张调色、逐张改字号。示例见 `examples/series-demo/style.json`。

### 2.2 颜色跟着语义对象走

- 同一对象在系列图里始终使用同一个颜色角色；
- 颜色只用于图形、背景色块或强调条，正文保持深色高对比；
- 优先使用色盲友好的 Okabe–Ito 调色板：`#0072B2`、`#E69F00`、`#009E73`、`#D55E00`、`#56B4E9`、`#F0E442`、`#CC79A7`；
- 不要只靠颜色传递信息，同时保留标签、形状或纹理差异。

### 2.3 用 symbol 复用图标

把可复用对象定义为 SVG `<symbol>`，各图通过 `<use href="#icon-id">` 引用，而不是每张图重画。逻辑 ID、symbol 名和颜色角色放在 `assets_map.json` 中。

图标在不同图中缩放时，给可描边图形加上 `vector-effect="non-scaling-stroke"`，保持视觉线宽一致；否则同一图标在图 1 和图 2 中会被缩放成不同粗细。

### 2.4 固定角色映射，不固定每张图的局部样式

- 图标题、图注：Times New Roman；
- 面板字母、对象标签、条件、坐标轴和图例：Arial；
- 标题/面板字母用真粗体，不用描边模拟；
- 同类文字全套图使用同一字号、字重、大小写、行距和锚点；
- 正式测试中若 `style.json` 指定字体，改用案例字体，不强行套用本基线。

### 2.5 排版先算网格，再放内容

- 先识别 `rows × cols`、每个子图比例和标签位置；
- 3 × 3 方形子图使用 180 × 180 mm，而不是强行放入 180 × 120 mm；
- 同一系列使用相同页边距、间距、子图尺寸和标签带高度；
- 面板字母依阅读顺序排列，并保持相同的相对位置；
- 默认留白：外边距 6 mm，子图间距 4 mm；
- 3 × 3 方形默认单格约 53.33 mm，PNG 300 dpi 对应 2126 × 2126 px。

### 2.6 对齐和连接线也要令牌化

- 同类图标的视觉中心和文字基线对齐；
- 所有箭头使用同一个 marker、线宽、线帽和颜色；
- 连接线只连接同一逻辑层级，不跨越标签和图形；
- 圆背景、矩形面板等容器样式在整套图中保持一致，避免每张图更换装饰语法。

### 2.7 从同一 SVG 导出 PNG

SVG 作为主文件，PNG 由同一 SVG 渲染，避免另写一套绘图层造成位置、字体和线宽不一致。默认 300 dpi；需要更高印刷质量时使用案例要求的分辨率。SVG 中保留真实文字，方便继续编辑。

### 2.8 生成后做程序化检查

- 所有 SVG 可被 XML 解析；
- 根节点 `width`、`height`、`viewBox` 与样式配置一致；
- 网格行数、列数、面板数量与输入一致；
- 每个 `<use>` 的 symbol 存在，逻辑资产 ID 都在 `assets_map.json` 中；
- 所有文字使用已登记的字体角色；
- 渲染后的 PNG 中无缺字、溢出、截断或字体替换；
- 同一对象在不同图中没有变化形态、颜色角色或标签拼写。

## 3. 本次自建复现

`examples/series-demo/` 包含一套原创合成样例，不是官方测试案例：

- `figure_1.svg`：180 × 120 mm 的三步实验流程，包含 sample tube、incubator、plate reader 三个对象，使用统一的圆形色块、箭头、标签和标题层级；
- `figure_2.svg`：180 × 180 mm 的 3 × 3 对象条件矩阵，共 9 个面板，每行复用同一个 symbol 和颜色角色；
- `style.json`：字体、颜色、线宽、字号和画布令牌；
- `assets_map.json`：逻辑对象、symbol 和颜色角色的对应关系；
- `build_demo_series.py`：从同一份令牌生成两张 SVG 的复现脚本。

复现重点是展示流程，不是声称这些图具有真实实验数据。图中的温度、体积和波长只用于合成演示。

## 4. 常见失误

1. 把 3 × 3 九宫格直接压缩到扁平的 3:2 画布；
2. 同一个图标在不同图中缩放后，线宽也跟着变化；
3. 每张图单独调颜色，导致同一对象的颜色角色漂移；
4. 用彩色小字代替高对比正文；
5. 只交文字建议，不生成真正的 SVG、PNG 和可复用配置；
6. 直接复制论文图，而不是复用其规则与结构；
7. 忽略案例自身的 `style.json`、`output_contract` 和术语表。

## 5. 参考图表风格档案

用户提供的三组参考图已拆解为 `references/chart-patterns.md`，数值化令牌见 `assets/chart-styles.json`：

- 3 × 3 多面板折线/拟合图；
- 并排柱状图；
- 散点图 + 边缘分布图。

这些 profile 的关键规则是：面板字母小写加粗、同变量同坐标范围、固定系列/类别颜色、图例顺序固定、误差条和显著性字母一致、图表类型改变时语义映射不变。

## 6. 数据图条件分支

本题主线是机理图、实验示意图和对象素材的系列统一。只有案例中确实出现坐标轴、数据点、柱值、误差条或统计注释时，才在风格统一前建立数据图：识别面板、单位、尺度、系列、数值和统计注释，再生成 `data_map.json`。该流程见 `references/data-recognition.md`，结构模板见 `assets/data-map.template.json`，SVG 清单工具为 `scripts/svg_inventory.py`。

## 7. 材料结构图补充

材料结构图可参考 `references/material-drawing.md` 和 `assets/material-patterns.json`：用晶胞、配位多面体、单胞计数等多视图表达同一结构；固定物种/位点颜色；显式标注占位数、配位数和模型类型；区分精确结构与缩小球/示意模型。

## 8. 外部素材与授权

需要补充外部图标时，先读 `references/asset-sourcing.md` 和 `assets/asset-source-catalog.json`，用 `scripts/search_scidraw.py` 查询作者、许可、DOI 和来源；按 `assets/asset-provenance.template.json` 记录原始文件、派生文件和修改。Bioicons、SciDraw、PhyloPic、SMART 等适合图标，SwissBioPics 适合细结构，ScienceSlides/Pathway Builder 适合通路模板，IBS2.0 适合序列/结构域图，BioRender 适合一体化模板；每个来源和素材的许可单独核对。CC-BY 素材保留署名、许可链接和 DOI。
