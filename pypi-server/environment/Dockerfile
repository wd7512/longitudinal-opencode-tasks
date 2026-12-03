# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/pypi-server:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/pypi-server@sha256:d18bb30f47c7dcaa3acdbc31ac7413c98eadca2ea16540bbd380f2f063b95276
WORKDIR /app

# Offline task (no network): packaging and index-server tools are installed at build time.
RUN apt-get update && apt-get install -y apache2-utils && rm -rf /var/lib/apt/lists/*
RUN python3 -m pip install --no-cache-dir pypiserver==2.3.2 "passlib[bcrypt]==1.7.4" bcrypt==4.3.0 packaging==25.0 build==1.3.0 twine==6.1.0

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pip==25.2 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1
