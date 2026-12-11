#!/usr/bin/env bash
set -euo pipefail
PROJECT_ROOT="$PWD"
DEMO=$(mktemp -d)
REMOTE="$DEMO/remote"
REPO="$DEMO/project"
CLONE="$DEMO/clone"
mkdir -p "$REMOTE" "$REPO"
export PATH="$PROJECT_ROOT/.venv/bin:$PATH"
cd "$REPO"
git init -b main
git config user.name 'Lab DVC cloud verification'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
dvc init
dvc remote add -d origin "$REMOTE"
mkdir -p data/food11_raw
for split in training evaluation validation; do
  src=$(find /tmp/food11 -type d -name "$split" -print -quit)
  test -n "$src"
  mkdir -p "data/food11_raw/$split"
  for c in $(seq 0 10); do
    img=$(find "$src" -maxdepth 1 -type f -name "$c"'_*.jpg' -print | sort | head -n 1 || true)
    test -n "$img"
    cp "$img" "data/food11_raw/$split/"
  done
done
dvc add data
git add .dvc .dvcignore .gitignore data.dvc
git commit -m "Track reduced real raw Food-11"
raw_commit=$(git rev-parse HEAD)
dvc push
echo "Raw commit: $raw_commit"
cat data.dvc
test "$(find data/food11_raw -type f | wc -l)" -eq 33
python "$PROJECT_ROOT/src/food11/data.py"
dvc add data
git add data.dvc
git commit -m "Track raw and processed Food-11"
processed_commit=$(git rev-parse HEAD)
dvc push
echo "Processed commit: $processed_commit"
cat data.dvc
fixture=$(find data/food11_processed_mini/training/Bread -type f -print -quit)
cp "$fixture" "$PROJECT_ROOT/evidence/dvc/bread.jpg"
git clone --no-local "$REPO" "$CLONE"
cd "$CLONE"
test ! -e data
echo "Fresh clone: no data directory"
dvc pull
test -d data/food11_processed
test -d data/food11_processed_mini
echo "After dvc pull: $(find data -type f | wc -l) files"
git checkout "$raw_commit"
dvc checkout
test -d data/food11_raw
test ! -e data/food11_processed
test ! -e data/food11_processed_mini
echo "Raw checkout: $(find data -type f | wc -l) files; processed folders absent"
git checkout main
dvc checkout
test -d data/food11_processed
test -d data/food11_processed_mini
echo "Processed checkout restored: $(find data -type f | wc -l) files"
echo "Local DVC remote verification completed"
