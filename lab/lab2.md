# Lab 2 — Training and MLflow
1. pyproject.toml declares direct requirements; uv.lock records resolved direct/transitive versions, sources and hashes. The resolved lockfile was retrieved from successful CI run 48804880449 and committed at 2a44761 after passing uv lock --check. CI now validates the tracked lock rather than regenerating it.
2. Backend store holds experiment/run/registry metadata (SQLite); artifact root stores models and other binary outputs.
3. MLflow tracking files are generated run outputs, not source or input data; MLflow owns their history.
4. set_experiment('food11') creates the experiment if missing and selects it.
5. Parameters are fixed configuration; metrics can be recorded at epoch steps to form curves.
6. Run params, metric charts and model artifacts appear in MLflow. The Compose artifact store is /mlflow-data/mlruns; exact URI and run ID will be recorded by the evidence workflow.
7. The best learning rate must be selected from measured validation accuracy. Higher is not always better: excessive LR can overshoot.
8. Compare LR and batch size against validation accuracy, changing one factor at a time. The evidence report will contain the measured values.
9. Select highest validation accuracy, not test accuracy; record the run ID.

The cloud workflow executes the four required configurations: LR .01/.001/.0001 with batch 32, and LR .001 with batch 64; each for five epochs. See its mlflow-observations.md artifact for actual results. Results are not yet observed.
