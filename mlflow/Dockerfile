FROM python:3.11-slim
RUN pip install --no-cache-dir 'mlflow>=2.22,<3'
RUN mkdir -p /mlflow-data/mlruns
EXPOSE 5000
CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5000", "--backend-store-uri", "sqlite:////mlflow-data/mlflow.db", "--serve-artifacts", "--artifacts-destination", "/mlflow-data/mlruns", "--default-artifact-root", "mlflow-artifacts:/"]
