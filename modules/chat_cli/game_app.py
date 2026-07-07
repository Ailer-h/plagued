"""Game window app: ChatWindow acts as the game log on the left, PlayerStatus on the right."""
from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal
from textual.widgets import Footer, Header, Input

from modules.chat_cli.widgets import ChatWindow, PlayerStatus

DEMO_PLAYER = {
    "name": "Ashen",
    "player_class": "combatant",
    "lvl": 3,
    "current_hp": 68,
    "max_hp": 90,
    "xp": 340,
    "stats": {"str": 12, "thg": 10, "int": 6, "chr": 5, "sns": 8, "agi": 9},
}


class GameApp(App):
    """Terminal game view: the game window on the left, player status on the right."""

    CSS_PATH = "game_app.tcss"
    BINDINGS = [Binding("ctrl+q", "quit", "Quit")]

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
        game.add_message("narrator", "You wake up in a dim, unfamiliar room...")

        self.query_one("#status", PlayerStatus).update_player(**DEMO_PLAYER)

        self.query_one("#prompt", Input).focus()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        text = event.value.strip()
        event.input.value = ""
        if not text:
            return

        game = self.query_one("#game", ChatWindow)

        if text == "/quit":
            self.exit()
        else:
            game.add_message("player", text)
            game.add_message("narrator", "(demo) Nothing happens.")

        self.query_one("#prompt", Input).focus()


def main() -> None:
    GameApp().run()


if __name__ == "__main__":
    main()
