# 八种专题图解

[返回图文指南](../index.html#topics) · [完整使用说明](https://github.com/jackywjj/jk-smart-diagram/blob/main/references/topics.md)

每组含合成资料、JSON 规格、逐项来源表、桌面和手机两份可编辑 SVG，以及同名 PNG、WebP。商业图另附两列原表。示例只说明制图方法，不代表真实服务或真实经营结果。

| 专题 | 依据及规格 | 图稿 | 核对重点 |
| --- | --- | --- | --- |
| AI 工作流 | [资料](agent/input.md) · [规格](agent/spec.json) | [桌面](agent/web-01.svg) · [手机](agent/mobile-01.png) | 两路必需，订单查询受授权限制。未授权直接跳过，草稿须人工复核 |
| 系统架构 | [资料](architecture/input.md) · [规格](architecture/spec.json) | [桌面](architecture/web-01.svg) · [手机](architecture/mobile-01.png) | 预约 API 调用日历、预约库，通知按订阅启用 |
| 调用时序 | [资料](sequence/input.md) · [规格](sequence/spec.json) | [桌面](sequence/web-01.svg) · [手机](sequence/mobile-01.png) | 借阅成功路径，馆藏服务返回到期日，借阅台返回回执 |
| 知识树 | [原文](tree/input.md) · [规格](tree/spec.json) | [桌面](tree/web-01.svg) · [手机](tree/mobile-01.png) | 三个阅读问题并列，没有流程箭头 |
| 时间轴 | [记录](timeline/input.md) · [规格](timeline/spec.json) | [桌面](timeline/web-01.svg) · [手机](timeline/mobile-01.png) | 最后两项相隔 14 天，按日期读取 |
| 转化漏斗 | [CSV](funnel/data.csv) · [规格](funnel/spec.json) | [桌面](funnel/web-01.svg) · [手机](funnel/mobile-01.png) | 逐级 75%、70%、80%，全程 504 ÷ 1200 = 42% |
| 分类对比 | [CSV](bar/data.csv) · [规格](bar/spec.json) | [桌面](bar/web-01.svg) · [手机](bar/mobile-01.png) | 公众号 460 人为最高，社群条长为最大条长的 320/460 |
| 月度趋势 | [CSV](trend/data.csv) · [规格](trend/spec.json) | [桌面](trend/web-01.svg) · [手机](trend/mobile-01.png) | 五月 480、六月 540，环比增加 12.5% |

从项目根目录执行。去掉 `--proof` 可仅用标准库输出 SVG 和来源索引。每次输出选用新目录。

```sh
python3 scripts/diagram.py demo/专题图解/agent/spec.json --output outputs/agent --proof
python3 scripts/diagram.py demo/专题图解/funnel/spec.json --data demo/专题图解/funnel/data.csv --output outputs/funnel --proof
python3 scripts/diagram.py demo/专题图解/funnel/spec.json --data demo/专题图解/funnel/data.csv --check outputs/funnel
```

校验练习可在私有副本中把到课人数改到报名人数以上，生成应停止。若把合成结果中的 42.0% 手改成 43.0%，对照原表执行检查也应停止。
