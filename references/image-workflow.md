# 生图与本地合成

基础 SVG 制图无需其他 Skill。以下命令从项目根目录执行。两个脚本使用 Python 3.10+ 和 Pillow 9.2+。下文以 Python 3.11 为例，可将 `python3.11` 替换为装有 Pillow 的解释器。缺少依赖时在虚拟环境中运行 `python3.11 -m pip install -U Pillow`。真实作业放在 Git 忽略的目录内，另选目录时自行检查提交范围。

## 1. 客户指定文件

没有定制内容时跳过这一步和第 3 步。只要要求加入 Logo、二维码、徽章、指定照片或其他客户内容，先请客户逐项指定已授权文件及用途。只有品牌名、网址、口头描述或无法区分的多个版本时，列出缺项并等待，禁止搜索替代、猜选、重绘或从网址生成二维码。客户如提供固定文案，按指定文件原文放入本地可编辑文字层。

有图片素材时，将[清单示例](../assets.example.json)另存为 `assets.local.json`，只保留本次要求的项目。示例里的文件名和坐标仅演示格式。填写客户指定的路径，按清单所在目录解析相对路径，建议把素材放在 `customer-assets/` 下。不要将客户文件、清单、链接、文件名或二维码内容传给生图模型。

- `id` 对应来源索引，以英文字母开头，全图唯一。`type` 为 `logo`、`qr` 或 `custom`。`file` 指向静态 PNG、JPEG 或 WebP。矢量标志请用获准的本地导出 PNG。
- `x`、`y` 是相对左上角的非负整数，位图用像素，SVG 用 viewBox 单位。可选 `width` 等比缩放，默认使用原图宽度。清单后项叠在前项上。
- 二维码请指定自带完整静区的正方形 PNG。按原尺寸加白底，不缩放、不裁剪。位置不够时调整版面或请客户提供合适尺寸的文件。

先运行[素材检查](../scripts/compose.py)，按打印的尺寸规划留白。确认清单覆盖了全部需求，脚本只检查已列的项目。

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

在版面预留区用 Python 叠加文件。合成阶段离线执行，不将合成图交回模型。按底稿类型选用一条命令，每次使用新的输出文件名。

```sh
python3.11 scripts/compose.py --assets assets.local.json --base outputs/figure.svg --output outputs/final.svg
python3.11 scripts/compose.py --assets assets.local.json --base outputs/base.png --output outputs/preview.png
```

- 优先在本地可信、自包含且 viewBox 从 `0 0` 开始的 SVG 源稿上合成。每项素材为可独立移动的内嵌 image 元素，再由最终 SVG 渲染预览。位图模式仅输出 PNG，另保留编辑源稿。
- 合成时检查边界及二维码与其他素材的重叠。对照原稿检查是否遮挡正文、箭头、标注和静区。按实际投放尺寸扫码，核对客户确认的目标。未验证时标「待复核」。
- 在本地 sources.md 记录素材 ID、指定文件及版本、脚本打印的原件 SHA-256、位置、授权范围与复核状态。交付前检查元数据，避免带出私有路径、密钥及内部回执。
