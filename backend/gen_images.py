"""
Generate product images 21.jpg ~ 50.jpg via pollinations.ai
(free, no API key). Style matches the existing white-background
studio product photos in public/images/.

Run:  venv/Scripts/python.exe gen_images.py
"""

import os
import time
import urllib.parse
import urllib.request

OUT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "public", "images",
)
OUT_DIR = os.path.normpath(OUT_DIR)

STYLE = (
    "professional product photography, single product, "
    "pure white background, bright studio lighting, "
    "e-commerce product shot, centered composition, "
    "high quality, photorealistic"
)

# (id, subject description)
SUBJECTS = {
    21: "a clear lemon-lime carbonated soda in a green-labeled plastic bottle, Korean cider",
    22: "a blue isotonic sports drink in a plastic bottle with blue label",
    23: "strawberry flavored pink milk in a small plastic bottle",
    24: "chocolate flavored brown milk in a small paper carton pack",
    25: "a bag of Korean shrimp crackers snack with a few crackers in front",
    26: "a bag of Korean thin potato chips snack",
    27: "chocolate chip cookies stacked next to the cookie package",
    28: "a milk chocolate bar wrapped in red foil next to an unwrapped piece",
    29: "colorful fruit jelly candies in an open snack bag",
    30: "Korean instant cup ramen noodles in a plastic cup with peel lid",
    31: "instant cooked white rice in a microwaveable plastic bowl with peel-off lid",
    32: "Korean cup tteokbokki, instant spicy rice cakes in a plastic cup",
    33: "Korean frozen meat dumplings mandu pack with several dumplings in front",
    34: "a canned luncheon meat can with sliced luncheon meat next to it",
    35: "a pack of fresh ripe strawberries",
    36: "a bunch of fresh purple grapes",
    37: "fresh orange persimmon fruits, two persimmons",
    38: "two fresh Korean pears, brown golden pears",
    39: "two fresh kiwifruits, one whole and one cut in half",
    40: "fresh tangerine mandarin oranges with leaves",
    41: "a beige shampoo bottle with pump",
    42: "a package of moist wet wipes tissues with lid",
    43: "a white toothpaste tube with cap",
    44: "a dish washing detergent bottle with lemon",
    45: "a hand sanitizer gel pump bottle",
    46: "Korean napa cabbage kimchi in a plastic container",
    47: "a black ballpoint pen",
    48: "a pack of AA alkaline batteries",
    49: "a compact folding umbrella, three-fold umbrella",
    50: "white KF94 face masks pack with one mask in front",
}

JPEG_MAGIC = b"\xff\xd8"


def fetch_image(pid: int, retries: int = 5) -> tuple[int, str]:
    """Download one generated image. Returns (id, status)."""
    prompt = f"{SUBJECTS[pid]}, {STYLE}"
    url = (
        "https://image.pollinations.ai/prompt/"
        + urllib.parse.quote(prompt)
        + f"?width=600&height=600&nologo=true&seed={pid}"
    )

    out_path = os.path.join(OUT_DIR, f"{pid}.jpg")

    # Skip if already generated in a previous run
    if os.path.exists(out_path) and os.path.getsize(out_path) > 10000:
        return pid, "skipped (exists)"

    last_error = None

    for attempt in range(1, retries + 1):

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
            )

            with urllib.request.urlopen(req, timeout=120) as resp:
                data = resp.read()

            # Validate JPEG
            if len(data) < 10000 or not data.startswith(JPEG_MAGIC):
                raise ValueError(
                    f"invalid image data ({len(data)} bytes)"
                )

            with open(out_path, "wb") as f:
                f.write(data)

            return pid, f"ok ({len(data)} bytes)"

        except Exception as exc:  # noqa: BLE001
            last_error = exc
            # Backoff before retry (service rejects bursts)
            time.sleep(5 * attempt)

    return pid, f"FAILED: {last_error}"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    results = []

    # Sequential: the free tier rejects parallel requests (HTTP 402)
    for pid in sorted(SUBJECTS):
        pid_result, status = fetch_image(pid)
        results.append((pid_result, status))
        print(f"[{pid_result:>2}] {status}", flush=True)
        time.sleep(2)

    failed = [r for r in results if r[1].startswith("FAILED")]

    print(f"\nDone. ok={len(results) - len(failed)}, failed={len(failed)}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
