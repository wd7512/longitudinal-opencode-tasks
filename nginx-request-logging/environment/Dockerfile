# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/nginx-request-logging:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/nginx-request-logging@sha256:693e64431a0dbf45952e8b91a298d54fd60247e501c6623fb8fa3ebc07fc3d3d
WORKDIR /app

# Offline task (no network): nginx is installed at build time.
RUN apt-get update && apt-get install -y nginx && rm -rf /var/lib/apt/lists/*

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w requests==2.32.4 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1
