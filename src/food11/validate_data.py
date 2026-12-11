"""Check the five Food-11 data contracts; nonzero exit on failure."""
import argparse
import hashlib
from pathlib import Path

from PIL import Image

try:
    from src.food11.data import CLASSES, SPLITS
except ModuleNotFoundError:
    from data import CLASSES, SPLITS


def validate(root: Path, minimum: int = 50, tau: float = 0.05):
    checks = dict.fromkeys(["class_folders", "image_format", "minimum_per_class",
                           "no_cross_split_duplicates", "class_distribution"], True)
    counts = {split: dict.fromkeys(CLASSES, 0) for split in SPLITS}
    hashes = {}
    for split in SPLITS:
        folder = root / split
        actual = {p.name for p in folder.iterdir() if p.is_dir()} if folder.is_dir() else set()
        if actual != set(CLASSES):
            checks["class_folders"] = False
        for category in CLASSES:
            directory = folder / category
            for path in sorted(directory.iterdir()) if directory.is_dir() else []:
                if not path.is_file():
                    checks["image_format"] = False
                    continue
                counts[split][category] += 1
                try:
                    with Image.open(path) as img:
                        img.load()
                        if img.mode != "RGB" or img.size != (128, 128):
                            checks["image_format"] = False
                    digest = hashlib.md5(path.read_bytes()).hexdigest()
                    if digest in hashes and hashes[digest] != split:
                        checks["no_cross_split_duplicates"] = False
                    hashes.setdefault(digest, split)
                except (OSError, ValueError):
                    checks["image_format"] = False
            if counts[split][category] < minimum:
                checks["minimum_per_class"] = False
    train_n = sum(counts["training"].values())
    val_n = sum(counts["validation"].values())
    if not train_n or not val_n:
        checks["class_distribution"] = False
    else:
        for c in CLASSES:
            if abs(counts["training"][c] / train_n - counts["validation"][c] / val_n) > tau:
                checks["class_distribution"] = False
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'} {name}")
    print(f"Split sizes: { {s: sum(v.values()) for s, v in counts.items()} }")
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--min-per-class", type=int, default=50)
    parser.add_argument("--tau", type=float, default=0.05)
    args = parser.parse_args()
    if args.min_per_class < 1 or not 0 <= args.tau <= 1:
        parser.error("invalid contract thresholds")
    raise SystemExit(0 if all(validate(args.dataset, args.min_per_class, args.tau).values()) else 1)
