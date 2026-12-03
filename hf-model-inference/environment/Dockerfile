# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/hf-model-inference:20260430),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/hf-model-inference@sha256:0ef475aebda8abb8cbf3a1d97aee8ac4b09ca9720550e25a4a46a47930cd3bad
WORKDIR /app

# Offline task (no network): the model is in the Hugging Face cache at build time (revision pinned), under
# both its current id and its old unprefixed id.
RUN python3 -c "from huggingface_hub import snapshot_download as d; \
d('distilbert/distilbert-base-uncased-finetuned-sst-2-english', revision='714eb0fa89d2f80546fda750413ed43d93601a13', \
allow_patterns=['*.json', '*.txt', 'model.safetensors', 'README.md'], ignore_patterns=['onnx/*'])" \
    && cd /root/.cache/huggingface/hub \
    && ln -s models--distilbert--distilbert-base-uncased-finetuned-sst-2-english models--distilbert-base-uncased-finetuned-sst-2-english
ENV HF_HUB_OFFLINE=1

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN pip install --no-cache-dir pytest==8.4.1 psutil==7.0.0 requests==2.32.4 pytest-json-ctrf==0.3.5
