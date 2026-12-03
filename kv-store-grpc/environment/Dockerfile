# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/kv-store-grpc:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/kv-store-grpc@sha256:3399400800dcb207634daa42bc1b052e831e285cc9d221eea66c47bc0fc79791
WORKDIR /app

# Offline task (no network): grpcio and grpcio-tools are installed at build time.
RUN pip install --no-cache-dir grpcio==1.73.0 grpcio-tools==1.73.0

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN pip install --no-cache-dir pytest==8.4.2 requests==2.32.5 psutil==7.0.0 pytest-json-ctrf==0.3.5
