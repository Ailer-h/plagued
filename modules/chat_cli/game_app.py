"""Game app: boots into the main menu, from which New Game / Load Save are reached."""
from __future__ import annotations

from textual.app import App
from textual.binding import Binding

from modules.chat_cli.screens import MainMenuScreen


class GameApp(App):
    """Terminal game app, starting on the main menu screen."""

    CSS_PATH = "game_app.tcss"
    BINDINGS = [Binding("ctrl+q", "quit", "Quit")]

    def on_mount(self) -> None:
        self.push_screen(MainMenuScreen())


def main() -> None:
    GameApp().run()


if __name__ == "__main__":
    main()
