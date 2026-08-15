cellpose 4.2.1.1-r1

Purpose:
  Segment, inspect, annotate, train, and export 2D or 3D microscopy data with
  Cellpose CLI/Python APIs or the official Qt GUI in a browser.

Usage:
  taf-cellpose -- --help
  taf-cellpose cellpose [CELLPOSE_OPTIONS]
  taf-cellpose python ANALYSIS.py
  taf-cellpose cellpose-gui [GUI_OPTIONS] -- IMAGE
  taf-cellpose cellpose-gui [GUI_OPTIONS] --demo

Common CLI workflows:
  taf-cellpose cellpose --image_path image.tif \
    --pretrained_model cpsam_v2 --save_png --verbose
  taf-cellpose cellpose --dir images --pretrained_model cpsam_v2 \
    --save_png --save_outlines --verbose
  taf-cellpose cellpose --image_path stack.tif --do_3D --z_axis 0 \
    --pretrained_model cpsam_v2 --save_tif

Open the GUI locally:
  Do not use bare taf-cellpose for GUI; the upstream no-argument entry expects
  an existing desktop. Use the managed cellpose-gui helper instead.
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
    taf-cellpose cellpose-gui --host-port 8765 --demo
  Wait for "Cellpose GUI is ready", then open the printed browser URL.
  Press Ctrl-C in the same terminal to stop every GUI child process.

Open real data:
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
    taf-cellpose cellpose-gui --host-port 8765 -- image.tif
  Add --zstack before -- to use the official 3D GUI with a stack.

GUI options:
  --demo              Open a generated image; no model is downloaded.
  --zstack            Open the official 3D GUI.
  --geometry WxH      Virtual desktop size; default 1440x1000.
  --port PORT         Container noVNC HTTP port; default 5801.
  --host-port PORT    Host-side mapped port printed in the URL.
  --password PASS     Add VNC authentication; this does not provide TLS.
  --startup-timeout S GUI readiness timeout; default 90 seconds.
  cellpose-gui --help lists all noVNC, VNC, display, and URL options.

Inputs:
  --image_path FILE   One microscopy image or stack.
  --dir DIRECTORY     Directory of images selected by upstream filters.
  ANALYSIS.py         Python program using the packaged Cellpose ecosystem.
  GUI IMAGE           Optional image after --; use --demo instead for a test.

Key outputs:
  *_seg.npy           Reloadable Cellpose GUI/session data.
  *_cp_masks.png/tif  Integer-labelled masks.
  Optional outlines, flows, ROI archives, and text selected by upstream flags.

Models and networking:
  Pretrained weights are not included. The first inference downloads the
  selected model unless it exists under CELLPOSE_LOCAL_MODELS_PATH.
  Persist that path with a backend volume mount for reuse and offline runs.
  GUI viewing, manual annotation, export, and --demo need no model download.

Platform and resources:
  Native linux/amd64 and linux/arm64 images use PyTorch CPU and software Qt.
  No CUDA/ROCm runtime is included. Large images, 3D, or training may require
  16-32 GB RAM or more, temporary disk, and substantial CPU time.

Paths with spaces:
  Preserve literal quotes through command mode:
  taf-cellpose cellpose --image_path "'data/my image.tif'" --save_png

Security and remote use:
  Keep the host mapping on 127.0.0.1. On a remote host use the SSH tunnel
  printed before startup. --password adds no TLS and may appear in history.

Boundaries:
  Model weights, datasets, GPU support, cluster schedulers, Jupyter, and site
  credentials are not included. Dask/BioImage.IO network behavior is explicit.
  Smoke uses synthetic data and cannot validate biological interpretation.

Detailed documentation:
  https://github.com/taffish/cellpose
  https://cellpose.readthedocs.io/

Wrapper options:
  taf-cellpose --help       Show this TAFFISH help.
  taf-cellpose --version    Show TAFFISH wrapper version.
  taf-cellpose --compile    Print generated shell code.
  taf-cellpose -- --help    Pass --help to the default cellpose command.
