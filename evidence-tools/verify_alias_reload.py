"""Verify Lab 4 alias reload against two actual trained versions.

Run on the host with a restored MLflow registry and the Compose inference service.
The API uses a loaded PyFunc model and keeps it in memory until startup repeats.
"""
import argparse
import io
import json
import os
import subprocess
import time
from pathlib import Path

import mlflow
import numpy as np
from PIL import Image

from src.food11.data import CLASSES


def probabilities(model, image):
    with Image.open(image) as img:
        x = np.asarray(img.convert("RGB").resize((128, 128), Image.Resampling.BILINEAR),
                       dtype=np.float32) / 255
    x = ((x - np.array([0.485, 0.456, 0.406], dtype=np.float32)) /
         np.array([0.229, 0.224, 0.225], dtype=np.float32))
    logits = np.asarray(model.predict(np.ascontiguousarray(x.transpose(2, 0, 1)[None])),
                        dtype=np.float64).reshape(-1)
    probs = np.exp(logits - logits.max())
    probs /= probs.sum()
    index = int(probs.argmax())
    return {"category": sorted(CLASSES)[index], "confidence": float(probs[index])}


def api_predict(raw):
    code = r'''import sys, urllib.request
b = sys.stdin.buffer.read()
body = b"--lab\r\nContent-Disposition: form-data; name=\"file\"; filename=\"image.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n" + b + b"\r\n--lab--\r\n"
req = urllib.request.Request("http://localhost:8000/predict", data=body,
                             headers={"Content-Type": "multipart/form-data; boundary=lab"})
print(urllib.request.urlopen(req, timeout=20).read().decode())'''
    for _ in range(60):
        result = subprocess.run(["docker", "compose", "exec", "-T", "inference",
                                 "python", "-c", code], input=raw, capture_output=True)
        if result.returncode == 0:
            return json.loads(result.stdout)
        time.sleep(3)
    raise RuntimeError(result.stderr.decode(errors="replace"))


def same(a, b):
    return a["category"] == b["category"] and abs(a["confidence"] - b["confidence"]) < 1e-4


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fixture", type=Path, default=Path("tests/fixtures/bread.jpg"))
    p.add_argument("--output", type=Path, default=Path("evidence/alias-reload.json"))
    args = p.parse_args()
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000"))
    client = mlflow.MlflowClient()
    old = str(client.get_model_version_by_alias("food11", "champion").version)
    versions = client.search_model_versions("name = 'food11'")
    raw = args.fixture.read_bytes()
    old_model = mlflow.pyfunc.load_model(f"models:/food11/{old}")
    old_ref = probabilities(old_model, io.BytesIO(raw))
    new = None
    for v in versions:
        if str(v.version) == old:
            continue
        model = mlflow.pyfunc.load_model(f"models:/food11/{v.version}")
        new_ref = probabilities(model, io.BytesIO(raw))
        if not same(old_ref, new_ref):
            new = str(v.version)
            break
    if new is None:
        raise RuntimeError("No distinguishable alternate version for this fixture")
    evidence = {"old_version": old, "new_version": new,
                "reference_old": old_ref, "reference_new": new_ref}
    try:
        subprocess.run(["docker", "compose", "restart", "inference"], check=True)
        evidence["before_alias_change"] = api_predict(raw)
        assert same(evidence["before_alias_change"], old_ref)
        client.set_registered_model_alias("food11", "champion", new)
        evidence["registry_alias_after_change"] = str(
            client.get_model_version_by_alias("food11", "champion").version)
        evidence["without_restart"] = api_predict(raw)
        assert same(evidence["without_restart"], old_ref)
        subprocess.run(["docker", "compose", "restart", "inference"], check=True)
        evidence["after_restart"] = api_predict(raw)
        assert same(evidence["after_restart"], new_ref)
        assert not same(evidence["without_restart"], evidence["after_restart"])
        evidence["result"] = "PASS"
    finally:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(evidence, indent=2) + "\n")
        client.set_registered_model_alias("food11", "champion", old)
        subprocess.run(["docker", "compose", "restart", "inference"], check=False)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
