"""Tests for modules.chat_cli.widgets.player_status.PlayerStatus."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App, ComposeResult

from modules.chat_cli.widgets import PlayerStatus
from modules.chat_cli.widgets.player_status import _bar


class _HostApp(App):
    def compose(self) -> ComposeResult:
        yield PlayerStatus(id="status")


class TestBarHelper(unittest.TestCase):
    def test_empty_bar_when_maximum_is_zero(self) -> None:
        bar = _bar(0, 0, width=10)
        self.assertEqual(str(bar), "░" * 10)

    def test_full_bar_when_current_meets_maximum(self) -> None:
        bar = _bar(10, 10, width=10)
        self.assertEqual(str(bar), "█" * 10)

    def test_half_bar_at_half_ratio(self) -> None:
        bar = _bar(5, 10, width=10)
        self.assertEqual(str(bar), "█" * 5 + "░" * 5)

    def test_ratio_is_clamped_to_one(self) -> None:
        # current exceeding maximum must not overflow the bar.
        bar = _bar(999, 10, width=10)
        self.assertEqual(str(bar), "█" * 10)


class TestPlayerStatusWidget(unittest.IsolatedAsyncioTestCase):
    async def test_renders_without_error_using_defaults(self) -> None:
        app = _HostApp()
        async with app.run_test():
            status = app.query_one(PlayerStatus)
            self.assertIsNone(status.player)

    async def test_update_player_merges_fields(self) -> None:
        app = _HostApp()
        async with app.run_test():
            status = app.query_one(PlayerStatus)
            status.update_player(name="Rin", lvl=1)
            status.update_player(current_hp=50)
            self.assertEqual(status.player["name"], "Rin")
            self.assertEqual(status.player["lvl"], 1)
            self.assertEqual(status.player["current_hp"], 50)

    async def test_update_player_merges_stats_incrementally(self) -> None:
        app = _HostApp()
        async with app.run_test():
            status = app.query_one(PlayerStatus)
            status.update_player(stats={"str": 1})
            status.update_player(stats={"agi": 2})
            self.assertEqual(status.player["stats"], {"str": 1, "agi": 2})


if __name__ == "__main__":
    unittest.main()
