# Lab 4 — Docker Compose
1. Deleting a container without a volume deletes its writable layer, including tracking metadata and artifacts. Standalone observation pending.
2. Named volumes are Docker-managed; bind mounts depend on host paths and permissions.
3. Compose creates a private network with service-name DNS; mlflow resolves to its container.
4. INFERENCE_URL makes the frontend portable without code edits.
5. Only MLflow (5000) and frontend (8501) publish host ports; frontend reaches inference at http://inference:8000.
6. Basic depends_on does not imply readiness; a healthcheck and bounded retry handle server availability. Missing champion is still an error.
7. Actual docker compose ps output pending; expected host ports are 5000 and 8501.
8. Inference retains the already-loaded model; restart loads the current alias.
9. The image contains serving code/dependencies, not the trained model.
10. down/up preserves named volumes; down -v removes them. Actual persistence demonstration pending; run only with disposable state.
11. Multi-host scheduling, scaling, failover and durable shared storage need orchestration and external state services. Compose is single-host.

The lab's Staging references are interpreted as champion, following Lab 3's alias convention.
