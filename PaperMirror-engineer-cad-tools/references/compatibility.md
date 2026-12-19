# 安装与兼容性说明

Skill 安装的是指令和配套文件。运行依赖（Python、CAD 软件、MCP 服务器、PDF 工具）需按本说明单独配置；安装 Skill 成功不代表这些外部能力已配置完成。全部依赖均为公开官方资源，由用户自行下载安装，本 Skill 不代装环境。

制图流程（任务确认、资料核对、校审、整改、交付、修订）与宿主无关。与宿主相关的只有两件事：Skill 文件装在哪里、MCP 服务器注册在哪里。

## 逐项安装清单

| # | 项目 | 来源 | 用途 |
| --- | --- | --- | --- |
| 1 | CAD 软件 | 各厂商官方渠道 | 通道 A 用：AutoCAD 完整版 2013+（2021 实测）、浩辰、中望。**LT / Web 版无 COM 接口，不支持**；macOS 无 COM，走通道 B |
| 2 | Python 3.10+ | [python.org](https://www.python.org/downloads/) | 运行工具与 MCP 服务器 |
| 3 | CAD-MCP 服务器 | [github.com/daobataotie/CAD-MCP](https://github.com/daobataotie/CAD-MCP)（Download ZIP 或 git clone），解压到任意目录如 `~/cad-mcp` | 通道 A：MCP 直连 CAD，35 个工具；解压后确认有 `src/server.py` |
| 4 | CAD-MCP 依赖 | `pip install pywin32 "mcp>=1.12,<2" pydantic Pillow`（国内可加 `-i https://mirrors.aliyun.com/pypi/simple/`） | 服务器运行 |
| 5 | PyMuPDF | `pip install PyMuPDF` | 本 Skill `tools/pdf-extract.py` 读 PDF |
| 6 | ezdxf + matplotlib | `pip install ezdxf matplotlib`（或 `pip install -r tools/requirements.txt`） | 通道 B：DXF 读、写、渲染 |
| 7 | DWG⇄DXF 转换 | [ODA File Converter](https://www.opendesign.com/guestfiles)（免费，首选）或 `brew install libredwg`（开源备选） | 通道 B：macOS/Linux 上 DWG 转 DXF、DXF 转回 DWG |
| 8 | 本 Skill 系列 | 本仓库或本目录 | 各 `PaperMirror-engineer-*` 目录复制到宿主 skills 目录 |
| 9 | MCP 注册（仅通道 A） | 见下表 | 服务名 `CAD`，`command` 填装好第 4 项依赖的 Python 绝对路径 |

安装后打开 CAD，在客户端让 AI `new_drawing` 并画一条线测试连接。

## 宿主配置

| 宿主 | Skill 目录 | MCP 注册 |
| --- | --- | --- |
| WorkBuddy | `~/.workbuddy/skills/` | `~/.workbuddy/mcp.json`，在连接器管理页信任启用 |
| Claude Code | `~/.claude/skills/` | `claude mcp add --scope user CAD -- <python> <server.py>` |
| Claude Desktop | `~/.claude/skills/`（按其文档） | `%APPDATA%\Claude\claude_desktop_config.json` |
| Codex | 按 Codex 的 Skill/AGENTS.md 机制 | `~/.codex/config.toml` |
| 通用（多宿主安装器） | — | 仓库托管到 GitHub 后可用 `npx skills add <user>/<repo> --skill PaperMirror-engineer-cad-tools`（将 `<user>/<repo>` 替换为你的 GitHub 仓库路径） |

JSON 类配置（WorkBuddy、Claude Desktop），合并进已有文件：

```json
{
  "mcpServers": {
    "CAD": {
      "command": "C:\\path\\to\\python.exe",
      "args": ["C:\\path\\to\\cad-mcp\\src\\server.py"]
    }
  }
}
```

Codex 的 TOML 配置：

```toml
[mcp_servers.CAD]
command = 'C:/path/to/python.exe'
args = ['C:/path/to/cad-mcp/src/server.py']
```

复制 Skill 时保留完整目录结构（`SKILL.md`、`references/`、`tools/`），不要只复制 SKILL.md；目录名与 frontmatter 的 `name` 保持一致。

## CAD 版本支持矩阵

CAD-MCP 通过 Windows COM 连接正在运行的 CAD，支持范围由 COM 决定：

| 软件 | 支持 | 说明 |
| --- | --- | --- |
| AutoCAD 完整版 2013–2026 | 支持 | 本系列在 2021 实测；ProgID 自动探测，连接失败时在 `CAD-MCP/src/config.json` 手工填写 `cad.progid` |
| AutoCAD 更早版本（2004+） | 理论可用 | COM 接口长期稳定，未逐一实测，用前先跑一张测试图 |
| **AutoCAD LT / Web 版** | **不支持** | 无 COM 自动化接口 |
| 浩辰 CAD（GstarCAD） | 支持 | `CAD-MCP/src/config.json` 的 `cad.type` 设为 `GstarCAD` 或 `GCAD` |
| 中望 CAD（ZWCAD） | 支持 | `cad.type` 设为 `ZWCAD` |

## macOS 与无 COM 环境（通道 B）

COM 仅 Windows 可用，但不装 Windows 也能完成制图链路——走 [DXF 文件级读写链路](macos-cad-io.md)：

| 环节 | 能力 | 说明 |
| --- | --- | --- |
| 读图、构件表 | 完整 | `tools/inspect-dxf.py`，DWG 先转 DXF |
| 写图、按角色修订 | 完整 | `tools/draw-dxf.py`，对象 id 以 XDATA 随图保存 |
| 图面核对 | 完整 | `tools/render-dxf.py` 渲染 PNG/PDF |
| 出图 | 校核级 PDF 完整；正式报审 PDF 建议在 CAD 内出 | CTB 线宽映射为近似 |
| 真实标注/动态块/关联填充 | 受限 | `draw-dxf.py` 当前支持 `line`/`polyline`/`circle`/`arc`/`text`/`dimension` 6 类基础实体（暂不直接写入 HATCH 与 INSERT 图块）；读取/渲染已有 DXF 中的填充与图块正常，往返转换交付前需抽查 |

本机装有 Mac 版 AutoCAD、BricsCAD、中望或浩辰时，可作为人工核对与正式出图的辅助终端（另存 DXF、SCRIPT 命令跑脚本、按布局页面设置打印），但无 COM，不能被 CAD-MCP 驱动。

## 排查顺序

1. 确认 CAD 已打开且是完整版（非 LT）。
2. 确认 `python -c "import win32com, mcp, pydantic, PIL"` 在配置文件所填的 Python 里能通过。
3. 确认 `CAD-MCP/src/config.json` 的 `cad.type` 与所装软件一致；连接失败时填写完整 ProgID（注册表 `SOFTWARE\Classes\AutoCAD.Application` 的 `CurVer`）。
4. 出图 `-PLOT` 的提示顺序随版本变化，先用一张图试跑并记录回答。

## 各 Skill 的运行依赖

| Skill | 依赖 |
| --- | --- |
| 其余 10 个 `PaperMirror-engineer-*` | 流程与规则装完即用。四个专业绘图 Skill 的 `references/standards/` 另含原创标准索引（MOC）与知识卡片（开源版不含标准全文），随目录整体复制即可用；不需要时整目录剔除，不影响流程运行 |
| `PaperMirror-engineer-cad-tools` | PDF 读取需 PyMuPDF；通道 B 需 ezdxf、matplotlib 与 DWG⇄DXF 转换器；通道 A 的 CAD 连接依赖第 1–4 项 |

## 环境要求与已知边界

- 通道 A 全功能需 Windows 10/11（COM 仅 Windows 可用）；macOS、Linux 及无 CAD-MCP 的 Windows 走通道 B（DXF 文件级），读图、写图、渲染可用，真实关联对象与 CTB 出图受限，见上表。PDF 核对工具与全部流程文档与平台无关。
- CAD-MCP 的 COM 写入与 `-PLOT` 透传尚未在本系列实测，首次使用先拿一张图试跑。
- 本 Skill 不代装任何环境。
