# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/count-dataset-tokens:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/count-dataset-tokens@sha256:9c513c4ba342bd95be501f6f5eadd4806a2b18749c87c251615825100130232d
WORKDIR /app

# Offline task (no network): the libraries, the dataset (both configurations) and the tokenizer are in the
# Hugging Face cache at build time. Revisions are pinned.
RUN pip install --no-cache-dir datasets==4.0.0 transformers==4.56.0 jinja2==3.1.6
RUN python3 -c "from huggingface_hub import snapshot_download as d; \
d('ryanmarten/OpenThoughts-1k-sample', repo_type='dataset', revision='a82400884621626d41bef89b7604f8054e7e00e0'); \
d('Qwen/Qwen2.5-1.5B-Instruct', revision='989aa7980e4cf806f80c7fef2b1adb7bc71aa306', ignore_patterns=['*.safetensors'])"
ENV HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
RUN python3 -c "from datasets import load_dataset as l; \
[l('ryanmarten/OpenThoughts-1k-sample', c, split='train') for c in ('default', 'metadata')]; \
from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('Qwen/Qwen2.5-1.5B-Instruct')"

# Offline task (no network, verifier included): the test tools are installed at build time.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1
