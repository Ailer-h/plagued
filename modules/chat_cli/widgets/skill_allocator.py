"""Right-panel widget for allocating a new character's skill points."""
from __future__ import annotations

import re

from textual.containers import Horizontal, VerticalScroll
from textual.widgets import Button, Static


def _format_skill_name(skill_name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", " ", skill_name).title()


class SkillAllocator(VerticalScroll):
    """Lists every skill with a +/- allocator, gated by a class's skill point pool.

    A class's baseSkills entries are either a plain skill name (an unconditional
    free skill, starting at 5) or a tuple of skill names (a choice group: both
    options are highlighted as eligible, but the free 5 only applies to whichever
    one the player clicks to select).
    """

    DEFAULT_CSS = """
    SkillAllocator {
        border: round $accent;
        padding: 0 1;
        width: 46;
    }
    SkillAllocator #skill-points-header {
        text-style: bold;
        text-align: center;
        margin-bottom: 1;
    }
    SkillAllocator .skill-row {
        height: 1;
        margin-bottom: 0;
    }
    SkillAllocator .skill-name {
        width: 1fr;
        height: 1;
        min-width: 0;
        border: none !important;
        border-top: none !important;
        border-bottom: none !important;
        padding: 0;
        background: transparent;
        color: $text;
        text-style: none;
        text-align: left;
        content-align: left middle;
    }
    SkillAllocator .skill-name:disabled {
        text-opacity: 100%;
    }
    SkillAllocator .skill-name--choice {
        color: $warning;
        text-style: bold;
    }
    SkillAllocator .skill-name--chosen {
        color: $success;
        text-style: bold;
    }
    SkillAllocator .skill-value {
        width: 3;
        text-align: center;
        color: $text-accent;
        text-style: bold;
    }
    SkillAllocator .skill-btn {
        min-width: 3;
        width: 3;
        height: 1;
        border: none !important;
        border-top: none !important;
        border-bottom: none !important;
        padding: 0;
    }
    """

    def __init__(self, skill_names: list[str], *, id: str | None = None) -> None:
        super().__init__(id=id)
        self.skill_names = skill_names
        self._plain_base_skills: set[str] = set()
        self._skill_to_group: dict[str, frozenset[str]] = {}
        self._group_choice: dict[frozenset[str], str | None] = {}
        self._points_total = 0
        self._points_spent = 0
        self._values: dict[str, int] = {name: 0 for name in skill_names}

    def compose(self):
        yield Static(id="skill-points-header")
        for skill_name in self.skill_names:
            with Horizontal(classes="skill-row"):
                yield Button(
                    _format_skill_name(skill_name),
                    id=f"choose-{skill_name}",
                    classes="skill-name",
                    disabled=True,
                )
                yield Static("0", id=f"value-{skill_name}", classes="skill-value")
                yield Button("-", id=f"minus-{skill_name}", classes="skill-btn")
                yield Button("+", id=f"plus-{skill_name}", classes="skill-btn")

    def on_mount(self) -> None:
        self.border_title = "Skills"
        self._refresh_all()

    @property
    def remaining_points(self) -> int:
        return self._points_total - self._points_spent

    def values(self) -> dict[str, int]:
        return dict(self._values)

    def configure(self, base_skills: list, skill_points: int) -> None:
        """Resets the allocation for a newly (pre)selected class.

        base_skills is the class's raw baseSkills list: plain skill names are
        unconditional free skills, tuples are choice groups (pick one).
        """
        self._plain_base_skills = set()
        self._skill_to_group = {}
        groups: list[frozenset[str]] = []

        for entry in base_skills:
            if isinstance(entry, tuple):
                group = frozenset(entry)
                groups.append(group)
                for skill_name in entry:
                    self._skill_to_group[skill_name] = group
            else:
                self._plain_base_skills.add(entry)

        self._group_choice = {group: None for group in groups}
        self._points_total = skill_points
        self._points_spent = 0
        self._values = {
            skill_name: (5 if skill_name in self._plain_base_skills else 0)
            for skill_name in self.skill_names
        }
        if self.is_mounted:
            self._refresh_all()

    def _base_value(self, skill_name: str) -> int:
        if skill_name in self._plain_base_skills:
            return 5
        group = self._skill_to_group.get(skill_name)
        if group is not None and self._group_choice.get(group) == skill_name:
            return 5
        return 0

    def _refresh_all(self) -> None:
        self.query_one("#skill-points-header", Static).update(
            f"Skill Points: {self.remaining_points}/{self._points_total}"
        )
        for skill_name in self.skill_names:
            self.query_one(f"#value-{skill_name}", Static).update(str(self._values[skill_name]))
            self._refresh_choice_button(skill_name)

    def _refresh_choice_button(self, skill_name: str) -> None:
        button = self.query_one(f"#choose-{skill_name}", Button)
        group = self._skill_to_group.get(skill_name)

        if group is None:
            button.disabled = True
            button.label = _format_skill_name(skill_name)
            button.remove_class("skill-name--choice", "skill-name--chosen")
            return

        chosen = self._group_choice.get(group) == skill_name
        button.disabled = False
        button.label = ("[x] " if chosen else "[ ] ") + _format_skill_name(skill_name)
        button.set_class(chosen, "skill-name--chosen")
        button.set_class(not chosen, "skill-name--choice")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id or ""
        if button_id.startswith("plus-"):
            self._increment(button_id.removeprefix("plus-"))
        elif button_id.startswith("minus-"):
            self._decrement(button_id.removeprefix("minus-"))
        elif button_id.startswith("choose-"):
            self._choose(button_id.removeprefix("choose-"))
        else:
            return
        event.stop()

    def _choose(self, skill_name: str) -> None:
        group = self._skill_to_group.get(skill_name)
        if group is None:
            return

        previous = self._group_choice.get(group)
        if previous == skill_name:
            return

        if previous is not None:
            self._values[previous] = max(0, self._values[previous] - 5)

        self._group_choice[group] = skill_name
        self._values[skill_name] += 5
        self._refresh_all()

    def _increment(self, skill_name: str) -> None:
        if skill_name not in self._values or self.remaining_points <= 0:
            return
        self._values[skill_name] += 1
        self._points_spent += 1
        self._refresh_all()

    def _decrement(self, skill_name: str) -> None:
        if skill_name not in self._values:
            return
        if self._values[skill_name] <= self._base_value(skill_name):
            return
        self._values[skill_name] -= 1
        self._points_spent -= 1
        self._refresh_all()
