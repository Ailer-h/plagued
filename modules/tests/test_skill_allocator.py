"""Tests for modules.chat_cli.widgets.skill_allocator.SkillAllocator."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from textual.app import App, ComposeResult
from textual.widgets import Button

from modules.chat_cli.widgets import SkillAllocator
from modules.entities.Player import SKILL_DEFINITIONS
from modules.entities.PlayerClass import PlayerClass

SKILL_NAMES = list(SKILL_DEFINITIONS.keys())


class _HostApp(App):
    """Minimal app hosting a single SkillAllocator, sized generously so no
    button ends up scrolled outside the test viewport."""

    def compose(self) -> ComposeResult:
        yield SkillAllocator(SKILL_NAMES, id="skill-panel")


class TestConfigure(unittest.IsolatedAsyncioTestCase):
    async def test_plain_base_skill_starts_at_five(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)):
            panel = app.query_one(SkillAllocator)
            perks = PlayerClass.getClassPerks("Fighter")
            panel.configure(perks["baseSkills"], perks["skillPoints"])
            # intimidation is Fighter's plain (non-choice) base skill.
            self.assertEqual(panel.values()["intimidation"], 5)

    async def test_choice_group_members_start_at_zero(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)):
            panel = app.query_one(SkillAllocator)
            perks = PlayerClass.getClassPerks("Fighter")
            panel.configure(perks["baseSkills"], perks["skillPoints"])
            # (fightMeelee, fightMeeleeWeapon) is a Fighter choice group: neither
            # gets the free 5 until the player clicks one.
            self.assertEqual(panel.values()["fightMeelee"], 0)
            self.assertEqual(panel.values()["fightMeeleeWeapon"], 0)

    async def test_other_skills_start_at_zero(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)):
            panel = app.query_one(SkillAllocator)
            perks = PlayerClass.getClassPerks("Fighter")
            panel.configure(perks["baseSkills"], perks["skillPoints"])
            self.assertEqual(panel.values()["athletics"], 0)

    async def test_points_pool_matches_class(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)):
            panel = app.query_one(SkillAllocator)
            perks = PlayerClass.getClassPerks("Hunter")
            panel.configure(perks["baseSkills"], perks["skillPoints"])
            self.assertEqual(panel.remaining_points, perks["skillPoints"])

    async def test_reconfigure_resets_previous_allocation(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = app.query_one(SkillAllocator)
            fighter = PlayerClass.getClassPerks("Fighter")
            panel.configure(fighter["baseSkills"], fighter["skillPoints"])

            await pilot.click("#plus-athletics")
            await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 1)

            hunter = PlayerClass.getClassPerks("Hunter")
            panel.configure(hunter["baseSkills"], hunter["skillPoints"])
            self.assertEqual(panel.values()["athletics"], 0)
            self.assertEqual(panel.remaining_points, hunter["skillPoints"])


class TestPlusMinusButtons(unittest.IsolatedAsyncioTestCase):
    async def _configured_panel(self, pilot, class_name="Fighter"):
        panel = pilot.app.query_one(SkillAllocator)
        perks = PlayerClass.getClassPerks(class_name)
        panel.configure(perks["baseSkills"], perks["skillPoints"])
        return panel

    async def test_plus_spends_a_point_and_raises_the_value(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            await pilot.click("#plus-athletics")
            await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 1)
            self.assertEqual(panel.remaining_points, 4)

    async def test_minus_cannot_go_below_zero_for_a_free_skill(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            await pilot.click("#minus-athletics")
            await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 0)
            self.assertEqual(panel.remaining_points, 5)

    async def test_minus_cannot_go_below_five_for_a_base_skill(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            for _ in range(3):
                await pilot.click("#minus-intimidation")
                await pilot.pause()
            self.assertEqual(panel.values()["intimidation"], 5)

    async def test_plus_is_blocked_once_points_run_out(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)  # Fighter: 5 points
            for _ in range(6):
                await pilot.click("#plus-athletics")
                await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 5)
            self.assertEqual(panel.remaining_points, 0)

    async def test_plus_then_minus_refunds_the_point(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            await pilot.click("#plus-athletics")
            await pilot.pause()
            await pilot.click("#minus-athletics")
            await pilot.pause()
            self.assertEqual(panel.values()["athletics"], 0)
            self.assertEqual(panel.remaining_points, 5)


class TestChoiceGroups(unittest.IsolatedAsyncioTestCase):
    async def _configured_panel(self, pilot, class_name="Fighter"):
        panel = pilot.app.query_one(SkillAllocator)
        perks = PlayerClass.getClassPerks(class_name)
        panel.configure(perks["baseSkills"], perks["skillPoints"])
        return panel

    async def test_plain_skill_choose_button_is_disabled(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            await self._configured_panel(pilot)
            button = pilot.app.query_one("#choose-intimidation", Button)
            self.assertTrue(button.disabled)

    async def test_group_member_choose_button_is_enabled(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            await self._configured_panel(pilot)
            button = pilot.app.query_one("#choose-fightMeelee", Button)
            self.assertFalse(button.disabled)

    async def test_choosing_a_group_member_grants_the_free_five(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            await pilot.click("#choose-fightMeelee")
            await pilot.pause()
            self.assertEqual(panel.values()["fightMeelee"], 5)
            self.assertEqual(panel.values()["fightMeeleeWeapon"], 0)
            self.assertEqual(panel.remaining_points, 5, "choosing must not cost skill points")

    async def test_switching_choice_preserves_extra_spent_points(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)

            await pilot.click("#choose-fightMeelee")
            await pilot.pause()
            await pilot.click("#plus-fightMeelee")
            await pilot.pause()
            await pilot.click("#plus-fightMeelee")
            await pilot.pause()
            self.assertEqual(panel.values()["fightMeelee"], 7)
            self.assertEqual(panel.remaining_points, 3)

            await pilot.click("#choose-fightMeeleeWeapon")
            await pilot.pause()
            self.assertEqual(panel.values()["fightMeelee"], 2, "keeps the 2 spent points, loses the free 5")
            self.assertEqual(panel.values()["fightMeeleeWeapon"], 5, "gains the free 5")
            self.assertEqual(panel.remaining_points, 3, "switching choice must not touch the points pool")

    async def test_choosing_the_already_chosen_skill_is_a_no_op(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            await pilot.click("#choose-fightMeelee")
            await pilot.pause()
            await pilot.click("#choose-fightMeelee")
            await pilot.pause()
            self.assertEqual(panel.values()["fightMeelee"], 5)
            self.assertEqual(panel.remaining_points, 5)

    async def test_unchosen_sibling_floor_drops_to_zero(self) -> None:
        app = _HostApp()
        async with app.run_test(size=(140, 60)) as pilot:
            panel = await self._configured_panel(pilot)
            await pilot.click("#choose-fightMeelee")
            await pilot.pause()
            await pilot.click("#choose-fightMeeleeWeapon")
            await pilot.pause()
            # fightMeelee is no longer chosen, so its minus floor is back to 0.
            await pilot.click("#minus-fightMeelee")
            await pilot.pause()
            self.assertEqual(panel.values()["fightMeelee"], 0)


if __name__ == "__main__":
    unittest.main()
