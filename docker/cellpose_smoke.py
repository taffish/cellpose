#!/usr/bin/env python3
"""Independent offline smoke paths for the TAFFISH Cellpose image."""

from __future__ import annotations

import argparse
import importlib.metadata as metadata
import json
import os
from pathlib import Path


EXPECTED_VERSION = "4.2.1.1"
EXPECTED = {
    "cellpose": EXPECTED_VERSION,
    "dinov3": "0.0.1",
    "torch": "2.13.0+cpu",
    "torchvision": "0.28.0+cpu",
    "PyQt6": "6.7.1",
    "dask": "2026.7.1",
    "distributed": "2026.7.1",
    "bioimageio.core": "0.11.0",
}


def check_identity() -> None:
    import bioimageio.core  # noqa: F401
    import cellpose
    import dask  # noqa: F401
    import dask_image  # noqa: F401
    import distributed  # noqa: F401
    import imagecodecs  # noqa: F401
    import nd2  # noqa: F401
    import nrrd  # noqa: F401
    import pyarrow  # noqa: F401
    import pyqtgraph  # noqa: F401
    import qtpy
    import torch
    import torchvision  # noqa: F401
    import zarr  # noqa: F401
    from cellpose.vit import CPDINO  # noqa: F401
    from dinov3.hub.backbones import dinov3_vitb16, dinov3_vitl16  # noqa: F401

    for package, expected in EXPECTED.items():
        assert metadata.version(package) == expected, package
    assert cellpose.version == EXPECTED_VERSION
    assert qtpy.API_NAME == "PyQt6", qtpy.API_NAME
    assert not torch.cuda.is_available()
    print(f"cellpose={EXPECTED_VERSION}")
    print(f"torch={torch.__version__}")
    print("accelerator=cpu")


def synthetic_image() -> "object":
    import numpy as np

    yy, xx = np.mgrid[:128, :128]
    image = np.zeros((128, 128, 3), dtype=np.float32)
    for channel, (cy, cx, radius) in enumerate(((42, 40, 20), (84, 83, 24), (44, 91, 15))):
        distance = ((yy - cy) ** 2 + (xx - cx) ** 2) / float(radius**2)
        image[..., channel] = np.exp(-3.0 * distance)
    return np.uint8(255 * image / image.max())


def labelled_masks() -> "object":
    import numpy as np

    yy, xx = np.mgrid[:128, :128]
    masks = np.zeros((128, 128), dtype=np.uint16)
    masks[(yy - 42) ** 2 + (xx - 40) ** 2 <= 17**2] = 1
    masks[(yy - 84) ** 2 + (xx - 83) ** 2 <= 20**2] = 2
    return masks


def check_core(output: Path) -> None:
    import numpy as np
    import tifffile
    from cellpose import dynamics, io, utils

    output.mkdir(parents=True, exist_ok=True)
    image_path = output / "synthetic.tif"
    image = synthetic_image()
    tifffile.imwrite(image_path, image, photometric="rgb")
    restored = io.imread_2D(image_path)
    assert restored.shape == image.shape, restored.shape

    expected_masks = labelled_masks()
    flows, centers = dynamics.masks_to_flows_gpu(expected_masks)
    assert centers is not None and len(centers) == 2
    reconstructed = dynamics.compute_masks(
        flows * 5.0,
        (expected_masks > 0).astype(np.float32),
        niter=120,
        flow_threshold=0,
        min_size=20,
        max_size_fraction=0.5,
    )
    assert reconstructed.max() == 2, int(reconstructed.max())
    outlines = utils.masks_to_outlines(reconstructed)
    assert int(outlines.sum()) > 80

    io.save_masks(
        image,
        reconstructed,
        [np.zeros((*image.shape[:2], 3), dtype=np.uint8), flows, expected_masks],
        os.fspath(image_path),
        png=True,
        tif=False,
        save_outlines=True,
        save_txt=True,
        savedir=output,
    )
    mask_path = output / "synthetic_cp_masks.png"
    outline_path = output / "synthetic_outlines_cp_masks.png"
    text_path = output / "synthetic_cp_outlines.txt"
    assert mask_path.stat().st_size > 100
    assert outline_path.stat().st_size > 100
    assert text_path.stat().st_size > 100
    summary = {
        "cellpose": EXPECTED_VERSION,
        "mask_count": int(reconstructed.max()),
        "outline_pixels": int(outlines.sum()),
    }
    (output / "core.json").write_text(json.dumps(summary, sort_keys=True) + "\n")
    print(output / "core.json")


def check_distributed(output: Path) -> None:
    import numpy as np
    import zarr
    from cellpose.contrib.distributed_segmentation import numpy_array_to_zarr

    output.parent.mkdir(parents=True, exist_ok=True)
    source = np.arange(8 * 16 * 12, dtype=np.uint16).reshape(8, 16, 12)
    array = numpy_array_to_zarr(os.fspath(output), source, chunks=(2, 8, 6))
    restored = np.asarray(zarr.open(os.fspath(output), mode="r"))
    assert array.shape == source.shape
    assert np.array_equal(source, restored)
    print(output)


def check_formats(output: Path) -> None:
    import numpy as np
    import nrrd
    import tifffile
    from cellpose import io
    from cellpose.export import load_bioimageio_cpnet_model  # noqa: F401

    output.mkdir(parents=True, exist_ok=True)
    volume = np.arange(4 * 24 * 32, dtype=np.uint16).reshape(4, 24, 32)
    nrrd_path = output / "volume.nrrd"
    tif_path = output / "volume.tif"
    nrrd.write(os.fspath(nrrd_path), volume)
    tifffile.imwrite(tif_path, volume)
    nrrd_restored, _ = nrrd.read(os.fspath(nrrd_path))
    tif_restored = io.imread(tif_path)
    assert np.array_equal(nrrd_restored, volume)
    assert np.array_equal(tif_restored, volume)
    print(output)


def install_assets() -> None:
    import shutil

    source = Path(os.environ["CELLPOSE_GUI_ASSETS"])
    destination = Path.home() / ".cellpose"
    destination.mkdir(parents=True, exist_ok=True)
    for name in ("logo.png", "cellposeSAM_gui.png", "cellpose_gui.png"):
        shutil.copyfile(source / name, destination / name)


def check_gui_export(output: Path) -> None:
    import logging
    import numpy as np
    import tifffile
    from cellpose.gui import gui
    from cellpose.gui import io as gui_io
    from qtpy.QtWidgets import QApplication

    output.mkdir(parents=True, exist_ok=True)
    install_assets()
    image_path = output / "gui-image.tif"
    tifffile.imwrite(image_path, synthetic_image(), photometric="rgb")

    app = QApplication.instance() or QApplication([])
    window = gui.MainW(image=os.fspath(image_path), logger=logging.getLogger("cellpose-smoke"))
    window.show()
    for _ in range(10):
        app.processEvents()
    assert window.loaded
    assert image_path.name in window.windowTitle(), window.windowTitle()

    gui_io._masks_to_gui(window, labelled_masks())
    gui_io._save_png(window)
    gui_io._save_sets(window)
    for _ in range(5):
        app.processEvents()
    screenshot = output / "cellpose-gui.png"
    assert window.grab().save(os.fspath(screenshot), "PNG")
    window.close()
    app.processEvents()
    assert screenshot.stat().st_size > 10_000
    assert (output / "gui-image_cp_masks.png").stat().st_size > 100
    assert (output / "gui-image_seg.npy").stat().st_size > 100
    print(screenshot)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("identity", "core", "distributed", "formats", "gui-export"))
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args()
    if args.mode != "identity" and args.output is None:
        parser.error(f"{args.mode} requires an output path")
    return args


def main() -> None:
    args = parse_args()
    if args.mode == "identity":
        check_identity()
    elif args.mode == "core":
        check_core(args.output)
    elif args.mode == "distributed":
        check_distributed(args.output)
    elif args.mode == "formats":
        check_formats(args.output)
    elif args.mode == "gui-export":
        check_gui_export(args.output)


if __name__ == "__main__":
    main()
