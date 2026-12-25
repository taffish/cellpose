cellpose 4.3-r1
Segment images and stacks on CPU, train on labelled pairs or edit masks in Qt.
Usage: taf-cellpose [COMMAND] [ARGS...]
  Inspect the wrapper with taf-cellpose --help or taf-cellpose --version.
  Try taf-cellpose --compile cellpose --version. For upstream use taf-cellpose -- --help or -- --version.
  taf-cellpose python analysis.py
  taf-cellpose python -m cellpose.gui.make_train --help
  taf-cellpose python -m cellpose.export --help
  taf-cellpose cellpose-gui --help
For spaces use --image_path "'data/my image.tif'". Use simple mount paths.
Only load trusted scripts, models and NPY files. Check terms in the README.

Run inference with a verified model
  Weights are separate. Choose cpsam_v2 (default), cpsam, cpdino or cpdino-vitb.
  Missing files can trigger unchecked downloads. Unknown names can fall back
  to the default. Check the logged path. Create a writable cache for --add_model.
  mkdir cellpose-models
  base=https://huggingface.co/mouseland/cellpose-sam/resolve
  rev=7c61431b5fbb078f3296754bd15d9f51b320f837
  curl -fL "$base/$rev/cpdino-vitb" -o cellpose-models/cpdino-vitb
  echo '3ed4c06a3963ab13ff377d4e2957174aaaf637434eb031ae9931fcbfaf9a217f  cellpose-models/cpdino-vitb' | shasum -a 256 -c -
  Continue only on OK. Mount this new directory read-only.
  export TAFFISH_CONTAINER_BACKEND=docker
  export TAFFISH_DOCKER_RUN_ARGS="-v $PWD/cellpose-models:/models:ro --env CELLPOSE_LOCAL_MODELS_PATH=/models"
  taf-cellpose cellpose --image_path image.tif --pretrained_model cpdino-vitb --save_png --save_tif --verbose
  taf-cellpose cellpose --dir images --pretrained_model cpdino-vitb --save_png --save_outlines --verbose
  taf-cellpose cellpose --image_path stack.tif --do_3D --z_axis 0 --channel_axis -1 \
    --pretrained_model cpdino-vitb --save_tif --verbose
  Use the same flags in TAFFISH_PODMAN_RUN_ARGS or TAFFISH_APPTAINER_RUN_ARGS (--bind for -v).
  Select the matching backend. For isolated Apptainer homes add env HOME="$HOME" before cellpose or python.

Native 4.3 limits also seen through the wrapper
  Back up results. Use fresh writable copies. Check axes after loading.
  The 2D reader can move channels last. --channel_axis 0 on 3x112x136 can silently
  give 136x3 masks. Omit it here and verify 112x136. On grayscale Z,Y,X the stack
  example adds a channel. --z_axis 0 alone can fail. Three slices may be tagged
  RGB. Check Z in the session and TIFF reader.
  cellpose saves *_seg.npy by the input unless --no_npy. With --image_path and
  --save_tif, --save_png, --save_txt or --save_flows, --savedir plus --output_name
  can replace the session then fail. --no_npy leaves the error. Use just a nonempty
  suffix or a fresh writable mount via --savedir. A missing directory fails early.
  Without --savedir, --dir_above with p.tif, ./p.tif or files directly under --dir .
  can overwrite exports here on exit 0 and leave old files above. images/p.tif can
  write above images. Check both. --savedir takes priority. The wrapper drops the
  empty shell word in --savedir '' (missing value, exit 2). --savedir= selects this
  directory but with --output_name can fail after a session write even for --dir.
  --in_folders groups exports except plots. ROI ZIPs stay beside the input.
  Pair --save_outlines with --save_tif or --save_png for nonempty 2D masks.
  TIFF alone gives no plot. For RGB use --save_png --save_mpl. Check *_cp_output*.png.
  Unwritable PNGs may stay stale on exit 0 without warning. Check permissions,
  stderr and fresh bytes. Decode *_cp_masks.png or .tif against the new session.
  Empty masks may leave old PNGs, plots, outlines, text, flows or ROIs. Check --save_rois ZIPs for missing IDs.
  make_train --tiff_masks can silently use .TIF images as labels. Use lowercase
  name.tif and name_masks.tif with no other .tif in paths. Missing masks can yield
  only crops on exit 0. For Z,Y,X read with channels last use --z_axis 0 --channel_axis -1.
  Reject crops after conversion errors. Compare all three views with labels.
  cellpose --train --file_list can fail on channel_axis before saving. Use
  --train --dir with paired files and test the new checkpoint by reloading it.
  Avoid python -m cellpose.export. BioImage.IO export fails on read-only
  site-packages/models. With private write access and rgb_3D.tif it still
  fails on duplicate channel_axis. A missing sample can trigger HTTP.
  Keep shared installs protected. Never upload an old cellpose_model.zip as new.
  cellpose.contrib.distributed_segmentation.myLocalCluster overwrites and by
  default deletes ~/.config/dask/distributed_cellpose_dask_config.yaml. Even
  persist_config=True overwrites. Back up files, create ~/.config/dask in a
  private writable HOME and use a fresh config_name.

View images without model downloads
  Choose one backend and free ports. Run one session at a time.
  TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:8765:5801" \
    taf-cellpose cellpose-gui --host-port 8765 --demo
  TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:8765:5801" \
    taf-cellpose cellpose-gui --host-port 8765 --demo
  TAFFISH_CONTAINER_BACKEND=apptainer \
    taf-cellpose env HOME="$HOME" cellpose-gui --bind-address 127.0.0.1 \
      --port 8765 --host-port 8765 --vnc-port 8810 --display :175 --demo
  Replace --demo with -- image.tif or --zstack -- stack.tif. Add the model
  mount for inference. Bare taf-cellpose and -- --Zstack need X and GUI assets.
  Use loopback. For remote work run ssh -N -L 8765:127.0.0.1:8765 user@server
  After "Cellpose GUI is ready." open this local URL in your browser.
  http://127.0.0.1:8765/vnc.html?autoconnect=1&resize=scale
  Save edits on a mount. Close the window or use Ctrl-C in the terminal.
  Keep the shell and terminal open until shutdown. Logs are temporary.
  On Apptainer TERM to the starter alone or losing the terminal can leave
  processes and files. Check both ports and the display after interruption.
  No password or TLS by default. --password may appear in command history
  and process listings. Use a trusted host with trusted local users.

Allow time and memory. No GPU runtime, datasets or external scheduler included.
See https://github.com/taffish/cellpose and https://cellpose.readthedocs.io/
