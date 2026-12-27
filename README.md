# Jacky的图解工坊

将 AI 工作流、技术架构、文章知识和商业数据做成可追溯的 SVG 图解。把集团的跨部门工作流程、工厂的作业指导书和岗位 SOP 做成可编辑的图解。用泳道图看谁负责、交给谁，用岗位操作卡看每步怎么做、做到什么标准，用异常判断图查退回和升级路径。

也支持教程步骤图与信息图、课程配图与板书、结构剖面与工作原理图。图上的关键步骤、数字和箭头可回查到原始资料。

**运行入口** [SKILL.md](SKILL.md)

**可视化使用指南** [在线浏览动态演示、企业套图、八种专题图解、多端案例、现场海报与画风对照](https://aifarmnote.com/jk-smart-diagram/) · [离线打开](demo/index.html)

直接打开 `demo/index.html` 即可浏览，无需启动服务。页面按需加载 WebP 预览和矢量海报，点击预览可查看原图或打开打印 PDF。

**作者** [Jacky Wu](references/author.md)

## 动态演示、软件操作与装配图

[在线体验三个案例](https://aifarmnote.com/jk-smart-diagram/#walkthrough) · [样张与输入](demo/动态演示/README.md) · [操作说明](references/walkthrough.md)

> 用 $jk-smart-diagram 把客服工单做成可以自己选择退回路径的演示，另交付一段给新人看的主线视频。保留每一步的条款依据。

在项目根目录用 Python 3.10+ 运行，打开生成的 play.html 即可离线演练。只导出交互流程和 SVG 时使用标准库。装好浏览器与视频依赖后加 `--media` 输出逐步 PNG、GIF 和无声 MP4。

```sh
python3 scripts/walkthrough.py demo/企业套图/current.json --output outputs/ticket-demo
```

## 企业套图、制度换版与原生编辑

[在线对照一线岗位卡](https://aifarmnote.com/jk-smart-diagram/#enterprise) · [演示资料](demo/企业套图/README.md) · [使用说明](references/enterprise.md) · [PPTX](demo/企业套图/kit.pptx) · [Draw.io](demo/企业套图/kit.drawio)

> 用 $jk-smart-diagram 对照两版 SOP，按品牌模板生成总览、泳道、岗位卡、异常判断、责任矩阵、培训问答、检查单和手机卡。列出变更条款和影响到的图，交付可编辑源稿。

CS-01 新版增加了关单时记录反馈渠道的要求。查看[换版清单](demo/企业套图/changes.md)，核对哪 4 张图需要改字。用 Python 3.10+ 在项目根目录试跑。默认输出 SVG、Draw.io 和核对清单，安装 python-pptx 1.0.2 后加 `--pptx` 可导出横版演示稿。

```sh
D=demo/企业套图
python3 scripts/enterprise.py "$D/current.json" --previous "$D/previous.json" --brand "$D/brand.json" --output outputs/cs11
```

## 从资料到专题图解

[在线切换桌面与手机样张](https://aifarmnote.com/jk-smart-diagram/#topics) · [本地案例与原表](demo/专题图解/README.md) · [输入格式与验收方法](references/topics.md)

| 资料 | 可以生成的图 |
| --- | --- |
| AI 助手工作说明、工具调用条件 | 并行分派、可选工具、汇合与人工审核的工作流 |
| 系统说明、请求记录 | 核心服务直接依赖图、参与方调用时序图 |
| 文章、教案、修订记录 | 知识树、时间轴 |
| 两列 CSV、Excel 或 Markdown 汇总表 | 转化漏斗、分类条形图、月度趋势图 |

> 用 $jk-smart-diagram 将这份 AI 助手设计文档画成工作流，区分必要和可选调用，标出谁复核答复。给我桌面版、手机版和逐项出处。

> 用 $jk-smart-diagram 把同批报名学员的阶段汇总表画成漏斗。分别计算每步和全程转化率，用原表检查数字和条宽。

使用 Python 3.10+ 可直接运行以下示例。Excel 另需 openpyxl。加 `--proof` 使用本机 Chrome 和 Playwright 检查并生成 PNG。

```sh
python3 scripts/diagram.py demo/专题图解/agent/spec.json --output outputs/agent
python3 scripts/diagram.py demo/专题图解/trend/spec.json --data demo/专题图解/trend/data.csv --output outputs/trend
```

## 同一份流程，手机、投影和打印分别排版

[切换九种输出规格与十二种 DG 风格](demo/index.html#multi) · [样例与检查记录](demo/多端图解/README.md) · [完整使用说明](references/diagram.md)

> 用 $jk-smart-diagram 根据附件客服 SOP 制作手机 9:16 速查图、16:9 投影版和 A4 讲义。采用 DG-01 极简商务，保留资料缺失时的返回步骤。核对来源和版面，交付 SVG、PNG、打印 PDF 和来源表。

提供原始资料，助手负责整理规格。有序流程按目标分别排版，手机纵排，投影横排，3:4 组图按步骤分页。还可选公众号长图、网页、2K、4K 和 A3。复杂泳道、课程概念和工程剖面继续用专项规则制图。直接试跑包内示例可用以下命令。

```sh
python3 scripts/diagram.py demo/多端图解/spec.json --output outputs/cs01
python3 scripts/diagram.py demo/多端图解/spec.json --check outputs/cs01
python3 scripts/check_diagram.py outputs/cs01/mobile-01.svg --width 390
```

前两条只需 Python 3.10+。第三条需要 Playwright 和本机 Chrome。第一条加 `--proof` 可在生成时实测并导出 PNG 与纸张 PDF，输出目录须为新目录。PNG、PDF 独立检查分别需 Pillow、PyMuPDF。业务结论、实际打印和扫码另验。

## 使用与交付

- **使用方式** 提供企业 SOP、作业指导书、岗位操作手册、教程、教案或技术材料，并说明受众、图的用途及目标尺寸。可指定 PB 画风、独立配色或其原始变体。工程剖面需已确认、可获准使用的几何基准。
- **交付物** 图像预览、可编辑源稿、逐元素来源和复核状态。按图种核对步骤、关系、数值、术语或几何。
- **资料** [教程](references/tutorial.md) · [企业 SOP](references/enterprise-sop.md) · [课程](references/lesson.md) · [工程](references/engineering.md) · [配色与画风](references/visual-styles.md)

## 可打印 PDF

教程、课程板书、工程示意图和现场 SOP 均支持[打印版交付](references/print.md)。纸型和方向由用户指定。未指定时看板优先 A3，讲义和手填单优先 A4。可直接这样提需求。

> 用 $jk-smart-diagram 把这份教程做成可打印 PDF，A4 横向，一步一页，按操作顺序合并。只交付 PDF。

已有最终 PNG 或 JPEG 时，可在项目根目录运行下列命令。生成的 PDF 每图一页，输出目录已由 Git 忽略。

```sh
python3 scripts/print_pdf.py --paper A4 --output outputs/checklist.pdf demo/出猪现场海报/03-交接核对.png
```

## 现场 SOP 宣传与打印

将同一份作业文件按张贴位置拆开。班前看板讲作业顺序，操作点提醒何时暂停和上报，交接台提供可手写的勾选单。支持 A3/A4 打印 PDF、可编辑 SVG、高清 PNG 和逐项来源。详见[现场打印规则](references/enterprise-sop.md#现场宣传与打印)。

**猪场出猪 Demo**　[图文使用指南](demo/index.html#posters) · [A3 三页打印稿](demo/出猪现场海报/出猪现场海报-A3.pdf) · [A4 三页打印稿](demo/出猪现场海报/出猪现场海报-A4.pdf) · [单页文件、源稿与复用指令](demo/出猪现场海报/README.md)

三张样稿分别采用 PB-38 等距流程图解、PB-17 小豆人涂鸦和 PB-15 极简线稿。可直接试印，实际张贴前请用本场有效制度核对内容，补齐联系人并完成审批。

## 给已有图稿加 Logo 或照片

指定底图和已授权素材，直接描述放在哪里、放多大、是否允许裁切。Skill 会检查文件、计算位置并在本地合成。可在[静态指南](demo/index.html#assets)中试选方位和尺寸，复制指令后与实际文件一起发给 Skill。

> 用 $jk-smart-diagram 给附件海报加上 logo.png，放右上角，宽占画布 15%，距右边和上边各 3%。把现场照 photo.jpg 放在左下角，铺满 480 × 320 像素，裁切时保留左侧主体。不要挡住步骤，交付 PNG。

## 模型、素材和依赖

基础制图可以独立运行，**没有必装的其他 Skill**。需要插画时默认使用宿主内置工具，也可以按[模型配置示例](config.example.json)接入外部服务。公司 Logo、二维码及其他定制内容必须由客户指定文件，使用 Python 在本地合成。详见[素材清单示例](assets.example.json)和[配置、命令与验收](references/image-workflow.md)。

| 工具或 Skill | 使用范围 |
| --- | --- |
| Python + Pillow | 外接生图和本地图片合成脚本需要。纯 SVG 手工制图无需安装 |
| [位图转打印 PDF](scripts/print_pdf.py) | 此脚本另需 ReportLab。直接使用现有 PDF 或由矢量编辑器导出时无需安装 |
| `imagegen` | 可选，宿主提供时用于无品牌插画底图 |
| `jk-illustration-styles` | 已收录所用[画风和配色](references/visual-styles.md)，仅扩展其他风格时按需使用 |
| `baoyu-diagram`、`baoyu-infographic` | 可选的 SVG 制图和信息图布局参考，流程不会自动调用 |

## 验证和演示

下载完整项目后，用浏览器打开 `demo/index.html` 即可离线浏览。切换案例可查看图稿、复制示例指令、打开原始资料和来源索引。页面本身不调用模型。

[三种企业 SOP 图解](demo/企业SOP样例/README.md) · [三类首轮样例和测试报告](demo/首轮样例/README.md) · [三版画风 Demo](demo/画风对照/README.md)

三个图解模式已完成首轮实际样例。另有同一自助还书步骤的三版画风对照。工程样例通过内部一致性检查，专业审签待完成。

## 独立维护

技能 ID 为 `jk-smart-diagram`。分发时保留入口、references、scripts 和两个 JSON 示例。维护记录、知识库、本地配置和客户作业仅留在本地。
