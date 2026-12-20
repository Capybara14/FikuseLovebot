import io

import requests
from PIL import Image

import config


def process_and_upload_sticker(raw_bytes):
    try:
        img = Image.open(raw_bytes).convert("RGBA")
        img.thumbnail((128, 128))
        canvas = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        canvas.paste(img, ((128 - img.width) // 2, (128 - img.height) // 2), mask=img)

        out = io.BytesIO()
        canvas.save(out, format="PNG")

        res = requests.post(
            "https://upload.imagekit.io/api/v1/files/upload",
            auth=(config.IMAGEKIT_PRIVATE_KEY, ""),
            files={"file": ("sticker.png", out.getvalue(), "image/png")},
            data={"fileName": "sticker.png"},
            timeout=10,
        )
        res.raise_for_status()
        return res.json().get("url")
    except Exception as e:
        print(e)
        return None
