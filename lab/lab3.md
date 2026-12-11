# Lab 3 — Model registry and Docker
1. A run artifact is an experiment output; registry versions provide a stable name, lineage and lifecycle. Actual version 1 was registered from the best run 9419f1c4f5724835921f15329e463b3a and assigned champion in [run 48807037259](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037259).
2. Champion and challenger are mutable aliases pointing to numeric versions, not built-in stages.
3. Model URI decouples serving from filesystem paths. Move the alias and restart inference without changing code.
4. Copy dependency manifests first so source changes reuse the dependency-install layer.
5. Measured naive image: 838,788,743 bytes (838.79 MB decimal). Multistage: 435,818,260 bytes (435.82 MB). Saved 402,970,483 bytes (48.04%). The dependency environment and Python base dominate the layers; the slim runtime omits builder-only files. See docker history in [evidence](https://github.com/lea-matta/mlops-lab-1/actions/runs/48807037259/artifacts/16535234808).
6. .dockerignore reduces context transfer and excludes data, local virtualenvs, Git history and secrets. Copying a host virtualenv can introduce incompatible dependencies.
7. Container localhost refers to that container; host.docker.internal resolves to host gateway on Docker Desktop. Linux host networking is another option.
8. Restarting a container fetches the champion again; source and dependencies are baked in, not the model. Verified in [cloud run 48810979823](https://github.com/lea-matta/mlops-lab-1/actions/runs/48810979823): the real Bread fixture predicted Bread at confidence 0.9934733653558525 on champion v1. After switching the alias to v3, the running API returned exactly the same confidence. After restarting inference (no build), Bread confidence became 0.997912526874115, matching the independently loaded v3. The original alias v1 was restored.
9. A registry and immutable image identifier are missing; Lab 5 publishes SHA-tagged images to GHCR.
