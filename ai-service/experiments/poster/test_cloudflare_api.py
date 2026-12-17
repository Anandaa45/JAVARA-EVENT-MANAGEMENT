import base64
import os
import time
from io import BytesIO
from pathlib import Path

import httpx
from dotenv import load_dotenv
from PIL import Image


load_dotenv(".env.cloudflare")

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL = "@cf/black-forest-labs/flux-1-schnell"

if not ACCOUNT_ID or not API_TOKEN:
    raise RuntimeError(
        "Cloudflare credentials are missing."
    )

url = (
    "https://api.cloudflare.com/client/v4/"
    f"accounts/{ACCOUNT_ID}/ai/run/{MODEL}"
)

headers = {
    "Authorization": f"Bearer {API_TOKEN}",
    "Content-Type": "application/json",
}

payload = {
    "prompt": (
        "Vintage Indonesian botanical illustration "
        "of turmeric, ginger, cloves, and cinnamon, "
        "hand-drawn heritage editorial artwork, "
        "fine organic linework, muted earthy colors, "
        "isolated centered composition, "
        "pure white background, "
        "no text, no logo, no watermark."
    ),
    "steps": 4,
}

print("=" * 60)
print("CLOUDFLARE WORKERS AI SMOKE TEST")
print("=" * 60)
print(f"Model: {MODEL}")
print("Generating image...")

start_time = time.perf_counter()

response = httpx.post(
    url,
    headers=headers,
    json=payload,
    timeout=120.0,
)

print(f"HTTP Status: {response.status_code}")

if not response.is_success:
    print(response.text)
    raise SystemExit(1)

data = response.json()

if not data.get("success"):
    print(data.get("errors"))
    raise SystemExit(1)

image_bytes = base64.b64decode(
    data["result"]["image"]
)

output_path = Path(
    "outputs/experiments/poster/cloudflare_test.png"
)

output_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)

with Image.open(BytesIO(image_bytes)) as image:
    image.load()
    image.save(output_path, format="PNG")

    print(f"Image Size: {image.size}")
    print(f"Image Mode: {image.mode}")

elapsed = time.perf_counter() - start_time

print(f"Latency: {elapsed:.2f} seconds")
print(f"Output: {output_path.resolve()}")
print("Image generation successful.")
