#!/bin/bash
set -euo pipefail

APP_MODULE=${APP_MODULE:-sarpoy_api.main:app}
HOST=${HOST:-0.0.0.0}
PORT=${PORT:-8000}

exec uvicorn "${APP_MODULE}" --host "${HOST}" --port "${PORT}"
