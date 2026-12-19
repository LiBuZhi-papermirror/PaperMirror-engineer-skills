<div align="center">

# PaperMirror-engineer-skills

**专业工程师级 AI 出图纸 Skill**

*以纸为镜，以规为尺 —— 把设计院的「多 Agent 分工、自研国标规范库、版本基线回档、校审分离、出图验真」完整工程化*

官方网站：[papermirror.top](http://papermirror.top) · 发起团队：**无纸镜（PaperMirror）**

</div>

![PaperMirror-engineer-skills Hero Banner](assets/hero-banner.jpg)

> **PaperMirror-engineer-skills** 是由 **无纸镜（PaperMirror）** 开源的**专业工程师级 AI 出图纸 Skill**，包含 **11 个可独立调用或串联运行的 Skill**，覆盖 **4 大工程专业、15 个细分方向、34 个常见图种**，面向工程专业学生、AI+CAD 接单者、中小微设计企业与工作室。

## 1. 关于无纸镜（PaperMirror）与社区交流

* **工作室与官网**：**无纸镜（PaperMirror）** 专注 AI × 工程制图与工业级设计工作流探索，致力于把真实设计院的制图标准、校审逻辑与跨专业协同转化为可复用的开源 AI 基础设施。访问官网了解更多：[papermirror.top](http://papermirror.top)

* **创始人与内容更新**：由创始人 **李不知** 发起并维护，持续分享 AI 工程制图实战拆解、Skill 架构设计与行业落地案例。

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>微信交流与企业定制</strong><br/>
      创始人微信：<code>WZJ052788</code><br/>
      添加请备注「制图」或「商务合作 / ai工程落地」<br/><br/>
      <img src="assets/wechat-qr.jpg" alt="无纸镜创始人微信二维码 WZJ052788" width="220" />
    </td>
    <td width="50%" valign="top">
      <strong>Skill 交流群</strong><br/>
      扫码加入 QQ 群，群号 <code>1138473369</code><br/><br/>
      <img src="assets/qq-group-qr.jpg" alt="PaperMirror Skill 交流群二维码 群号 1138473369" width="220" />
    </td>
  </tr>
</table>

## 2. 六阶段全链路工作流与核心亮点

![PaperMirror-engineer-skills 六阶段全链路工作流](assets/workflow-architecture.jpg)

市面上大多数「AI + CAD」尝试还停留在让模型吐坐标画线的演示阶段——缺资料就瞎编、改一处毁全图、没有版本管理更没有规范依据。**PaperMirror-engineer-skills** 直接把设计院的完整生产制度代码化，具备以下 **6 大核心亮点**：

### 亮点一：六阶段全链路完整工程工作流（可串行，亦可任意单点切入）

完整复刻真实设计院从接单到定稿的 **6 大工作阶段**：**任务确认（intake） → 资料与依据核对（preflight） → 四专业绘制图纸 → 只读校审（review）与交付前整改（correction） → 出图交付（delivery） → 交付后修订（revision）**。既支持从一句模糊需求一路跑通成套出图，也支持拿着已有图纸直接做校审、改图或出图打包，11 个 Skill 均内置自然口语触发词与清晰边界。

### 亮点二：多 Agent 独立分工绘图 + 图元级权限隔离

拒绝让单个 Agent 往一张图里乱画。34 个标准图种全部拆解为 **4\~5 类独立绘图 Agent**（例如建筑平面图拆为「轴网 / 墙柱 / 门窗组件 / 标注 / 杂项」），并在 `drawing-types.json` 中用 `depends_on` 显式约束先后依赖（如必须等墙柱 Agent 交回回执，标注 Agent 才能落笔）。底层通过 `ENGINEER` XDATA 为每个图元写入 `(对象 ID, 负责角色, 依据来源)`，配合「派工单 → 回执 → 句柄对照表」，**代码级禁止跨角色越权修改**，实现真正的外科手术式局部改图；即使经历 DWG⇄DXF 往返导致 CAD 句柄重排，也能通过对象 ID 自动重建映射。

### 亮点三：完整版本基线与「可回档改图」机制

彻底解决 AI 改图「越改越乱、找不回旧版」的痛点。系统严格区分「交付前内部整改（`correction`）」与「交付后甲方反馈修订（`revision`）」：

* **原稿永不覆盖**：每次改图强制保留原底稿、另存新版本，自动添加修订云线并更新图签修订栏。

* **冲突意见先仲裁**：当同一部位收到互相冲突的批注或反馈时，先列出冲突来源交由用户拍板，再执行修改。

* **支持单张/整套一键回档**：用户随时可以指定恢复某一历史交付版本（整套回退或单张图纸回退），并自动核对回退后与现版关联图纸的衔接关系。

### 亮点四：接入自研国标专业规范知识库（三层效力体系）

四个专业 Skill 各自深度接入无纸镜自研整理的**工程规范知识库骨架（`references/standards/`）**，涵盖建筑、土木、给排水、环境工程四大专业的 **MOC 分类标准索引与 36 份原创核心限值知识卡片**（如防火分区与疏散距离、混凝土保护层与最小配筋率、管网叠压供水、污水排放与声环境限值等），并配套《CAD 工程制图规范手册》与各图种专项校审清单。

* 明确执行 **`项目制图规定 > 制图规范手册 > drawing-types.json 默认值`** 三层效力优先级，资料缺失或规范冲突时绝不脑补，而是标记为「待核项」。

* 开源版出于版权合规剥离了标准原文，保留完整检索目录与知识卡片结构，**支持团队或个人按目录无缝挂载本地私有国标全文库**。

### 亮点五：双通道跨平台同协议 CAD 架构

底层支撑 Skill（`PaperMirror-engineer-cad-tools`）彻底打破 CAD 生态的 Windows 垄断：

* **通道 A（Windows 原生直连）**：通过开源 `CAD-MCP` 直连本机 AutoCAD、浩辰、中望 CAD，原生读写 DWG、标注、填充与图块。

* **通道 B（macOS / Linux 文件级读写）**：通过 DWG⇄DXF 转换 + 5 个轻量 Python 工具（公制写图、结构化体检、中文字体渲染、PDF 提取校验、批量打印脚本）跑通闭环。

* **双通道同协议**：无论走哪条通道，上层 10 个 Skill 的派工单、角色隔离、校审清单与出图验收标准完全一致。

### 亮点六：写读分离闭环 + 机器级出图验真 + 28+ 回归验收用例（Eval）

* `review` 严格只读不改图，输出带 `(专业, 图种 id, role id)` 三元组定位的问题清单；`delivery` 只出图不改图，出完 PDF 后调用 `pdf-extract.py` 反向核对页数、图幅与实测尺寸线比例，并执行「出图前八项必查自检」。

* 仓库自带 `eval/acceptance-cases.md`（覆盖 28+ 真实工程边界场景）与 `examples/floor-plan-minimal` 1 分钟最小可运行示例，具备软件工程级可测试性。

| 对比维度 | 常规 AI 画图脚本 | PaperMirror-engineer-skills | 
| ----- | ----- | ----- | 
| **工作流完整度** | 单步生成脚本，无前后衔接 | **6 阶段全链路闭环**，支持端到端或单点即插即用 | 
| **多 Agent 协同** | 单 Prompt 混画，互相覆盖图层 | **多 Agent 独立分工 + `depends_on` 依赖 + XDATA 权限隔离** | 
| **版本与改图** | 覆盖原图，改坏只能重画 | **可回档改图**：留底稿、画云线、冲突仲裁、支持历史版本回滚 | 
| **规范与依据** | 靠模型记忆瞎编尺寸与条款 | **接入自研国标专业规范知识库**（MOC + 知识卡片 + 三层效力） | 
| **跨平台能力** | 绑定 Windows COM 或玩具级 DXF | **双通道同协议**：Win 原生 CAD / Mac & Linux DXF 全链路打通 | 

## 3. 11 个独立 Skill 完整索引

| 工作阶段 | Skill 标识 | 核心定位与交接产物 | 
| ----- | ----- | ----- | 
| 任务确认 | `PaperMirror-engineer-intake` | 收敛模糊需求，输出**任务确认单**（范围、专业、图纸清单、交付要求与待确认项） | 
| 依据核对 | `PaperMirror-engineer-preflight` | 核对底图版本与资料冲突，输出**资料与依据核对单** | 
| 专业绘图 | `PaperMirror-engineer-architecture` | 建筑工程、建筑装饰、既有建筑（10 图种）待校审图纸 | 
| 专业绘图 | `PaperMirror-engineer-civil` | 岩土、结构、市政、道桥隧、工民建（9 图种）待校审图纸 | 
| 专业绘图 | `PaperMirror-engineer-water` | 建筑给排水、市政管网、给水厂与污水厂（7 图种）待校审图纸 | 
| 专业绘图 | `PaperMirror-engineer-environment` | 水/气/固废治理与环境修复防护（8 图种）待校审图纸 | 
| 校审 | `PaperMirror-engineer-review` | 只读检查不改图，输出带 `(专业, 图种, role)` 定位的**问题清单** | 
| 交付前整改 | `PaperMirror-engineer-correction` | 按已确认问题局部改图、加云线、留原稿并记录复核结果 | 
| 出图交付 | `PaperMirror-engineer-delivery` | 批量出图 PDF 并机器校验页数/图幅/比例，打包交付（不改图） | 
| 交付后修订 | `PaperMirror-engineer-revision` | 处理交付后反馈、仲裁冲突意见，或恢复指定历史版本 | 
| 底层支撑 | `PaperMirror-engineer-cad-tools` | 双通道跨平台 CAD 读写、XDATA 角色隔离、渲染与出图脚本层 | 

## 4. 真实出图案例展示

以下案例图均基于 **PaperMirror-engineer-skills** 工程制图链路产出，覆盖建筑总平、构造节点详图、建筑给排水成套平面、市政管网规划以及净水厂构筑物平剖面：

实际出图效果取决于模型能力，尽可能选择高性能模型。

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>建筑总平面与片区场地规划</strong><br/>
      <code>PaperMirror-engineer-architecture</code> · <code>site</code><br/><br/>
      <img src="assets/cases/case-01-site-masterplan.png" alt="建筑总平面与场地规划案例" width="100%" />
      <br/><em>大尺度片区总平面布置：用地红线、建筑轮廓、道路路网与景观绿化分层清晰，共用统一坐标系。</em>
    </td>
    <td width="50%" valign="top">
      <strong>构造与结构节点详图 1:20</strong><br/>
      <code>PaperMirror-engineer-architecture</code> / <code>civil</code> · <code>detail-schedule</code><br/><br/>
      <img src="assets/cases/case-02-construction-details.jpg" alt="构造与结构节点详图案例" width="100%" />
      <br/><em>1:20 墙身节点、雨棚节点与楼梯节点详图：保温/防水/结构构造层次引出标注完整，标高体系与剖切定位对齐。</em>
    </td>
  </tr>
</table>

### 多层建筑给排水与消防喷淋成套平面（`PaperMirror-engineer-water` · `building-plan`）

![建筑给排水成套平面图案例](assets/cases/case-03-building-mep-plans.jpg)

*地下室、首层、二层至标准层成套平面图：给水、排水与消防系统按色号与图层隔离，立管编号跨层保持一致。*

### 市政给排水管网规划与水力节点成套图（`PaperMirror-engineer-water` · `network-plan`）

![市政管网规划与节点图案例](assets/cases/case-04-municipal-network.jpg)

*涵盖管网拓扑、等高线叠加总平、节点水压/阀门标注及材料汇总表，按图种分工规则统一输出。*

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>净水厂 V 型滤池平面布置图</strong><br/>
      <code>PaperMirror-engineer-water</code> / <code>environment</code> · <code>plant-layout</code><br/><br/>
      <img src="assets/cases/case-05-v-filter-plan.jpg" alt="V型滤池平面布置图案例" width="100%" />
    </td>
    <td width="50%" valign="top">
      <strong>净水厂 V 型滤池 1-1 / 2-2 剖面图</strong><br/>
      <code>PaperMirror-engineer-water</code> / <code>environment</code> · <code>plant-layout</code><br/><br/>
      <img src="assets/cases/case-06-v-filter-sections.png" alt="V型滤池剖面图案例" width="100%" />
    </td>
  </tr>
  <tr>
    <td colspan="2">
      <em>40.1 m × 43.3 m 双组 8 座 V 型滤池总平面与纵横剖面图：完整表达反冲洗泵房、鼓风机房、DN500/DN600/DN1400 管廊、滤层高程与工艺说明。</em>
    </td>
  </tr>
</table>

## 5. 多 Agent 独立分工与四大专业 34 个标准图种

![多 Agent 独立分工绘图与四大专业 34 个标准图种](assets/multi-agent-disciplines.jpg)

每个专业 Skill 内置 `references/drawing-types.json`（含默认图层、线型、ACI 颜色、出图比例与前置依赖）、分图种校审清单，以及自研整理的 **MOC 标准索引与核心知识卡片**：

| 专业 Skill | 覆盖方向（共 15 个） | 图种数 | 代表图种 | 
| ----- | ----- | ----- | ----- | 
| `PaperMirror-engineer-architecture` | 建筑工程、建筑装饰、既有建筑 | 10 | 总平面、楼层平面、立剖面、节点与门窗表、装修、幕墙、现状拆改、历史建筑、屋顶平面、防火分区 | 
| `PaperMirror-engineer-civil` | 岩土、结构、市政、道桥隧、工民建 | 9 | 地质剖面、基坑支护、结构配筋、节点详图、市政构筑物、道路平纵横、桥涵隧道、土建详图、钻孔柱状图 | 
| `PaperMirror-engineer-environment` | 水污染、大气污染、固废、环境修复与防护 | 8 | 废水流程图/P&ID、治理站布置与高程、废气流程图与风管平剖、固废物流与布置、场地修复剖面、噪声防护 | 
| `PaperMirror-engineer-water` | 建筑给排水、市政管网、给水厂与污水厂 | 7 | 建筑给排水平面与系统图、泵房/卫生间详图、市政管网平面与纵断面、厂站工艺流程图与总平面高程 | 

## 6. 快速开始（直接复制这些口语提示词）

安装完成后，无需记忆复杂的 Skill 名称，直接把任务原话、底图或批注发给你的 AI Agent 即可自动路由到对应阶段：

| 你想做什么 | 直接这样说 | 自动触发的 Skill | 
| ----- | ----- | ----- | 
| 刚拿到甲方需求，理清范围 | 「帮我梳理一下这份方案，出个制图任务确认单，列出要画哪些图和缺什么资料。」 | `PaperMirror-engineer-intake` | 
| 手里有多版底图，核对依据 | 「这几版 DWG 和批注 PDF 里门洞尺寸不一致，帮我做个资料与依据核对。」 | `PaperMirror-engineer-preflight` | 
| 按确认方案画建筑/土木/水/环图 | 「按已确认的草图和参数，帮我画一层建筑平面图（或 V 型滤池平剖面）。」 | 对应四大专业绘图 Skill | 
| 拿到一张旧图，只查问题不改图 | 「帮我校审一下这张图纸，按图层、标高、编号和跨图一致性列出问题清单。」 | `PaperMirror-engineer-review` | 
| 按校审意见做交付前改图 | 「按这份校审问题清单把图纸改完，加修订云线并保留原底稿。」 | `PaperMirror-engineer-correction` | 
| 批量出 PDF 并核对成套交付包 | 「把这几张定稿图出成 PDF，核对页数、图幅和比例，整理成交付包。」 | `PaperMirror-engineer-delivery` | 
| 交付后甲方反悔或要回退旧版 | 「甲方发了新批注，帮我基于 v2 版本修订（或直接用回 v1 那一版）。」 | `PaperMirror-engineer-revision` | 

## 7. 安装与双通道配置

### 方式一：使用 `npx skills` 一键安装（推荐）

需 Node.js 18+：

```
# 查看仓库内全部 11 个可安装 Skill
npx skills add LiBuZhi-papermirror/PaperMirror-engineer-skills --list

# 安装全套 11 个 Skill（含底层 CAD 工具层）
npx skills add LiBuZhi-papermirror/PaperMirror-engineer-skills --skill '*' --yes --copy

# 按需安装单个专业 + 支撑工具层（示例：建筑绘图 + CAD 工具）
npx skills add LiBuZhi-papermirror/PaperMirror-engineer-skills \
  --skill PaperMirror-engineer-architecture \
  --skill PaperMirror-engineer-cad-tools --yes --copy
```

### 方式二：Claude Code / Codex 本地克隆接入

```
mkdir -p ~/ai-skills && cd ~/ai-skills
git clone https://github.com/LiBuZhi-papermirror/PaperMirror-engineer-skills.git
```

在 Claude Code 或 Codex 中将需要的 `PaperMirror-engineer-*/SKILL.md` 注册为技能目录或 Subagent，后续更新只需 `git pull`。

### 底层 CAD 运行环境配置（双通道二选一）

* **通道 A（Windows 原生直连 CAD）**：安装本机 CAD（AutoCAD / 浩辰 / 中望）并配置开源 [CAD-MCP](https://github.com/daobataotie/CAD-MCP)，详细清单见 `PaperMirror-engineer-cad-tools/references/compatibility.md`。

* **通道 B（macOS / Linux 文件级读写，零 CAD 依赖快速体验）**：

```
pip install ezdxf matplotlib pymupdf
```

安装后可在仓库根目录 **1 分钟跑通最小建筑平面图闭环**（生成公制 DXF → 体检元数据 → 渲染 PNG 复核）：

```
mkdir -p output
python3 PaperMirror-engineer-cad-tools/tools/draw-dxf.py \
  PaperMirror-engineer-architecture/references/drawing-types.json \
  examples/floor-plan-minimal/plan.json \
  output/floor-plan-v1.dxf
python3 PaperMirror-engineer-cad-tools/tools/inspect-dxf.py output/floor-plan-v1.dxf
python3 PaperMirror-engineer-cad-tools/tools/render-dxf.py \
  output/floor-plan-v1.dxf output/floor-plan-v1.png
```

## 8. 合规声明与开源协议

* **工程合规声明**：本仓库提供的所有 Skill、脚本与知识卡片仅用于辅助工程制图、方案表达与校审提效，**不构成正式工程设计文件，不替代注册工程师的专业判断与法定签署**。开源版 `references/standards/` 仅包含原创 MOC 索引与知识点卡片，不含受版权保护的国家/行业标准全文，正式引用前请通过官方渠道核对现行有效标准正本。

* **开源协议**：本项目采用 [MIT License](LICENSE) 开源，Copyright (c) 2026 PaperMirror (无纸镜)。欢迎提交 Issue、PR 或补充更多行业图种规则。

各 Skill 的目录说明、交接关系和验收方式见 [docs/skill-catalog.md](docs/skill-catalog.md)。