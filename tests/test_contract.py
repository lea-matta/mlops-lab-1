import shutil

from PIL import Image

from src.food11.data import CLASSES, SPLITS
from src.food11.validate_data import validate


def test_contract_and_duplicate(tmp_path):
    for s, split in enumerate(SPLITS):
        for c, category in enumerate(CLASSES):
            folder = tmp_path / split / category
            folder.mkdir(parents=True)
            Image.new("RGB", (128, 128), (s * 70, c * 20, 13)).save(folder / "image.png")
    assert all(validate(tmp_path, minimum=1).values())
    shutil.copyfile(tmp_path / "training/Bread/image.png",
                    tmp_path / "evaluation/Bread/duplicate.png")
    assert not validate(tmp_path, minimum=1)["no_cross_split_duplicates"]
    (tmp_path / "evaluation/Bread/duplicate.png").unlink()
    assert all(validate(tmp_path, minimum=1).values())
