# 生图与本地合成

基础 SVG 制图无需其他 Skill。以下命令从项目根目录执行。两个脚本使用 Python 3.10+ 和 Pillow 9.2+。下文以 Python 3.11 为例，可将 `python3.11` 替换为装有 Pillow 的解释器。缺少依赖时在虚拟环境中运行 `python3.11 -m pip install -U Pillow`。真实作业放在 Git 忽略的目录内，另选目录时自行检查提交范围。

## 1. 客户指定文件

没有定制内容时跳过这一步和第 3 步。只要要求加入 Logo、二维码、徽章、指定照片或其他客户内容，先请客户逐项指定已授权文件及用途。只有品牌名、网址、口头描述或无法区分的多个版本时，列出缺项并等待，禁止搜索替代、猜选、重绘或从网址生成二维码。客户如提供固定文案，按指定文件原文放入本地可编辑文字层。

### 从提示词到成图

客户只需指定素材和意图。由 Skill 把附件名或本地路径对应到实际文件，代填[清单](../assets.example.json)，调用脚本并检查结果。以下指令可独立使用，文件名换成客户指定的版本。

> 用 $jk-smart-diagram 给海报 poster.png 的右上角加 logo.png，宽占画布 15%，距右和上各 3%，保持透明，完整显示。把 qr.png 放右下，距右和下各 32 像素，保留白边。交付新 PNG。

> 用 $jk-smart-diagram 把 photo.jpg 放进 figure.svg 左下角的 480 × 320 留白，左边和下边各留 24 个单位。允许裁切铺满，保留左侧主体。输出可编辑 SVG 和预览。

> 用 $jk-smart-diagram 把上一版的 Logo 移到顶部居中，距顶 24 像素，最大宽度 240、最大高度 80，其他素材不动。用原稿重新合成。

将本次需要的项目写入 `assets.local.json`，路径相对清单所在目录，建议素材放在 `customer-assets/`。不要将客户文件、清单、链接、文件名或二维码内容传给生图模型。仅调整已有图时跳过第 2 步。多张图逐张读取画布并验算，保留未合成稿。

### 方位和适配

- `id` 对应来源索引，以英文字母开头，全图唯一。`type` 为 `logo`、`qr` 或 `custom`。`file` 指向静态 PNG、JPEG 或 WebP。矢量标志请用获准的本地导出 PNG。脚本按 EXIF 校正方向。
- `position` 按下面九个方位摆放。用 `marginX`、`marginY` 从对应边向内留空，默认 0，居中轴省略。也可改用左上角非负整数 `x`、`y`，此时不填方位和边距。清单后项叠在前项上。

| 左 | 中 | 右 |
| --- | --- | --- |
| 左上 `top-left` | 上中 `top` | 右上 `top-right` |
| 左中 `left` | 居中 `center` | 右中 `right` |
| 左下 `bottom-left` | 下中 `bottom` | 右下 `bottom-right` |

- `width`、`height` 取正整数或百分比字符串，边距也可按百分比给出。横向按画布宽，纵向按画布高，四舍五入到整数。位图用像素，SVG 用 viewBox 单位。例，1000 × 600 的底图上，宽高比 3∶1 的 Logo 放右上，宽 15%、两边各留 3%，结果为 150 × 50，左上坐标为 (820, 18)。印刷毫米数按成品图在纸面上的实际宽高换算，考虑打印边距。
- `fit: "contain"` 为默认。只给宽或高时等比换算，给两项时等比放入上限框，按实际显示尺寸定位，不拉伸。都省略时用原尺寸。客户未指定大小或位置时，先按已留空位等比适配。没有明确留白时，Logo 可从右上、宽 15%、边距 3% 开始试排，外部图片从可用空白区开始。复核后告知实际选择。固定方位放不下且无法调整底图时，列出冲突请客户取舍。
- 仅客户明确允许裁切的 `custom` 可设 `fit: "cover"`，必须同时给宽高。`focus` 用上表方位指定优先保留的区域，默认居中。比如放在左下的照片可选 `focus: "right"` 保留照片右侧。只给宽和比例时先由 Skill 推算高度。不得裁去证据、必要标注或指定主体。
- 二维码请指定自带完整静区的正方形 PNG。按原尺寸加白底，不缩放、不裁剪。位置不够时调整版面或请客户提供合适尺寸的文件。

先运行[素材检查](../scripts/compose.py)核对原图尺寸和哈希。清单未列的素材无法自动核对。只检查素材时，百分比和最终坐标留到带底图预检时计算。

```sh
python3.11 scripts/compose.py --assets assets.local.json --check
```

## 2. 制作无品牌底图

直接绘制 SVG 或已有底图时无需模型。需要插画时，无本地配置或 `image.provider` 为 `builtin` 时由宿主内置生图工具完成。仅描述通用场景、画风和留白，禁止模型生成、参考或合成客户素材。检查底图有无伪标志、伪码和多余文字。关键内容在可编辑层完成。

需要外接时，编辑 `config.local.json`，文件不存在时从[配置示例](../config.example.json)复制。将 `image.provider` 改为 `external`，填写获准的完整 HTTPS `endpoint` 和 `model`。将密钥放入 `apiKeyEnv` 指定的进程环境变量，默认名为 `DIAGRAM_IMAGE_API_KEY`。脚本不读取 .env 文件。只使用自己核过的配置，接口会收到该凭证及提示词，可能产生费用。

确认允许向该服务发送文字后，将审核过的脱敏纯文本保存为 `inputs/prompt.txt`。脚本不会自动脱敏。用[外接生图脚本](../scripts/generate_base.py)生成底图。

```sh
python3.11 scripts/generate_base.py --prompt-file inputs/prompt.txt --output outputs/base.png
```

接口需支持 Bearer 认证，接受 JSON POST 的 `model` 和 `prompt`，同步返回 HTTP 200 和 `{"data":[{"b64_json":"..."}]}`，响应上限 32 MiB。仅支持直接返回图片的 Base64，不跟随跳转或下载 URL。失败时报告原因，未经确认不换服务或重新计费调用。

## 3. 本地合成与验收

在版面预留区用 Python 叠加文件。合成阶段离线执行，不将合成图交回模型。先带底稿执行预检，检查脚本报告的坐标和尺寸。通过后按底稿类型选用对应合成命令，每次使用新的输出文件名。

```sh
python3.11 scripts/compose.py --assets assets.local.json --base outputs/figure.svg --check
python3.11 scripts/compose.py --assets assets.local.json --base outputs/figure.svg --output outputs/final.svg
python3.11 scripts/compose.py --assets assets.local.json --base outputs/base.png --output outputs/preview.png
```

- 底稿先通过[静态 SVG 检查](diagram.md)，拒绝脚本、事件、外链资源和复杂样式，预检不能替代来源审核。优先在本地可信、自包含且 viewBox 从 `0 0` 开始的 SVG 源稿上合成。每项素材为可独立移动的内嵌 image 元素，再由最终 SVG 渲染预览。位图模式仅输出 PNG，另保留编辑源稿。
- 脚本检查边界及二维码与其他素材的重叠。脚本无法判断底图的内容或主体是否完整，必须渲染复核。对照原稿检查是否遮挡正文、箭头、标注和静区。按实际投放尺寸扫码，核对客户确认的目标。未验证时标「待复核」。
- 在本地 sources.md 记录素材 ID、指定文件及版本、脚本打印的原件 SHA-256、最终坐标和尺寸、适配与裁切方式、授权范围与复核状态。交付前检查元数据，避免带出私有路径、密钥及内部回执。
