"""Tests for modules.entities.Player."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from modules.entities.Player import SKILL_DEFINITIONS, Player
from modules.entities.PlayerClass import PlayerClass

VALID_ATTRS = {"con", "int", "agi", "chr", "str", "sns"}


class TestSkillDefinitions(unittest.TestCase):
    def test_not_empty(self) -> None:
        self.assertGreater(len(SKILL_DEFINITIONS), 0)

    def test_every_skill_attribute_is_valid(self) -> None:
        for skill_name, attributes in SKILL_DEFINITIONS.items():
            with self.subTest(skill=skill_name):
                self.assertIsInstance(attributes, tuple)
                self.assertTrue(1 <= len(attributes) <= 3)
                self.assertTrue(set(attributes).issubset(VALID_ATTRS))


class TestPlayerInit(unittest.TestCase):
    def setUp(self) -> None:
        self.player = Player()

    def test_defaults(self) -> None:
        self.assertIsNone(self.player.name)
        self.assertIsNone(self.player.className)
        self.assertEqual(self.player.hp, 100)
        self.assertEqual(self.player.lvl, 1)

    def test_attributes_start_at_zero(self) -> None:
        self.assertEqual(self.player.attributes, {key: 0 for key in VALID_ATTRS})

    def test_skills_mirror_skill_definitions(self) -> None:
        self.assertEqual(set(self.player.skills.keys()), set(SKILL_DEFINITIONS.keys()))
        for skill_name, attributes in SKILL_DEFINITIONS.items():
            with self.subTest(skill=skill_name):
                self.assertEqual(self.player.skills[skill_name]["proficiency"], 0)
                self.assertEqual(self.player.skills[skill_name]["attributes"], attributes)

    def test_skills_dict_is_a_fresh_copy_per_instance(self) -> None:
        # Two players must not share the same skills dict/state.
        other = Player()
        other.skills["athletics"]["proficiency"] = 3
        self.assertEqual(self.player.skills["athletics"]["proficiency"], 0)


class TestSkillCheck(unittest.TestCase):
    def setUp(self) -> None:
        self.player = Player()
        self.player.attributes["str"] = 4
        self.player.attributes["con"] = 2

    def test_rejects_no_attributes(self) -> None:
        with self.assertRaises(ValueError):
            self.player.skill_check((), skill_proficiency=0, goal=1)

    def test_rejects_more_than_two_attributes(self) -> None:
        with self.assertRaises(ValueError):
            self.player.skill_check(("str", "con", "agi"), skill_proficiency=0, goal=1)

    def test_single_attribute_success(self) -> None:
        # roll = proficiency(2) + str(4) = 6 >= goal(6)
        self.assertTrue(self.player.skill_check(("str",), skill_proficiency=2, goal=6))

    def test_single_attribute_failure(self) -> None:
        # roll = proficiency(0) + str(4) = 4 < goal(10)
        self.assertFalse(self.player.skill_check(("str",), skill_proficiency=0, goal=10))

    def test_two_attributes_sum_both(self) -> None:
        # roll = proficiency(1) + str(4) + con(2) = 7 >= goal(7)
        self.assertTrue(self.player.skill_check(("str", "con"), skill_proficiency=1, goal=7))

    def test_unknown_attribute_counts_as_zero(self) -> None:
        # roll = proficiency(5) + unknown(0) = 5 >= goal(5)
        self.assertTrue(self.player.skill_check(("does_not_exist",), skill_proficiency=5, goal=5))

    def test_equipment_proficiency_multiplies_main_attribute_only(self) -> None:
        # roll = proficiency(1) + (equip(2) * str(4)) + con(2) = 11 >= goal(11)
        self.assertTrue(
            self.player.skill_check(
                ("str", "con"), skill_proficiency=1, goal=11, equipment_proficiency=2
            )
        )


class TestLoadPlayerInfo(unittest.TestCase):
    def setUp(self) -> None:
        self.player = Player()
        self.player_info = {
            "name": "Aria",
            "con": 1,
            "int": 2,
            "agi": 3,
            "chr": 4,
            "str": 5,
            "sns": 6,
            "skills": {"athletics": 2, "survival": 1},
            "className": "Fighter",
        }

    def test_raises_if_already_loaded(self) -> None:
        self.player.className = "Fighter"
        with self.assertRaises(AttributeError):
            self.player.loadPlayerInfo(self.player_info)

    def test_sets_name_and_class(self) -> None:
        self.player.loadPlayerInfo(self.player_info)
        self.assertEqual(self.player.name, "Aria")
        self.assertEqual(self.player.className, "Fighter")

    def test_sets_base_attributes(self) -> None:
        self.player.loadPlayerInfo(self.player_info)
        # chr/sns aren't in Fighter's bonusAttributes, so these reflect the
        # raw playerInfo values with no class bonus mixed in.
        self.assertEqual(self.player.attributes["chr"], 4)
        self.assertEqual(self.player.attributes["sns"], 6)

    def test_applies_health_increase_from_class(self) -> None:
        self.player.loadPlayerInfo(self.player_info)
        expected_hp = 100 + PlayerClass.getClassPerks("Fighter")["healthIncrease"]
        self.assertEqual(self.player.hp, expected_hp)

    def test_loads_skill_proficiencies(self) -> None:
        self.player.loadPlayerInfo(self.player_info)
        self.assertEqual(self.player.skills["athletics"]["proficiency"], 2)
        self.assertEqual(self.player.skills["survival"]["proficiency"], 1)

    def test_applies_bonus_attributes_from_class(self) -> None:
        self.player.loadPlayerInfo(self.player_info)
        perks = PlayerClass.getClassPerks("Fighter")
        for attr, bonus in perks["bonusAttributes"].items():
            with self.subTest(attr=attr):
                self.assertEqual(self.player.attributes[attr], self.player_info[attr] + bonus)


if __name__ == "__main__":
    unittest.main()
