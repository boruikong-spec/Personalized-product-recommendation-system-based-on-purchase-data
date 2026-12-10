"""
Process all 50 product images:

1. Watermark removal (images 21-50 only):
   the "pollinations.ai" watermark sits in the bottom-right
   corner on the white background, never touching the product.
   -> find dark connected components that lie ENTIRELY inside
      the bottom-right corner region and paint them white.
   Components belonging to the product always extend outside
   the corner region, so they are never touched.

2. Background removal (all 50 images):
   rembg (Bria-RMBG model) -> transparent RGBA PNG.

Output: public/images/{id}.png  (original .jpg kept as backup)

Run:  venv/Scripts/python.exe process_images.py
"""

import os
from collections import deque

import numpy as np
from PIL import Image
from rembg import remove

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.normpath(os.path.join(BACKEND_DIR, "..", "public", "images"))

WATERMARK_IDS = range(21, 51)          # new images have the pollinations.ai mark
CORNER = (0.55, 0.72)                  # corner region: x >= 55% w, y >= 72% h
DARK_THR = 240                         # brightness below this counts as "dark"


def remove_watermark(img: Image.Image) -> Image.Image:
    """Erase watermark components fully contained in the corner region."""
    arr = np.asarray(img.convert("RGB")).astype(np.int16)
    h, w = arr.shape[:2]

    gray = arr.mean(axis=2)
    dark = gray < DARK_THR

    cx = int(w * CORNER[0])
    cy = int(h * CORNER[1])

    visited = np.zeros((h, w), dtype=bool)
    wipe = np.zeros((h, w), dtype=bool)
    erased_boxes = []

    for sy in range(cy, h):
        for sx in range(cx, w):
            if dark[sy, sx] and not visited[sy, sx]:
                # BFS this component over the whole image
                comp = []
                outside = False
                queue = deque([(sy, sx)])
                visited[sy, sx] = True

                while queue:
                    y, x = queue.popleft()
                    comp.append((y, x))

                    if x < cx or y < cy:
                        outside = True

                    for ny, nx in (
                        (y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)
                    ):
                        if (
                            0 <= ny < h and 0 <= nx < w
                            and dark[ny, nx] and not visited[ny, nx]
                        ):
                            visited[ny, nx] = True
                            queue.append((ny, nx))

                if not outside and len(comp) < (w * h) * 0.05:
                    for y, x in comp:
                        wipe[y, x] = True
                    ys = [p[0] for p in comp]
                    xs = [p[1] for p in comp]
                    erased_boxes.append(
                        (min(xs), min(ys), max(xs), max(ys))
                    )

    if not wipe.any():
        return img, 0

    # dilate the wipe mask by 2px to catch anti-aliased halo
    dil = wipe.copy()
    dil[1:, :] |= wipe[:-1, :]
    dil[:-1, :] |= wipe[1:, :]
    dil[:, 1:] |= wipe[:, :-1]
    dil[:, :-1] |= wipe[:, 1:]
    dil[2:, :] |= wipe[:-2, :]
    dil[:-2, :] |= wipe[2:, :]
    dil[:, 2:] |= wipe[:, :-2]
    dil[:, :-2] |= wipe[:, 2:]

    arr[dil] = 255
    return Image.fromarray(arr.astype(np.uint8)), len(erased_boxes)


def main():
    session = None  # rembg reuses its model across calls automatically

    for pid in range(1, 51):
        src = os.path.join(IMG_DIR, f"{pid}.jpg")
        dst = os.path.join(IMG_DIR, f"{pid}.png")

        if os.path.exists(dst):
            print(f"[{pid:>2}] skipped (png exists)")
            continue

        img = Image.open(src)

        # 1. watermark
        marks = 0
        if pid in WATERMARK_IDS:
            img, marks = remove_watermark(img)

        # 2. background removal
        cutout = remove(img)

        # 3. save PNG
        cutout.save(dst)

        size_kb = os.path.getsize(dst) // 1024
        print(f"[{pid:>2}] watermark_components={marks} -> {size_kb} KB", flush=True)

    print("\nAll done.")


if __name__ == "__main__":
    main()
