from PIL import Image
import pytest

from src.food11.data import CLASSES, category_from_filename, resize_image, process_dataset


def test_category_from_filename():
    assert category_from_filename("0_12.jpg") == "Bread"
    assert category_from_filename("10_3.jpg") == "Vegetable-Fruit"


def test_resize_image_shape_and_mode():
    out = resize_image(Image.new("L", (512, 384)))
    assert out.size == (128, 128)
    assert out.mode == "RGB"


def test_eleven_classes():
    assert len(CLASSES) == 11


def test_invalid_class():
    with pytest.raises(ValueError):
        category_from_filename("-1_0.jpg")


def test_prepare_mini_cap(tmp_path):
    for split in ("training", "validation", "evaluation"):
        folder = tmp_path / "food11_raw" / split
        folder.mkdir(parents=True)
        for i in range(101 if split == "training" else 1):
            Image.new("RGB", (8, 8)).save(folder / f"0_{i}.jpg")
    process_dataset(tmp_path)
    assert len(list((tmp_path / "food11_processed/training/Bread").glob("*.jpg"))) == 101
    assert len(list((tmp_path / "food11_processed_mini/training/Bread").glob("*.jpg"))) == 100
