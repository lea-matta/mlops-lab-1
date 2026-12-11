"""Deliberate failure for the isolated Lab 5 protected-branch experiment."""


def test_deliberate_failure():
    assert 1 == 2, "Intentional Lab 5 failure; this commit must not be merged"
