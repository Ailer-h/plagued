"""Tests for modules.entities.PlayerClass.PlayerClass."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from modules.entities.Player import SKILL_DEFINITIONS
from modules.entities.PlayerClass import PlayerClass

REQUIRED_PERK_KEYS = {"healthIncrease", "bonusAttributes", "profficiencies", "baseSkills", "skillPoints"}
VALID_ATTRS = {"con", "int", "agi", "chr", "str", "sns"}


class TestClassRoster(unittest.TestCase):
    def test_expected_classes_are_defined(self) -> None:
        self.assertEqual(set(PlayerClass.classes.keys()), {"Fighter", "Hunter", "Survivalist"})

    def test_every_class_has_the_required_perk_keys(self) -> None:
        for class_name, perks in PlayerClass.classes.items():
            with self.subTest(class_name=class_name):
                self.assertTrue(REQUIRED_PERK_KEYS.issubset(perks.keys()))

    def test_bonus_attributes_use_valid_attribute_keys(self) -> None:
        for class_name, perks in PlayerClass.classes.items():
            with self.subTest(class_name=class_name):
                self.assertTrue(set(perks["bonusAttributes"]).issubset(VALID_ATTRS))

    def test_skill_points_are_positive_ints(self) -> None:
        for class_name, perks in PlayerClass.classes.items():
            with self.subTest(class_name=class_name):
                self.assertIsInstance(perks["skillPoints"], int)
                self.assertGreater(perks["skillPoints"], 0)

    def test_base_skills_reference_real_skills(self) -> None:
        # Every plain or paired baseSkills entry must name a skill that actually
        # exists in Player.SKILL_DEFINITIONS, otherwise the skill panel can't
        # apply the class's free starting points to it.
        for class_name, perks in PlayerClass.classes.items():
            for entry in perks["baseSkills"]:
                names = entry if isinstance(entry, tuple) else (entry,)
                for name in names:
                    with self.subTest(class_name=class_name, skill=name):
                        self.assertIn(name, SKILL_DEFINITIONS)

    def test_base_skills_entries_are_str_or_tuple(self) -> None:
        for class_name, perks in PlayerClass.classes.items():
            for entry in perks["baseSkills"]:
                with self.subTest(class_name=class_name, entry=entry):
                    self.assertIsInstance(entry, (str, tuple))
                    if isinstance(entry, tuple):
                        self.assertTrue(all(isinstance(item, str) for item in entry))


class TestGetClassPerks(unittest.TestCase):
    def test_returns_the_matching_class(self) -> None:
        for class_name in PlayerClass.classes:
            self.assertIs(PlayerClass.getClassPerks(class_name), PlayerClass.classes[class_name])

    def test_unknown_class_falls_back_to_fighter(self) -> None:
        self.assertIs(PlayerClass.getClassPerks("NotARealClass"), PlayerClass.classes["Fighter"])


if __name__ == "__main__":
    unittest.main()
