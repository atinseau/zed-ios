#!/bin/bash
set -euo pipefail
unset CDPATH
cd "$(dirname "$0")"
umask 077
export HF_HOME="$PWD/.agent-cache" HF_HUB_DISABLE_XET=1 HF_HUB_DISABLE_IMPLICIT_TOKEN=1
export TOKENIZERS_PARALLELISM=false
exec uv run --managed-python --python "$PWD/.venv/bin/python" --with mlx-lm==0.32.2 --with transformers==5.27.1 python agent_local.py
