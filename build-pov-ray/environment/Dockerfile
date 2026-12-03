# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/build-pov-ray:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/build-pov-ray@sha256:874baf49341e2853a15a9184e308c7eb632e97f434359fcff2891c6e5ca1b39b
WORKDIR /app

# The POV-Ray 2.2 source archives, from https://www.povray.org/ftp/pub/povray/Old-Versions/Official-2.2/
COPY sources/ /app/sources/

# Test tools for the offline verifier (the container has no network): uv, Python 3.13 and the tests'
# packages, cached at build time exactly as tests/test.sh asks for them.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pillow==11.1.0 -w numpy==2.3.1 -w scikit-image==0.25.0 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1

# Local apt source: these packages are downloaded, not installed, and the package lists are kept, so
# `apt-get install build-essential ncompress` works with no network.
RUN rm -f /etc/apt/apt.conf.d/docker-clean \
    && echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' >/etc/apt/apt.conf.d/99keep-downloads \
    && apt-get update && apt-get install --download-only -y build-essential ncompress
