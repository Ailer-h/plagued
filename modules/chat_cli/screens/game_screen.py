"""Game screen: the game log on the left, player status on the right."""
from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.screen import Screen
from textual.widgets import Footer, Header, Input

from modules.chat_cli.widgets import ChatWindow, PlayerStatus


class GameScreen(Screen):
    """Active playthrough view, initialised with the current player's data."""

    def __init__(self, player_data: dict) -> None:
        super().__init__()
        self.player_data = player_data

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="body"):
            yield ChatWindow(id="game")
            yield PlayerStatus(id="status")
        yield Input(placeholder="Type an action, or /quit", id="prompt")
        yield Footer()

    def on_mount(self) -> None:
        game = self.query_one("#game", ChatWindow)
        game.border_title = "Game"
        game.add_message(
            "narrator",
            f"{self.player_data['name']} wakes up in a dim, unfamiliar room...",
        )

        self.query_one("#status", PlayerStatus).update_player(**self.player_data)

        self.query_one("#prompt", Input).focus()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        text = event.value.strip()
        event.input.value = ""
        if not text:
            return

        game = self.query_one("#game", ChatWindow)

        if text == "/quit":
            self.app.exit()
        else:
            game.add_message("player", text)
            game.add_message("narrator", "(demo) Nothing happens.")

        self.query_one("#prompt", Input).focus()
