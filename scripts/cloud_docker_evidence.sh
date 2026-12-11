#!/usr/bin/env bash
set -euo pipefail
mkdir -p evidence/cloud
out=evidence/cloud/docker-observations.txt
exec > >(tee "$out") 2>&1
trap 'docker compose logs --no-color || true; docker compose down || true' EXIT
docker build -t food11-api:lab-multistage .
docker build -f Dockerfile.naive -t food11-api:lab-naive .
docker image ls food11-api
for img in food11-api:lab-naive food11-api:lab-multistage; do
  docker image inspect "$img" --format '{{.RepoTags}} size_bytes={{.Size}}'
  docker history --no-trunc "$img"
done
docker compose build mlflow
image=$(docker compose images -q mlflow | head -1)
docker run --name lab-standalone-check "$image" sh -c 'echo disposable > /mlflow-data/standalone-check'
docker rm lab-standalone-check
docker run --rm "$image" sh -c 'test ! -e /mlflow-data/standalone-check && echo "Standalone writable-layer marker disappeared"'
docker compose up -d --build inference frontend
for i in $(seq 1 90); do
  if docker compose exec -T inference python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/health').read())"; then break; fi
  if [ "$i" = 90 ]; then exit 1; fi
  sleep 3
done
docker compose ps
fixture=$(find data/food11_processed_mini/validation/Bread -type f -print -quit)
[ -n "$fixture" ]
predict() {
  docker compose exec -T inference python -c 'import sys, urllib.request; b=sys.stdin.buffer.read(); body=b"--lab\r\nContent-Disposition: form-data; name=\"file\"; filename=\"bread.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n"+b+b"\r\n--lab--\r\n"; req=urllib.request.Request("http://localhost:8000/predict",data=body,headers={"Content-Type":"multipart/form-data; boundary=lab"}); print(urllib.request.urlopen(req).read().decode())' < "$fixture"
}
wait_predict() {
  for i in $(seq 1 90); do if predict; then return 0; fi; sleep 3; done
  return 1
}
echo 'Lab 3 Q8 / Lab 4 Q8–9: prediction before and after restart'
wait_predict
docker compose restart inference
wait_predict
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
