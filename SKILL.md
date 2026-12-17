---
name: scientific-figure-series-consistency
description: Reuse supplied scientific illustration assets and keep a series visually consistent across mechanism diagrams, experimental schematics, object icons, colors, layout, grid counts, and typography. Use when unifying or adding scientific figures; handle quantitative charts only when the case actually contains them. Defaults use Times New Roman and Arial with publication canvas rules.
---

# Scientific Figure Series Consistency

## 第一步：判断图稿类型，再识别科研内容与素材

本任务的主线是**科研机理图、实验流程/示意图、对象图标与素材的系列统一**。统计图表绘制是条件分支：只有当案例确实包含坐标轴、数据点、柱值或统计注释时，才启用数据识别流程。

1. **读取案例与原始图稿**：读取 `/input/case.json`、案例 `task.md`、`style.json`、参考风格和可用素材，先判断它是机理示意图、实验流程、图标/素材图、数据图，还是混合系列。
2. **运行结构盘点**：`python scripts/svg_inventory.py <svg...> --out inventory.json`，查看画布、面板组、文本、字体、颜色、`<symbol>`/`<use>` 和嵌入位图。
3. **机理/示意图主流程**：识别对象、节点、连接线、箭头、标签、分组、层级、面板数量和科学含义；核对可用素材文件，建立逻辑对象 ID 到 SVG symbol、标签和颜色角色的映射，保留原图布局方向和节点数量。
4. **数据图条件分支**：只有当面板中存在坐标轴、数据点、柱值、误差条或统计注释时，才按 `references/data-recognition.md` 识别坐标范围、刻度、系列、数值和统计信息，并按 `assets/data-map.template.json` 生成 `data_map.json`。
5. **内容先于风格**：先建立内容/资产映射，确认对象和科学信息完整，再套用字体、画布、配色和图标风格；风格统一不得以改写或删减科学内容为代价。
6. **生成后复核**：机理图核对对象、连接关系、节点数、标签和素材映射；数据图额外核对坐标、点数、柱值、误差条和统计注释；数据识别不确定项必须显式记录。

## 已锁定的基础

### 字体基线

开始任何绘图、替换或重排前，先读取 `assets/typography.json` 和 `references/typography.md`。

1. 案例输入或 `style.json` 明确给出字体时，优先采用案例规则。
2. 案例只给一种字体时，整套图统一使用该字体。
3. 案例没有指定字体时，使用 **Arial + Times New Roman**：
   - Arial：面板编号、坐标轴、刻度、图例、节点、对象标签、短标注、单位、比例尺；
   - Times New Roman：图标题、图注、成句解释和长注释。
4. 最多保留这两个主字体家族，全套系列图使用同一套角色映射。
5. SVG 中保留可编辑文字，不把全部文字转为路径；PNG 预览必须与 SVG 使用同一字体栈。

### 画布基线

开始排版前读取 `assets/canvas.json` 和 `references/canvas.md`。

1. 案例指定画布尺寸或比例时，优先采用案例规则。
2. 案例未指定时，默认采用双栏 **180 × 120 mm（3:2）**，PNG 按 300 dpi 导出为 **2126 × 1417 px**。
3. 单栏图采用 85 × 64 mm，1.5 栏图采用 120 × 80 mm；同一系列使用同一版式预设。
4. SVG 为主文件，PNG 为同比例导出；不拉伸、不裁切科学内容，画布内部保留至少 6 mm 安全边距。
5. 先识别原图的行列数、面板比例和标签带位置；图片数量不等于画布比例。3 × 3 方形子图默认使用 **180 × 180 mm**，不要把九宫格强压进 180 × 120 mm 的 3:2 画布。
6. 3 × 3 方形子图若每格下方需要 6 mm 外部标签带，使用 **180 × 198 mm**；其他网格用 `scripts/plan_canvas.py` 按行列数、子图比例、边距和间距计算。
7. 保持原图全部行、列和面板数量，不合并、不删除、不重排；同一系列的子图比例、间距和标签带高度保持一致。

## 已复现并沉淀的作图技巧

详细学习笔记见 `references/figure-craft.md`，可运行样例见 `examples/series-demo/`。

### 核心规则

1. **先读案例，再套基线**：先读 `/input/case.json`、案例 `task.md`、`style.json` 和 `output_contract`，以案例规则替换本文件中的默认值。
2. **先建样式令牌**：把字体、颜色、字号、线宽、圆角、边距和间距放入一份配置，所有图使用同一来源。
3. **颜色跟语义对象绑定**：同一对象跨图使用同一颜色角色；文字保持深色高对比；不要只靠颜色传递信息。
4. **图标用 symbol 复用**：逻辑对象 ID 对应固定 `<symbol>` 和颜色角色；不同图用 `<use>` 引用，缩放图标时保持描边视觉线宽一致。
5. **网格先算后画**：识别原始 `rows × cols`；保留全部面板；3 × 3 使用网格预设或 `scripts/plan_canvas.py`，不压缩或重排。
6. **排版令牌化**：同层级文字使用相同字体、字重、字号、对齐和基线；箭头使用统一 marker、线宽和线帽；同类容器样式统一。
7. **同一 SVG 导出 PNG**：PNG 从同一 SVG 渲染，避免另画一套；SVG 保留可编辑文字；默认 300 dpi。
8. **生成后校验**：检查 XML、画布尺寸、网格数量、symbol 引用、资产数量、字体角色、文字溢出和 PNG 一致性。

### 图表型系列图的补充规则

参考图拆解见 `references/chart-patterns.md`，对应令牌见 `assets/chart-styles.json`。

1. **面板编号**：默认使用小写粗体 `a`、`b`、`c`，放在坐标区外左上角；图例和数据系列顺序固定。
2. **3 × 3 折线/拟合图**：同变量保持相同坐标范围和刻度；使用浅灰水平虚线网格；红、蓝、黑系列颜色保持固定；拟合线与 marker 使用同一系列颜色；图例使用紧凑的行式 key，并在每个面板保持相同顺序。
3. **并排柱状图**：y 轴从 0 开始；只保留左、下轴线；无背景网格；柱体使用固定类别配色；误差条线宽和 cap 大小统一；显著性字母使用小写并保持固定偏移。
4. **散点 + 边缘分布**：散点使用半透明填充；组别颜色固定；回归线带置信带；切换密度图/直方图时保持同一批点、回归线、坐标范围和统计注释不变。
5. **跨图表一致性**：图表类型可以改变坐标区和布局，但语义颜色、字体角色、标签拼写、图例顺序和科学内容保持不变；同一类别在不同面板中不换颜色。
6. **字重层级**：坐标轴标题加粗，刻度标签常规；标题/图注和坐标轴标签保持一致层级，不随面板改变。

### 材料结构图的补充规则

材料图先读 `references/material-drawing.md` 和 `assets/material-patterns.json`。

1. **先确定结构问题和表示模式**：球棍、空间填充、缩小球、晶胞、配位多面体、层状截面或顶视晶格；同一问题只选一种主表达。
2. **颜色和图例绑定物种/位点**：同一元素或位点在整个系列中固定颜色；同一元素的不等价位点若用不同颜色，必须在图例中说明原因。
3. **显式给出占位和数量**：如 A 顶点 8 × 1/8、B 体心 1、X 面心 6 × 1/2；公式、晶胞计数和配位数互相核对。
4. **多视图保持一致**：晶胞、配位多面体、单胞计数或侧视/顶视图之间，物种颜色、命名和结构参数保持一致；标注透视、正交、侧视或顶视。
5. **定量标注必须有来源**：晶格常数、键长、键角、配位数、堆垛顺序和缺陷浓度只写输入提供或可验证的值；没有来源时用占位符并注明示意。
6. **区分模型类型**：明确标出精确结构、缩小球模型、局部放大或“schematic / not to scale”。
7. **精确结构使用领域工具**：CIF/POSCAR、SMILES/RDKit 或等价结构数据；机制箭头只表达输入支持的结论。

### 外部素材与授权

外部素材只在案例允许且缺少合适图标时使用，案例提供的素材优先。详见 `references/asset-sourcing.md`。

可选来源目录见 `assets/asset-source-catalog.json`：Bioicons、SciDraw、PhyloPic、SMART、Iconfinder、Iconfont 适合图标和剪影；SwissBioPics 适合细节较多的细胞/细胞器结构；ScienceSlides、Pathway Builder 适合通路模板；IBS2.0 适合蛋白/核酸结构域示意；BioRender 适合一体化模板。每个来源和每个素材的许可都需要单独核对。

1. **先查元数据再下载**：用 `python scripts/search_scidraw.py --query ... --vector-only` 查询 SciDraw 等来源的作者、许可、DOI 和来源页。
2. **逐项核对许可**：SciDraw 常见 CC-BY 4.0 与 CC0 1.0，但必须以单个图稿的 `license` 字段为准；CC-BY 必须保留作者、标题、来源、许可链接、DOI 和修改说明。
3. **区分原始与派生**：保留原文件，派生文件单独保存并记录改色、缩放、viewBox 归一化和描边统一。
4. **检查 SVG 质量**：优先纯矢量，检查是否含 `<image>` 或外链位图；必要时归一化 viewBox、class 和颜色，但不要删除版权元数据。
5. **风格映射**：SciDraw 常见扁平、少量颜色、简洁剪影，适合小尺寸图标；复用时映射到系列颜色、线宽和圆角规则，不改变对象的科学形态。
6. **写入来源记录**：在 `assets_map.json` 和 `assets/asset-provenance.template.json` 中登记逻辑 ID、作者、许可、DOI、来源、原始文件、派生文件、修改和使用位置。

### 样例的定位

`examples/series-demo/` 是自建合成复现，不是官方测试案例。它演示：

- `figure_1.svg`：三步实验流程图标复用与文字层级；
- `figure_2.svg`：3 × 3 九宫格中同一对象的重复引用和完整面板数量；
- `style.json`、`assets_map.json`：可复用样式和资产映射；
- `build_demo_series.py`：从同一份令牌生成两张 SVG；
- `validate_demo.py`：程序化检查画布、面板数量、symbol 引用和字体角色。

`examples/mechanism-demo/` 提供另一组自建机制图示例：层状材料、芳香环表面锚定、病毒进入、四阶段机理流程和钙钛矿多视图。每张图都带 `style.json` 和 `build_mechanisms.py`，用于演示材料结构的多视图、占位计数和机制流程。

正式案例出现不同风格时，沿用这些方法，不照抄样例的调色板或排版；案例的字体、素材和版式规则优先。

## 正式案例执行顺序

1. 读取案例输入与 `output_contract`，记录必须保留的对象、节点、面板数量、标签和输出字段；
2. 从 `style.json`、参考图和可用素材中抽取并统一字体、颜色、线宽和布局令牌；
3. 建立逻辑对象 ID、素材 symbol、标签和颜色角色映射；
4. 先处理一张基准图，再将其规则应用到其他图；替换或新增图沿用已有规则；
5. 输出可编辑 SVG、要求的 PNG、复用配置和 `result.json`；
6. 按校验清单检查后提交。
