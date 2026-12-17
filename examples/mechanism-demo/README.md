# 机制图与材料结构示例

这是一组自建、原创、合成的机制图和材料结构图，用来验证 `style.json` 驱动的多面板排版、对象复用、材料结构多视图和科学标注。它们不是平台官方测试案例，也不代表真实实验数据。

## 文件

- `style.json`：字体、颜色、线宽、字号和画布令牌；
- `build_mechanisms.py`：只使用标准库生成 5 张 SVG；
- `mechanism_material.svg`：层状材料、层间离子、表面基团和顶视晶格；
- `mechanism_molecule.svg`：通用芳香环与表面锚定；
- `mechanism_virus.svg`：受体结合、膜内陷和基因组释放；
- `mechanism_workflow.svg`：材料 → 界面 → 细胞/病毒过程 → 功能结果的四阶段模板；
- `mechanism_perovskite.svg`：ABX₃ 单胞、BX₆ 配位八面体和单胞计数。

## 复现

```powershell
python build_mechanisms.py
```

脚本默认把 SVG 写回当前目录。PNG 预览放在提交包外部的 `docs/previews/`，不进入只收文本的 Skill 提交包。

## 设计要点

- 材料结构采用多视图表达：晶胞、配位多面体、占位计数；
- 同一元素或位点颜色固定，并给出计数和化学计量；
- 机制图按步骤排列，箭头语义保持一致；
- 标题和图注使用 Times New Roman，图内标签使用 Arial；
- 所有图都注明 synthetic schematic，避免被误认为真实数据。

## 参考来源

- [MSE3D](https://mse3d.com/)：材料结构多视图、占位计数和配位多面体的组织方式；
- [SciDraw](https://scidraw.io/)：扁平矢量图标和逐图稿授权记录。

只学习通用的可视化组织方法，没有复用网站受版权保护的图片、动画或代码。
