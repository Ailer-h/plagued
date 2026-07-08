"""Tests for modules.chat_cli.screens.game_screen.GameScreen."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App
from textual.widgets import Input

from modules.chat_cli.screens.game_screen import GameScreen
from modules.chat_cli.widgets import ChatWindow, PlayerStatus

PLAYER_DATA = {
    "name": "Rin",
    "player_class": "Fighter",
    "lvl": 1,
    "current_hp": 125,
    "max_hp": 125,
    "xp": 0,
    "stats": {"str": 1, "con": 1},
}


class _HostApp(App):
    def on_mount(self) -> None:
        self.push_screen(GameScreen(dict(PLAYER_DATA)))


class TestGameScreenSetup(unittest.IsolatedAsyncioTestCase):
    async def test_greets_the_player_by_name(self) -> None:
        app = _HostApp()
        async with app.run_test():
            game = app.screen.query_one("#game", ChatWindow)
            self.assertEqual(len(game.children), 1)
            self.assertIn("Rin", game.children[0].content_text)

    async def test_player_status_receives_the_player_data(self) -> None:
        app = _HostApp()
        async with app.run_test():
            status = app.screen.query_one("#status", PlayerStatus)
            self.assertEqual(status.player["name"], "Rin")
            self.assertEqual(status.player["current_hp"], 125)

    async def test_prompt_input_is_focused(self) -> None:
        app = _HostApp()
        async with app.run_test():
            self.assertIsInstance(app.focused, Input)
            self.assertEqual(app.focused.id, "prompt")


class TestGameScreenPrompt(unittest.IsolatedAsyncioTestCase):
    async def test_quit_command_exits_the_app(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press(*"/quit")
            await pilot.press("enter")
            await pilot.pause()
            self.assertTrue(app._exit)

    async def test_regular_text_is_echoed_into_the_chat_log(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press(*"hello")
            await pilot.press("enter")
            await pilot.pause()
            game = app.screen.query_one("#game", ChatWindow)
            # greeting + player line + narrator reply
            self.assertEqual(len(game.children), 3)
            self.assertEqual(game.children[1].content_text, "hello")

    async def test_submitting_clears_the_input(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press(*"hello")
            await pilot.press("enter")
            await pilot.pause()
            prompt = app.screen.query_one("#prompt", Input)
            self.assertEqual(prompt.value, "")

    async def test_blank_submission_does_nothing(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press("enter")
            await pilot.pause()
            game = app.screen.query_one("#game", ChatWindow)
            self.assertEqual(len(game.children), 1, "only the initial greeting should be present")


if __name__ == "__main__":
    unittest.main()
