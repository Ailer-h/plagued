"""Tests for modules.chat_cli.widgets.select_menu.SelectMenu."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App, ComposeResult

from modules.chat_cli.widgets import SelectMenu


class _HostApp(App):
    """Minimal app that hosts a single SelectMenu for direct interaction."""

    def __init__(self, options: list[str]) -> None:
        super().__init__()
        self._options = options
        self.highlighted_events: list[tuple[int, str]] = []
        self.selected_events: list[tuple[int, str]] = []
        self.cancelled_events = 0

    def compose(self) -> ComposeResult:
        yield SelectMenu(self._options, title="Test Menu")

    def on_mount(self) -> None:
        self.query_one(SelectMenu).focus()

    def on_select_menu_highlighted(self, message: SelectMenu.Highlighted) -> None:
        self.highlighted_events.append((message.index, message.value))

    def on_select_menu_selected(self, message: SelectMenu.Selected) -> None:
        self.selected_events.append((message.index, message.value))

    def on_select_menu_cancelled(self, message: SelectMenu.Cancelled) -> None:
        self.cancelled_events += 1


class TestSelectMenuConstruction(unittest.TestCase):
    def test_requires_at_least_one_option(self) -> None:
        with self.assertRaises(ValueError):
            SelectMenu([])

    def test_stores_the_given_options(self) -> None:
        menu = SelectMenu(["a", "b", "c"])
        self.assertEqual(menu.options, ["a", "b", "c"])


class TestSelectMenuNavigation(unittest.IsolatedAsyncioTestCase):
    async def test_starts_highlighted_on_first_option(self) -> None:
        app = _HostApp(["a", "b", "c"])
        async with app.run_test():
            menu = app.query_one(SelectMenu)
            self.assertEqual(menu.highlighted, 0)

    async def test_down_and_up_wrap_around(self) -> None:
        app = _HostApp(["Fighter", "Hunter", "Survivalist"])
        async with app.run_test() as pilot:
            menu = app.query_one(SelectMenu)
            self.assertEqual(menu.highlighted, 0)

            await pilot.press("down")
            self.assertEqual(menu.highlighted, 1)

            await pilot.press("down")
            self.assertEqual(menu.highlighted, 2)

            await pilot.press("down")
            self.assertEqual(menu.highlighted, 0, "should wrap back to the first option")

            await pilot.press("up")
            self.assertEqual(menu.highlighted, 2, "should wrap back to the last option")

    async def test_home_and_end_jump_to_bounds(self) -> None:
        app = _HostApp(["a", "b", "c", "d"])
        async with app.run_test() as pilot:
            menu = app.query_one(SelectMenu)

            await pilot.press("end")
            self.assertEqual(menu.highlighted, 3)

            await pilot.press("home")
            self.assertEqual(menu.highlighted, 0)

    async def test_vim_keys_behave_like_arrows(self) -> None:
        app = _HostApp(["a", "b", "c"])
        async with app.run_test() as pilot:
            menu = app.query_one(SelectMenu)

            await pilot.press("j")
            self.assertEqual(menu.highlighted, 1)

            await pilot.press("k")
            self.assertEqual(menu.highlighted, 0)

    async def test_navigation_posts_highlighted_messages(self) -> None:
        app = _HostApp(["a", "b", "c"])
        async with app.run_test() as pilot:
            await pilot.press("down")
            await pilot.pause()
            self.assertIn((1, "b"), app.highlighted_events)


class TestSelectMenuConfirmationAndCancel(unittest.IsolatedAsyncioTestCase):
    async def test_enter_posts_selected_with_current_highlight(self) -> None:
        app = _HostApp(["Fighter", "Hunter", "Survivalist"])
        async with app.run_test() as pilot:
            await pilot.press("down")
            await pilot.press("enter")
            await pilot.pause()
            self.assertEqual(app.selected_events, [(1, "Hunter")])

    async def test_escape_posts_cancelled(self) -> None:
        app = _HostApp(["Fighter", "Hunter"])
        async with app.run_test() as pilot:
            await pilot.press("escape")
            await pilot.pause()
            self.assertEqual(app.cancelled_events, 1)


if __name__ == "__main__":
    unittest.main()
