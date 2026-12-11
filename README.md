# Food-11 MLOps labs

Labs 1–5: dataset versioning and preparation, ResNet18 and MLflow, Docker inference, Compose and Streamlit, CI/CD and model promotion.

The original Lab 1 answers, DVC pointer and history are retained. The existing pointer records 990 files, not a full data-contract-ready dataset.

## Reproduce

Install Python 3.11, uv, Docker and Docker Compose. Run:

    uv lock --check
    uv sync --frozen
    uv run pytest -q
    uv run ruff check src tests scripts

Restore the DVC data using your configured remote and credentials, or obtain the instructor-specified public dataset at https://www.kaggle.com/datasets/karakaggle/food11. Place the three raw splits in data/food11_raw/. Never commit secrets or raw dataset files.

    uv run python -m src.food11.data --deduplicate
    uv run python -m src.food11.validate_data data/food11_processed_mini
    docker compose up -d --build --wait mlflow
    uv run python -m scripts.experiments --epochs 5 --gate
    docker compose up -d --build inference frontend

MLflow: http://localhost:5000. Frontend: http://localhost:8501. The inference service is private to the Compose network. Restart inference after changing the champion alias.

The CI workflow checks source and API health, then publishes a SHA-tagged image on main. The evidence workflow uses a disposable registry and records genuine observed metrics, Docker observations and the resolved lockfile in its run artifacts. It stops before training if the data contract fails. Do not run the destructive persistence demonstration on a registry containing valuable experiments.

The optional deduplication step preserves the original and full processed datasets; the clean mini set is validated before training. See lab/ for numbered answers, including the measured cold/warm CI timing comparison. The exact lockfile from successful run 48804880449 was verified and committed on the lab branch (2a44761). Experimental results must be verified before submission. No cloud results are claimed by this commit.
