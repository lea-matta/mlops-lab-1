# Lab 2 — Training and MLflow
1. pyproject.toml declares direct requirements; uv.lock records resolved direct/transitive versions, sources and hashes. The resolved lockfile was retrieved from successful CI run 48804880449 and committed at 2a44761 after passing uv lock --check. CI now validates the tracked lock rather than regenerating it.
2. Backend store holds experiment/run/registry metadata (SQLite); artifact root stores models and other binary outputs.
3. MLflow tracking files are generated run outputs, not source or input data; MLflow owns their history.
4. set_experiment('food11') creates the experiment if missing and selects it.
5. Parameters are fixed configuration; metrics can be recorded at epoch steps to form curves.
6. Run params, metric charts and model artifacts appear in MLflow. The Compose artifact store is /mlflow-data/mlruns on the named volume; MLflow exposes it via its artifact proxy. The best run is 9419f1c4f5724835921f15329e463b3a; the model is under that run's artifacts/model directory. The registry snapshot contains the actual SQLite database and model artifacts.
7. The measured best learning rate is 0.0001 (71.81% final validation accuracy at batch 32). LR 0.01 gave 12.14%, near chance; LR 0.001 gave 52.37%. Higher is not always better: excessive steps can destabilize fine-tuning.
8. Compare LR and batch size against validation accuracy, changing one factor at a time. At LR 0.001, batch 64 yielded 54.84% validation accuracy versus 52.37% at batch 32 (+2.47 percentage points); the best of the tested combinations is LR 0.0001 and batch 32. This is a single-seed comparison, not a universal batch-size conclusion.
9. Highest final validation accuracy: run 9419f1c4f5724835921f15329e463b3a (71.81% validation, 75.36% test). It was registered as food11 version 1, champion.

The cloud workflow executes the four required configurations: LR .01/.001/.0001 with batch 32, and LR .001 with batch 64; each for five epochs. See its mlflow-observations.md artifact for actual results. Measured results from [cloud run](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037259) ([evidence artifact](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037259/artifacts/16535234808)):

| LR | Batch | Validation accuracy | Test accuracy | Run ID |
|---:|---:|---:|---:|---|
| 0.01 | 32 | 12.14% | 10.13% | 15a920a49e1446fbb72c6c4be247c586 |
| 0.001 | 32 | 52.37% | 55.11% | d387fb3175b742b18945d8124570e721 |
| 0.0001 | 32 | 71.81% | 75.36% | 9419f1c4f5724835921f15329e463b3a |
| 0.001 | 64 | 54.84% | 58.12% | 61817f8344274de9b345b1fd761a285c |

All used five epochs on the leakage-checked mini dataset. The cloud logs show the per-epoch metric history; the artifact preserves the exact values. UI-based Compare/parallel coordinates inspection was not performed directly; the same comparisons are derived from recorded MLflow measurements.
