# 最小示例：建筑平面图（Channel B）

本示例演示如何用 `PaperMirror-engineer-cad-tools` 的 DXF 通道，在无需打开桌面 CAD 的情况下，1 分钟跑通「生成 DXF → 体检校核 → 渲染出图」闭环。

## 1. 安装依赖

```bash
pip install ezdxf matplotlib
```

## 2. 运行命令（在仓库根目录执行）

```bash
mkdir -p output

# 1) 按建筑楼层平面图规则生成公制 DXF
python3 PaperMirror-engineer-cad-tools/tools/draw-dxf.py \
  PaperMirror-engineer-architecture/references/drawing-types.json \
  examples/floor-plan-minimal/plan.json \
  output/floor-plan-v1.dxf

# 2) 结构化体检与实体元数据核对
python3 PaperMirror-engineer-cad-tools/tools/inspect-dxf.py output/floor-plan-v1.dxf

# 3) 渲染 PNG 用于视觉复核
python3 PaperMirror-engineer-cad-tools/tools/render-dxf.py \
  output/floor-plan-v1.dxf output/floor-plan-v1.png
```
