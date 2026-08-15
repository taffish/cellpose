# cellpose

`cellpose` packages Cellpose 4.2.1.1 for TAFFISH, including the command-line
interface, Python API, training and distributed extras, the CellposeDINO
integration, and the official Qt graphical interface through noVNC.

Package identity:

- name: `cellpose`
- command: `taf-cellpose`
- kind: `tool`
- version: `4.2.1.1-r1`
- image: `ghcr.io/taffish/cellpose:4.2.1.1-r1`
- platforms: native `linux/amd64` and `linux/arm64`
- app license: Apache-2.0
- upstream: [MouseLand/cellpose v4.2.1.1](https://github.com/MouseLand/cellpose/releases/tag/v4.2.1.1)

## What This App Packages

Cellpose segments cells and nuclei in 2D and 3D microscopy images. The thin
default entry remains the upstream `cellpose` executable, and TAFFISH automatic
command mode exposes the other installed executables and the complete Python
environment. The app adds `cellpose-gui` only because a browser-accessible Qt
session needs coordinated Xvfb, VNC, noVNC, readiness, and signal cleanup.

The official `cellpose[all]` surface is retained: GUI, Dask/distributed,
ND2, NRRD, Zarr, PyArrow, and BioImage.IO dependencies. CellposeDINO needs
DINOv3 code that is not declared by the Cellpose wheel, so the DINOv3 commit
current at the Cellpose release is explicitly pinned and licensed in the
image. PyTorch and TorchVision come from the official CPU wheel index; this
avoids multi-gigabyte CUDA libraries in a container that does not declare GPU
runtime wiring.

Pretrained weights are deliberately not embedded. Upstream downloads them on
first model use from MouseLand's Hugging Face repository and honors
`CELLPOSE_LOCAL_MODELS_PATH`. The four current model files range from about
344 MB to 1.23 GB each and total about 4 GB, so bundling every model would make
all users pull data they may never use. The small official GUI logo/help assets
are embedded because upstream otherwise downloads them on first GUI launch.

Exact dependency versions, source identities, checksums, and upstream license
copies are stored under `/opt/cellpose/share/doc/` in the image.

## Scope

This app supports:

- Cellpose CLI and Python API for preprocessing, segmentation, mask/flow
  conversion, measurement, output export, and CPU training;
- the official `cpsam_v2`, `cpsam`, `cpdino`, and `cpdino-vitb` model names
  when the corresponding user-accessible weights are available;
- 2D and 3D official Qt interfaces, manual mask editing, training controls,
  and GUI exports through a browser-accessible noVNC session;
- official all-extra formats and integrations, including TIFF, PNG, JPEG,
  ND2, NRRD, Zarr/Dask, ROI files, and BioImage.IO APIs.

This app does not bundle pretrained weights, microscopy datasets, an external
cluster scheduler, a Jupyter service, CUDA/ROCm libraries, or GPU device
configuration.

DINOv3 is bundled only as the pinned runtime used by CellposeDINO backbones.
Its standalone research training launchers and SLURM integration are not a
second supported application surface: `scontrol` and site schedulers remain
external, while DINOv3's optional Git provenance probe safely reports `N/A`
when a source checkout and `git` are absent. The hard-link checkpoint helper's
`cp` dependency is supplied by the base system and checked by smoke metadata.

## Container Contents

- `cellpose`: upstream CLI and default command.
- `cellpose-gui`: public managed Qt/Xvfb/VNC/noVNC helper.
- `cellpose-gui-launcher`: internal launcher for the official 2D/3D GUI.
- `python`: Cellpose, DINOv3, PyTorch CPU, official extras, and frozen runtime.
- Xvfb, twm, x11vnc, noVNC 1.7.0, Websockify 0.13.0, and Qt/X11 libraries.

Runtime closure audit:

| Upstream path | Image provider | Evidence or explicit boundary |
| --- | --- | --- |
| Cellpose CLI, Python and native extensions | frozen `/opt/cellpose` environment plus Debian runtime libraries | exact identity, `pip check`, `ldd`, core mask/flow smoke |
| CellposeDINO backbones | pinned DINOv3 source and official CPU Torch wheels | import smoke plus real `cpdino-vitb` model inference |
| TIFF/PNG/ND2/NRRD/Zarr/BioImage.IO | official `cellpose[all]` dependency closure | independent formats, distributed and GUI-export smoke |
| Official Qt 2D/3D GUI | PyQt6/Qt, GUI assets, Xvfb, twm, x11vnc, noVNC and Websockify | independent 2D/3D readiness, real browser interaction and export |
| Pretrained model files | user cache or explicit upstream download | not bundled; persistent-cache contract and network-enabled acceptance run |
| Dask/DINO scheduler integration | Python adapters only | SLURM/PBS/LSF commands, site configuration and credentials are external |
| DINO provenance/checkpoint helpers | optional `git` probe, system `cp`, external `scontrol` | `git` degrades to `N/A`; `cp` is in existence smoke; `scontrol` is outside the CellposeDINO runtime scope |

## Command-Line Usage

Inspect upstream options and identity:

```sh
taf-cellpose -- --help
taf-cellpose -- --version
```

Segment one image from the directory containing it:

```sh
taf-cellpose cellpose \
  --image_path image.tif \
  --pretrained_model cpsam_v2 \
  --save_png --verbose
```

Process every supported image in a directory:

```sh
taf-cellpose cellpose \
  --dir images \
  --pretrained_model cpsam_v2 \
  --save_png --save_outlines --verbose
```

For volumetric data, review upstream axis/channel semantics before using
`--do_3D`, `--z_axis`, or `--channel_axis`:

```sh
taf-cellpose cellpose \
  --image_path stack.tif --do_3D --z_axis 0 \
  --pretrained_model cpsam_v2 --save_tif
```

Run a Python analysis or training program in the packaged environment:

```sh
taf-cellpose python analysis.py
```

The first form after `taf-cellpose` is significant. Use
`taf-cellpose -- --help` when passing an option directly to the default
Cellpose command. For ordinary work, the explicit
`taf-cellpose cellpose ...` form makes the upstream executable boundary clear.

Current automatic command mode reconstructs a shell command. For paths with
spaces, preserve literal quotes as part of the argument:

```sh
taf-cellpose cellpose --image_path "'data/my image.tif'" --save_png
taf-cellpose python "'scripts/my analysis.py'"
```

## Pretrained Model Cache

Without a persistent mount, an ephemeral container may download a selected
model again on a later run. Create a host cache and mount it read-write while
setting the upstream cache variable:

```sh
mkdir -p cellpose-models
TAFFISH_DOCKER_RUN_ARGS="-v $PWD/cellpose-models:/models -e CELLPOSE_LOCAL_MODELS_PATH=/models" \
  taf-cellpose cellpose \
    --image_path image.tif --pretrained_model cpsam_v2 --save_png
```

Once the required file is present, the same command can run without network.
For controlled deployments, pre-populate that directory and mount it read-only
with `:ro`. Model downloads originate from
`https://huggingface.co/mouseland/cellpose-sam/`; verify upstream terms and the
model identity required by your study.

## GUI Usage

The helper needs a host-to-container port mapping. This loopback-only example
maps host port 8765 to the default noVNC port 5801 and opens generated demo
data without downloading a model:

Do not use bare `taf-cellpose` or raw `cellpose --Zstack` as the container GUI
entry. Those upstream forms expect an existing desktop display and do not
provide the managed URL, readiness, logs, or signal cleanup contract. Use the
`cellpose-gui` helper for both official 2D and 3D interfaces.

```sh
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  taf-cellpose cellpose-gui --host-port 8765 --demo
```

The helper immediately prints the intended browser URL, an SSH tunnel pattern,
Ctrl-C instructions, and its temporary log directory. Wait for
`Cellpose GUI is ready`, then open the printed URL. Keep that terminal open;
Ctrl-C stops Cellpose, noVNC, VNC, the window manager, and Xvfb and returns
status 130 with a stopping confirmation.

### Testing the GUI from a source checkout

With the current TAFFISH runtime, `taf run` is not a supported entry for this
long-running GUI: its host-side runner buffers the session output and Ctrl-C
can stop the outer SBCL process without forwarding the signal to the attached
container. This is a TAFFISH core runner boundary, not a `cellpose-gui`
cleanup path. Do not use `taf run ... cellpose-gui` for local GUI acceptance.

Build the real wrapper and test that wrapper instead:

```sh
taf build
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  target/taf-cellpose-v4.2.1.1-r1 \
    cellpose-gui --host-port 8765 --demo
```

Installed users should continue to use the shorter `taf-cellpose` examples in
this document and in `taf-cellpose --help`. The checkout-only build command is
intentionally absent from the installed terminal help.

Open a real 2D image or the 3D GUI:

```sh
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  taf-cellpose cellpose-gui --host-port 8765 -- image.tif

TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  taf-cellpose cellpose-gui --host-port 8765 --zstack -- stack.tif
```

`cellpose-gui --help` lists geometry, internal HTTP/VNC/display ports, printed
URL host/port, password, and startup timeout. `--` separates helper options
from the optional image. The GUI can open without weights for viewing, manual
annotation, and export; running model inference or training requires the
selected model file and appropriate resources.

The default no-password mode is intended only with a loopback host binding.
On a remote machine keep the published port on `127.0.0.1` and use the SSH
tunnel printed at startup. `--password` adds VNC authentication but no TLS, and
its value may be visible in process listings or shell history. Loopback plus
SSH is the preferred contract.

Podman uses its backend-specific run-argument variable:

```sh
TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  taf-cellpose cellpose-gui --host-port 8765 --demo
```

Apptainer normally shares the host network namespace; choose a free port and
bind the helper itself to loopback:

```sh
TAFFISH_CONTAINER_BACKEND=apptainer \
  taf-cellpose cellpose-gui --bind-address 127.0.0.1 \
    --port 8765 --host-port 8765 --demo
```

Docker is the release-test backend. Podman and Apptainer follow the documented
contracts but remain backend-specific maintainer validation boundaries.

## Inputs and Outputs

The CLI accepts a single path with `--image_path` or a directory with `--dir`.
Supported readers include common 2D formats and multi-dimensional TIFF, ND2,
and NRRD; the correct channel and Z axes depend on the source layout. Training
uses image/mask pairs and upstream naming/filter options. Never infer axis or
channel meaning solely from array shape for production microscopy data.

Common upstream outputs beside an input image include:

- `*_seg.npy`: Cellpose session data used for GUI reload and mask editing;
- `*_cp_masks.png` or `*_cp_masks.tif`: integer-labelled masks;
- optional `*_cp_outlines.txt`, outline images, flow images, ROI archives, and
  summary files selected by CLI flags or GUI export actions.

Cellpose may overwrite outputs with the same upstream-defined name. Work in a
controlled output directory or preserve prior results before rerunning.

## Resources, Networking, and Platform

Both declared architectures are native. The image is CPU-only and the GUI
uses software rendering; no host display or GPU is required. Small 2D images
can run with several GB of RAM, while large images, 3D stacks, training, and
distributed materialization can need 16–32 GB or more plus temporary disk.
CPU training and 3D inference may be slow.

Runtime internet is only needed for uncached model weights, remote user data,
or explicitly networked integrations. The GUI shell and demo are offline.
BioImage.IO example/export code can resolve remote resources when directed to
them. `dask-jobqueue` supplies adapters, but real SLURM/PBS/LSF executables,
cluster configuration, authentication, and networking belong to the target
site and are not hidden inside this image.

The image is large because it retains the full official all-extra Python,
Torch, Qt, BioImage.IO, PyArrow, and distributed surface. CUDA packages and all
pretrained model weights are excluded. Multi-stage construction removes
resolver caches, package tests, development headers, static archives, bytecode,
and apt indexes without deleting supported readers or runtime libraries.
The measured local images are 2,025,087,534 bytes on amd64 and 1,841,873,758
bytes on arm64. On arm64 the 1.4 GB Python environment is dominated by Torch
(428 MB), PyQt6 (202 MB), PyArrow (130 MB), SciPy (71 MB), imagecodecs (60 MB),
and OpenCV (38 MB). Further material reduction would remove a declared
inference, GUI, distributed, BioImage.IO, or microscopy-format capability; no
significant safe build-residue margin remains.

## Boundaries and Troubleshooting

- A model-download error means the selected weight is absent and runtime
  network access is unavailable; use the persistent cache contract above.
- If the browser cannot connect, confirm the host mapping targets the helper's
  container `--port` and that `--host-port` matches the host side.
- If GUI startup times out, inspect the printed log directory for separate
  Xvfb, window-manager, VNC, noVNC, and Cellpose logs.
- GUI readiness proves that noVNC responds and a real Qt window is visible; it
  does not mean a large image or model operation has completed.
- CPU-only is an intentional portable baseline. Adding `--use_gpu` cannot make
  this image GPU-enabled; a future GPU-specific app/release would need explicit
  CUDA/ROCm dependencies and backend device policy.
- Tiny synthetic smoke does not establish biological validity, production-scale
  speed, correct microscopy axes, or suitability of a pretrained model.

## Testing

Nine independent offline smoke paths cover exact package/provenance identity,
real mask-to-flow conversion and mask reconstruction, PNG/outline/text export,
Dask/Zarr conversion, NRRD/TIFF and BioImage.IO imports, a real PyQt6 main
window with mask/session export, independent 2D and 3D managed noVNC readiness,
startup-period Ctrl-C, ready-state TERM, residue cleanup, and invalid inputs.
Full GUI smoke is kept out of Dockerfile build-time checks so QEMU arm64 builds
use stable identity/help/dynamic-library probes rather than timing-sensitive
rendering.

These checks validate packaging and integration, not scientific correctness on
user data. Production-data visual interpretation, large-image responsiveness,
and model suitability remain explicit acceptance boundaries for the user's
images and model choice.

The generated wrapper was exercised separately for help, version, option
passthrough, automatic Python command mode, and the managed GUI. Browser QA
reached the real Qt main window over noVNC, rendered the generated microscopy
image, opened the Models menu, and found no browser warnings or errors. The
real wrapper printed its startup card before readiness and passed Ctrl-C both
during readiness and after ready with status 130; an attached-runtime TERM
returned 143. Every lifecycle run printed a stopping confirmation and left no
container or listening port.

After correcting the 3D demo fixture to the upstream-compatible `Z x Y x X`
grayscale shape, the rebuilt wrapper also opened the real 3D Qt window with a
seven-plane stack. Browser QA opened its Models menu and changed the canvas to
the three-view orthographic layout; browser logs were empty. The independent
3D smoke passed on amd64 and arm64, and the browser session closed with
Ctrl-C 130 and no residue.

The development-only `taf run` path was also audited separately. It buffered
the long-running GUI output and Ctrl-C interrupted the outer SBCL runner rather
than the attached container, so it is deliberately excluded from supported GUI
examples. The resulting audit container was stopped, and the source-checkout
instructions above use the verified target wrapper instead.

A network-enabled acceptance run downloaded the official 328 MiB
`cpdino-vitb` weight into an ephemeral container, loaded it through the pinned
DINOv3 integration, and completed CPU segmentation of the synthetic 128×128
TIFF with non-empty session and mask outputs. Inference took about 203 seconds
and the full command about 214 seconds on the local arm64 test host. This proves
the packaged model path works; it also reinforces that production performance
and scientific suitability must be evaluated with the user's own data.

## License and Citation

TAFFISH packaging is Apache-2.0. Cellpose software is BSD-3-Clause. DINOv3 is
included under its own custom license, copied to
`/opt/cellpose/share/doc/dinov3/LICENSE.md`; users must review its attribution,
use, and other terms. noVNC, Websockify, model weights, training data, and all
transitive packages retain their own terms. Upstream identifies its annotated
datasets separately from the BSD software license; do not assume that code,
weights, and data share one license.

Please cite the current model work according to upstream guidance:

Pachitariu M, Rariden M, Stringer C. *Cellpose-SAM: superhuman generalization
for cellular segmentation*. bioRxiv (2025).
[doi:10.1101/2025.04.28.651001](https://doi.org/10.1101/2025.04.28.651001).

Also consult the upstream citation page for earlier Cellpose publications:

- documentation: <https://cellpose.readthedocs.io/>
- GUI guide: <https://cellpose.readthedocs.io/en/latest/gui.html>
- models: <https://cellpose.readthedocs.io/en/latest/models.html>
- source: <https://github.com/MouseLand/cellpose>
