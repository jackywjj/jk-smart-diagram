# CS-01 · V1.1 · 客户工单如何升级与关闭

一线客服与二线支持 · 合成示例 · 待业务复核

## 条款

- S1 · §1 触发与登记 · 一线客服无法按知识库解决客户问题时，登记问题描述、复现信息和已尝试的操作。工单被退回时，一线根据退回说明补齐缺项。
- S2 · §2 提交二线 · 一线提交工单号、问题描述、复现信息和已尝试的操作给二线支持。补齐后的工单沿同一入口再次提交。
- S3 · §3 核对与回传 · 二线核对问题描述、复现信息、已尝试操作。资料缺失时，二线在原工单写明缺项并退回一线补齐。资料齐全时，二线处理问题，将处理结论和建议动作写回原工单，再交回一线。
- S4 · §4 关闭 · 一线按二线结论反馈客户，在原工单记录反馈时间和反馈渠道，再将工单标记为已关闭。

## 步骤与出口

- submit · 一线客服 · 登记并提交 · 知识库无法解决时，登记并提交工单号、问题描述、复现信息及已尝试操作。 / S1, S2
  - 提交二线 → review / S2
- review · 二线支持 · 核对资料 · 核对问题描述、复现信息及已尝试的操作。 / S3
  - 资料齐全 → resolve / S3
  - 资料不全，在原单写明缺项，退一线补齐后重提 → submit / S1, S2, S3
- resolve · 二线支持 · 处理并回传 · 处理后，在原工单写回结论和建议动作。 / S3
  - 交回一线 → close / S3
- close · 一线客服 · 反馈并关单 · 按结论反馈客户，在原工单记录反馈时间和反馈渠道，再标记为已关闭。 / S4

## 01 · overview · 流程总览   /   客户工单如何升级与关闭

- `role-submit` / S1, S2
- `step-submit` / S1, S2
- `when-submit` / S2
- `role-review` / S3
- `step-review` / S3
- `when-review` / S3
- `role-resolve` / S3
- `step-resolve` / S3
- `when-resolve` / S3
- `role-close` / S4
- `step-close` / S4
- `exceptions` / S1, S2, S3
- `link-step-submit-step-review` · 提交二线 / S2
- `link-step-review-step-resolve` · 资料齐全 / S3
- `link-step-resolve-step-close` · 交回一线 / S3

## 02 · lanes · 跨岗泳道   /   按编号读主线，分支见异常判断页

- `lane-0` / S1, S2, S4
- `lane-1` / S3
- `step-submit` / S1, S2
- `step-review` / S3
- `step-resolve` / S3
- `step-close` / S4
- `link-step-submit-step-review` · 提交二线 / S2
- `link-step-review-step-resolve` · 资料齐全 / S3
- `link-step-resolve-step-close` · 交回一线 / S3

## 03 · role-1-1 · 岗位操作卡   /   一线客服

- `step-submit` / S1, S2
- `action-submit` / S1, S2
- `out-submit` / S1, S2
- `step-close` / S4
- `action-close` / S4

## 04 · role-2-1 · 岗位操作卡   /   二线支持

- `step-review` / S3
- `action-review` / S3
- `out-review` / S1, S2, S3
- `step-resolve` / S3
- `action-resolve` / S3
- `out-resolve` / S3

## 05 · branch-1 · 异常判断   /   二线支持 · 核对资料

- `origin` / S3
- `condition-0` / S3
- `step-0` / S3
- `condition-1` / S1, S2, S3
- `step-1` / S1, S2
- `link-origin-condition-0` · 资料齐全 / S3
- `link-condition-0-step-0` · 资料齐全 / S3
- `link-origin-condition-1` · 资料不全，在原单写明缺项，退一线补齐后重提 / S1, S2, S3
- `link-condition-1-step-1` · 资料不全，在原单写明缺项，退一线补齐后重提 / S1, S2, S3

## 06 · matrix · 责任矩阵   /   执行与接收

- `step-submit` / S1, S2
- `cell-submit-0` / S1, S2
- `cell-submit-1` / S1, S2
- `step-review` / S3
- `cell-review-0` / S1, S2, S3
- `cell-review-1` / S1, S2, S3
- `step-resolve` / S3
- `cell-resolve-0` / S3
- `cell-resolve-1` / S3
- `step-close` / S4
- `cell-close-0` / S4
- `cell-close-1` / S4

## 07 · training-1 · 岗前培训   /   谁来做，做完交给谁？

- `step-submit` / S1, S2
- `answer-submit` / S1, S2
- `step-review` / S3
- `answer-review` / S1, S2, S3

## 08 · training-2 · 岗前培训   /   谁来做，做完交给谁？

- `step-resolve` / S3
- `answer-resolve` / S3
- `step-close` / S4
- `answer-close` / S4

## 09 · checklist · 执行检查单   /   按步骤核对

- `step-submit` / S1, S2
- `action-submit` / S1, S2
- `step-review` / S3
- `action-review` / S3
- `step-resolve` / S3
- `action-resolve` / S3
- `step-close` / S4
- `action-close` / S4

## 10 · mobile-1 · 客户工单如何升级与关闭

- `step-submit` / S1, S2
- `action-submit` / S1, S2
- `step-review` / S3
- `action-review` / S1, S2, S3
- `step-resolve` / S3
- `action-resolve` / S3
- `step-close` / S4
- `action-close` / S4
