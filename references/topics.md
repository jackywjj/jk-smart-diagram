# 专题图解使用说明

## 从一份原始资料开始

用户提供可使用的原文或表格，说明读者、用途和目标尺寸。助手负责选图、提取事实、填写规格并交付图稿。选择专题后，以本页的输入和验收规则为准。保留资料版次、条款、缺项及复核状态。图上的文字、节点、箭头和数值应可编辑。

| 想回答的问题 | kind | 需要的资料 |
| --- | --- | --- |
| AI 把任务分给谁，谁批准结果 | agent | 调度说明、工具调用条件、汇总规则及人工复核要求 |
| 一个服务直接依赖哪些系统 | architecture | 系统说明、接口定义或获准的代码片段 |
| 一次操作怎样请求和返回 | sequence | 一条完整调用路径上的参与方和有序消息 |
| 文章中有哪些并列知识点 | tree | 原文、章节及适用范围 |
| 各个里程碑发生在什么时候 | timeline | 事件、确切日期及成果 |
| 同一批人在哪里流失 | funnel | 依业务顺序排列、逐级去重的阶段人数 |
| 哪个分类的值最高 | bar | 同口径、同单位的分类汇总 |
| 末月比上月变化多少 | trend | 连续自然月的月度汇总 |

## 可直接复制的指令

> 用 $jk-smart-diagram 阅读附件里的 SKILL.md 和获准查看的脚本。区分真实调用、条件调用和人工判断，给新同事一张桌面版和一张手机图。没有调用证据的内容列为待确认。

只读检查入口和具体调用点。不要运行被分析的 Skill、向接口发请求或读取密钥。说明中列出的工具可能只供选择。每条实际调用注明文件、函数或段落；缺乏运行记录时写清是静态分析。确有并行分派、结果汇合及人工复核才用 agent 模板。只有依赖关系时用 architecture，有先后和回执时用 sequence。禁止为了填满模板编造审核人或调用顺序。

> 用 $jk-smart-diagram 给研发团队画预约服务的直接依赖图，再选一个成功请求画时序图。区分读写、外部通知和返回值。

架构图的箭头由调用方指向被调用方，标注动作和边界。时序图从上到下排列，返回箭头按真实方向填写。重试、失败、授权拒绝等按原始材料分图说明。多层拓扑、并行竞态或多入口时按子系统拆分，或直接绘制有来源编号的专用 SVG。

> 用 $jk-smart-diagram 把文章的中心观点和三组论据整理成知识树。另用附件中的历次修订日期画时间轴，保留每项的出处。

树的连线只表达归类。日期按公历升序，同日合并，等距节点不表示持续时长。不要把时间先后写成因果，或给缺日期的事件填推测值。

> 用 $jk-smart-diagram 把这份课程序列汇总表画成漏斗。说明同一批次、各步分母和全程转化率。输出手机与桌面版，附原表行号和验算过程。

开始前核对统计窗、单位、去重范围和缺失值。跨口径数据要分图。未提供原表时先索取，不能凭图形反推精确数值。实际使用中只读取指定的脱敏汇总，不把客户明细放进公开图稿。

## 规格与命令

沿用[统一规格](diagram.md)的 schema 1、title、audience、document、version、review、styleId、sources 与 targets。新增 `kind` 和 `subtitle`。专题图用 `styleId` 对应的 DG 默认配色，可用 `paletteId` 覆盖。图形结构由 kind 决定。专题目标为 `web`（1440 宽）和 `mobile`（840 宽，按 390 px 检查），均随内容增高。标题建议 15 字以内，副标题 23 字以内，手机上也要写清限定条件。需要纸质文件时按[打印规则](print.md)单独导出。

[在线案例](https://aifarmnote.com/jk-smart-diagram/#topics)可下载每个图种的规格、原始依据和 CSV。将所选规格保存为 inputs/spec.json。下列前两条是不同任务，选择其一并使用新目录。

```sh
python3 scripts/diagram.py inputs/spec.json --output outputs/relations --proof
python3 scripts/diagram.py inputs/spec.json --data inputs/data.csv --output outputs/report --proof
python3 scripts/diagram.py inputs/spec.json --data inputs/data.csv --check outputs/report
```

Python 3.10+，基础 SVG 与来源索引使用标准库。省略 `--proof` 时不生成 PNG。加上该选项需要 Playwright 和本机 Chrome，会在本地渲染并检查文字、字号及连线。桌面文件为 web-01.svg，手机文件为 mobile-01.svg。专题 `--check` 对照原表和规格逐文件重算 SVG 与 sources.md，手调过的几何也会报告差异。避免只改箭头、柱长或数字造成矛盾。只需检查编辑后的版面时用 `scripts/check_diagram.py`。

### 关系图的字段

每个元素的 `source` 是来源表中的一个 ID，值对应原文的文件和位置。不要沿用主线流程的 steps。以下模板只适合表中列出的关系。

- agent、architecture、tree 指定 `root`（name、source）以及 2–4 项 `branches`（name、role、detail、source）。role 写调用动作或分类问题，detail 写结果或说明。name 和 role 各不超过 7 字，detail 建议不超过 16 字。调用分支的 `optional: true` 表示可选，写明条件，知识树不使用。agent 另需 `merge` 与 `human`，各含 detail（最多 15 字）和 source，分别说明汇合规则、复核及未通过时的动作。
- sequence 用 2–4 个 `actors`（name、source），按顺序给出 1–12 条 `messages`（from、to、type、label、source）。端点用已声明的名称，type 选 call、reply、optional。实线为调用，虚线配文字区分返回或可选。不要省去消息涉及的参与方。
- timeline 给出 2–12 项 `events`（date、name、detail、source），date 使用 YYYY-MM-DD，日期严格递增。

### 商业数据的字段

每份图只接收一张独立的两列汇总表。规格另填 `unit`、`columns`（原表列名按顺序填写）和 `source`（口径与表格依据 ID）。副标题写明统计范围。如下示例和 CSV 配套，可直接试算。

```json
{
  "schema": 1, "kind": "funnel", "title": "课程报名转化",
  "subtitle": "秋季班 · 同批学员逐级去重", "audience": "课程运营",
  "document": "BIZ-01", "version": "1.0", "review": "合成示例 · 待复核",
  "styleId": "DG-01", "targets": ["web", "mobile"],
  "sources": {"S1": "data.csv 第 2–4 行，同批报名学员中的到课与结课人数"},
  "unit": "人", "source": "S1", "columns": ["阶段", "人数"]
}
```

```csv
阶段,人数
报名,100
到课,80
结课,60
```

- 表格通过 `--data` 显式传入。支持 UTF-8 CSV、单个 Markdown 竖线表格（.md）和 Excel 工作簿（.xlsx，需 openpyxl，规格另填 `sheet` 指定工作表）。Excel 使用已核对的值，月份以文本保存。不要传入公式、错误单元格、合并单元格或汇总行。
- 最多 5 MB，XLSX 解压内容最多 25 MB。标签不重复，最多 7 字。数值非负，至多 9 位整数、2 位小数，不加千分位符或单位。缺失值、全零表和混用单位须先处理。零基数显示「无基数」。百分比按十进制四舍五入到一位。表格 SHA-256 和行号写入来源索引。
- 漏斗使用 2–12 行非递增整数。上例到课率为 80 ÷ 100，结课相对到课为 60 ÷ 80，全程为 60 ÷ 100。条宽表示人数，起点为全宽。程序只能检查数量，是否真是同一批人需要业务核实。
- 分类对比为 2–12 行，保留原始排序。条形从零开始，长度除以最大条长等于原值除以最大值。
- 趋势图为 2–6 个连续月份，首列 YYYY-MM。末月环比为（末月值 − 上月值）÷ 上月值。按零基线绘制，不为缺失月份补零。更长序列可按连续区间拆图，每张单独标明期间与量级。

## 交付前走查

逐项检查箭头、条件、节点来源和原始数字。试走可选工具未启用和人工退回两种情况。检查数据单位、比率分母、日期和坐标刻度。实测不能替代原始资料核对或专业审批。保留未核实项，公开之前检查身份信息、内网地址与文件元数据。
