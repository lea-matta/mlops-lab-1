"""Train pretrained ResNet18 and log reproducible MLflow runs."""
import argparse
import os
import random
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms


def image_transform():
    return transforms.Compose([
        transforms.Resize((128, 128)), transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])


def build_model(pretrained=True):
    weights = models.ResNet18_Weights.DEFAULT if pretrained else None
    model = models.resnet18(weights=weights)
    model.fc = nn.Linear(model.fc.in_features, 11)
    return model


def epoch_pass(model, loader, criterion, device, optimizer=None):
    training = optimizer is not None
    model.train(training)
    loss_sum = correct = total = 0
    with torch.set_grad_enabled(training):
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            if training:
                optimizer.zero_grad()
            logits = model(images)
            loss = criterion(logits, labels)
            if training:
                loss.backward()
                optimizer.step()
            count = labels.size(0)
            loss_sum += loss.item() * count
            correct += (logits.argmax(dim=1) == labels).sum().item()
            total += count
    if not total:
        raise ValueError("Empty dataset")
    return loss_sum / total, correct / total


def main():
    import mlflow
    import mlflow.pytorch
    from mlflow.models import infer_signature

    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=["processed", "mini"], default="mini")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=0.001)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--root", type=Path, default=Path("data"))
    args = parser.parse_args()
    if args.epochs < 1 or args.lr <= 0 or args.batch_size < 1:
        parser.error("epochs, learning rate and batch size must be positive")
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    root = args.root / ("food11_processed_mini" if args.dataset == "mini" else
                        "food11_processed")
    splits = {s: datasets.ImageFolder(root / s, transform=image_transform())
              for s in ("training", "validation", "evaluation")}
    classes = splits["training"].classes
    if len(classes) != 11 or any(ds.classes != classes for ds in splits.values()):
        raise ValueError("All splits must contain the same 11 classes")
    loaders = {s: DataLoader(ds, batch_size=args.batch_size, shuffle=s == "training")
               for s, ds in splits.items()}
    model = build_model().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=args.lr)
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000"))
    mlflow.set_experiment("food11")
    with mlflow.start_run() as run:
        mlflow.log_params({"dataset": args.dataset, "epochs": args.epochs, "lr": args.lr,
                           "batch_size": args.batch_size, "seed": args.seed,
                           "architecture": "resnet18", "pretrained": True,
                           "device": str(device), "test_size": len(splits["evaluation"])})
        mlflow.log_dict({"classes": classes}, "classes.json")
        for epoch in range(1, args.epochs + 1):
            train_loss, _ = epoch_pass(model, loaders["training"], criterion, device, optimizer)
            val_loss, val_acc = epoch_pass(model, loaders["validation"], criterion, device)
            mlflow.log_metrics({"train_loss": train_loss, "val_loss": val_loss,
                                "val_accuracy": val_acc}, step=epoch)
            print(f"epoch={epoch} train_loss={train_loss:.4f} val_accuracy={val_acc:.4f}", flush=True)
        _, test_acc = epoch_pass(model, loaders["evaluation"], criterion, device)
        mlflow.log_metric("test_accuracy", test_acc)
        model = model.cpu().eval()
        example = next(iter(loaders["validation"]))[0][:1].numpy()
        with torch.no_grad():
            output = model(torch.from_numpy(example)).numpy()
        mlflow.pytorch.log_model(model, "model", signature=infer_signature(example, output),
                                 input_example=example)
        print(f"run_id={run.info.run_id} test_accuracy={test_acc:.4f}")


if __name__ == "__main__":
    main()
