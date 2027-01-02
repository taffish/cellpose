# Cellpose

Cellpose segments images and stacks on the CPU and lets you inspect and edit masks in a browser.

Cellpose is developed by the [Cellpose project](https://www.cellpose.org/). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `cellpose` · `4.3-r1`

📖 **Usage guide** — See how to install and use this version on [TAFFISH Hub](https://taffish.github.io/en/apps/cellpose/4.3-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/cellpose) and [GHCR](https://github.com/taffish/cellpose/pkgs/container/cellpose).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Graphical Interface](#graphical-interface) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**Cellpose 4.3** includes CPU support and a Qt desktop. Choose a program after the launcher.

- **Command line** — `cellpose` takes the upstream options. Starting without arguments requires a display.
- **Browser desktop** — `cellpose-gui` starts the graphical session and needs a reachable port.
- **Python 3.12.13** — `python` supports `import cellpose` with `torch 2.13.0+cpu`, `torchvision 0.28.0+cpu` and `numpy 2.4.4`. See the [dependency constraints](docker/constraints.txt).

Model weights are separate. Missing files can trigger network downloads. The `myLocalCluster` helper overwrites its Dask configuration and deletes it by default. Keep a backup.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install cellpose 4.3-r1
```

## Quick Start

Use Docker on a trusted host with port `8765` free. The viewer demo needs no input image or model weights. Keep the session on loopback.

```sh
(
  export TAFFISH_CONTAINER_BACKEND=docker
  export TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801"
  taf-cellpose-v4.3-r1 cellpose-gui --host-port 8765 --demo
)
```

Wait for `Cellpose GUI is ready.` and open the printed URL to view the generated demo image.

## Usage

Use `cellpose-gui` for manual editing or `cellpose` with verified model weights for inference.

### Install and inspect

Install the exact version and inspect the two help systems.

```sh
taf install cellpose 4.3-r1
taf-cellpose --version
taf-cellpose --help
taf-cellpose -- --version
taf-cellpose -- --help
taf-cellpose --compile cellpose --version
```

The wrapper handles the first help and version forms. `--` ends wrapper option parsing. The default command remains `cellpose`. Automatic command mode accepts the explicit executable name, for example `taf-cellpose python -m cellpose --version`. Use a trusted working directory containing your scripts and data. Command mode reconstructs a shell command. Use simple paths for mounts and literal quotes for trusted filenames with spaces.

```sh
taf-cellpose python "'my analysis.py'"
```

<details>
<summary>Choose and verify a model</summary>

Weights are external. The four named models are independent choices. `cpsam_v2` is the default. Select one explicitly with `--pretrained_model` or point that option to your trusted checkpoint. Check the actual path with `--verbose` before relying on any result. An unknown identifier or missing custom path can silently select the default in a quiet run. A local file with a matching name can take precedence.

The [MouseLand repository at revision 7c61431](https://huggingface.co/mouseland/cellpose-sam/tree/7c61431b5fbb078f3296754bd15d9f51b320f837) provides the following files. The image contains no weights.

| Model | Bytes | SHA-256 |
| --- | ---: | --- |
| `cpdino-vitb` | 343,599,997 | `3ed4c06a3963ab13ff377d4e2957174aaaf637434eb031ae9931fcbfaf9a217f` |
| `cpsam_v2` | 1,233,586,851 | `0f1cc3f7ecdd8a037a57c6c48d9d8921391be4cbce3fa9f13c3e3a2e1253c667` |
| `cpsam` | 1,233,587,898 | `e1440429eb384f95afe32bcba6510f90d518eaedc917ede549bed6804004abe2` |
| `cpdino` | 1,213,987,717 | `fad0dda262554922da1c5ab0e0004b00c1b14b8a48bea6781b89222567577573` |

Review the terms before downloading or sharing. For a fresh personal path, run these commands in the directory where you will work. Stop if the directory already exists. This example fetches only `cpdino-vitb` and records a checksum inventory for later rechecking.

```sh
mkdir cellpose-models
base=https://huggingface.co/mouseland/cellpose-sam/resolve
rev=7c61431b5fbb078f3296754bd15d9f51b320f837
curl -fL "$base/$rev/cpdino-vitb" -o cellpose-models/cpdino-vitb
echo '3ed4c06a3963ab13ff377d4e2957174aaaf637434eb031ae9931fcbfaf9a217f  cellpose-models/cpdino-vitb' > model.sha256
shasum -a 256 -c model.sha256
```

Use only files that pass verification. For another member substitute the name and corresponding hash. A site administrator can download once into a private staging directory, check the hashes, record the revision and publish a site-wide directory to authorized users when permitted. Give ordinary users read-only access and directory traversal. Keep other files and user lists out of the shared cache. Recheck files after transfer or interrupted downloads. For existing 4.2 caches, the filename alone does not prove identity.

Choose one of these mount configurations. For a shared cache, substitute its absolute path for `$PWD/cellpose-models`. Docker and Podman here run with external networking disabled. For Apptainer use the approved site network policy. If the runtime resets a custom home to a read-only account path, use `taf-cellpose env HOME="$HOME" cellpose ...` or `taf-cellpose env HOME="$HOME" python ...` with the writable home already mounted by the wrapper. Apptainer 1.5.3 rejects a direct `--env HOME=...` override. Where supported, append `--net --network none` for offline command-line work.

```sh
export TAFFISH_CONTAINER_BACKEND=docker
export TAFFISH_DOCKER_RUN_ARGS="--network none -v $PWD/cellpose-models:/models:ro --env CELLPOSE_LOCAL_MODELS_PATH=/models"
```

```sh
export TAFFISH_CONTAINER_BACKEND=podman
export TAFFISH_PODMAN_RUN_ARGS="--network none -v $PWD/cellpose-models:/models:ro --env CELLPOSE_LOCAL_MODELS_PATH=/models"
```

```sh
export TAFFISH_CONTAINER_BACKEND=apptainer
export TAFFISH_APPTAINER_RUN_ARGS="--bind $PWD/cellpose-models:/models:ro --env CELLPOSE_LOCAL_MODELS_PATH=/models"
```

By default Cellpose uses `~/.cellpose/models`. Explicit `CELLPOSE_LOCAL_MODELS_PATH` overrides that directory. Missing weights may trigger an upstream download from the mutable `main` branch. The 4.3 downloader disables certificate validation and performs no checksum check. Prefer the pinned host download above. With a read-only cache, missing keys can cause a network attempt or a write error. For `--add_model` or GUI model management create a separate writable personal directory first. Registration copies a file and updates `gui_models.txt`, without proving the checkpoint loads. Never load untrusted scripts, model files, NumPy session data or training lists.

</details>

<details>
<summary>Process images on CPU</summary>

Use a fresh writable copy of your inputs. The examples below use the model mounted above and write outputs in the working tree. The shorter option examples in the notes assume the same `--pretrained_model cpdino-vitb` setting.

```sh
taf-cellpose cellpose --image_path "'data/my image.tif'" \
  --pretrained_model cpdino-vitb --save_png --save_tif --verbose
taf-cellpose cellpose --dir images \
  --pretrained_model cpdino-vitb --save_png --save_outlines --verbose
taf-cellpose cellpose --image_path stack.tif --do_3D --z_axis 0 --channel_axis -1 \
  --pretrained_model cpdino-vitb --save_tif --verbose
```

#### Check axes after loading

Use `--image_path` for one file and `--dir` for directory selection. Inspect the shape returned by `cellpose.io.imread_2D` or `imread_3D` and compare your exports with the source coordinates. A session and a TIFF can agree while both have the wrong shape.

- **2D channels first.** The 4.3 reader already rearranged a 3×112×136 TIFF to 112×136×3. Passing `--channel_axis 0` to `cellpose --image_path first.tif --save_tif` moved the axes again. The command exited 0 with all-background 136×3 masks in both files. Omitting that option for this input restored the expected 112×136 output. Check the loaded array before reusing any axis from the file.
- **Grayscale stacks.** For a Z,Y,X TIFF, `--do_3D --z_axis 0` alone can raise an out-of-range channel error. In the stack example, `--channel_axis -1` selects a reader that adds a singleton channel after X. For four-dimensional arrays that reader can infer channels from the smallest dimension. Check the inferred order for each layout.
- **Short stacks.** A three-slice mask from the example had the same shape and values as the session, yet the TIFF reported one RGB page with three samples per pixel and axes `SYX`. Check the session, TIFF tags and how your reader distinguishes depth from colour. If necessary, save a separate copy with explicit spatial axes and reopen it in the target application.

#### Protect files and check each export

Use new writable directories and backup copies. Check the permissions of existing files as well as their parent directories. Compare bytes, decoded labels and dimensions with the current session. Reusing names can mix results from different runs.

**Where exports go.** With no `--savedir`, `cellpose --image_path p.tif --save_tif --dir_above` can overwrite `./p_cp_masks.tif` on exit 0 and leave `../p_cp_masks.tif` stale. The same applies to `./p.tif` and files directly selected by `--dir .`. Cellpose takes two parent steps on the file path as written before resolving it. From the directory containing `images`, `images/p.tif` places the mask above `images`, as does an absolute path to that file. Check both locations and protect old files.

For a predictable destination, create an empty directory, mount it writable and pass its container path to `--savedir`. This overrides `--dir_above`. Omit `--output_name` for a single image. A nonexistent directory fails before inference. With `--dir` and `--savedir` pointing to the same directory, Cellpose keeps the default mask suffix.

**Empty arguments.** In command mode the wrapper drops the empty shell argument in `--savedir ''`. Cellpose sees a missing value and exits 2 before writing a session. Direct native invocation preserves that empty argument. The spelling `--savedir=` also passes an empty value through the wrapper. This selects the working directory, even with `--dir_above`. Combining that empty value with `--output_name` can fail in `samefile` after replacing the session for either a single image or directory input.

Under the selected directory, `--in_folders` groups masks, flows, image outlines and text outlines in `masks/`, `flows/`, `outlines/` and `txt_outlines/`. Plots stay at the top of that directory. Sessions and ROI ZIPs still go beside each input when written.

| Invocation | 4.3 behaviour and a safer choice |
| --- | --- |
| `cellpose --image_path p.tif --save_tif --savedir out --output_name _mask` | Even with a writable existing `out`, the command can overwrite `p_seg.npy` next to the input, then exit 1 in `samefile` with a `TypeError`. No new `out/p_mask.tif` is written. `--no_npy` preserves the old session but the export still fails. Existing mask files may survive unchanged. |
| Single file, one naming option | Use just `--savedir out` for `out/p_cp_masks.tif` or just `--output_name _mask` for `p_mask.tif` beside the image. Both can overwrite existing files. With `--dir images`, a distinct existing output directory and a custom suffix worked together. |
| `--save_png`, `--save_tif`, `--save_txt` or `--save_flows` | Each enables the export branch affected by the single-file naming fault. `--no_npy` suppresses the usual `*_seg.npy` write only. `--save_rois` runs separately and ordinarily writes `*_rois.zip` beside the input. An earlier export error can prevent it. |
| `--save_mpl` and `--save_outlines` | Neither alone opens the export branch. For nonempty 2D images request outlines with `--save_tif` or `--save_png`. TIFF plus `--save_mpl` can exit 0 with no plot. For RGB use `--save_png --save_mpl` and check `*_cp_output*.png`. Plotting requires PNG output to be enabled, Matplotlib and a suitable layout. Use TIFF for 3D masks. |
| `--save_png --save_tif` | An unwritable `*_cp_masks.png` can remain stale on exit 0 while the session and `*_cp_masks.tif` update. A permission warning appeared with a 0400 file and was absent with a read-only file mount. Check stderr, verify fresh bytes and decode both masks. A writable copy allowed the PNG to update. |
| Empty masks and ROI export | `io.save_masks` and `io.save_rois` can leave an old PNG, plot, outline, text, flow file or ROI ZIP while a newly written TIFF contains only zeros. Use unique names and inspect the mask before accepting any sidecar. Compare actual ZIP members with label IDs, since empty contours can be skipped. |

#### Prepare crops and train

Use `taf-cellpose python -m cellpose.gui.make_train --help` for the native slice generator. Choose `--tiff_masks` with `name_masks.tif` or `--seg_masks` with `name_seg.npy`. Work on lowercase `name.tif` copies and avoid other occurrences of `.tif` in the path. The lookup uses literal string replacement.

- With `--tiff_masks` and `upper.TIF`, 4.3 can silently read the source image as its own labels even when `upper_masks.tif` exists. All three sessions had incorrect labels on exit 0. The same image bytes in a lowercase pair produced the expected labels. A missing companion can instead yield a warning and only unlabelled crops on exit 0.
- For Z,Y,X TIFF stacks read with a final channel, use `--z_axis 0 --channel_axis -1`. A conversion error can be printed while the program continues writing crops from the original array. Reject the affected run. Check the YX, ZY and ZX files in `train/` against the source planes and labels before reuse.
- Use `cellpose --train --dir` with image and mask pairs. A single `--image_path` cannot train. With `--train --dir data --file_list new.npy` a valid `train_files` list and matching flows reached a `channel_axis` argument error in `_get_batch` after the save path was announced. No new checkpoint was written. Avoid list mode in 4.3. Check for sidecar flow files and reload the new checkpoint from `models/`. Recheck normalization, gradients and outputs before comparing versions.

#### Other upstream entry points

**BioImage.IO model export fails in 4.3.** `taf-cellpose python -m cellpose.export --help` works. The [official export step](https://github.com/MouseLand/cellpose/blob/v4.3/docs/models.rst) writes under `/opt/cellpose/lib/python3.12/site-packages/models/<weight-stem>/`, independently of the working directory and model cache. A read-only installation fails at directory creation. Missing `rgb_3D.tif` can trigger an HTTP download. With a private writable mount and a local test image, `convert_image` received `channel_axis` twice and failed before loading weights. An existing `cellpose_model.zip` remained unchanged. Avoid this exporter, keep shared installations protected and never upload an unverified file. Packaging beyond this error and website upload were not tested.

**Dask configuration.** The Python API `cellpose.contrib.distributed_segmentation.myLocalCluster` overwrites `~/.config/dask/distributed_cellpose_dask_config.yaml` at startup and removes it on normal context exit by default. `persist_config=True` retains the replacement. Back up existing settings, use a private writable HOME, create `~/.config/dask` and set a fresh `config_name`. Local checks used only an isolated loopback worker and synthetic Zarr arrays.

</details>

### TAFFISH help

```sh
taf-cellpose-v4.3-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/cellpose/4.3-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Graphical Interface

To view your own image, replace `--demo` with `-- image.tif`. Save edits in the mounted working directory before closing the window or pressing Ctrl-C.

### Open the official GUI in your browser

Choose **one** of the following commands in a fresh terminal. Docker and Podman map host port 8765 to HTTP port 5801 on the private container network. Publish only on host loopback. Apptainer normally shares the host network. Use a free display and two free ports and bind the helper itself to loopback. In all cases the desktop is unencrypted and allows control of the session. Use a trusted host and trusted local users.

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  taf-cellpose cellpose-gui --host-port 8765 --demo
```

```sh
TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  taf-cellpose cellpose-gui --host-port 8765 --demo
```

```sh
TAFFISH_CONTAINER_BACKEND=apptainer \
  taf-cellpose env HOME="$HOME" cellpose-gui --bind-address 127.0.0.1 \
    --port 8765 --host-port 8765 --vnc-port 8810 --display :175 --demo
```

1. Keep the foreground terminal open. The start message gives the host URL, tunnel, stop key and temporary log location. For remote work run `ssh -N -L 8765:127.0.0.1:8765 user@server` locally. VNC has no password by default. `--password` adds authentication without TLS and can expose the value in process arguments or history. Keep remote access inside SSH.
2. Wait for `Cellpose GUI is ready.` and open [the noVNC desktop](http://127.0.0.1:8765/vnc.html?autoconnect=1&resize=scale). The helper checks the application window, desktop services, HTTP page and VNC handshake. Model computations and user data still need separate verification.
3. For a file replace `--demo` with `-- image.tif` or `--zstack -- stack.tif`. The generated 3D demo uses `--zstack --demo`. In the 3D window try the **ortho** checkbox. Viewing, manual editing and export work without model weights. For inference include the verified model mount and environment variable in the same backend run arguments.
4. Save to the mounted working directory before closing the Qt window or pressing Ctrl-C in the terminal. The managed helper stops its desktop and returns 130 on Ctrl-C or 143 on TERM through the attached Docker or Podman runtime, or through the foreground Apptainer job group. The internal temporary directory is removed on shutdown. Startup failures show component log tails. Check the port mapping, display number, cache permissions and logs if startup fails.

On Apptainer keep an interactive job-control shell and its terminal open. Close the Qt window normally or use Ctrl-C. For automated TERM handling, signal the foreground job group while keeping its controlling shell alive. Targeting the Apptainer `starter` process alone failed to forward TERM. The helper catches HUP, preserves an earlier stop request and tries stderr if stdout is closed. Forced termination or losing the terminal can still interrupt message delivery or cleanup. Check the process tree, both listening ports, the display lock and socket and the printed session directory after interrupted shutdown. Avoid removing shared X11 objects or unrelated files.

The virtual desktop defaults to 1440×1000. The main window fills it. Browser scaling keeps the aspect ratio, so a wide or tall viewport can have unused margins. Use `taf-cellpose cellpose-gui --help` for display, geometry, HTTP/VNC ports, URL and timeout options. Allow 90 seconds by default. The displayed `--host-port` must match your mapping. Publishing a port or mapping a different number does not change what the helper prints.

The upstream bare `taf-cellpose` and `taf-cellpose -- --Zstack` expect an existing X desktop and local logo/help assets or network access. They can abort without a display. The internal `cellpose-gui-launcher` starts Qt with packaged assets and still needs X. The managed `cellpose-gui` wraps the official windows with Xvfb, twm, x11vnc, Websockify and noVNC. It stores per-session logs under a private `/tmp` directory. Qt and Cellpose can also store preferences, help assets, logging and caches in the mounted home directory. Protect the home and working directory from untrusted access.

#### From a source checkout

Use the generated wrapper for long sessions to see the startup announcement and deliver signals directly to the runtime. In a separate development test with TAFFISH 0.13.0, `taf run` showed no live startup text while the port was already open. Ctrl-C returned 1 and left the attached container running. We stopped that container separately. For a locally built candidate image use these commands at the project root.

```sh
taf build
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
  target/taf-cellpose-v4.3-r1 cellpose-gui --host-port 8765 --demo
```

## Inputs and Outputs

For local images and stacks, work on fresh writable copies. By default, the command-line tool saves a `*_seg.npy` file beside the input. ROI ZIP files also stay beside the input, even when other exports go elsewhere.

## Technical Details

Release: [v4.3-r1](https://github.com/taffish/cellpose/tree/v4.3-r1) · [Package manifest](https://github.com/taffish/cellpose/blob/1e8cfa94a7f909055fa8d8a16f389aee7a1e8cd6/taffish.toml) · Image: `ghcr.io/taffish/cellpose:4.3-r1`

<details>
<summary>Package overview</summary>

TAFFISH `cellpose` 4.3-r1 packages [MouseLand Cellpose 4.3](https://github.com/MouseLand/cellpose/releases/tag/v4.3) for CPU image analysis. Use the native command line, run a Python script, or work with the official Qt windows in a browser. The managed desktop can display and edit images offline without model weights.

| Package | Value |
| --- | --- |
| Kind and command | Tool • `taf-cellpose` |
| Image | `ghcr.io/taffish/cellpose:4.3-r1` |
| Platforms | Native `linux/amd64` and `linux/arm64` |
| Source | [v4.3 commit](https://github.com/MouseLand/cellpose/tree/9a86c9a448a3066be859638aebe8d042fc4ca14b) and [PyPI wheel](https://pypi.org/project/cellpose/4.3/) |
| Terms | Apache-2.0 packaging, BSD-3-Clause Cellpose software, separate component and data terms below |

</details>

<details>
<summary>Runtime, scope and verification</summary>

| Capability | Provider and checks | Limits |
| --- | --- | --- |
| CLI, Python, training | Official `cellpose[all]` wheel, Python 3.12, CPU PyTorch 2.13.0 and TorchVision 0.28.0 | No CUDA, ROCm, device wiring, datasets or Jupyter service |
| CellposeDINO | DINOv3 code at [a044468](https://github.com/facebookresearch/dinov3/tree/a044468d1846ac62ccf5ca3103fc500881fbeffe) plus separately verified weights | Independent DINOv3 research launchers and SLURM jobs are outside the Cellpose runtime. The optional Git probe can report N/A. System `cp` is available for checkpoint copies. |
| Images and labels | TIFF, PNG, JPEG, ND2, NRRD, Zarr, PyArrow, BioImage.IO, ROI, Matplotlib and scikit-image | Local TIFF, PNG, NRRD, mask, flow, ROI and Zarr checks use synthetic arrays. The local BioImage.IO model exporter fails as described above. Instrument-specific ND2 files and remote services require separate validation. |
| Distributed processing | Dask, distributed, jobqueue and upstream adapters | Cluster configuration, authentication, schedulers such as `scontrol` and remote data are external |
| Desktop | PyQt6, software rendering, packaged official logos/help images, Xvfb, twm with core fonts, x11vnc, Websockify 0.13.0, noVNC 1.7.0 | Keep all host endpoints private. Reading external resources, remote data, model downloads or external integrations can require network access. |

The Dockerfile pins the Python base manifest, Cellpose artifacts, DINOv3, noVNC and CPU wheel hashes. System packages resolve against live Debian indexes. The constrained Python installation uses live distribution indexes. Exact package records, source identities and license copies are under `/opt/cellpose/share/doc/`. Rebuilding against a changed index can change the result. Recheck inputs and the complete runtime after any rebuild.

Native local Docker images measured about 2.12 GB on amd64 and 1.94 GB on arm64. These sizes include the full Python, Qt, Torch and image-processing dependencies. On arm64, Torch accounts for about 428 MiB, PyQt6 202 MiB, PyArrow 130 MiB and SciPy 71 MiB. Multi-stage construction avoids shipping build caches, apt indexes, selected package tests, development headers and static libraries. Keep space for a separate model cache, temporary files and outputs. Large stacks and training can need tens of gigabytes of memory. CPU inference can take minutes even for a small image.

The manifest defines ten offline tests plus a combined command inventory. Coverage includes source identity, imports, mask and flow conversion, local file formats, distributed arrays, real Qt export, separate managed 2D and 3D sessions, interruption, invalid options and a failing window manager. Build-time probes are limited to imports, identity, commands and runtime libraries. Real model inference, browser actions and terminal signals need separate runtime checks. Synthetic engineering fixtures give no evidence of biological accuracy, throughput or suitability for your study.

#### Validation scope

The original 11 representative engineering tasks passed in their tested configurations. These covered command dispatch, single images, directories, 3D stacks, data APIs, training and reload, slice generation, model handling, native Qt and the managed 2D and 3D desktops. Including the official BioImage.IO model export brings the result to **11 of 12**, with that export failing. The examples above also document failures within otherwise working tasks. Native and wrapped 4.3 commands showed the same failures in the paired checks. No upstream behaviour was changed.

Native runtime checks covered Docker and Podman on arm64, plus Docker, Podman and Apptainer on amd64. The additional paired reproductions used amd64 Docker. The offline command inventory, ten manifest tests, desktop lifecycle checks and individual counterexamples are separate from the task count.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: BSD-3-Clause.

The TAFFISH packaging uses Apache-2.0. The [Cellpose license](https://github.com/MouseLand/cellpose/blob/v4.3/LICENSE) is BSD-3-Clause. Review [DINOv3’s own agreement](https://github.com/facebookresearch/dinov3/blob/a044468d1846ac62ccf5ca3103fc500881fbeffe/LICENSE.md) before use or redistribution. The image retains that agreement at `/opt/cellpose/share/doc/dinov3/LICENSE.md`. Distribution of those materials must carry its terms and a copy of the agreement. Acknowledge their use in applicable research publications. Qt, noVNC, Websockify and other dependencies retain their own terms.

The [model card](https://huggingface.co/mouseland/cellpose-sam) lists BSD-3-Clause. [Upstream](https://github.com/MouseLand/cellpose/blob/v4.3/README.md) identifies the training data and annotated dataset as CC-BY-NC. Assess model, data and site-sharing permissions separately.

For Cellpose-SAM cite Pachitariu M, Rariden M and Stringer C, [Cellpose-SAM: superhuman generalization for cellular segmentation](https://doi.org/10.1101/2025.04.28.651001), bioRxiv (2025). For training and other methods see the [upstream citation guide](https://github.com/MouseLand/cellpose/blob/v4.3/README.md#citation), [documentation](https://cellpose.readthedocs.io/), [GUI guide](https://cellpose.readthedocs.io/en/latest/gui.html) and [model reference](https://cellpose.readthedocs.io/en/latest/models.html).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
