"""Run the supplied example on a temporary copy of the configuration, without windows."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "image_blending_pbl4"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def image(path, width, height):
    data = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    require(data is not None and data.shape[:2] == (height, width),
            f"Missing image or unexpected dimensions: {path}")
    return data


def check(folder):
    config = folder / "config.json"
    shutil.copyfile(ROOT / "config.json", config)
    settings = json.loads(config.read_text(encoding="utf-8"))
    w, h = map(int, settings["measured"]["resolution"].split(" x "))
    n = settings["overlap_px"]
    require(0 < n < w, "This example needs an overlap between 1 and width - 1.")

    def run(output, *args):
        subprocess.run([sys.executable, "-B", "main.py", "--config", str(config),
                        "--out", str(output), *args], cwd=ROOT, check=True)

    measured = folder / "measured"
    geometry = folder / "geometry"
    for output in (measured, geometry):
        options = ["--geometry"] if output == geometry else []
        run(output, "prepare", *options)
        for side in ("left", "right"):
            for suffix in ("1_original", "2_blended"):
                image(output / side / f"{side}_{suffix}.png", w, h)
            image(output / "masks" / f"{side}_mask.png", w, h)
            if output == geometry:
                image(output / "masks" / f"{side}_mask_typeA_step.png", w, h)
            else:
                ruler = output / side / "ruler.png"
                run(output, "pattern", "--side", side, "--save", str(ruler))
                image(ruler, w, h)

    for name in ("preview_1_no_blending.png", "preview_2_blended.png"):
        require(cv2.imread(str(geometry / "preview" / name)) is not None, f"Missing geometry preview: {name}")
    original = cv2.imread(str(ROOT / "images/original/panorama_lake.jpg"))
    reference = cv2.resize(original, (2 * w - n, h), interpolation=cv2.INTER_AREA)
    errors = []
    for name in ("preview_1_no_blending.png", "preview_2_blended.png"):
        sample = image(measured / "preview" / name, 2 * w - n, h)
        diff = cv2.absdiff(sample, reference)
        require(not diff[:, :w-n].any() and not diff[:, w:].any(), "Changes outside the overlap")
        band = diff[:, w-n:w]
        print(f"{name}   mean absolute error {band.mean():.4f}   maximum {band.max()}")
        errors.append(band.mean())
    require(errors[1] < errors[0] and errors[1] < 1, "Unexpected measured-mode blend error")
    print("Example passed. This checks simulated output only.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp))
