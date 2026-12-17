# Scientific Figure Series Consistency

**A rule-first Skill for unifying scientific figure series: reusable assets, publication typography, grid-aware layout, and verifiable data fidelity.**

面向科研论文和科研汇报的系列插图：让已有图稿、新增图稿和替换图稿继续保持同一套对象画法、图标、配色、字体和版式。主线是科研机理图、实验流程示意图和对象素材图；只有案例中确实存在数据图时，才启用数值识别与数据保真分支。

## Preview

自建合成样例，用来验证同一套样式令牌和素材能否跨图复用。它们不是官方测试案例。

![Three-step lab workflow](docs/previews/figure_1.png)

![3x3 object-condition grid](docs/previews/figure_2.png)

## 核心特点

### 1. 规则优先级明确

案例的 `case.json`、`task.md`、`style.json` 和 `output_contract` 永远优先；没有案例规则时才采用参考图的主导样式，最后才回退到默认基线。

- 默认字体：**Times New Roman + Arial**；
- 默认画布：**180 × 120 mm**，PNG preview 300 dpi；
- 3 × 3 方形网格：180 × 180 mm，支持外部标签带和不同子图比例；
- 期刊配置：Nature、Science、Cell Press 的参考尺寸作为可选 profile。

### 2. 样式令牌化

`assets/` 中的 JSON 记录字体、颜色、线宽、圆角、字号、画布和图表 profile。所有图从同一份令牌生成，而不是逐张调样式。

### 3. 素材和图标可复用

- 逻辑对象 ID → SVG `<symbol>` → 颜色角色；
- 各图用 `<use>` 引用同一个 symbol；
- 图标缩放时通过 `vector-effect` 保持视觉线宽；
- `assets_map.json` 记录对象、symbol、标签和来源关系。

### 4. 机理图主线，数据图条件分支

- 机理/示意图：识别对象、节点、箭头、层级、面板数量、布局方向和素材映射；
- 数据图：仅在存在坐标轴、数据点、柱值、误差条或统计注释时，提取坐标范围、系列、数值和统计信息；
- 不把普通示意图强行转成数据图，也不在风格迁移时丢失科学内容。

### 5. 程序化自检

- `scripts/plan_canvas.py`：按行列数、子图比例、边距和间距计算论文画布；
- `scripts/svg_inventory.py`：盘点 SVG 面板、文本、数值标签、字体、颜色和 symbol 引用；
- `examples/series-demo/validate_demo.py`：检查画布、面板数量、资产引用和字体角色。

## 目录

```text
SKILL.md                         技能入口和执行流程
SUBMISSION.md                    设计说明、验证记录与限制
assets/                          字体、画布、图表 profile、数据图模板
references/                      字体、画布、制图技巧、参考图表、数据识别规则
scripts/                         画布计算、SVG 结构盘点
examples/series-demo/            自建系列图、样式配置、生成与校验脚本
```

## 快速开始

需要 Python 3.9+；脚本只使用标准库。

```powershell
python examples/series-demo/build_demo_series.py
python examples/series-demo/validate_demo.py
python scripts/svg_inventory.py examples/series-demo/figure_1.svg examples/series-demo/figure_2.svg
python scripts/plan_canvas.py --rows 3 --cols 3 --cell-aspect 1:1
```

使用时先阅读 [`SKILL.md`](SKILL.md)，并在案例环境中读取 `/input/case.json`、`task.md`、`style.json`、素材和 `output_contract`。

## 当前验证状态

- 两张自建 SVG 与对应 PNG 预览可由同一份样式令牌生成；
- 三面板流程和 3 × 3 九宫格均通过面板数量、symbol 引用和字体角色检查；
- 所有 JSON 配置通过解析校验；SVG 通过 XML 校验；
- 公开仓库中的 PNG 仅用于文档预览，不进入提交包；提交包保持文本文件形式。

## 限制

- 官方测试案例的实际图稿、样式规则和 `output_contract` 没有公开，当前验证基于自建合成样例；
- 数据图分支提供结构盘点、数据图模板和人工/视觉复核流程；完整 OCR 和坐标反演尚未自动化；
- 当前版本是可持续迭代的初版，后续重点是端到端案例执行和前后对比验证。
