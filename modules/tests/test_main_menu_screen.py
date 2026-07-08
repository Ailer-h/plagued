"""Tests for modules.chat_cli.screens.main_menu.MainMenuScreen."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App

from modules.chat_cli.screens.character_creation import CharacterCreationScreen
from modules.chat_cli.screens.load_save import LoadSaveScreen
from modules.chat_cli.screens.main_menu import MainMenuScreen
from modules.chat_cli.widgets import SelectMenu


class _HostApp(App):
    def on_mount(self) -> None:
        self.push_screen(MainMenuScreen())


class TestMainMenuNavigation(unittest.IsolatedAsyncioTestCase):
    async def test_menu_is_focused_on_mount(self) -> None:
        app = _HostApp()
        async with app.run_test():
            self.assertIsInstance(app.focused, SelectMenu)

    async def test_new_game_pushes_character_creation(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press("enter")  # "New Game" is the first/highlighted option
            await pilot.pause()
            self.assertIsInstance(app.screen, CharacterCreationScreen)

    async def test_load_save_pushes_load_save_screen(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press("down")  # "Load Save"
            await pilot.press("enter")
            await pilot.pause()
            self.assertIsInstance(app.screen, LoadSaveScreen)

    async def test_quit_exits_the_app(self) -> None:
        app = _HostApp()
        async with app.run_test() as pilot:
            await pilot.press("down")
            await pilot.press("down")  # "Quit"
            await pilot.press("enter")
            await pilot.pause()
            self.assertTrue(app._exit)


if __name__ == "__main__":
    unittest.main()
