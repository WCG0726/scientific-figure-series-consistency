# 外部科研素材与授权记录

公开素材库可以作为案例没有提供图标时的补充来源，但授权、来源和修改记录必须跟随素材进入资产表。优先使用案例明确提供的素材；外部素材不替代案例指定对象。

## 1. SciDraw 参考

[SciDraw](https://scidraw.io/) 是一个科学插图资源库，提供按类别/关键词检索的 SVG、PNG、JPEG 等素材。公开 API 的图稿记录包含名称、作者、许可、DOI 和原始图片地址。站点的版权说明和每个图稿的 `license` 字段都需要逐项查看。

当前可见的类别主要是模式生物、细胞和其他实验对象；常见授权为 **CC-BY 4.0** 或 **CC0 1.0**。不能只看站点总说明，要以每个图稿记录中的许可为准。

## 2. 使用原则

1. 先确认案例是否允许外部素材；案例指定对象、可用素材和数量始终优先；
2. 逐项读取图稿的 `license`、`primary_author`、`doi`、`image_url` 和来源页面；
3. CC-BY 4.0 素材需要保留作者、标题、来源、许可链接和 DOI，并说明修改；
4. CC0 素材仍记录来源和作者，便于复核；
5. 将原始文件与派生文件分开保存，派生文件记录改色、缩放、归一化 viewBox、描边统一等操作；
6. 不删除原始 SVG 中的版权或元数据；如果要在最终图注中放置授权信息，按案例输出契约安排。

推荐引用格式：

```text
Author (Year). Title [Illustration]. License. SciDraw.io. https://doi.org/DOI
```

没有 DOI 时使用图稿的来源页面。

## 3. SciDraw 的 SVG 风格观察

- 扁平化、少量颜色，许多图标只有一两种主色；
- 单色或双色剪影较多，容易统一改成系列色；
- 轮廓简洁，适合小尺寸面板和重复引用；
- 有些 SVG 只提供 viewBox，没有显式 width/height；嵌入前需要规范化；
- 个别 SVG 内含 `<image>` 栅格对象，复用前需要检查是否真的纯矢量；
- 有些图标带独立 CSS class 或旧式 id，统一配色时需要同步修改 class 或 style。

## 4. 从素材库到系列图

1. 用关键词或类别搜索，优先选择 `is_vector=true` 且 `image_type=svg` 的素材；
2. 检查 SVG 中是否有 `<image>`、外链图片或位图 base64；
3. 复制原始文件到独立目录，保留来源；
4. 用统一 style token 重新着色、统一描边宽度和端点；
5. 用逻辑对象 ID 记录到 `assets_map.json`，同时写入授权信息；
6. 在系列图中通过 `<symbol>`/`<use>` 或统一引用的方式复用，保持对象形态不漂移。

## 5. 命令工具

`scripts/search_scidraw.py` 只查询公开元数据，不自动下载文件：

```powershell
python scripts/search_scidraw.py --query virus --vector-only --limit 10
python scripts/search_scidraw.py --category cell --vector-only --limit 20
```

输出包含作者、年份、许可、DOI、来源页、图像地址和建议引用文本。下载和修改前仍需逐项核对许可。

## 6. 授权记录模板

`assets/asset-provenance.template.json` 提供可复用的记录结构。每个外部素材至少记录：逻辑 ID、标题、作者、年份、许可、许可链接、DOI、来源页、原始文件、派生文件、修改说明、引用文本和使用位置。

## 8. 十一个公开素材来源与选型

参考文章：[《科研绘图王炸：11款矢量素材免费网站/软件合集！》](https://zhuanlan.zhihu.com/p/677863535)。原文按“图标/组件类”和“示意图模板类”整理；下面按任务用途重新归类，具体格式、可用性和许可以各网站当前页面为准。结构化版本见 `assets/asset-source-catalog.json`。

### 图标、组件与剪影

- **Bioicons**（https://bioicons.com/）：SVG 生物、化学、医学图标，适合细胞、器官、耗材和分子对象；逐图标核对许可。
- **SciDraw**（https://scidraw.io/）：扁平、少量颜色的 SVG 图标，适合细胞、模式生物和实验耗材；常见 CC-BY/CC0，按图稿记录核对。
- **PhyloPic**（https://www.phylopic.org/）：动物、植物等生物剪影，适合系统发育树、比较图和进化示意图；不同图片许可不同。
- **Iconfinder**（https://www.iconfinder.com/）：通用图标和插图，适合补充符号、箭头和辅助对象；免费和商业许可混合。
- **Iconfont**（https://www.iconfont.cn/）：阿里图标库，适合简约通用图标；注册后下载，逐图标核对作者与许可。
- **Servier SMART**（https://smart.servier.com/）：医学、解剖和细胞生物插画，提供 PNG/PPT，PPT 素材可取消组合后编辑。

### 细结构、通路与领域模板

- **SwissBioPics**（https://www.swissbiopics.org/）：高细节的细胞和细胞器矢量结构，适合亚细胞机理图；可拆分细节组件，再按系列风格重绘。
- **ScienceSlides / SilenceSlide**：PPT 插件形式，含信号通路、细胞和组织结构模板；模板可在 PPT 中取消组合、修改和重组，保留原有文献出处。
- **Pathway Builder Tool 2.0**：分子生物学通路图工具，内置细胞器、分子、箭头和通路模板；适合从零搭建通路草图。
- **IBS 2.0**（https://ibs.renlab.org/#/home）：蛋白质和核酸序列/结构域示意图工具，支持模板以及多边形、括号、曲线和折线等元素。
- **BioRender**（https://biorender.com/）：图标与模板一体化平台，适合快速组图；需要账号，订阅/试用和导出条款按当前平台规定核对。

### 选型流程

1. 先看案例给定素材；不足时，再按“图标 → 细结构 → 通路/领域模板 → 一体化模板”的顺序补足；
2. 只下载可编辑的 SVG、EPS 或 PPT 源文件，优先避免只拿到合并后的位图；
3. 在矢量编辑器或 PPT 中取消组合、删减、换色、统一描边和字体，保留原文件；
4. 把拆分后的组件写入自己的素材库，用逻辑对象 ID 管理；
5. 保留每个来源的作者、许可、DOI/来源页和修改说明；
6. 不直接把模板当作最终图，机制关系、标签和箭头仍需按案例证据重建。

## 9. 边界

- 不把外部素材的许可当成整个提交包的许可；
- 不把 SciDraw 的图片、代码或品牌标识当作自己的原创作品；
- 不在未核对许可的情况下批量下载或再分发；
- 如果案例没有提供授权或来源，优先使用自绘矢量示意，并明确标注“schematic”。
