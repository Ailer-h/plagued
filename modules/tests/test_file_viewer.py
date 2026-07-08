"""Tests for modules.chat_cli.widgets.file_viewer.FileViewer."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App, ComposeResult
from textual.widgets import Static

from modules.chat_cli.widgets import FileViewer

THIS_FILE = Path(__file__).resolve()


class _HostApp(App):
    def compose(self) -> ComposeResult:
        yield FileViewer(id="viewer")


class TestFileViewer(unittest.IsolatedAsyncioTestCase):
    async def test_defaults_to_no_file_loaded_message(self) -> None:
        app = _HostApp()
        async with app.run_test():
            viewer = app.query_one(FileViewer)
            body = viewer.query_one("#file-viewer-body", Static)
            self.assertEqual(body.content, "[dim]No file loaded[/]")

    async def test_load_sets_border_title_to_the_path(self) -> None:
        app = _HostApp()
        async with app.run_test():
            viewer = app.query_one(FileViewer)
            viewer.load(THIS_FILE)
            self.assertEqual(viewer.border_title, str(THIS_FILE))

    async def test_load_missing_file_shows_an_error(self) -> None:
        app = _HostApp()
        async with app.run_test():
            viewer = app.query_one(FileViewer)
            missing = THIS_FILE.parent / "does_not_exist_at_all.py"
            viewer.load(missing)
            body = viewer.query_one("#file-viewer-body", Static)
            self.assertIn("No such file", str(body.content))

    async def test_load_existing_file_does_not_raise(self) -> None:
        app = _HostApp()
        async with app.run_test():
            viewer = app.query_one(FileViewer)
            viewer.load(THIS_FILE)  # must not raise
            body = viewer.query_one("#file-viewer-body", Static)
            self.assertIsNotNone(body.content)

    async def test_expands_user_in_the_given_path(self) -> None:
        app = _HostApp()
        async with app.run_test():
            viewer = app.query_one(FileViewer)
            viewer.load(str(THIS_FILE))
            self.assertEqual(viewer.path, THIS_FILE.expanduser())


if __name__ == "__main__":
    unittest.main()
