# 系列图复现样例

这是一套自建、原创、合成的科研系列图，用来验证 `style.json` 驱动的对象复用、字体角色、颜色角色、线宽和 3 × 3 网格排布。它不是平台官方测试案例，也不代表真实实验数据。

## 文件

- `style.json`：样式令牌（字体、颜色、线宽、字号、画布）；
- `assets_map.json`：逻辑对象、SVG symbol 和颜色角色映射；
- `build_demo_series.py`：使用标准库生成两张 SVG；
- `figure_1.svg`：180 × 120 mm 三步实验流程；
- `figure_2.svg`：180 × 180 mm、3 × 3 共 9 个面板的对象条件矩阵；
- `validate_demo.py`：检查画布、面板数量、资产引用和字体角色。

## 复现

```powershell
python build_demo_series.py
python validate_demo.py
```

PNG 预览放在本仓库的 `docs/previews/`，避免把二进制文件带入只收文本的 Skill 提交包。正式使用时，PNG 应由同一 SVG 渲染，默认 300 dpi。

## 两张图演示的技巧

1. 同一逻辑对象在两个图中引用同一个 `<symbol>`；
2. 图标缩放时用 `vector-effect="non-scaling-stroke"` 保持线宽；
3. 形状使用对象语义色，文字统一深色高对比；
4. 标题/图注使用 Times New Roman，图内标签使用 Arial；
5. 第二张图保持完整的 3 × 3 面板数量，不压缩成 3:2；
6. 所有布局和样式来自同一份 `style.json`，而不是两张图各自硬编码。
