"""Load the champion once; predict using the training preprocessing."""
import asyncio
import io
import os
from contextlib import asynccontextmanager
from typing import Annotated

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from src.food11.data import CLASSES

model = None
CLASS_ORDER = sorted(CLASSES)


@asynccontextmanager
async def lifespan(app):
    global model
    model = None
    if not os.getenv("SKIP_MODEL"):
        import mlflow
        mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000"))
        for attempt in range(12):
            try:
                model = mlflow.pyfunc.load_model("models:/food11@champion")
                break
            except Exception:
                if attempt == 11:
                    raise
                await asyncio.sleep(5)
    yield
    model = None


app = FastAPI(title="Food-11 API", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(file: Annotated[UploadFile, File()]):
    if model is None:
        raise HTTPException(503, "Model not loaded")
    try:
        raw = file.file.read(10 * 1024 * 1024 + 1)
        if len(raw) > 10 * 1024 * 1024:
            raise HTTPException(413, "Image exceeds 10 MB")
        with Image.open(io.BytesIO(raw)) as img:
            img = img.convert("RGB").resize((128, 128), Image.Resampling.BILINEAR)
            x = np.asarray(img, dtype=np.float32) / 255.0
        x = ((x - np.array([0.485, 0.456, 0.406], dtype=np.float32)) /
             np.array([0.229, 0.224, 0.225], dtype=np.float32))
        x = np.ascontiguousarray(x.transpose(2, 0, 1)[None, ...])
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError) as exc:
        raise HTTPException(400, "Invalid image") from exc
    logits = np.asarray(model.predict(x), dtype=np.float64).reshape(-1)
    if logits.size != len(CLASS_ORDER) or not np.isfinite(logits).all():
        raise HTTPException(502, "Invalid model output")
    probabilities = np.exp(logits - logits.max())
    probabilities /= probabilities.sum()
    index = int(probabilities.argmax())
    return {"category": CLASS_ORDER[index], "confidence": float(probabilities[index])}
