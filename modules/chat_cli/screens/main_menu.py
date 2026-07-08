"""Main menu screen: entry point of the game, offers New Game / Load Save / Quit."""
from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Footer, Header, Static

from modules.chat_cli.widgets import SelectMenu

MENU_OPTIONS = ["New Game", "Load Save", "Quit"]


class MainMenuScreen(Screen):
    """First screen shown on launch, hosting the New Game/Load Save/Quit menu."""

    DEFAULT_CSS = """
    MainMenuScreen {
        align: center middle;
    }
    MainMenuScreen #menu-wrapper {
        width: auto;
        height: auto;
        align: center middle;
    }
    MainMenuScreen #title {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    MainMenuScreen SelectMenu {
        min-width: 30;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical(id="menu-wrapper"):
            yield Static("PLAGUED", id="title")
            yield SelectMenu(MENU_OPTIONS, title="Main Menu")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one(SelectMenu).focus()

    def on_select_menu_selected(self, message: SelectMenu.Selected) -> None:
        if message.value == "New Game":
            from modules.chat_cli.screens.character_creation import CharacterCreationScreen

            self.app.push_screen(CharacterCreationScreen())
        elif message.value == "Load Save":
            from modules.chat_cli.screens.load_save import LoadSaveScreen

            self.app.push_screen(LoadSaveScreen())
        elif message.value == "Quit":
            self.app.exit()
