import math

import pytest

from src.food11.promote import gate


def test_gate_accept_reject():
    assert gate(0.85, 0.80, 1000)[0]
    assert not gate(0.81, 0.80, 1000)[0]
    assert gate(0.85, 0.80, 1000)[1] == pytest.approx(math.sqrt(0.8 * 0.2 / 1000))


def test_gate_invalid():
    with pytest.raises(ValueError):
        gate(0.8, 0.7, 0)
