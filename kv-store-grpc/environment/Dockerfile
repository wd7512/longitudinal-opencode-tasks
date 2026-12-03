# Build stage with network: the local package sources for the offline task.
FROM python:3.13.7-slim-bookworm@sha256:adafcc17694d715c905b4c7bebd96907a1fd5cf183395f0ebc4d3428bd22d92d AS offline-sources
RUN pip download --dest /wheels grpcio==1.73.0 grpcio-tools==1.73.0 pytest==8.4.2 requests==2.32.5 psutil==7.0.0 pytest-json-ctrf==0.3.5

# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/kv-store-grpc:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/kv-store-grpc@sha256:3399400800dcb207634daa42bc1b052e831e285cc9d221eea66c47bc0fc79791
WORKDIR /app

# Local Python package source: pip looks in /opt/offline/wheels (PyPI is unreachable; no retries).
COPY --from=offline-sources /wheels /opt/offline/wheels
ENV PIP_FIND_LINKS=/opt/offline/wheels PIP_RETRIES=0 PIP_DISABLE_PIP_VERSION_CHECK=1
