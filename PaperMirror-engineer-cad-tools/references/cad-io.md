# CAD 连接与读写链路

本文件规定 DWG、DXF、PDF 和扫描件怎么进入绘图流程，几何怎么写进 CAD 并核对，以及怎么出成品 PDF。各阶段的 `PaperMirror-engineer-*` Skill 按需引用本文件。CAD 读写分两条通道：**通道 A** 通过 MCP 服务器 CAD-MCP（服务名 `CAD`）直连本机 CAD（Windows），**通道 B** 为 DXF 文件级读写（macOS/Linux 及无 COM 环境可用，见 [DXF 文件级读写链路](macos-cad-io.md)）。工具清单见[本 Skill 的 SKILL.md](../SKILL.md)。

## 铁律

1. 不凭记忆画图。每次写入前后都用 `list_entities`、`get_entity_properties` 和 `screenshot`（通道 B 用 inspect-dxf 与渲染图）核对，确认后才报告完成。
2. 用户提供的文件只读。需要修改时先 `save_drawing` 另存工作副本，从不覆盖来源文件。
3. 句柄（handle）是对象的唯一凭证。查询返回什么就记录什么，不虚构、不沿用过期句柄。
4. 工具只做读写和表达。工程数值、构件选型和判断沿用项目已确认的资料；核对发现的疑点记为待核，不自行改数。

## 输入：把资料读成可核对的信息

| 资料 | 入口 | 得到什么 |
| --- | --- | --- |
| DWG / DXF | 通道 A：`open_drawing` 直接打开；通道 B：DWG 先转 DXF 后用 `tools/inspect-dxf.py` | 原生读图层、实体、文字、标注 |
| 矢量 PDF | `tools/pdf-extract.py` | 页尺寸与图幅、线段坐标、文字位置 |
| 扫描 PDF / 照片 | `tools/pdf-extract.py --png` 渲染 | 页面图片，人工识别构件并标定比例 |
| 草图、数据表、批注 | 由「资料与依据核对」处理 | 记录到核对单 |

### 读 DWG / DXF 的顺序

1. `open_drawing` 打开文件。图很大时先 `list_layers` 识别组织，再按层查。
2. `list_entities` 取模型空间实体清单。图层名为中文或命名混乱时，按实体数量和颜色归纳，不自行重命名。
3. `get_entity_properties` 按句柄细查关键对象，把门窗编号、轴号、标高、管径、设备位号整理成构件表。
4. `screenshot` 看整体图面。空间关系以截图为准，坐标只用来核对数值。
5. 大图先按层、按区域查询，避免一次读入过多实体。

### 矢量 PDF

PDF 内部单位是磅（pt），1 pt = 1/72 英寸 = 0.3528 mm。

```powershell
python tools/pdf-extract.py plan.pdf --pages 1,3 --mm-per-pt 35.28 --out plan.json
```

- 从 CAD 导出的 PDF 整页比例一致，用一条已知尺寸线标定：`mm-per-pt = 标注值 ÷ 该线段 pt 长度`。典型 1:100 出图约为 35.28。
- 读出的几何用于重建轮廓，关键尺寸以文字标注为准。文字被炸开成线条时按线条处理，内容从渲染图读取。

### 扫描 PDF 与照片

1. 用 `--png` 渲染页面（dpi 150–300），只用于识别构件和读取文字。
2. 找一条已知尺寸算出像素与实际长度的比例。纸张弯曲或拍摄倾斜时按区域分别标定，并记为精度受限。
3. 以标定结果重建几何；无法确认的细节列为待核。手绘草图缺尺寸时在「资料与依据核对」中列为待补，不凭比例估算。

## 写入与核对

写入按[绘图记录](drawing-record.md)派发类别，各类别在其默认图层用 `draw_*`、`add_dimension`、`draw_hatch`、`insert_block` 写入，写完即用 `list_entities` 和 `screenshot` 核对。对象 id 与 CAD 句柄的对照表存入绘图记录，供校审和修订回查。通道 B 的写入与核对见 [DXF 文件级读写链路](macos-cad-io.md)：写入用 `tools/draw-dxf.py`（对象 id 以 XDATA 随图保存，按角色隔离修订），核对用 `tools/inspect-dxf.py` 与 `tools/render-dxf.py`。

文字：中文字高按出图比例换算（图纸面 3.5 mm × 比例分母），字体用 CAD 环境字体，`screenshot` 确认无问号。

标注与填充用 `add_dimension` 和 `draw_hatch`，是 CAD 原生关联对象，优于静态仿制。

## 出图：CAD 到 PDF

1. `save_drawing` 保存最终 DWG（另存新版本，不覆盖原文件）。
2. PDF 用 `send_command` 透传 `-PLOT`。沿用布局页面设置时提示最少：布局已配置好打印机、图幅和比例时，`-PLOT` 按默认回答即可出图。命令序列随版本变化，先用一张图试跑，必要时把实际回答记录成本项目的出图命令模板。
3. 模型空间放大图框的图，`-PLOT` 用 Window 框选图框范围、比例 1:1；布局空间出图按 1:1 打印布局。两种约定在任务确认阶段问清。
4. 成品 PDF 用 `tools/pdf-extract.py` 核对：页数与图幅对应本轮清单；以 `--mm-per-pt 0.3528` 读出纸面毫米，取一条尺寸线验证实测长度 × 出图比例等于标注值；渲染页面检查文字、线型和图框。

## 环境准备

- CAD-MCP 服务器、Python 及其依赖、各客户端的 MCP 注册均由用户按[安装与兼容性说明](compatibility.md)自行完成，本 Skill 不代装环境。已装 CAD 的 COM ProgID 可用注册表 `SOFTWARE\Classes\AutoCAD.Application` 的 `CurVer` 查看。
- 本机 CAD 为 AutoCAD 2013 及以上完整版（已验证 2021；LT、Web 版不支持；macOS 无 COM，走通道 B）或浩辰、中望，使用时保持 CAD 处于打开状态。
- `tools/pdf-extract.py` 需要 `pip install PyMuPDF`；通道 B 的 DXF 工具（inspect-dxf、draw-dxf、render-dxf、make-plot-script）与 pdf-extract 同在 `tools/`，依赖 `pip install -r tools/requirements.txt`（PyMuPDF、ezdxf、matplotlib），安装与用法见 [DXF 文件级读写链路](macos-cad-io.md)。

## 验证记录

- 首版 DXF 工具链的四个小样（建筑平面、道路图、市政管网纵断面、水处理流程）经 AutoCAD 2021 验证可编辑，作为画法与核对规则的来源。
- CAD-MCP 的 `-PLOT` 透传和 COM 写入尚未在本系列实测，首次使用先按一张图试跑并记录命令模板。
- DXF 工具链已于 2026-12 升级为正式跨平台通道（`tools/`，macOS 样例回归通过），详见 macos-cad-io.md 的验证记录。

## 边界

- 不做三维建模、参数化约束和动态块定义这类深度 CAD 功能，需要时交由人工在 CAD 中完成。
- 不替代设计人员的工程判断，不生成签章或注册信息。
