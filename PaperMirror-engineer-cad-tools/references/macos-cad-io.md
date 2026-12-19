# DXF 文件级读写链路（通道 B，跨平台）

无 Windows COM 环境时的正式读写通道：macOS、Linux、Windows 无 CAD-MCP 的环境均可运行。DWG 先转换为 DXF，读、写、核对、渲染由 `tools/` 下的脚本完成；铁律与句柄机制沿用 [CAD 连接与读写链路](cad-io.md)，派工与交接字段见[绘图记录](drawing-record.md)。本 Skill 不代装环境，依赖由用户按下列清单自行安装。

## 与通道 A 的能力对照

| 能力 | 通道 A（CAD-MCP / COM，Windows） | 通道 B（DXF 文件级，跨平台） |
| --- | --- | --- |
| 打开 DWG | `open_drawing` 原生打开 | 先转换为 DXF 工作副本，原文件不动 |
| 读图 | `list_layers` / `list_entities` / `get_entity_properties` | `tools/inspect-dxf.py`（JSON，含句柄、文字、标注、块） |
| 看图面 | `screenshot` | `tools/render-dxf.py` 渲染 PNG/PDF/SVG |
| 写入 | `draw_*` / `add_dimension` / `draw_hatch` / `insert_block`，实时可见 | `tools/draw-dxf.py` 从 plan JSON 写入，对象 id 以 XDATA 随图保存 |
| 按角色修订 | 编辑类工具 + 句柄对照表 | `draw-dxf.py --base --role`，脚本强制只动本角色实体 |
| 撤销 | `undo` / `redo` | 删除工作副本重画；错误改动不上传正式版本 |
| 出图 | `send_command` 透传 `-PLOT` | `render-dxf.py` 渲染校核级 PDF；正式 PDF 在 CAD 内出图 |
| 批量出图 | 逐图 `-PLOT` | `tools/make-plot-script.py` 生成 .scr（Windows accoreconsole 用） |
| 关联标注 / 动态块 / 图案填充 | CAD 原生关联对象 | `draw-dxf.py` 当前仅直接写入 `line`/`polyline`/`circle`/`arc`/`text`/`dimension` 6 类基础实体，暂不写入 HATCH 或 INSERT 图块；已有 DXF 中的动态块转换后可能降级为普通块 |

同一任务中途不换通道：版本基准、对象 id 与对照表都绑定在一条链路上。需要把通道 B 的成果交给通道 A 继续时，转回 DWG 后按 XDATA 里的对象 id 重建句柄对照表。

## 环境准备（macOS 为例）

1. Python 3.10+，`pip install -r tools/requirements.txt`（PyMuPDF、ezdxf、matplotlib）。
2. **DWG⇄DXF 转换**，二选一：
   - **ODA File Converter**（首选，保真度高）：从 Open Design Alliance 官网 guest files 免费下载 macOS 版，装到「应用程序」。转换器本身免费使用。
   - **LibreDWG**（开源备选，无界面）：`brew install libredwg`，提供 `dwg2dxf` 等命令。对新版 DWG 的兼容性以当前版本为准，转换后必须核对。
3. 也可人工在任何本机 CAD（如 Mac 版 AutoCAD、BricsCAD、中望、浩辰）里「另存为 DXF」——人工转换同样先另存工作副本。

## 转换操作

ODA File Converter 支持命令行调用（会弹出进度窗口，属正常）：

```
/Applications/ODAFileConverter.app/Contents/MacOS/ODAFileConverter \
  <输入文件或目录> <输出目录> ACAD2018 DXF 0 1 [文件名过滤]
```

- 目标版本用 ACAD2018 或更高；`type` 处填 DXF 读、DWG 交付时转回。
- LibreDWG 路线：`dwg2dxf --as r2018 文件.dwg` 在源文件目录生成同名 .dxf，完成后把 DXF 移到工作目录。
- 转换在**副本**上进行：复制一份再转，用户原文件保持只读。
- 转换后先看质量再动笔：`inspect-dxf.py` 汇总里的 `audit.errors` 和 `entity_count` 与源图规模对得上才继续；错误多或实体数异常时先排查转换问题。

## 读取

1. `tools/inspect-dxf.py 图.dxf --out 报告.json` 得到图层、线型、文字样式、块、布局和文字样例；`--entities` 加按 `--layer`、`--type`、`--bbox`、`--near`、`--text` 过滤的实体记录（含句柄）。
2. 交回调用方的构件表与通道 A 同一口径：哪些可确认位置尺寸、哪些只有图面线索、哪些待核。
3. 空间关系以 `tools/render-dxf.py 图.dxf 预览.png` 的渲染图为准，坐标用来核数值。

## 写入与修订

1. 派工与回执字段沿用[绘图记录](drawing-record.md)。plan JSON 的 `profile` 填本专业 `drawing-types.json` 里的图种 id，`role` 填 role id，图层/线型/颜色默认值由脚本从 profile 取。
2. `tools/draw-dxf.py profiles.json plan.json 输出.dxf` 新建图纸；修订加 `--base 工作版.dxf --role 类别名`，脚本拒绝改动其他角色的实体，对象 id 重复、图层非法、基线版本不符都会报错终止。
3. 每个对象的 id、role、source 以 XDATA（APPID `ENGINEER`）随图保存，`publish` 前自动审计并做实体往返校验；写入失败时输出原始错误，不用"大概画上了"代替确认。
4. 写完核对：`inspect-dxf.py` 复查 tracked 记录与实体计数，`render-dxf.py` 渲染看图面。核对通过才报告该类完成。
5. 句柄对照表主键用**对象 id**（XDATA），CAD 句柄作辅助记录：DWG⇄DXF 往返后句柄可能重排，转换后抽查若干对象，句柄漂移时按对象 id 重建对照表。

## 出图

1. `render-dxf.py 图.dxf 成图.pdf --layout 布局名` 输出矢量 PDF（模型空间或布局）。渲染的线宽与 CTB 打印样式映射是近似，核对版式、比例和内容用它；**正式报审 PDF 在 CAD 内出图**（Mac 版 CAD 打开 DXF/DWG 按布局页面设置打印），或转 Windows 通道 `-PLOT`。
2. `make-plot-script.py` 生成的 .scr 用于 Windows 的 accoreconsole 批量出图；Mac 版 AutoCAD 没有 accoreconsole，可在其内人工运行脚本（SCRIPT 命令）。
3. 成品 PDF 用 `tools/pdf-extract.py` 核对页数、图幅，并以一条尺寸线核对出图比例——与通道 A 同一标准。

## 验证记录

- 2026-12-19 在 macOS（ezdxf 1.4.5 / matplotlib 3.11.2，Python venv）完成样例回归：用建筑 floor-plan 分工新建图纸（轴线、外墙、文字、尺寸标注共 5 个 tracked 实体）→ 跨角色改动被正确拒绝（annotation 角色删 grid 实体时报错终止）→ 两次按角色修订（r2 加文字、r3 删轴线）→ inspect-dxf 读回 audit 0 错误、XDATA tracked 与句柄一致、中文文字正常 → render-dxf 渲染 PNG/PDF 图面正确。DWG⇄DXF 转换依赖 ODA File Converter 或 LibreDWG，随环境安装后用真实 DWG 首次试跑核对句柄保持情况。
- 画法与核对规则的 AutoCAD 2021 可编辑性验证沿用首版 DXF 工具链四个小样的记录，见 [CAD 连接与读写链路](cad-io.md)。

## 已知边界

- ezdxf 不读 DWG，一切读写以 DXF 为载体；涉及 DWG 专有数据（自定义对象、代理图形）的图，转换后信息可能不全，此时改用通道 A 或人工处理。
- 无实时交互：没有 `send_command`，特殊命令与 CAD 内操作交给人工或通道 A。
- 动态块、关联尺寸、OLE 等对象经 DWG→DXF→DWG 往返可能降级；交付转回 DWG 后抽查关键对象确认表达未受损。
- 中文字体：SHX 大字体在渲染中可能缺字形，文字内容以 inspect 读出的 JSON 为准，渲染图只核线位与布局。
- 单写入者同样适用：同一份 DXF 工作文件同一时刻只由一个执行者写入，类别并行时由一个执行者按依赖顺序落盘。
