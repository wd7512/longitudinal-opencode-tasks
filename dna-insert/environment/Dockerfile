# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/dna-insert:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/dna-insert@sha256:4dd8760694e355de85ecf03605cb487ccdb33322f6afad513d2920829baa33b2
WORKDIR /app

# Offline task (no network): the tools the task needs (EMBOSS, primer3) are installed at build time.
RUN apt-get update && apt-get install -y emboss primer3 && rm -rf /var/lib/apt/lists/*

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1
