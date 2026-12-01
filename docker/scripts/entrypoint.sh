#!/bin/bash
set -e

if [ "${DOWNLOAD_MODEL:-true}" = "true" ]; then
    if [ "${MODEL_REPO_ID:-${REPO_ID:-hexgrad/Kokoro-82M-v1.1-zh}}" = "hexgrad/Kokoro-82M" ]; then
        python download_model.py --output api/src/models/v1_0
    else
        python download_model.py --output api/src/models/v1_1_zh --voices-output api/src/voices/v1_1_zh
    fi
fi

exec python -m uvicorn api.src.main:app --host "${HOST:-0.0.0.0}" --port "${PORT:-8880}" --log-level debug