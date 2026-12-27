# 企业套图与制度换版

适用于有明确主线的短流程。先按[企业 SOP](enterprise-sop.md)核对岗位、原文和例外，再将同一份材料拆成总览、泳道、岗位卡、异常判断、责任矩阵、培训问答、执行检查单和手机速查卡。无例外时省略判断页。矩阵只表示执行岗和从出口推导的跨岗接收方，同岗继续办理不另标接收。审批、会签和时限必须有明确依据。

## 直接提需求

> 用 $jk-smart-diagram 核对两版客服工单制度，保留原有步骤编号，按附件的品牌色、字体和页脚生成企业套图。请列出变更条款、影响到的图和待复核的元素，交付可编辑的 PPTX、Draw.io、手机卡和来源索引。先不发布。

需要现行制度、适用岗位、文件编号、版号、审核状态和获准使用的品牌资料。换版另附上一版。只有一版时可以首制，不推断差异。没有审批证据就在 review 中写“待业务复核”。图片标志只接受明确指定且有权使用的本地静态 PNG，不自动查找或下载。

## 整理输入

脚本读取助手依据原文整理并核准的 JSON。原始 Word、PDF 或扫描件先提取条款，模糊字句和冲突规则交给负责人确认。参见[流程规格](diagram.md)和[在线案例](https://aifarmnote.com/jk-smart-diagram/#enterprise)。

- 使用 schema 1。保留 title、document、version、review、audience 和 styleId，targets 填 slide、mobile。套图有固定的横竖布局，颜色以品牌配置为准。其他单一尺寸或 DG 风格用 diagram.py。
- sources 的键作为跨版稳定的条款 ID，值填写条号及可比对的原文。只有标题时无法发现正文变更。steps 按主线排序，每步写 id、owner、title、body、source、routes。首个出口通向下一步，其余出口逐一标明条件、落点、来源。末步 routes 留空数组。
- 同一动作沿用 id，标题、文案、岗位或去向变动时更新对应字段。条款变化后同步核对步骤和出口。脚本根据结构和文字比对，不判定语义等价，也不会替你改写遗漏的步骤。
- 每组 2–6 步、最多 4 个岗位。岗位按首次出现顺序编号，同岗每页至多 2 步。每个额外出口与主线出口并排对照。超长流程按交接点分组，另记分组间的承接关系。若提示某个元素文案过长，请保留条件、数值和去向，精简或拆分后重跑，勿省掉异常规则。

品牌 JSON 示例如下。使用深色六位色值，白底文字或白字对比度至少 4.5。字体填接收端已安装且有使用权的单个字体名。文件不内嵌字体。页眉预留 Logo 区，默认留白。

```json
{"name":"云舟服务中心","color":"#075E64","font":"Noto Sans CJK SC","footer":"客服培训用稿"}
```

## 在技能根目录运行

需要 Python 3.10+。仓库示例目录为 demo/企业套图，WorkBuddy 解压后把第一行改成 `D=examples`。在允许本地执行脚本的终端运行。输出必须是新目录，真实制度和输出放在获准的私有位置。

```sh
D=demo/企业套图
python3 scripts/enterprise.py "$D/current.json" --previous "$D/previous.json" --brand "$D/brand.json" --output outputs/cs11
python3 scripts/enterprise.py "$D/current.json" --previous "$D/previous.json" --brand "$D/brand.json" --check outputs/cs11
```

默认只用标准库，生成逐页 SVG、kit.drawio、sources.md 和换版时的 changes.md。首制省略 --previous。换培训模板时将 brand.json 改为 academy.json，另选输出目录。可按需加下列参数。

| 参数 | 依赖和结果 |
| --- | --- |
| `--pptx` | 在所用 Python 环境安装 `python3 -m pip install python-pptx==1.0.2`。额外生成 kit.pptx，所有横版页均为原生形状、文字和连接线。PowerPoint 共用横版画布，竖版手机卡单独交付。 |
| `--logo 路径.png` | 需 Pillow。读取不超过 1600 万像素的静态 PNG，等比缩放并去除原文件元数据，图像嵌入各格式。授权范围要覆盖分发。 |
| `--proof` | 需 Playwright 和本机 Chrome。离线测量 SVG 的文字、字号和连线，导出逐页 PNG。只验证浏览器渲染。 |
| `--check 目录` | 用与生成时相同的输入、参数和运行环境逐字节核对本次应生成的文件。手工编辑、PNG 压缩或渲染环境变化均可能触发差异。保留编辑稿，在新目录重新生成后比较。 |

## 复核和编辑

1. 打开 changes.md，按条款查看新旧文本、步骤和出口，再核对各页变化元素。引用条款变化而图中文字不变时仍需复核。页眉版号和审核栏单独核对。两版使用本次同一品牌重排，比较不含曾经手动拖动的元素或旧品牌样式。
2. 按 sources.md 的页名和元素 ID 查原文。SVG 对应组 ID，Draw.io 对应单元 ID，PPTX 对应选择窗格中的形状名称。总览和泳道只画主路径，异常页另列分支。逐一检查分支落点和实际接收岗。
3. 用桌面版 diagrams.net 打开 kit.drawio，或在 PowerPoint 打开 kit.pptx。双击节点改字、拖动主线节点检查箭头跟随。手动改动不会回写 JSON。长期维护应将核准事实更新到规格，再导出所有页面。接收端缺少字体时检查换行与遮挡。
4. 业务负责人复核后再发放。保留两版原始资料、规格和审核记录。需要回退时取回已批准的上版整套文件，避免混用新旧卡片。
