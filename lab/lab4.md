# Lab 4 — Docker Compose
1. Deleting a container without a volume deletes its writable layer, including tracking metadata and artifacts. Verified in [cloud run 48810979823](https://github.com/lea-matta/mlops-lab-1/actions/runs/48810979823): a marker written to /mlflow-data in a standalone container disappeared after deletion and creation of a new container.
2. Named volumes are Docker-managed; bind mounts depend on host paths and permissions.
3. Compose creates a private network with service-name DNS; mlflow resolves to its container.
4. INFERENCE_URL makes the frontend portable without code edits.
5. Only MLflow (5000) and frontend (8501) publish host ports; frontend reaches inference at http://inference:8000.
6. Basic depends_on does not imply readiness; a healthcheck and bounded retry handle server availability. Missing champion is still an error.
7. Observed docker compose ps: frontend Up, 127.0.0.1:8501->8501/tcp; inference Up, 8000/tcp internal only; mlflow Up (healthy), 127.0.0.1:5000->5000/tcp. Streamlit /_stcore/health returned ok.
8. Verified with real trained models: version 1 reference and API confidence for Bread = 0.9934733653558525. Setting champion to v3 did not change the running prediction (same confidence). After docker compose restart inference, Bread confidence became 0.997912526874115, equal to the separately loaded v3. The original champion v1 was restored in the disposable registry.
9. The image contains serving code/dependencies, not the trained model. The preceding experiment used a restart without rebuilding any image, verifying independent model deployment.
10. down/up preserves named volumes; down -v removes them. Observed champion before=1 after=1 following down/up; after down -v and up, the registry was empty. The archived training snapshot was not altered. All destructive operations used a disposable volume.
11. Multi-host scheduling, scaling, failover and durable shared storage need orchestration and external state services. Compose is single-host.

The lab's Staging references are interpreted as champion, following Lab 3's alias convention.
