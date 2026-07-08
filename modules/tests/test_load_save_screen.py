"""Tests for modules.chat_cli.screens.load_save."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from modules.chat_cli.screens.load_save import _to_player_data


class TestToPlayerData(unittest.TestCase):
    def test_renames_stat_to_stats(self) -> None:
        save = {"player_data": {"name": "Josh", "stat": {"str": 1, "int": 3}}}
        result = _to_player_data(save)
        self.assertEqual(result["stats"], {"str": 1, "int": 3})

    def test_preserves_other_player_data_fields(self) -> None:
        save = {"player_data": {"name": "Josh", "lvl": 2, "stat": {}}}
        result = _to_player_data(save)
        self.assertEqual(result["name"], "Josh")
        self.assertEqual(result["lvl"], 2)

    def test_missing_stat_defaults_to_empty_dict(self) -> None:
        save = {"player_data": {"name": "Josh"}}
        result = _to_player_data(save)
        self.assertEqual(result["stats"], {})


if __name__ == "__main__":
    unittest.main()
