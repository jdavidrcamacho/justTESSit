"""Tests for the public package interface."""

import justtessit


def test_public_interface():
    assert justtessit.__version__ == "2.0.0"
    assert callable(justtessit.check_star)
    assert callable(justtessit.check_coordinates)
