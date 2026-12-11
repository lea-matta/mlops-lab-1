"""Prepare Food-11 images in ImageFolder format."""
import argparse
import hashlib
import shutil
from pathlib import Path

from PIL import Image

CLASSES = ["Bread", "Dairy product", "Dessert", "Egg", "Fried food", "Meat",
           "Noodles-Pasta", "Rice", "Seafood", "Soup", "Vegetable-Fruit"]
SPLITS = ("training", "evaluation", "validation")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def category_from_filename(filename: str) -> str:
    index = int(Path(filename).stem.split("_")[0])
    if not 0 <= index < len(CLASSES):
        raise ValueError(f"Invalid class ID: {index}")
    return CLASSES[index]


def resize_image(img: Image.Image, size: int = 128) -> Image.Image:
    return img.convert("RGB").resize((size, size), Image.Resampling.LANCZOS)


def process_dataset(root: Path = Path("data"), deduplicate: bool = False) -> None:
    raw = root / "food11_raw"
    full = root / "food11_processed"
    mini = root / "food11_processed_mini"
    for split in SPLITS:
        if not (raw / split).is_dir():
            raise FileNotFoundError(raw / split)
    for output in (full, mini):
        if output.exists():
            shutil.rmtree(output)
    for split in SPLITS:
        counts = dict.fromkeys(CLASSES, 0)
        for category in CLASSES:
            for output in (full, mini):
                (output / split / category).mkdir(parents=True, exist_ok=True)
        for path in sorted((raw / split).iterdir()):
            if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            category = category_from_filename(path.name)
            with Image.open(path) as img:
                result = resize_image(img)
                dest = full / split / category / path.name
                result.save(dest)
            if not deduplicate and counts[category] < 100:
                shutil.copyfile(dest, mini / split / category / path.name)
            counts[category] += 1
        print(f"{split}: {sum(counts.values())} processed; {counts}")
    if deduplicate:
        # Reserve evaluation first, then validation; never train on an image
        # selected into either held-out split. Refill from the original split.
        seen = {}
        for split in ("evaluation", "validation", "training"):
            selected = skipped = 0
            for category in CLASSES:
                count = 0
                for path in sorted((full / split / category).iterdir()):
                    if count == 100:
                        break
                    digest = hashlib.md5(path.read_bytes()).hexdigest()
                    if digest in seen and seen[digest] != split:
                        skipped += 1
                        continue
                    shutil.copyfile(path, mini / split / category / path.name)
                    seen[digest] = split
                    count += 1
                    selected += 1
            print(f"{split}: {selected} clean mini images; {skipped} duplicate candidates skipped")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("data"))
    parser.add_argument("--deduplicate", action="store_true")
    args = parser.parse_args()
    process_dataset(args.root, args.deduplicate)
