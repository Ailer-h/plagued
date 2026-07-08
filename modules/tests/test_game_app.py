"""Smoke tests for modules.chat_cli.game_app.GameApp, the game's entrypoint."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from modules.chat_cli.game_app import GameApp
from modules.chat_cli.screens.main_menu import MainMenuScreen


class TestGameAppBoot(unittest.IsolatedAsyncioTestCase):
    async def test_boots_into_the_main_menu(self) -> None:
        app = GameApp()
        async with app.run_test():
            self.assertIsInstance(app.screen, MainMenuScreen)

    async def test_ctrl_q_quits(self) -> None:
        app = GameApp()
        async with app.run_test() as pilot:
            await pilot.press("ctrl+q")
            await pilot.pause()
            self.assertTrue(app._exit)


if __name__ == "__main__":
    unittest.main()
