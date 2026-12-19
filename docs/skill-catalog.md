# AI 工程制图 Skill 工作清单

系列覆盖建筑、土木、给排水、环境工程，面向学生、AI＋CAD 接单者、中小微企业和工作室。首页先展示六个工作阶段，另设专业索引。两条查找路径指向同一套独立 Skill。

**任务确认 → 资料与依据核对 → 绘制图纸 → 校审与整改 → 出图交付 → 修订与定稿**

用户可带着制图需求或已有方案进入，也可凭手上的图纸、问题清单、成品文件或交付反馈直接调用对应 Skill。

## 制图原则

先理解工程对象和关系，再绘制图纸。重绘时结合已确认的资料，理解原图表达的构件、空间或系统，以及尺寸、标高、连接和跨图关系，再按本轮要求重建图纸。图上的线条和图形为识别工程对象提供线索，无法确认的工程信息记录为待核。

AI 绘图不替代设计判断，也不进入签署环节。交付用途涉及报审或施工时，各环节向用户说明正式文件需由有相应资质的设计单位编制并签署；交付文件不含签章或注册师信息。

## 专业绘图的 Agent 分工

专业绘图先识别本轮图纸的专业、图种和内容，再按对应图种的规则分派绘图任务。四个专业 Skill 内置 34 个常见图种的分工规则，每个图种定义 4 至 5 类职责，并带图层、线型和颜色的默认值；每个图种注明缺省出图比例（scale），需要前序定位的类别注明依赖（depends_on），易混淆的图种附归属说明（note）。项目指定了分类规则时优先采用。校审沿用本轮分工定位问题，问题清单记录负责及受影响的类别。交付前整改和交付后修订按问题调用对应绘图 Agent，只涉及一个类别时可单独处理。

[建筑平面五类分工示例](PaperMirror-engineer-architecture/references/floor-plan-agents.md)用来说明按图种分派和局部修改机制。正式绘图按对应图种的已确认分类规则执行。

## 专业资料的接入

各专业 Skill 收录了制图标准、专业规范、图集入口和可追溯的公开工程实务。对应图种的规则记录绘制职责和复核方法。使用具体条款和图集节点时，按本项目确认适用版本、范围和引用位置。后续可按图种补充项目制图规定、已选节点和实测经验。四个专业 Skill 的 `references/standards/` 各自收录按专业整理的标准索引目录（MOC）与原创知识卡片（开源版不含受版权保护的标准全文），查条文要点先查本地索引与卡片，正式引用前核对官方正本并注明「标准号+条款号」；通用制图表达见 CAD 规范手册。

## 11 个独立 Skill

本系列的 Skill 统一使用 `PaperMirror-engineer-` 前缀，后缀按具体功能命名，可以使用一个或多个由短横线连接的英文词。目录名与 `SKILL.md` 的 `name` 保持一致。

| 工作阶段 | Skill | 英文标识 | 什么时候单独用 | 交付物与交接 |
| --- | --- | --- | --- | --- |
| 任务确认 | [任务确认](PaperMirror-engineer-intake/SKILL.md) | `PaperMirror-engineer-intake` | 手里有委托原话、作业要求或已有方案，想明确本次要做什么 | 任务确认单。记录范围、专业、图纸清单、交付要求和待确认事项，供资料与依据核对使用。 |
| 资料与依据核对 | [资料与依据核对](PaperMirror-engineer-preflight/SKILL.md) | `PaperMirror-engineer-preflight` | 已知道要出哪些图，需要确定哪些底图、方案或资料可以用 | 本次采用的资料及版本、制图依据和待补项，供专业绘图使用。 |
| 绘制图纸 | [建筑绘图](PaperMirror-engineer-architecture/SKILL.md) | `PaperMirror-engineer-architecture` | 按已明确的任务和资料绘制指定建筑图纸 | 建筑专业待校审图纸。 |
| 绘制图纸 | [土木绘图](PaperMirror-engineer-civil/SKILL.md) | `PaperMirror-engineer-civil` | 按已明确的任务和资料绘制指定土木图纸 | 土木专业待校审图纸。 |
| 绘制图纸 | [给排水绘图](PaperMirror-engineer-water/SKILL.md) | `PaperMirror-engineer-water` | 按已明确的任务和资料绘制指定给排水图纸 | 给排水专业待校审图纸。 |
| 绘制图纸 | [环境工程绘图](PaperMirror-engineer-environment/SKILL.md) | `PaperMirror-engineer-environment` | 按已明确的任务和资料绘制指定环境工程图纸 | 环境工程专业待校审图纸。 |
| 校审与整改 | [校审](PaperMirror-engineer-review/SKILL.md) | `PaperMirror-engineer-review` | 手里已有图纸，需要检查并定位问题 | 可定位、可复核的问题清单。经确认要修改的事项交给交付前整改。 |
| 校审与整改 | [交付前整改](PaperMirror-engineer-correction/SKILL.md) | `PaperMirror-engineer-correction` | 待交付图纸已有明确的校审意见或问题清单 | 按已确认的意见修改后的图纸，供后续复查或交付。 |
| 出图交付 | [出图交付](PaperMirror-engineer-delivery/SKILL.md) | `PaperMirror-engineer-delivery` | 要从 CAD 出图并整理交付，或手里已有成品，只需核对和整理 | 与本轮版本对应的交付文件包。首次交付和再次交付共用。 |
| 修订与定稿 | [交付后修订](PaperMirror-engineer-revision/SKILL.md) | `PaperMirror-engineer-revision` | 图纸已经交付，收到新的反馈，或用户想采用某个历史版本 | 按反馈修改并复核后的图纸，或直接调用用户选定的历史文件。需要再发图时交给出图交付。 |
| 支撑 | [CAD 连接与读写](PaperMirror-engineer-cad-tools/SKILL.md) | `PaperMirror-engineer-cad-tools` | 需要读取或打开 DWG、DXF、PDF、扫描件，在 CAD 中画图和改图，从 CAD 出 PDF 或核对成品 | 结构化的读图结果、CAD 中的图纸与句柄对照表、成品核对结果。供各阶段调用，不单独面向用户交付。 |

图纸一经用户认可，流程可在出图交付结束。发生反馈时才进入修订与定稿。用户要恢复旧版时，直接调用对应历史文件。修改后的复核属于交付后修订。

## 四个绘图 Skill 的专业方向

| 绘图 Skill | 专业方向 |
| --- | --- |
| 建筑绘图 | 建筑工程、建筑装饰、既有建筑 |
| 土木绘图 | 岩土工程、结构工程、市政工程、道路桥梁隧道工程、工业与民用建筑工程 |
| 给排水绘图 | 建筑给排水、市政管网、给水厂与污水厂 |
| 环境工程绘图 | 水污染治理、大气污染治理、固体废物处理、环境修复与防护 |

具体系统、工程对象和图种随项目登记。建筑绘图以工程图纸为交付范围。各方向的覆盖范围和跨专业查找见[四专业制图方向覆盖清单](四专业制图方向覆盖清单.md)。

- 绘制图纸按四个专业各设一个 Skill。一个专业里的具体方向作为内部模块，逐项定义并验收。
- 校审、交付前整改、交付后修订各保留一个入口，内部按四个专业组织。任务确认、资料与依据核对、出图交付是通用入口。
- CAD 读写与出图作为支撑 Skill 单独存放，其他 Skill 引用其工具，不在各自目录内复制。
- 设计一个专业方向时，用四个问题描述它。画什么工程对象？依据哪些资料或已定方案？交付哪些图、表或文件？用什么可观察的结果判断画对了？

## 制作与验收

制作按三步走：

1. 选取几条能覆盖不同输入的请求，写出你认可的交付结果。
2. 从结果倒推入口、最低输入、输出和交接字段。把具体规则填入相应的 `SKILL.md`。
3. 换一条请求试用，最好带一个缺项或容易误判的要求。对照期望结果，核对 Skill 有没有处理好这个差异。

[任务确认场景样例](PaperMirror-engineer-intake/references/request-scenarios.md)可用于第一步。第二步已完成：11 个 Skill 全部形成第一版，覆盖已确定的 15 个专业方向和 34 个图种。第三步使用[验收用例](eval/acceptance-cases.md)，换版后从其中抽用例重跑。

### 已完成的内容

- **六个通用 Skill**。任务确认、资料与依据核对、校审（含通用图面核对与跨专业问题记录）、交付前整改（原图保留、云线标识、图签修订栏、改后复核）、出图交付（出图脚本、交付清单、补件与部分交付、成套性与合规）、交付后修订（反馈冲突、历史版本调用）。
- **四个专业绘图 Skill**。15 个专业方向、34 个图种的 Agent 分工与图层默认值；各图种的绘制核对点和分图种校审清单见各自的 `references/`。
- **CAD 连接与读写（双通道）**。通道 A 通过 MCP 服务器 CAD-MCP 直连本机 CAD（Windows）：DWG 原生读写、按类别图层画线/文字/标注/填充、句柄对照与截图核对、出图 PDF 后用 pdf-extract 核对。通道 B 为 DXF 文件级读写（macOS/Linux 可用）：DWG⇄DXF 转换后用 `tools/` 的 inspect/draw/render 脚本读写渲染，对象 id 以 XDATA 随图保存，句柄与角色隔离机制不变，见[DXF 文件级读写链路](PaperMirror-engineer-cad-tools/references/macos-cad-io.md)。比例、线型、字高、图例和表达模式见[制图表达规范](PaperMirror-engineer-cad-tools/references/drawing-conventions.md)。
- **写作规范**。description 含口语触发词与相邻 Skill 指引，各 Skill 设「边界」小节，问题清单的 Agent 类别按三元组记录，派工单与回执有模板，核对单、问题清单和整改记录各有填好的样例。
- **知识补项**。建筑、土木、给排水的制图与设计标准入口，防火分区、屋顶平面和钻孔柱状图图种，跨专业重叠的查找规则。

### 待办

- CAD-MCP 的 COM 写入和 `-PLOT` 透传尚未在本系列实测，首次使用先拿一张图试跑；实际命令回答记录成本项目的出图命令模板。
- 完整项目的版式、复杂对象和正式出图仍需用实际项目图纸验收。首版 DXF 工具链曾用建筑平面、道路图、市政管网纵断面和水处理流程四个小样核对画法与核对规则，相关规则延续到两条通道；DXF 工具已于 2026-12 升级为正式跨平台通道（`PaperMirror-engineer-cad-tools/tools/`），并补齐 DWG⇄DXF 转换环节。

## CAD 连接与读写（双通道）

[CAD 连接与读写 Skill](PaperMirror-engineer-cad-tools/SKILL.md)通过 MCP 服务器 [CAD-MCP](https://github.com/daobataotie/CAD-MCP) 直连本机 CAD（AutoCAD、浩辰、中望），为各阶段提供可执行的读写入口。读图用 `open_drawing` 直接打开 DWG/DXF，`list_layers`、`list_entities`、`get_entity_properties` 和 `screenshot` 取得图层、文字、标注和图面；写图按类别在默认图层用 `draw_*`、`add_dimension`、`draw_hatch`、`insert_block` 写入，对象 id 与 CAD 句柄的对照表存入绘图记录；出图用 `send_command` 透传 `-PLOT`，再用 pdf-extract 核对成品页数、图幅和比例。Skill 安装的是流程和工具映射，运行依赖（CAD、Python、CAD-MCP、PyMuPDF）由用户按[安装与兼容性说明](PaperMirror-engineer-cad-tools/references/compatibility.md)的逐项清单自行下载安装并注册 MCP。资料类型的处理顺序、模型空间与布局空间的画图约定、环境准备和验证记录见[CAD 连接与读写链路](PaperMirror-engineer-cad-tools/references/cad-io.md)，派工单与句柄对照表见[绘图记录](PaperMirror-engineer-cad-tools/references/drawing-record.md)。无 Windows 或无法注册 MCP 时（如 macOS），按[DXF 文件级读写链路](PaperMirror-engineer-cad-tools/references/macos-cad-io.md)用 DWG⇄DXF 转换加 `tools/` 脚本完成同样的读、写、核对与出图，两条通道的派工、句柄和交付标准一致。

## 快速体验（最小示例）

想在 1 分钟内验证 DXF 绘图、校验与渲染链路，可直接运行 [examples/floor-plan-minimal](examples/floor-plan-minimal/README.md) 中的最小建筑平面图示例。
