FROM python:3.11-slim
RUN pip install --no-cache-dir 'mlflow==2.22.5' 'sqlalchemy==2.0.41' 'alembic==1.15.2' 'gunicorn==23.0.0' 'Flask==3.1.1' 'Werkzeug==3.1.3' 'click==8.1.8' 'numpy<2.3' 'pandas<3' 'fastapi==0.115.12' 'starlette==0.46.2' 'pydantic==2.11.4'
RUN mkdir -p /mlflow-data/mlruns
EXPOSE 5000
CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5000", "--workers", "1", "--backend-store-uri", "sqlite:////mlflow-data/mlflow.db", "--serve-artifacts", "--artifacts-destination", "/mlflow-data/mlruns", "--default-artifact-root", "mlflow-artifacts:/"]
