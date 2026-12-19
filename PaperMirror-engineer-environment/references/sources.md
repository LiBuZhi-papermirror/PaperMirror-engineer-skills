# 环境工程制图依据与实务

## 正式依据与选用图集

| 资料 | 查什么 |
| --- | --- |
| [本地规范索引与知识卡片（references/standards/）](standards/) | 收录环境工程专业标准索引 [MOC-环境工程专业](standards/MOC-环境工程专业.md) 与 3 张原创限值知识卡片（不含受版权保护的标准全文）。检索标准与核心限值先查 MOC 与知识卡片；正式引用具体条款前请通过官方渠道核对现行标准正本，并注明「标准号+条款号」。 |
| [本系列 CAD 工程制图规范手册（drawing-standards-manual.pdf）](../../PaperMirror-engineer-cad-tools/references/drawing-standards-manual.pdf) | 通用基础（第 2 章）与环境工程专项（3.4 节）：PFD/P&ID 线宽层级、设备位号与管道编号规则、仪表圆圈与检测控制代号、水力高程图表达、风管截面与采样段标注、防水套管提资。章节索引见[drawing-standards-index.md](../../PaperMirror-engineer-cad-tools/references/drawing-standards-index.md)。 |
| [生态环境部 HJ 2050-2015 环境工程设计文件编制指南](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/other/hjbhgc/201512/t20151224_320144.htm) | 水、气、固体废物、物理污染防治与修复工程的阶段、图件和编制深度。 |
| [HJ 2015-2012 水污染治理](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/other/hjbhgc/201203/t20120330_225540.htm) · [HJ 2000-2010 大气污染治理](https://www.mee.gov.cn/gkml/hbb/bgg/201012/t20101224_199107.htm) | 对应工程的通用依据入口。针对具体工艺核对生态环境部目录中适用的专项规范。 |
| [HJ 2035-2013 固体废物处理处置](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/gthw/qtxgbz/201309/t20130930_261141.shtml) · [HJ 2034-2013 噪声与振动](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/other/hjbhgc/201309/t20130930_261140.shtml) · [HJ 25.4-2019 建设用地土壤修复](https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/trhj/201912/t20191224_749895.shtml) | 对照各方向项目采用的方案、流程、设施、修复分区或措施。 |
| [16S708 餐饮废水隔油设备与 22CS04-2 一体化污水设备等目录](https://www.chinabuilding.com.cn/shtml/bookslist-1-4.html) | 适用设备或配套构造的标准或参考图集入口。先确认采用的工艺、设备、适用条件，再引用具体编号与页次。 |
| [生态环境部 生活垃圾焚烧典型工艺流程图示](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202109/W020210901593953682274.pdf) | 图示展示工段、残余流股和排放等表达方式。引用时说明案例文件的性质，项目按已定工艺绘制。 |

## 公开经验中可复用的检查

- 公开污水处理站改造资料可以对照工艺流程和场地布置。实际绘图先用设备编号及进出接口对应两套图，再检查连接、旁通、回流和外部接口。图上的位置和工艺连接分别回查对应来源。[广州公开的污水站改造项目资料](https://sthjj.gz.gov.cn/attachment/7/7396/7396144/9123962.pdf)
- 公开 P&ID 提取项目把设备、流股和仪表分别记录，并避免合并同一图纸的不同修订。核对旧图时沿位号追线，遇到不清楚的连通处、跨页接口或模糊编号，注明来源并留待核实。[作者公开的 P&ID 解析流程](https://github.com/cutacoto/pid-to-knowledge-graph/blob/main/skills/pid-to-kg/SKILL.md)
- Equinor 的公开图面审查流程检查位号、箭头、接续与遮挡，并要求检查最终纸面。可用作流程图可读性与字段完整性的工作方法。工艺有效性、处理能力及达标判断由项目工程依据和审查覆盖。[Equinor NeqSim 流程图审查](https://github.com/equinor/neqsim/blob/master/.github/skills/neqsim-pfd-layout-review/SKILL.md)
