#!/usr/bin/env python3
"""Launch the official Cellpose Qt GUI with reproducible offline assets."""

from __future__ import annotations

import argparse
import os
import shutil
import tempfile
from pathlib import Path


EXPECTED_VERSION = "4.3"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="open a generated image")
    parser.add_argument("--zstack", action="store_true", help="open the 3D GUI")
    parser.add_argument("image", nargs="?", type=Path, help="image opened at startup")
    args = parser.parse_args()
    if args.demo and args.image is not None:
        parser.error("--demo cannot be combined with IMAGE")
    if args.image is not None and not args.image.is_file():
        parser.error(f"image does not exist: {args.image}")
    return args


def install_gui_assets() -> None:
    source = Path(os.environ.get("CELLPOSE_GUI_ASSETS", "/opt/cellpose/share/gui"))
    destination = Path.home() / ".cellpose"
    destination.mkdir(parents=True, exist_ok=True)
    for name in ("logo.png", "cellposeSAM_gui.png", "cellpose_gui.png"):
        source_file = source / name
        if not source_file.is_file():
            raise RuntimeError(f"packaged GUI asset is missing: {source_file}")
        target = destination / name
        if not target.is_file():
            shutil.copyfile(source_file, target)


def make_demo(zstack: bool) -> Path:
    import numpy as np
    import tifffile

    height = width = 192
    yy, xx = np.mgrid[:height, :width]
    centers = ((55, 58, 24), (128, 72, 30), (92, 137, 22), (145, 143, 18))
    image = np.zeros((height, width, 3), dtype=np.float32)
    for index, (cy, cx, radius) in enumerate(centers):
        distance = ((yy - cy) ** 2 + (xx - cx) ** 2) / float(radius**2)
        image[..., index % 3] += np.exp(-2.5 * distance)
        image[..., (index + 1) % 3] += 0.35 * np.exp(-5.0 * distance)
    image += 0.04 * np.sin(xx / 7.0)[..., None]
    image -= image.min()
    image = np.uint8(255 * image / image.max())

    with tempfile.NamedTemporaryFile(prefix="cellpose-demo-", suffix=".tif", delete=False) as tmp:
        output = Path(tmp.name)
    if zstack:
        grayscale = image.astype(np.float32).mean(axis=2)
        planes = []
        for plane in range(7):
            factor = 0.55 + 0.45 * np.cos((plane - 3) * np.pi / 8.0) ** 2
            planes.append(np.uint8(grayscale * factor))
        # The upstream 3D GUI expects Z x Y x X (or Z x Y x X x channels).
        # A RGB stack is interpreted as an extra dimension during GUI loading.
        tifffile.imwrite(output, np.stack(planes), photometric="minisblack")
    else:
        tifffile.imwrite(output, image, photometric="rgb")
    return output


def main() -> None:
    args = parse_args()
    install_gui_assets()
    image = make_demo(args.zstack) if args.demo else args.image
    image_arg = None if image is None else os.fspath(image.resolve())

    if args.zstack:
        from cellpose.gui import gui3d

        gui3d.run(image=image_arg)
    else:
        from cellpose.gui import gui

        gui.run(image=image_arg)


if __name__ == "__main__":
    main()
