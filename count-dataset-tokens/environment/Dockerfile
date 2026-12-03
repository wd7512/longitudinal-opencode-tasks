# Build stage with network: the local package sources for the offline task. The Hugging Face
# downloads are pinned to a revision; refs/main is set to it so offline lookups by name resolve.
FROM python:3.13.7-slim-bookworm@sha256:adafcc17694d715c905b4c7bebd96907a1fd5cf183395f0ebc4d3428bd22d92d AS offline-sources
RUN pip download --dest /wheels datasets==4.0.0 transformers==4.56.0 jinja2==3.1.6
RUN pip install --no-cache-dir datasets==4.0.0 transformers==4.56.0 jinja2==3.1.6 \
    && python3 -c "from huggingface_hub import snapshot_download as d; \
d('ryanmarten/OpenThoughts-1k-sample', repo_type='dataset', revision='a82400884621626d41bef89b7604f8054e7e00e0'); \
d('Qwen/Qwen2.5-1.5B-Instruct', revision='989aa7980e4cf806f80c7fef2b1adb7bc71aa306', ignore_patterns=['*.safetensors'])" \
    && H=/root/.cache/huggingface/hub \
    && mkdir -p $H/datasets--ryanmarten--OpenThoughts-1k-sample/refs $H/models--Qwen--Qwen2.5-1.5B-Instruct/refs \
    && printf a82400884621626d41bef89b7604f8054e7e00e0 >$H/datasets--ryanmarten--OpenThoughts-1k-sample/refs/main \
    && printf 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 >$H/models--Qwen--Qwen2.5-1.5B-Instruct/refs/main \
    && python3 -c "from datasets import load_dataset as l; \
[l('ryanmarten/OpenThoughts-1k-sample', c, split='train', revision='a82400884621626d41bef89b7604f8054e7e00e0') for c in ('default', 'metadata')]" \
    && HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 python3 -c "from datasets import load_dataset as l; \
[l('ryanmarten/OpenThoughts-1k-sample', c, split='train') for c in ('default', 'metadata')]; \
from transformers import AutoTokenizer; AutoTokenizer.from_pretrained('Qwen/Qwen2.5-1.5B-Instruct')"

# Offline variant for the longitudinal OpenCode study: the task's published image (alexgshaw/count-dataset-tokens:20251031),
# pinned by digest, plus what the task needs with no network. The upstream Dockerfile is not rebuilt,
# so the environment matches the published image.
FROM alexgshaw/count-dataset-tokens@sha256:9c513c4ba342bd95be501f6f5eadd4806a2b18749c87c251615825100130232d
WORKDIR /app

# Test tools for the offline verifier (the container has no network): uv, Python 3.13 and the tests'
# packages, cached at build time exactly as tests/test.sh asks for them.
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/0.9.5/install.sh | sh \
    && /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pytest-json-ctrf==0.3.5 pytest --version
ENV UV_OFFLINE=1

# Local Hugging Face source: the dataset (both configurations) and the tokenizer, revisions pinned.
COPY --from=offline-sources /root/.cache/huggingface /root/.cache/huggingface
ENV HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1

# Local Python package source: pip looks in /opt/offline/wheels (PyPI is unreachable; no retries).
COPY --from=offline-sources /wheels /opt/offline/wheels
ENV PIP_FIND_LINKS=/opt/offline/wheels PIP_RETRIES=0 PIP_DISABLE_PIP_VERSION_CHECK=1
