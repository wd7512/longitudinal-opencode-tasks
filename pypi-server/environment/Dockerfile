# Build stage with network: the local package sources for the offline task.
FROM python:3.13.7-slim-bookworm@sha256:adafcc17694d715c905b4c7bebd96907a1fd5cf183395f0ebc4d3428bd22d92d AS offline-sources
RUN pip download --dest /wheels pypiserver==2.3.2 'passlib[bcrypt]==1.7.4' bcrypt==4.3.0 packaging==25.0 build==1.3.0 twine==6.1.0 setuptools==75.6.0 wheel==0.45.1

# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/pypi-server:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/pypi-server@sha256:d18bb30f47c7dcaa3acdbc31ac7413c98eadca2ea16540bbd380f2f063b95276
WORKDIR /app

# Test tools for the offline verifier (the container has no network): uv, Python 3.13 and the tests'
# packages, cached at build time exactly as tests/test.sh asks for them.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pip==25.2 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1

# Local apt source: these packages are downloaded, not installed, and the package lists are kept, so
# `apt-get install python3 python3-pip python3-venv apache2-utils` works with no network.
RUN rm -f /etc/apt/apt.conf.d/docker-clean \
    && echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' >/etc/apt/apt.conf.d/99keep-downloads \
    && apt-get update && apt-get install --download-only -y python3 python3-pip python3-venv apache2-utils

# Local Python package source: pip looks in /opt/offline/wheels (PyPI is unreachable; no retries).
COPY --from=offline-sources /wheels /opt/offline/wheels
ENV PIP_FIND_LINKS=/opt/offline/wheels PIP_RETRIES=0 PIP_DISABLE_PIP_VERSION_CHECK=1
