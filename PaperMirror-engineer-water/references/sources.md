# 给排水制图依据与实务

## 正式依据与图集

| 资料 | 查什么 |
| --- | --- |
| [本地规范索引与知识卡片（references/standards/）](standards/) | 按主题目录收录给排水标准分类索引（MOC）与 12 篇原创知识卡片（不含受版权保护的标准全文）；[00-总览](standards/00-总览/)为入口。检索标准与核心条文要点先查 MOC 与知识卡片；正式引用具体条款前请通过官方渠道核对现行标准正本，并注明「标准号+条款号」。 |
| [本系列 CAD 工程制图规范手册（drawing-standards-manual.pdf）](../../PaperMirror-engineer-cad-tools/references/drawing-standards-manual.pdf) | 通用基础（第 2 章）与给排水专项（3.3 节）：建筑底图灰淡显、管道系统代号与线型、管径标注 DN/De/dn/D×δ/d、压力管中心标高与重力流管内底标高、坡度与流向注写、轴测系统图画法。章节索引见[drawing-standards-index.md](../../PaperMirror-engineer-cad-tools/references/drawing-standards-index.md)。 |
| [GB 55020-2021 建筑给水排水与节水通用规范公告](https://www.mohurd.gov.cn/gongkai/zc/wjk/art/2021/art_17339_762458.html) | 建筑给排水项目适用要求的入口。 |
| GB/T 50106-2010《建筑给水排水制图标准》 | 给排水图纸的图例、线型和编号表达。表达细则以规范手册对应章节为准；标准全文请通过官方渠道核对版本与项目适用性。 |
| GB 50015-2019《建筑给水排水设计标准》 | 建筑内部系统划分与管径、坡度等表达口径。具体参数由已确认水力计算提供。 |
| GB 50013-2018《室外给水设计标准》 · GB 50014-2021《室外排水设计标准》 | 市政管网和厂站的水力口径与术语。具体参数采用已确认的工程资料。 |
| [GB 55026-2022 城市给水工程项目规范公告](https://www.mohurd.gov.cn/gongkai/zc/wjk/art/2022/art_17339_765626.html) · [GB 55027-2022 城乡排水工程项目规范公告](https://www.mohurd.gov.cn/gongkai/zc/wjk/art/2024/art_17339_765619.html) | 市政给水、排水系统及给水厂、污水厂相关工程范围。 |
| [市政公用工程设计文件编制深度规定 2025 年版](https://www.hunan.gov.cn/zqt/zcsd/202508/33755681/files/9b2650b68d58432891c914754747b856.pdf) | 给水、排水工程图纸清单的分阶段表达。核对厂站、管网、节点、流程和高程中本轮要交的图。 |
| [09S304 卫生设备安装](https://www.chinabuilding.com.cn/book-1814.html-09S304) | 已选定卫生设备的安装图及节点。采用条件与产品接口按项目核对。 |
| [20S515 排水检查井，出版方试阅](https://ebook.chinabuilding.com.cn/zbooklib/bookpdf/probation?SiteID=1&bookID=136481) · [23S516 与 23S519，出版方目录](https://ebook.chinabuilding.com.cn/zbooklib/conciseCatalogueList?SiteID=1&sublibID=2147&currentSublibInnerCode=0029000100030005) | 已确定井型、管道基础与接口、小型排水构筑物的图集入口。 |
| [22S803 及厂站配套设备图集目录](https://www.chinabuilding.com.cn/shtml/bookslist-1-4.html) | 已选水池或设备的构造表达。图集适用条件、项目审批或指定要求均需核对。 |

## 公开经验中可复用的检查

- 公开的苏州市民用建筑设计院项目图纸要求，室外管线与单体出户或接管的定位、管径和标高互相核对。整理项目交接时，把接口编号、控制标高和来源图分别定位到室外及单体图。[太仓市项目公示中的给排水图](https://www.taicang.gov.cn/taicang/gsgg/202507/58e884167eaa47778468d4ec01b1f085/files/23d9488cdcce4b4ea60ceb225377376f.pdf)
- SWMM Network 的公开流水线按管段、节点、排口和数据字段检查网络结构。可借鉴唯一节点编号、显式连接、未识别接驳待核。实际管径、流量、标高和坡向沿用项目已定工程资料。[作者公开的管网 QA](https://github.com/Zhonghao1995/agentic-swmm-workflow/blob/main/skills/swmm-network/SKILL.md)
- 厂站不同图纸采用同一组构筑物或设备位号。工艺高程按来源注明水位、高程或接口类型，既可回查流程和表格，也能与总平面、构筑物图比对。[市政设计文件编制深度规定](https://www.hunan.gov.cn/zqt/zcsd/202508/33755681/files/9b2650b68d58432891c914754747b856.pdf)
