"""Prepare Food-11 images in ImageFolder format."""
import argparse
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


def process_dataset(root: Path = Path("data")) -> None:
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
            if counts[category] < 100:
                shutil.copyfile(dest, mini / split / category / path.name)
            counts[category] += 1
        print(f"{split}: {sum(counts.values())} processed, "
              f"{sum(min(n, 100) for n in counts.values())} mini; {counts}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("data"))
    process_dataset(parser.parse_args().root)
