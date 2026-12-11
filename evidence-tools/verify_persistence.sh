#!/usr/bin/env bash
set -euo pipefail
docker run --name lab-standalone-check food11-mlflow:standalone sh -c 'echo disposable > /mlflow-data/standalone-check'
docker rm lab-standalone-check
docker run --rm food11-mlflow:standalone sh -c 'test ! -e /mlflow-data/standalone-check && echo "Standalone writable-layer marker disappeared"'
registry() { uv run python -c 'from mlflow import MlflowClient; c=MlflowClient("http://127.0.0.1:5000"); print(c.get_model_version_by_alias("food11","champion").version)'; }
before=$(registry)
docker compose down
docker compose up -d --wait mlflow
after=$(registry)
printf 'Champion before=%s after=%s\n' "$before" "$after"
test "$before" = "$after"
docker compose down -v
docker compose up -d --wait mlflow
uv run python -c 'from mlflow import MlflowClient; c=MlflowClient("http://127.0.0.1:5000"); assert not c.search_registered_models(); print("Registry empty after down -v")'
