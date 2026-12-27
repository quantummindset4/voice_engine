ARG UV_VERSION

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv_source

FROM ubuntu@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391

ARG PYTHON_VERSION
ARG VENV_PATH

ENV DEBIAN_FRONTEND=noninteractive
ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python
ENV UV_HTTP_TIMEOUT=300
ENV UV_LINK_MODE=copy
ENV PYTHONUNBUFFERED=1

# System dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        git \
        ffmpeg \
        libsndfile1 \
        build-essential && \
    rm -rf /var/lib/apt/lists/*

# Pinned UV package manager
COPY --from=uv_source /uv /uvx /usr/local/bin/

# Exact Python environment
ENV VIRTUAL_ENV=${VENV_PATH}
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"

RUN --mount=type=cache,target=/root/.cache/uv \
    uv python install "${PYTHON_VERSION}" && \
    uv venv --python "${PYTHON_VERSION}" "${VIRTUAL_ENV}"

# Verified dependency inventory
COPY requirements.lock.txt /tmp/requirements.lock.txt

# Separate CUDA-specific PyTorch packages
RUN grep -vE '^(torch|torchaudio)==' \
    /tmp/requirements.lock.txt \
    > /tmp/requirements-other.txt

# Install the exact captured dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install \
        --python "${VIRTUAL_ENV}/bin/python" \
        --no-deps \
        --index-url https://pypi.org/simple \
        -r /tmp/requirements-other.txt

# Install CUDA 12.4 PyTorch binaries
RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install \
        --python "${VIRTUAL_ENV}/bin/python" \
        --no-deps \
        --index-url https://download.pytorch.org/whl/cu124 \
        torch==2.6.0+cu124 \
        torchaudio==2.6.0+cu124

# Validate installed dependencies
RUN uv pip check --python "${VIRTUAL_ENV}/bin/python"

# Validate runtime imports
RUN python --version && \
    python -c "import torch, torchaudio; print('Torch:', torch.__version__); print('TorchAudio:', torchaudio.__version__); print('CUDA runtime:', torch.version.cuda)"

WORKDIR /studio

CMD ["bash"]
