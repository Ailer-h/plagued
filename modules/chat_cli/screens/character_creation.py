"""Character creation screen: choose a name and starting class before a new game begins."""
from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Footer, Header, Input, Static

from modules.chat_cli.widgets import SelectMenu
from modules.entities.Class import Class

BASE_HP = 100
DEFAULT_NAME = "Wanderer"


def _class_summary() -> Text:
    name_width = max(len(class_name) for class_name in Class.classes)
    hp_width = max(len(f"{perks['healthIncrease']:+d}") for perks in Class.classes.values())

    summary = Text()
    for class_name, perks in Class.classes.items():
        bonuses = ", ".join(f"{attr.upper()} +{value}" for attr, value in perks["bonusAttributes"].items())
        hp = f"{perks['healthIncrease']:+d}".rjust(hp_width)
        summary.append(f"{class_name.capitalize():<{name_width}}", style="bold cyan")
        summary.append(f"  HP {hp} | {bonuses}\n", style="dim")
    return summary


class CharacterCreationScreen(Screen):
    """Collects a character name and class, then hands off to the game screen."""

    DEFAULT_CSS = """
    CharacterCreationScreen {
        align: center middle;
    }
    CharacterCreationScreen #creation-wrapper {
        width: auto;
        height: auto;
    }
    CharacterCreationScreen #title {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }
    CharacterCreationScreen #name-input {
        width: 40;
        margin-bottom: 1;
    }
    CharacterCreationScreen #class-summary {
        margin-bottom: 1;
    }
    CharacterCreationScreen SelectMenu {
        min-width: 40;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Vertical(id="creation-wrapper"):
            yield Static("Character Creation", id="title")
            yield Input(placeholder="Enter your name", id="name-input")
            yield Static(_class_summary(), id="class-summary")
            yield SelectMenu(
                list(Class.classes.keys()),
                title="Choose your class",
            )
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#name-input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.query_one(SelectMenu).focus()

    def on_select_menu_selected(self, message: SelectMenu.Selected) -> None:
        player_class = message.value
        perks = Class.getClassPerks(player_class)
        max_hp = BASE_HP + perks["healthIncrease"]
        name = self.query_one("#name-input", Input).value.strip() or DEFAULT_NAME

        player_data = {
            "name": name,
            "player_class": player_class,
            "lvl": 1,
            "current_hp": max_hp,
            "max_hp": max_hp,
            "xp": 0,
            "stats": dict(perks["bonusAttributes"]),
        }

        from modules.chat_cli.screens.game_screen import GameScreen

        self.app.switch_screen(GameScreen(player_data))

    def on_select_menu_cancelled(self, message: SelectMenu.Cancelled) -> None:
        self.app.pop_screen()
