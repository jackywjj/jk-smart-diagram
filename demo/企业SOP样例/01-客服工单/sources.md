# 客服工单图来源索引

依据合成 [CS-01 v1.0](sop.md)。以下节点、箭头和事实均已对照样例条款。实际业务由客服主管和岗位代表复核。

| 图上元素 ID | 含义 | 来源 |
| --- | --- | --- |
| `trigger`、`register` | 知识库无法解决时登记，收到退回后补齐 | §1 |
| `submit`、`handoff-checklist` | 向二线移交原工单及四项资料 | §2 |
| `edge-register-submit`、`edge-submit-review` | 首次和补齐后都经一线提交，由二线核查 | §2、§3 |
| `review`、`return`、`edge-review-return`、`edge-return-register` | 缺项则在原工单说明并退回一线 | §3、§1 |
| `resolve`、`edge-review-resolve`、`edge-resolve-close` | 资料齐全时二线处理，写回原工单并交回一线 | §3 |
| `close` | 反馈给客户，记录反馈时间，再关闭工单 | §4 |
