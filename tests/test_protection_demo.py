"""Deliberate failure for the isolated Lab 5 protected-branch experiment."""

from src.food11.data import category_from_filename


def test_deliberate_failure():
    assert category_from_filename("0_1.jpg") == "Soup", "Intentional Lab 5 failure"
