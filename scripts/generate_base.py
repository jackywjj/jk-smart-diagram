"""Generate an unbranded illustration from approved text only."""

import argparse
import base64
import http.client
import io
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

MAX_RESPONSE = 32 * 1024 * 1024


def generate(config, prompt):
    if config.get("provider") != "external":
        raise ValueError("未启用 external，请使用内置生图工具或本地底图")
    url = urlsplit(config["endpoint"])
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.query or url.fragment or url.hostname.endswith(".invalid")):
        raise ValueError("请填写受信任的 HTTPS 生图接口，不要包含凭证或查询参数")
    model = config["model"].strip()
    if not model or not prompt.strip():
        raise ValueError("模型名和脱敏提示词均不能为空")
    key = os.environ.get(config["apiKeyEnv"])
    if not key or not key.isascii() or not key.isprintable() or not key.strip():
        raise ValueError("apiKeyEnv 指定的环境变量缺失或无效")

    payload = {
        "model": model,
        "prompt": prompt.strip() + "\nNo text, logos, QR codes, watermarks or arrows.",
    }
    # Never follow redirects with the credential or forward an entire config/job.
    conn = http.client.HTTPSConnection(url.hostname, url.port, timeout=120)
    try:
        conn.request("POST", url.path or "/", json.dumps(payload).encode(),
                     {"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"生图接口返回 HTTP {response.status}")
        raw = response.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise ValueError("生图响应超过 32 MiB")
    finally:
        conn.close()
    data = base64.b64decode(json.loads(raw)["data"][0]["b64_json"], validate=True)
    with Image.open(io.BytesIO(data), formats=("PNG", "JPEG", "WEBP")) as image:
        result = image.convert("RGBA")
        result.info.clear()
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path(__file__).resolve().parents[1] / "config.local.json")
    parser.add_argument("--prompt-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png" or args.output.exists():
        parser.error("请指定一个新的 PNG 输出路径")
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))["image"]
        prompt = args.prompt_file.read_text(encoding="utf-8")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        image = generate(config, prompt)
        with args.output.open("xb") as out:
            image.save(out, format="PNG")
    except FileNotFoundError:
        parser.error("请先提供 config.local.json 和脱敏提示词文件")
    except (OSError, http.client.HTTPException, UnicodeError, Image.DecompressionBombError):
        parser.error("请检查本地文件、HTTPS 连接及返回图片，未自动重试")
    except (KeyError, IndexError, TypeError, AttributeError, json.JSONDecodeError):
        parser.error("请检查 image 配置及响应中的 data[0].b64_json")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
