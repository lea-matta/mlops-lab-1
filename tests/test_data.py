import pytest
from PIL import Image

from src.food11.data import CLASSES, category_from_filename, process_dataset, resize_image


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


def test_deduplicate_preserves_full_and_refills_mini(tmp_path):
    from src.food11.validate_data import validate

    for s, split in enumerate(("training", "validation", "evaluation")):
        folder = tmp_path / "food11_raw" / split
        folder.mkdir(parents=True)
        for c in range(11):
            # One shared image and one unique per split.
            Image.new("RGB", (16, 16), (0, c * 20, 20)).save(folder / f"{c}_0.png")
            Image.new("RGB", (16, 16), (s * 70 + 30, c * 20, 20)).save(
                folder / f"{c}_1.png")
    process_dataset(tmp_path, deduplicate=True)
    assert all(validate(tmp_path / "food11_processed_mini", minimum=1).values())
    assert (tmp_path / "food11_processed/training/Bread/0_0.png").exists()
    assert not (tmp_path / "food11_processed_mini/training/Bread/0_0.png").exists()
