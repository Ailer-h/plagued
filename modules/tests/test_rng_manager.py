"""Tests for modules.Managers.RGNManager.RNGManager."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from modules.Managers.RGNManager import RNGManager


class TestGetBoolEvent(unittest.TestCase):
    def test_negative_percentage_raises(self) -> None:
        with self.assertRaises(ValueError):
            RNGManager.getBoolEvent(-0.1)

    def test_zero_percentage_is_always_false(self) -> None:
        for _ in range(200):
            self.assertFalse(RNGManager.getBoolEvent(0))

    def test_percentage_of_one_is_always_true(self) -> None:
        for _ in range(200):
            self.assertTrue(RNGManager.getBoolEvent(1))

    def test_percentage_above_one_is_always_true(self) -> None:
        for _ in range(200):
            self.assertTrue(RNGManager.getBoolEvent(2.5))

    def test_fifty_percent_lands_roughly_in_the_middle(self) -> None:
        trials = 3000
        true_count = sum(1 for _ in range(trials) if RNGManager.getBoolEvent(0.5))
        ratio = true_count / trials
        # Wide margin (binomial std at n=3000,p=0.5 is ~27, i.e. ~0.9%) to avoid flakiness.
        self.assertTrue(0.35 < ratio < 0.65, f"unexpected true ratio: {ratio}")

    def test_returns_plain_bool(self) -> None:
        self.assertIsInstance(RNGManager.getBoolEvent(0.5), bool)


if __name__ == "__main__":
    unittest.main()
