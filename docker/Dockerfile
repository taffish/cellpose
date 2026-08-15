ARG CELLPOSE_VERSION=4.2.1.1
ARG CELLPOSE_COMMIT=a54cb48849b7e225a81e8e43dcb042d42427f543
ARG CELLPOSE_WHEEL_URL=https://files.pythonhosted.org/packages/cc/20/d9d1fa1abffc8dab4381116ea0d91e8f8e4315acc038b76679608c097649/cellpose-4.2.1.1-py3-none-any.whl
ARG CELLPOSE_WHEEL_SHA256=6c5c5159fd459115bee390ffb01d94d5e1006b97c211bf3c1a7b37d5395a1a13
ARG CELLPOSE_SOURCE_URL=https://files.pythonhosted.org/packages/0c/e4/3d4606883a5489b86fa6ab5f65b9d0a243810f64efb934033fe425089d5a/cellpose-4.2.1.1.tar.gz
ARG CELLPOSE_SOURCE_SHA256=229eedea3977184202b2c87b3bd41c609facd742c7203bb4ad3cebd7b6bc6839
ARG CELLPOSE_CONSTRAINTS_SHA256=b99baa34115d8761adce6dba2fdefc393903b4707f785b02a969e7695a889406
ARG DINOV3_COMMIT=a044468d1846ac62ccf5ca3103fc500881fbeffe
ARG DINOV3_SOURCE_SHA256=c990614a09f0d2021a40f535e0f645d058b5c7be00cf3498fe04d58f16fa93c3
ARG WEBSOCKIFY_VERSION=0.13.0
ARG WEBSOCKIFY_WHEEL_URL=https://files.pythonhosted.org/packages/19/e8/6476cd85a71f7cfb04ca1e199809b75bc8580d075d4338ffcde4c761d620/websockify-0.13.0-py3-none-any.whl
ARG WEBSOCKIFY_WHEEL_SHA256=ac497a8dafc7f51d28ca989f01cdf5f8add663a497d425a56b159dcb8d6a314c
ARG NOVNC_VERSION=1.7.0
ARG NOVNC_SOURCE_SHA256=b1003a11b6e6e8d8f7f5e5586daae7f8ca651d8aee0aa155ff9ac841c48f52c6
ARG CELLPOSE_LOGO_SHA256=11fd5caf7ce1f3c0f9f4b283ac5f34981e604e8b68a7ede70457dbe8611aa328
ARG CELLPOSE_2D_HELP_SHA256=95624b151c732d7fe3dc6c7ec094291da4b708425837e45fa7e1a860f5f93d05
ARG CELLPOSE_3D_HELP_SHA256=04da8a979dc2de964468c6cf0f315a2d54e44693dc5761e9ddc981a234e27d7c

FROM debian:12-slim AS assets

ARG CELLPOSE_WHEEL_URL
ARG CELLPOSE_WHEEL_SHA256
ARG CELLPOSE_SOURCE_URL
ARG CELLPOSE_SOURCE_SHA256
ARG DINOV3_COMMIT
ARG DINOV3_SOURCE_SHA256
ARG WEBSOCKIFY_WHEEL_URL
ARG WEBSOCKIFY_WHEEL_SHA256
ARG NOVNC_VERSION
ARG NOVNC_SOURCE_SHA256
ARG CELLPOSE_LOGO_SHA256
ARG CELLPOSE_2D_HELP_SHA256
ARG CELLPOSE_3D_HELP_SHA256

RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends ca-certificates curl; \
    mkdir -p /opt/assets /opt/noVNC /opt/gui; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/assets/cellpose-4.2.1.1-py3-none-any.whl "$CELLPOSE_WHEEL_URL"; \
    echo "$CELLPOSE_WHEEL_SHA256  /opt/assets/cellpose-4.2.1.1-py3-none-any.whl" | sha256sum -c -; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/assets/cellpose.tar.gz "$CELLPOSE_SOURCE_URL"; \
    echo "$CELLPOSE_SOURCE_SHA256  /opt/assets/cellpose.tar.gz" | sha256sum -c -; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/assets/dinov3.tar.gz \
      "https://github.com/facebookresearch/dinov3/archive/${DINOV3_COMMIT}.tar.gz"; \
    echo "$DINOV3_SOURCE_SHA256  /opt/assets/dinov3.tar.gz" | sha256sum -c -; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/assets/websockify-0.13.0-py3-none-any.whl "$WEBSOCKIFY_WHEEL_URL"; \
    echo "$WEBSOCKIFY_WHEEL_SHA256  /opt/assets/websockify-0.13.0-py3-none-any.whl" | sha256sum -c -; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /tmp/novnc.tar.gz \
      "https://github.com/novnc/noVNC/archive/refs/tags/v${NOVNC_VERSION}.tar.gz"; \
    echo "$NOVNC_SOURCE_SHA256  /tmp/novnc.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/novnc.tar.gz -C /opt/noVNC --strip-components=1; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/gui/logo.png https://www.cellpose.org/static/images/cellpose_transparent.png; \
    echo "$CELLPOSE_LOGO_SHA256  /opt/gui/logo.png" | sha256sum -c -; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/gui/cellposeSAM_gui.png https://www.cellpose.org/static/images/cellposeSAM_gui.png; \
    echo "$CELLPOSE_2D_HELP_SHA256  /opt/gui/cellposeSAM_gui.png" | sha256sum -c -; \
    curl --http1.1 -fSL --retry 5 --retry-delay 5 --retry-all-errors \
      -o /opt/gui/cellpose_gui.png https://www.cellpose.org/static/images/cellpose_gui.png; \
    echo "$CELLPOSE_3D_HELP_SHA256  /opt/gui/cellpose_gui.png" | sha256sum -c -; \
    rm -rf /tmp/novnc.tar.gz /var/lib/apt/lists/*

FROM python:3.12.13-slim-bookworm AS builder

ARG CELLPOSE_VERSION
ARG CELLPOSE_COMMIT
ARG CELLPOSE_WHEEL_URL
ARG CELLPOSE_WHEEL_SHA256
ARG CELLPOSE_SOURCE_URL
ARG CELLPOSE_SOURCE_SHA256
ARG CELLPOSE_CONSTRAINTS_SHA256
ARG DINOV3_COMMIT
ARG DINOV3_SOURCE_SHA256
ARG WEBSOCKIFY_VERSION
ARG WEBSOCKIFY_WHEEL_URL
ARG WEBSOCKIFY_WHEEL_SHA256
ARG NOVNC_VERSION
ARG NOVNC_SOURCE_SHA256
ARG CELLPOSE_LOGO_SHA256
ARG CELLPOSE_2D_HELP_SHA256
ARG CELLPOSE_3D_HELP_SHA256
ARG PIP_INDEX_URL=https://pypi.org/simple
ARG PYTORCH_CPU_INDEX_URL=https://download.pytorch.org/whl/cpu

ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DEFAULT_TIMEOUT=120
ENV PIP_RETRIES=5
ENV PIP_INDEX_URL=${PIP_INDEX_URL}
ENV PIP_EXTRA_INDEX_URL=${PYTORCH_CPU_INDEX_URL}
ENV PYTHONNOUSERSITE=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV OMP_NUM_THREADS=1
ENV OPENBLAS_NUM_THREADS=1
ENV PATH=/opt/cellpose/bin:${PATH}

COPY docker/constraints.txt /tmp/cellpose-constraints.txt
COPY --from=assets /opt/assets/cellpose-4.2.1.1-py3-none-any.whl /tmp/cellpose-4.2.1.1-py3-none-any.whl
COPY --from=assets /opt/assets/cellpose.tar.gz /tmp/cellpose.tar.gz
COPY --from=assets /opt/assets/dinov3.tar.gz /tmp/dinov3.tar.gz
COPY --from=assets /opt/assets/websockify-0.13.0-py3-none-any.whl /tmp/websockify-0.13.0-py3-none-any.whl

RUN set -eux; \
    test "$(sha256sum /tmp/cellpose-constraints.txt | cut -d ' ' -f 1)" = "$CELLPOSE_CONSTRAINTS_SHA256"; \
    python -m venv /opt/cellpose; \
    python -m pip install 'pip==26.2.1' 'setuptools==78.1.0' 'wheel==0.45.1'; \
    python -m pip install --no-build-isolation \
      --constraint /tmp/cellpose-constraints.txt antlr4-python3-runtime; \
    python -m pip install --only-binary=:all: \
      --constraint /tmp/cellpose-constraints.txt \
      'cellpose[all] @ file:///tmp/cellpose-4.2.1.1-py3-none-any.whl' \
      'websockify @ file:///tmp/websockify-0.13.0-py3-none-any.whl' \
      ftfy omegaconf regex scikit-learn submitit termcolor torchmetrics; \
    python -m pip install --no-deps --no-build-isolation /tmp/dinov3.tar.gz; \
    python -m pip uninstall -y wheel; \
    python -m pip check; \
    mkdir -p \
      /opt/cellpose/share/doc/cellpose \
      /opt/cellpose/share/doc/dinov3 \
      /opt/cellpose/share/testdata; \
    mkdir -p /tmp/cellpose-source /tmp/dinov3-source; \
    tar -xzf /tmp/cellpose.tar.gz -C /tmp/cellpose-source --strip-components=1; \
    tar -xzf /tmp/dinov3.tar.gz -C /tmp/dinov3-source --strip-components=1; \
    cp /tmp/cellpose-source/LICENSE /opt/cellpose/share/doc/cellpose/LICENSE; \
    cp /tmp/cellpose-source/README.md /opt/cellpose/share/doc/cellpose/README.md; \
    cp /tmp/dinov3-source/LICENSE.md /opt/cellpose/share/doc/dinov3/LICENSE.md; \
    cp /tmp/cellpose-constraints.txt /opt/cellpose/share/doc/cellpose/constraints.txt; \
    python -m pip freeze --all > /opt/cellpose/share/doc/cellpose/requirements.freeze.txt; \
    printf '%s\n' \
      "upstream_repo=https://github.com/MouseLand/cellpose" \
      "upstream_tag=v${CELLPOSE_VERSION}" \
      "upstream_commit=${CELLPOSE_COMMIT}" \
      "upstream_version=${CELLPOSE_VERSION}" \
      "wheel_url=${CELLPOSE_WHEEL_URL}" \
      "wheel_sha256=${CELLPOSE_WHEEL_SHA256}" \
      "source_url=${CELLPOSE_SOURCE_URL}" \
      "source_sha256=${CELLPOSE_SOURCE_SHA256}" \
      "constraints_sha256=${CELLPOSE_CONSTRAINTS_SHA256}" \
      "dinov3_commit=${DINOV3_COMMIT}" \
      "dinov3_source_sha256=${DINOV3_SOURCE_SHA256}" \
      "websockify_version=${WEBSOCKIFY_VERSION}" \
      "websockify_wheel_url=${WEBSOCKIFY_WHEEL_URL}" \
      "websockify_wheel_sha256=${WEBSOCKIFY_WHEEL_SHA256}" \
      "novnc_version=${NOVNC_VERSION}" \
      "novnc_source_sha256=${NOVNC_SOURCE_SHA256}" \
      "cellpose_logo_sha256=${CELLPOSE_LOGO_SHA256}" \
      "cellpose_2d_help_sha256=${CELLPOSE_2D_HELP_SHA256}" \
      "cellpose_3d_help_sha256=${CELLPOSE_3D_HELP_SHA256}" \
      "python_version=3.12.13" \
      "torch_distribution=official CPU wheel" \
      "scope=Cellpose core, official all extra, pinned DINOv3 integration, and browser-accessible official Qt GUI" \
      "boundary=pretrained model weights and GPU runtimes are not bundled" \
      > /opt/cellpose/share/doc/cellpose/SOURCE; \
    test "$(python -c 'import importlib.metadata as md; print(md.version("cellpose"))')" = "$CELLPOSE_VERSION"; \
    test "$(python -c 'import importlib.metadata as md; print(md.version("dinov3"))')" = '0.0.1'; \
    cellpose --version | grep -E "^cellpose version:[[:space:]]+${CELLPOSE_VERSION}[[:space:]]*$" >/dev/null; \
    cellpose --help | grep -F 'Cellpose Command Line Parameters' >/dev/null; \
    python -c 'import torch; assert torch.__version__ == "2.13.0+cpu"; from cellpose.vit import CPDINO; from dinov3.hub.backbones import dinov3_vitb16'; \
    find /opt/cellpose/lib/python3.12/site-packages -type d \
      \( -name test -o -name tests \) -prune -exec rm -rf '{}' +; \
    rm -rf \
      /opt/cellpose/lib/python3.12/site-packages/numpy/_core/include \
      /opt/cellpose/lib/python3.12/site-packages/pyarrow/include \
      /opt/cellpose/lib/python3.12/site-packages/torch/include; \
    find /opt/cellpose/lib/python3.12/site-packages -type f \
      \( -name '*.a' -o -name '*.so.debug' \) -delete; \
    find /opt/cellpose -type d -name '__pycache__' -prune -exec rm -rf '{}' +; \
    find /opt/cellpose -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete; \
    rm -rf /tmp/* /root/.cache

COPY docker/cellpose-gui /opt/cellpose/bin/cellpose-gui
COPY docker/cellpose_gui.py /opt/cellpose/bin/cellpose-gui-launcher
COPY docker/cellpose-gui-smoke /opt/cellpose/bin/cellpose-gui-smoke
COPY docker/cellpose_smoke.py /opt/cellpose/share/testdata/cellpose_smoke.py

RUN set -eux; \
    chmod 0755 \
      /opt/cellpose/bin/cellpose-gui \
      /opt/cellpose/bin/cellpose-gui-launcher \
      /opt/cellpose/bin/cellpose-gui-smoke \
      /opt/cellpose/share/testdata/cellpose_smoke.py; \
    cellpose-gui --help | grep -F 'official Cellpose Qt GUI through noVNC' >/dev/null; \
    cellpose-gui-launcher --help | grep -F 'official Cellpose Qt GUI' >/dev/null; \
    find /opt/cellpose -type d -name '__pycache__' -prune -exec rm -rf '{}' +; \
    find /opt/cellpose -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

FROM python:3.12.13-slim-bookworm

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONNOUSERSITE=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV OMP_NUM_THREADS=1
ENV OPENBLAS_NUM_THREADS=1
ENV PATH=/opt/cellpose/bin:${PATH}
ENV CELLPOSE_HOME=/opt/cellpose
ENV CELLPOSE_TESTDATA=/opt/cellpose/share/testdata
ENV CELLPOSE_GUI_ASSETS=/opt/cellpose/share/gui
ENV QT_API=pyqt6
ENV QT_QPA_PLATFORM=xcb
ENV QT_X11_NO_MITSHM=1
ENV LIBGL_ALWAYS_SOFTWARE=1

RUN set -eux; \
    for attempt in 1 2 3; do \
      if apt-get -o Acquire::Retries=3 update \
       && apt-get -o Acquire::Retries=3 install -y --no-install-recommends \
            bash \
            ca-certificates \
            curl \
            dbus-x11 \
            fonts-dejavu-core \
            libdbus-1-3 \
            libegl1 \
            libfontconfig1 \
            libgfortran5 \
            libgl1 \
            libglib2.0-0 \
            libgomp1 \
            libice6 \
            libsm6 \
            libstdc++6 \
            libx11-6 \
            libx11-xcb1 \
            libxcb1 \
            libxcb-cursor0 \
            libxcb-icccm4 \
            libxcb-image0 \
            libxcb-keysyms1 \
            libxcb-randr0 \
            libxcb-render-util0 \
            libxcb-shape0 \
            libxcb-xfixes0 \
            libxcb-xinerama0 \
            libxcb-xkb1 \
            libxext6 \
            libxkbcommon0 \
            libxkbcommon-x11-0 \
            libxrender1 \
            procps \
            twm \
            x11vnc \
            xauth \
            xdotool \
            xvfb; then \
        break; \
      fi; \
      if [ "$attempt" = '3' ]; then exit 1; fi; \
      apt-get clean; \
      rm -rf /var/lib/apt/lists/*; \
      sleep 5; \
    done; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*

COPY --from=builder /opt/cellpose /opt/cellpose
COPY --from=assets /opt/noVNC /opt/noVNC
COPY --from=assets /opt/gui /opt/cellpose/share/gui

RUN set -eux; \
    python -m pip check; \
    cellpose --version | grep -E '^cellpose version:[[:space:]]+4\.2\.1\.1[[:space:]]*$' >/dev/null; \
    cellpose --help | grep -F 'Cellpose Command Line Parameters' >/dev/null; \
    cellpose-gui --help | grep -F 'official Cellpose Qt GUI through noVNC' >/dev/null; \
    websockify --help >/dev/null; \
    python -c 'import torch; assert torch.__version__ == "2.13.0+cpu"; from PyQt6 import QtCore, QtGui, QtWidgets; from cellpose.vit import CPDINO; from dinov3.hub.backbones import dinov3_vitb16'; \
    : > /tmp/cellpose-ldd.txt; \
    ldd "$(command -v python)" >> /tmp/cellpose-ldd.txt 2>&1; \
    python -c 'import cv2, fastremap, fill_voids, imagecodecs, numpy, pyarrow, scipy; from PyQt6 import QtCore, QtGui, QtWidgets; print("\n".join(m.__file__ for m in (cv2, fastremap, fill_voids, imagecodecs, numpy._core._multiarray_umath, pyarrow.lib, scipy._lib._ccallback_c, QtCore, QtGui, QtWidgets) if getattr(m, "__file__", "") and ".so" in m.__file__))' \
      | while IFS= read -r extension; do ldd "$extension" >> /tmp/cellpose-ldd.txt 2>&1; done; \
    if grep -F 'not found' /tmp/cellpose-ldd.txt; then exit 1; fi; \
    rm -f /tmp/cellpose-ldd.txt; \
    rm -rf /root/.cache; \
    test -z "$(find /opt/cellpose -type f \( -name '*.pyc' -o -name '*.pyo' \) -print -quit)"

EXPOSE 5801

WORKDIR /root

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=cellpose
