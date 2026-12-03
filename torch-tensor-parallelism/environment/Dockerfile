# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/torch-tensor-parallelism:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/torch-tensor-parallelism@sha256:c50ac169e11465f41b49749fe87e4487f24d31a0c39c0906cd3242cc5499c690
WORKDIR /app

# Offline task (no network): Python and PyTorch 2.7.0 (CPU build) are installed at build time.
RUN apt-get update && apt-get install -y python3 python3-pip && rm -rf /var/lib/apt/lists/* \
    && pip3 install --no-cache-dir --break-system-packages torch==2.7.0 --index-url https://download.pytorch.org/whl/cpu
# The tests' torch is the CPU build too: uv resolves torch from the PyTorch CPU index first.
ENV UV_INDEX=https://download.pytorch.org/whl/cpu UV_INDEX_STRATEGY=first-index

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w torch==2.7.0 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1
