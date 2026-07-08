"""Integration tests for the character creation screen's full flow."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App
from textual.widgets import Input

from modules.chat_cli.screens.character_creation import CharacterCreationScreen
from modules.chat_cli.screens.game_screen import GameScreen
from modules.chat_cli.widgets import SelectMenu, SkillAllocator
from modules.entities.PlayerClass import PlayerClass


class _HostApp(App):
    def on_mount(self) -> None:
        self.push_screen(CharacterCreationScreen())


class TestInitialState(unittest.IsolatedAsyncioTestCase):
    async def test_name_input_is_focused_on_mount(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)):
            self.assertIsInstance(app.focused, Input)

    async def test_skill_panel_previews_the_first_class(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)):
            screen = app.screen
            menu = screen.query_one(SelectMenu)
            panel = screen.query_one(SkillAllocator)
            perks = PlayerClass.getClassPerks(menu.options[0])
            self.assertEqual(panel.remaining_points, perks["skillPoints"])


class TestClassPreviewFollowsHighlight(unittest.IsolatedAsyncioTestCase):
    async def test_arrowing_through_classes_updates_the_skill_panel(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            screen = app.screen
            menu = screen.query_one(SelectMenu)
            panel = screen.query_one(SkillAllocator)

            menu.focus()
            await pilot.press("down")
            await pilot.pause()

            current_class = menu.options[menu.highlighted]
            expected_points = PlayerClass.getClassPerks(current_class)["skillPoints"]
            self.assertEqual(panel.remaining_points, expected_points)

    async def test_switching_class_resets_any_allocated_points(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            screen = app.screen
            menu = screen.query_one(SelectMenu)
            panel = screen.query_one(SkillAllocator)

            await pilot.click("#plus-athletics")
            await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 1)

            menu.focus()
            await pilot.press("down")
            await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 0)


class TestBeginAdventure(unittest.IsolatedAsyncioTestCase):
    async def test_begin_adventure_switches_to_the_game_screen(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            await pilot.click("#begin-button")
            await pilot.pause()
            self.assertIsInstance(app.screen, GameScreen)

    async def test_blank_name_falls_back_to_default(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            await pilot.click("#begin-button")
            await pilot.pause()
            self.assertEqual(app.screen.player_data["name"], "Wanderer")

    async def test_typed_name_is_used(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            name_input = app.screen.query_one("#name-input", Input)
            name_input.value = "Rin"
            await pilot.click("#begin-button")
            await pilot.pause()
            self.assertEqual(app.screen.player_data["name"], "Rin")

    async def test_player_data_uses_the_highlighted_class(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            menu = app.screen.query_one(SelectMenu)
            await pilot.press("down")  # highlight Hunter
            await pilot.pause()
            expected_class = menu.options[menu.highlighted]

            await pilot.click("#begin-button")
            await pilot.pause()
            self.assertEqual(app.screen.player_data["player_class"], expected_class)

    async def test_player_data_hp_reflects_class_health_increase(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            menu = app.screen.query_one(SelectMenu)
            player_class = menu.options[menu.highlighted]
            expected_hp = 100 + PlayerClass.getClassPerks(player_class)["healthIncrease"]

            await pilot.click("#begin-button")
            await pilot.pause()
            self.assertEqual(app.screen.player_data["max_hp"], expected_hp)
            self.assertEqual(app.screen.player_data["current_hp"], expected_hp)

    async def test_player_data_includes_the_allocated_skills(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            await pilot.click("#plus-athletics")
            await pilot.pause()

            await pilot.click("#begin-button")
            await pilot.pause()
            self.assertEqual(app.screen.player_data["skills"]["athletics"], 1)


class TestCancelling(unittest.IsolatedAsyncioTestCase):
    async def test_escape_on_class_menu_pops_the_screen(self) -> None:
        class _MenuHostApp(App):
            def on_mount(self) -> None:
                self.push_screen(CharacterCreationScreen())

        app = _MenuHostApp()
        async with app.run_test(size=(140, 50)) as pilot:
            screen_count_before = len(app.screen_stack)
            menu = app.screen.query_one(SelectMenu)
            menu.focus()
            await pilot.press("escape")
            await pilot.pause()
            self.assertEqual(len(app.screen_stack), screen_count_before - 1)


if __name__ == "__main__":
    unittest.main()
