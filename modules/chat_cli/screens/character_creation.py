"""Character creation screen: choose a name, class, and skills before a new game begins."""
from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Static

from modules.chat_cli.widgets import SelectMenu, SkillAllocator
from modules.entities.Player import SKILL_DEFINITIONS
from modules.entities.PlayerClass import PlayerClass

BASE_HP = 100
DEFAULT_NAME = "Wanderer"


def _class_summary() -> Text:
    name_width = max(len(class_name) for class_name in PlayerClass.classes)
    hp_width = max(len(f"{perks['healthIncrease']:+d}") for perks in PlayerClass.classes.values())

    summary = Text()
    for class_name, perks in PlayerClass.classes.items():
        bonuses = ", ".join(f"{attr.upper()} +{value}" for attr, value in perks["bonusAttributes"].items())
        hp = f"{perks['healthIncrease']:+d}".rjust(hp_width)
        summary.append(f"{class_name.capitalize():<{name_width}}", style="bold cyan")
        summary.append(f"  HP {hp} | {bonuses}\n", style="dim")
    return summary


class CharacterCreationScreen(Screen):
    """Collects a character name, class, and skill allocation, then hands off to the game screen."""

    DEFAULT_CSS = """
    CharacterCreationScreen #creation-body {
        align: center middle;
        height: 1fr;
    }
    CharacterCreationScreen #creation-wrapper {
        width: auto;
        height: auto;
        margin-right: 2;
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
        margin-bottom: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="creation-body"):
            with Vertical(id="creation-wrapper"):
                yield Static("Character Creation", id="title")
                yield Input(placeholder="Enter your name", id="name-input")
                yield Static(_class_summary(), id="class-summary")
                yield SelectMenu(
                    list(PlayerClass.classes.keys()),
                    title="Choose your class",
                )
                yield Button("Begin Adventure", id="begin-button")
            yield SkillAllocator(list(SKILL_DEFINITIONS.keys()), id="skill-panel")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#name-input", Input).focus()
        first_class = self.query_one(SelectMenu).options[0]
        self._sync_skill_panel(first_class)

    def _sync_skill_panel(self, class_name: str) -> None:
        perks = PlayerClass.getClassPerks(class_name)
        self.query_one(SkillAllocator).configure(perks["baseSkills"], perks["skillPoints"])

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.query_one(SelectMenu).focus()

    def on_select_menu_highlighted(self, message: SelectMenu.Highlighted) -> None:
        self._sync_skill_panel(message.value)

    def on_select_menu_selected(self, message: SelectMenu.Selected) -> None:
        self._sync_skill_panel(message.value)
        self.query_one(SkillAllocator).focus()

    def on_select_menu_cancelled(self, message: SelectMenu.Cancelled) -> None:
        self.app.pop_screen()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "begin-button":
            self._begin_adventure()

    def _begin_adventure(self) -> None:
        menu = self.query_one(SelectMenu)
        player_class = menu.options[menu.highlighted]
        perks = PlayerClass.getClassPerks(player_class)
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
            "skills": self.query_one(SkillAllocator).values(),
        }

        from modules.chat_cli.screens.game_screen import GameScreen

        self.app.switch_screen(GameScreen(player_data))
