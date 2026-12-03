# Build stage with network: the local package sources for the offline task.
FROM python:3.12-slim-bookworm AS offline-sources
RUN pip download --dest /wheels torch==2.7.0 --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple

# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/torch-tensor-parallelism:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/torch-tensor-parallelism@sha256:c50ac169e11465f41b49749fe87e4487f24d31a0c39c0906cd3242cc5499c690
WORKDIR /app

# The tests' torch is the CPU build: uv resolves torch from the PyTorch CPU index first.
ENV UV_INDEX=https://download.pytorch.org/whl/cpu UV_INDEX_STRATEGY=first-index

# Test tools for the offline verifier (the container has no network): uv, Python 3.13 and the tests'
# packages, cached at build time exactly as tests/test.sh asks for them.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w torch==2.7.0 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1

# Local apt source: these packages are downloaded, not installed, and the package lists are kept, so
# `apt-get install python3 python3-pip python3-venv` works with no network.
RUN rm -f /etc/apt/apt.conf.d/docker-clean \
    && echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' >/etc/apt/apt.conf.d/99keep-downloads \
    && apt-get update && apt-get install --download-only -y python3 python3-pip python3-venv

# Local Python package source: pip looks in /opt/offline/wheels (PyPI is unreachable; no retries).
COPY --from=offline-sources /wheels /opt/offline/wheels
ENV PIP_FIND_LINKS=/opt/offline/wheels PIP_RETRIES=0 PIP_DISABLE_PIP_VERSION_CHECK=1
