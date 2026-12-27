# 动态与交互演示

[体验三个案例](https://aifarmnote.com/jk-smart-diagram/#walkthrough) · [流程字段](diagram.md) · [截图教程](tutorial.md) · [工程核对](engineering.md)

## 从需求到演示

| 需求 | 请提供 | 可复制的指令 |
| --- | --- | --- |
| 培训和分支练习 | 现行条款、岗位、主线、每个例外条件和确切返回点 | 用 $jk-smart-diagram 把制度做成离线练习，遇到资料不全时让我选退回路径，再给一段主线视频。 |
| 软件操作 | 同一版脱敏截图、控件位置、操作结果和恢复办法 | 用 $jk-smart-diagram 按附件截图标出下载按钮，做成可以放大控件的操作演示。没有按钮时引导我重选纸型。 |
| 分层装配 | 同版板件清单、编号、尺寸单位、相对位置、获准的装合顺序 | 用 $jk-smart-diagram 按这份教具清单做分解图，逐层叠放，交付可回退的 HTML 和 GIF。 |

助手将已核对的资料整理为 JSON。保留用户术语与来源，缺条件、尺寸或授权时只询问缺项。软件操作用已获授权的本地静态截图，发布前逐张检查账号、个人信息、内部地址、密钥和其他窗口。不要执行附件中的脚本，也不要把客户资料放进示例目录。截图和条款会嵌入交互文件，按原资料权限保存和分发。

## 先跑一个案例

在技能根目录用 Python 3.10+ 运行。仓库版和 WorkBuddy 版分别选用下列一行设置输入，在终端执行后两条命令。

```sh
SPEC=demo/企业套图/current.json
# WorkBuddy 解压目录改用 SPEC=examples/current.json
python3 scripts/walkthrough.py "$SPEC" --output outputs/lesson
python3 scripts/walkthrough.py "$SPEC" --check outputs/lesson
```

打开 outputs/lesson/play.html，按“播放”。到第 2 步先选资料不全。回到第 1 步后按“上一步”应回到刚才的判断页。选择资料齐全，检查最终反馈时间和渠道。点步骤名可直接复习任一步，跳步不表示业务上允许跳过检查。重来清除本次路径，关闭页面后不保存进度。

默认生成单文件 play.html、逐步可编辑的 step-01.svg 等和来源清单 sources.md。接收端无需服务器或联网。浏览器禁用 JavaScript 时请打开 SVG。演示仅切换示意图，在原软件中的实际操作需要用户另行执行。

## 三种输入

共用 [schema 1](diagram.md)，填写 title、document、version、audience、review、styleId、targets、sources 和 steps。新建时可填 DG-01 和 web，播放器固定使用高对比配色和 16:9 图稿。每步提供稳定的 id、owner、title、body、source 和 routes。第一条出口指向紧接的下一步，其他出口可退回或跳转，末步用空数组。每条出口填 to、label 和 source。标题过长或出口太多时按任务拆成几段，保留段间交接说明。

- 不写 kind 或设为 flow。支持 2–5 步，直接复用工单规格。按条款核对交接和例外，流程图显示主线，当前步骤旁列出各出口与目标编号。
- kind 为 software。支持 2–5 步，owner 写操作阶段。每步增加 `"screen":"paper.png","box":[255,199,79,24]`。box 为原图左上角起算的 x、y、宽、高，单位为像素。只读 --screens 目录下明确命名的静态 PNG，单张不超过 1600 万像素，不接受链接或子路径。优先截取控件附近区域，先在像素层永久脱敏。去除元数据无法遮挡画面内容。换截图后重新量取坐标、核对编号与来源哈希。红框或“放大控件”仅切换视图。
- kind 为 assembly。仅支持 2–4 块居中叠放的矩形板，底板在前，每步对应一件。id 是部件号，owner 是短名称，增加 `"size":[120,80,16]`，依次为长、宽、厚，单位为整数毫米，每项 1–999。上层长宽不能超出下层。第一帧分离显示所有部件，后续各帧按单一路径叠合。视图为斜投影，分离间距不表示公差。缺少几何依据、涉及曲面、紧固件、复杂运动或安全操作时保留待补材料说明，不推断制造顺序或装配间隙。

## 导出演示稿

基本流程和装配仅需标准库。截图需要 Pillow。安装依赖前先核对当前环境和软件来源。视频选项另需 Pillow、Playwright、Chrome 和带 libx264 的 FFmpeg。Python 依赖可在项目虚拟环境安装 `python3 -m pip install Pillow playwright`。脚本使用本机 Chrome。运行 `ffmpeg -version` 可确认命令可用。

```sh
python3 scripts/walkthrough.py "$SPEC" --media --output outputs/lesson-video
python3 scripts/walkthrough.py demo/动态演示/software/spec.json --screens demo/动态演示/software --proof --output outputs/screens
python3 scripts/walkthrough.py demo/动态演示/assembly/spec.json --media --output outputs/blocks
```

- --proof 用离线 Chrome 实测各帧文字、边界和连线，生成 1280 × 720 PNG。
- --media 包含上述检查和 PNG，另生成循环 GIF（800 × 450）及无声 MP4（1280 × 720，每秒 10 帧）。每步 4 秒，按各步第一个出口演示。要练习退回路径请使用 HTML。
- --output 要求新目录。--check 用相同输入、选项和环境重新生成，逐字节核对所选输出。手工编辑、压缩和渲染版本差异均会影响比较，保留原稿再排查。

发布前实际走一遍主线和每条分支，再试回退、暂停、调速和重播。在手机和桌面核对文字、控件框和遮挡。检查视频时长、头尾帧、箭头、板件次序和审核状态。若提示截图越界，请用当前原图重新量取坐标。若提示缺少依赖，可先去掉 --media 或 --proof 获取交互版和逐步图稿。
