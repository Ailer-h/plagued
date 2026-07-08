"""Load save screen: pick one of the existing saved games to resume."""
from __future__ import annotations

import json
from pathlib import Path

from textual import events
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Footer, Header, Static

from modules.chat_cli.widgets import SelectMenu

GAMES_PATH = Path(__file__).resolve().parents[3] / "data" / "games.json"


def _load_saves() -> dict:
    try:
        with GAMES_PATH.open("r", encoding="utf-8") as file:
            games = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}

    return {name: data for name, data in games.items() if data.get("player_data")}


def _to_player_data(save: dict) -> dict:
    player_data = save["player_data"]
    return {**player_data, "stats": player_data.get("stat", {})}


class LoadSaveScreen(Screen):
    """Lists saved games from data/games.json and resumes the chosen one."""

    DEFAULT_CSS = """
    LoadSaveScreen {
        align: center middle;
    }
    LoadSaveScreen #load-wrapper {
        width: auto;
        height: auto;
        align: center middle;
    }
    LoadSaveScreen #title {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    LoadSaveScreen SelectMenu {
        min-width: 30;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self.saves = _load_saves()

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical(id="load-wrapper"):
            yield Static("Load Save", id="title")
            if self.saves:
                yield SelectMenu(list(self.saves.keys()), title="Select a save")
            else:
                yield Static("No saved games found. Press Escape to go back.")
        yield Footer()

    def on_mount(self) -> None:
        if self.saves:
            self.query_one(SelectMenu).focus()

    def on_key(self, event: events.Key) -> None:
        if not self.saves and event.key == "escape":
            self.app.pop_screen()
            event.stop()

    def on_select_menu_selected(self, message: SelectMenu.Selected) -> None:
        from modules.chat_cli.screens.game_screen import GameScreen

        save = self.saves[message.value]
        self.app.switch_screen(GameScreen(_to_player_data(save)))

    def on_select_menu_cancelled(self, message: SelectMenu.Cancelled) -> None:
        self.app.pop_screen()
