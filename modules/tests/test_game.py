"""Tests for the root-level Game class (game.py)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from game import Game
from modules.Managers.WeatherManager import WeatherManager


class TestGameInit(unittest.TestCase):
    def test_defaults(self) -> None:
        game = Game()
        self.assertEqual(game.currentDay, 0)
        self.assertFalse(game.isNight)
        self.assertFalse(game.isRaining)
        self.assertFalse(game.isSnowing)
        self.assertEqual(game.temperatureInC, 0)
        self.assertEqual(game.biomeWeather, "")
        self.assertIsNone(game.player)


class TestNewGame(unittest.TestCase):
    def test_starts_on_day_one_daytime(self) -> None:
        game = Game()
        game.newGame()
        self.assertEqual(game.currentDay, 1)
        self.assertFalse(game.isNight)

    def test_picks_a_known_biome_weather(self) -> None:
        game = Game()
        game.newGame()
        self.assertIn(game.biomeWeather, WeatherManager.weatherTypes)

    def test_rolls_weather_events_within_the_biomes_range(self) -> None:
        game = Game()
        game.newGame()
        low, high = WeatherManager.weatherTypes[game.biomeWeather]["temperatureRange"]
        self.assertGreaterEqual(game.temperatureInC, low)
        self.assertLess(game.temperatureInC, high)


class TestElapseDay(unittest.TestCase):
    def test_increments_current_day(self) -> None:
        game = Game()
        game.newGame()
        self.assertEqual(game.currentDay, 1)
        game.elapseDay()
        self.assertEqual(game.currentDay, 2)
        game.elapseDay()
        self.assertEqual(game.currentDay, 3)

    def test_rerolls_weather_events_using_the_existing_biome(self) -> None:
        game = Game()
        game.newGame()
        biome_before = game.biomeWeather
        game.elapseDay()
        # elapseDay must not change which biome weather is active, only reroll
        # that biome's daily events.
        self.assertEqual(game.biomeWeather, biome_before)
        low, high = WeatherManager.weatherTypes[biome_before]["temperatureRange"]
        self.assertGreaterEqual(game.temperatureInC, low)
        self.assertLess(game.temperatureInC, high)


if __name__ == "__main__":
    unittest.main()
