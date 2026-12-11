# Lab 3 — Model registry and Docker
1. A run artifact is an experiment output; registry versions provide a stable name, lineage and lifecycle. Actual registered version will be recorded in the evidence workflow.
2. Champion and challenger are mutable aliases pointing to numeric versions, not built-in stages.
3. Model URI decouples serving from filesystem paths. Move the alias and restart inference without changing code.
4. Copy dependency manifests first so source changes reuse the dependency-install layer.
5. Compare naive and multistage image sizes and docker history in the cloud evidence artifact; actual sizes not yet observed.
6. .dockerignore reduces context transfer and excludes data, local virtualenvs, Git history and secrets. Copying a host virtualenv can introduce incompatible dependencies.
7. Container localhost refers to that container; host.docker.internal resolves to host gateway on Docker Desktop. Linux host networking is another option.
8. Restarting a container fetches the champion again; source and dependencies are baked in, not the model. Actual restart observation pending.
9. A registry and immutable image identifier are missing; Lab 5 publishes SHA-tagged images to GHCR.
