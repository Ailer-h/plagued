"""Widget that displays the player's live stats: HP/XP bars and core stats."""
from __future__ import annotations

import json
from pathlib import Path

from rich.console import Group
from rich.text import Text
from textual.containers import VerticalScroll
from textual.reactive import reactive
from textual.widgets import Static

STYLE_PATH = Path(__file__).resolve().parents[3] / "style.json"


def _load_style() -> dict:
    try:
        with STYLE_PATH.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}


STYLE = _load_style()
HP_COLOR = STYLE.get("HP_BAR", "red")
XP_COLOR = STYLE.get("XP_BAR", "green")

STAT_LABELS = {
    "str": "Strength",
    "thg": "Toughness",
    "int": "Intellect",
    "chr": "Charisma",
    "sns": "Senses",
    "agi": "Agility",
}

DEFAULT_PLAYER = {
    "name": "-",
    "player_class": "-",
    "lvl": 1,
    "current_hp": 0,
    "max_hp": 0,
    "xp": 0,
    "stats": {},
}


def _bar(current: int, maximum: int, *, width: int = 20, style: str = "red") -> Text:
    """Render a filled/empty block bar for a current/max stat."""
    ratio = 0 if maximum <= 0 else max(0, min(1, current / maximum))
    filled = round(ratio * width)
    bar = Text()
    bar.append("█" * filled, style=style)
    bar.append("░" * (width - filled), style="dim")
    return bar


class PlayerStatus(VerticalScroll):
    """Scrollable panel showing the player's name, class, HP/XP bars, and stats."""

    DEFAULT_CSS = """
    PlayerStatus {
        border: round $accent;
        padding: 0 1;
    }
    """

    player: reactive[dict | None] = reactive(None)

    def compose(self):
        yield Static(id="player-status-body")

    def on_mount(self) -> None:
        self.border_title = "Status"
        self._refresh_body()

    def watch_player(self, player: dict | None) -> None:
        self._refresh_body()

    def _refresh_body(self) -> None:
        if not self.is_mounted:
            return

        data = {**DEFAULT_PLAYER, **(self.player or {})}
        stats = data["stats"]

        header = Text()
        header.append(f"{data['name']}\n", style="bold white")
        header.append(f"Lvl {data['lvl']} {str(data['player_class']).capitalize()}", style="dim")

        hp_label = Text(f"HP  {data['current_hp']}/{data['max_hp']}\n", style=f"bold {HP_COLOR}")
        hp_bar = _bar(data["current_hp"], data["max_hp"], style=HP_COLOR)

        xp_label = Text(f"XP  {data['xp']}\n", style=f"bold {XP_COLOR}")
        xp_bar = _bar(data["xp"], max(data["xp"], 100), style=XP_COLOR)

        stats_block = Text()
        for key, label in STAT_LABELS.items():
            stats_block.append(f"{label:<10}", style="dim")
            stats_block.append(f"{stats.get(key, 0)}\n", style="bold cyan")

        self.query_one("#player-status-body", Static).update(
            Group(header, Text(), hp_label, hp_bar, Text(), xp_label, xp_bar, Text(), stats_block)
        )

    def update_player(self, **fields) -> None:
        """Merge the given fields (e.g. current_hp=5, stats={...}) and re-render."""
        merged = {**(self.player or {}), **fields}
        if "stats" in fields:
            merged["stats"] = {**(self.player or {}).get("stats", {}), **fields["stats"]}
        self.player = merged
