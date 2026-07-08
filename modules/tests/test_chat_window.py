"""Tests for modules.chat_cli.widgets.chat_window.ChatWindow."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App, ComposeResult

from modules.chat_cli.widgets import ChatWindow
from modules.chat_cli.widgets.chat_window import ChatMessage


class _HostApp(App):
    def compose(self) -> ComposeResult:
        yield ChatWindow(id="chat")


class TestChatMessage(unittest.TestCase):
    def test_known_role_gets_its_own_css_class(self) -> None:
        message = ChatMessage("narrator", "Hello")
        self.assertTrue(message.has_class("role-narrator"))

    def test_unknown_role_falls_back_to_role_other(self) -> None:
        message = ChatMessage("mystery", "Hello")
        self.assertTrue(message.has_class("role-other"))


class TestChatWindow(unittest.IsolatedAsyncioTestCase):
    async def test_add_message_mounts_a_new_child(self) -> None:
        app = _HostApp()
        async with app.run_test():
            window = app.query_one(ChatWindow)
            self.assertEqual(len(window.children), 0)

            window.add_message("player", "Hello there")
            await app.workers.wait_for_complete()

            self.assertEqual(len(window.children), 1)
            self.assertIsInstance(window.children[0], ChatMessage)

    async def test_add_message_returns_the_created_message(self) -> None:
        app = _HostApp()
        async with app.run_test():
            window = app.query_one(ChatWindow)
            message = window.add_message("narrator", "It begins")
            self.assertEqual(message.role, "narrator")
            self.assertEqual(message.content_text, "It begins")

    async def test_multiple_messages_accumulate_in_order(self) -> None:
        app = _HostApp()
        async with app.run_test():
            window = app.query_one(ChatWindow)
            window.add_message("player", "first")
            window.add_message("narrator", "second")
            await app.workers.wait_for_complete()

            self.assertEqual(len(window.children), 2)
            self.assertEqual(window.children[0].content_text, "first")
            self.assertEqual(window.children[1].content_text, "second")


if __name__ == "__main__":
    unittest.main()
