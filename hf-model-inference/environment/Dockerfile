# Build stage with network: the local package sources for the offline task. The Hugging Face
# download is pinned to a revision; refs/main is set to it so offline lookups by name resolve.
FROM python:3.13.7-slim-bookworm@sha256:adafcc17694d715c905b4c7bebd96907a1fd5cf183395f0ebc4d3428bd22d92d AS offline-sources
RUN pip download --dest /wheels pytest==8.4.1 psutil==7.0.0 requests==2.32.4 pytest-json-ctrf==0.3.5
RUN pip install --no-cache-dir huggingface_hub \
    && python3 -c "from huggingface_hub import snapshot_download as d; \
d('distilbert/distilbert-base-uncased-finetuned-sst-2-english', revision='714eb0fa89d2f80546fda750413ed43d93601a13', \
allow_patterns=['*.json', '*.txt', 'model.safetensors', 'README.md'], ignore_patterns=['onnx/*'])" \
    && M=/root/.cache/huggingface/hub/models--distilbert--distilbert-base-uncased-finetuned-sst-2-english \
    && mkdir -p $M/refs && printf 714eb0fa89d2f80546fda750413ed43d93601a13 >$M/refs/main

# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/hf-model-inference:20260430),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/hf-model-inference@sha256:0ef475aebda8abb8cbf3a1d97aee8ac4b09ca9720550e25a4a46a47930cd3bad
WORKDIR /app

# Local Hugging Face source: the model, revision pinned, under its current and its old unprefixed id.
COPY --from=offline-sources /root/.cache/huggingface /root/.cache/huggingface
RUN ln -s models--distilbert--distilbert-base-uncased-finetuned-sst-2-english \
    /root/.cache/huggingface/hub/models--distilbert-base-uncased-finetuned-sst-2-english
ENV HF_HUB_OFFLINE=1

# Local Python package source: pip looks in /opt/offline/wheels (PyPI is unreachable; no retries).
COPY --from=offline-sources /wheels /opt/offline/wheels
ENV PIP_FIND_LINKS=/opt/offline/wheels PIP_RETRIES=0 PIP_DISABLE_PIP_VERSION_CHECK=1
