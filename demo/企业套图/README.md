# CS-01 · 客服工单换版

[切换样张](../index.html#enterprise) · [使用指南](../../references/enterprise.md) · [V1.0 合成制度](../企业SOP样例/01-客服工单/sop.md) · [旧版规格](previous.json) · [新版规格](current.json)

V1.1 只改第 4 条。关单前，除反馈时间外，还要在原工单留下反馈渠道。两版原文都在规格的 sources 字段内。岗位、主线、退回条件和步骤 ID 保持不变。案例组织和制度均为虚构。

| 复核结果 | 打开对应图稿 |
| --- | --- |
| 4 张需要改字 | [一线岗位卡](role-1-1.svg)、[培训下篇](training-2.svg)、[执行检查单](checklist.svg)、[手机速查](mobile-1.svg) |
| 3 张正文不变，需复核引用 | [总览](overview.svg)、[跨岗泳道](lanes.svg)、[责任矩阵](matrix.svg) |
| 3 张正文和布局沿用 | [二线岗位卡](role-2-1.svg)、[异常判断](branch-1.svg)、[培训上篇](training-1.svg) |

对照[旧岗位卡](old.svg)、[新版岗位卡](role-1-1.svg)和[培训模板](academy.svg)。[服务中心配置](brand.json)与[学院配置](academy.json)只改变外观和署名。两张对照图不放入新版套图，避免发错版。

在仓库根目录用安装了 python-pptx 1.0.2 的 Python 运行以下命令。只需 SVG 和 Draw.io 时去掉 --pptx。

```sh
D=demo/企业套图
python3 scripts/enterprise.py "$D/current.json" --previous "$D/previous.json" --brand "$D/brand.json" --pptx --output outputs/cs11-office
```

下载 [PPTX 横版 9 页](kit.pptx) 与 [Draw.io 全部 10 页](kit.drawio)。在第 1 页拖动“核对资料”，确认两侧连接线跟随。在第 3 页编辑 action-close，按[来源索引](sources.md)回查 S4。对照[换版清单](changes.md)，检查第 02 步资料不全仍退回第 01 步。所有页面的版号统一更新，审核状态仍为待业务复核。
