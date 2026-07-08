"""Tests for modules.Managers.WeatherManager.WeatherManager."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from modules.Managers.WeatherManager import WeatherManager


class TestWeatherTypes(unittest.TestCase):
    def test_get_weather_type_returns_a_known_type(self) -> None:
        for _ in range(200):
            weather_type = WeatherManager.getWeatherType()
            self.assertIn(weather_type, WeatherManager.weatherTypes)

    def test_get_weather_values_returns_the_matching_dict(self) -> None:
        for weather_type, expected in WeatherManager.weatherTypes.items():
            self.assertIs(WeatherManager.getWeatherValues(weather_type), expected)

    def test_get_weather_values_unknown_type_returns_none(self) -> None:
        self.assertIsNone(WeatherManager.getWeatherValues("NotARealWeather"))

    def test_total_weights_matches_manual_sum(self) -> None:
        expected = sum(values["mapWeight"] for values in WeatherManager.weatherTypes.values())
        self.assertAlmostEqual(WeatherManager._getTotalWeights(), expected)


class TestWeatherEvents(unittest.TestCase):
    def test_events_respect_invariants_for_every_weather_type(self) -> None:
        for weather_type, values in WeatherManager.weatherTypes.items():
            low, high = values["temperatureRange"]
            for _ in range(50):
                events = WeatherManager.getWeatherEvents(weather_type)

                with self.subTest(weather_type=weather_type):
                    self.assertIn("isRaining", events)
                    self.assertIn("isSnowing", events)
                    self.assertIn("temperature", events)

                    self.assertGreaterEqual(events["temperature"], low)
                    self.assertLess(events["temperature"], high)

                    if events["temperature"] > 3:
                        self.assertFalse(events["isSnowing"])

                    if events["isSnowing"]:
                        self.assertFalse(events["isRaining"])

    def test_snowy_weather_can_actually_snow_when_cold(self) -> None:
        # Snowy's range is (-10, 10), well within the "cold enough to snow" window,
        # so across enough trials at least one should snow (guards against the
        # isSnowing/isRaining coupling silently zeroing everything out).
        saw_snow = any(
            WeatherManager.getWeatherEvents("Snowy")["isSnowing"] for _ in range(300)
        )
        self.assertTrue(saw_snow, "expected at least one snowy roll out of 300 tries")


if __name__ == "__main__":
    unittest.main()
