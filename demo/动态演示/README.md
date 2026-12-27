# 三种离线演示

[演示首页](../index.html#walkthrough) · [完整用法](../../references/walkthrough.md)

打开各组的 play.html。下载单个 HTML 后断网也可操作。点击步骤名跳转，选择出口前进，点“上一步”按实际路径回退。每步默认停留 4 秒。选项超过一个时自动暂停。无声 MP4 和 GIF 每步沿首个出口前进，画面同时列出其他条件。

## 流程推演

[交互版](flow/play.html) · [MP4](flow/demo.mp4) · [GIF](flow/preview.gif) · [规格](../企业套图/current.json) · [条款](flow/sources.md)

沿用 CS-01 V1.1 合成案例。先走 01 → 02 → 01，再补齐重提，沿 02 → 03 → 04 完成。退回后按“上一步”应回到 02。最后核对反馈时间与渠道。

逐步 SVG　[登记](flow/step-01.svg) · [核对](flow/step-02.svg) · [处理](flow/step-03.svg) · [关单](flow/step-04.svg)

## 软件操作

[交互版](software/play.html) · [MP4](software/demo.mp4) · [GIF](software/preview.gif) · [规格](software/spec.json) · [来源](software/sources.md)

使用本项目[多端图解](../index.html#multi)实际页面的[版式控件](software/select.png)和[讲义区](software/paper.png)。点击红框可以放大。选择“没有 PDF”后返回版式菜单，重选纸型。实际下载请在原页面操作，演练不会替你点击或提交。

逐步 SVG　[选择版式](software/step-01.svg) · [核对讲义](software/step-02.svg) · [下载入口](software/step-03.svg)

## 分层装配

[交互版](assembly/play.html) · [MP4](assembly/demo.mp4) · [GIF](assembly/preview.gif) · [规格](assembly/spec.json) · [零件依据](assembly/sources.md)

原创三层矩形教具。先核对三层长宽厚，再依次放下中板和顶板。点上一步检查逆向分离。分离距离用于阅读，不属于制造尺寸。教学示意未经工程审签。

逐步 SVG　[分解图](assembly/step-01.svg) · [中板贴合](assembly/step-02.svg) · [装合图](assembly/step-03.svg)

在仓库根目录复现，输出目录须为新目录。加 `--media` 可同时生成短片和动图。

```sh
D=demo/动态演示
python3 scripts/walkthrough.py demo/企业套图/current.json --output outputs/flow
python3 scripts/walkthrough.py "$D/software/spec.json" --screens "$D/software" --output outputs/software
python3 scripts/walkthrough.py "$D/assembly/spec.json" --output outputs/assembly
```
