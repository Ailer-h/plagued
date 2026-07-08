from modules.Managers.RGNManager import RNGManager as rng
from dataclasses import dataclass
from random import choices, randrange

@dataclass
class WeatherManager():

    weatherTypes = {
        "Humid": {
            "rainChance": 0.35,
            "snowChance": 0,
            "temperatureRange": (15,30),
            "mapWeight": 0.25
        },
        "Dry": {
            "rainChance": 0.05,
            "snowChance": 0,
            "temperatureRange": (18,35),
            "mapWeight": 0.1
        },
        "Arid": {
            "rainChance": 0,
            "snowChance": 0,
            "temperatureRange": (20,40),
            "mapWeight": 0.05
        },
        "Snowy": {
            "rainChance": 0.1,
            "snowChance": 0.35,
            "temperatureRange": (-10,10),
            "mapWeight": 0.15
        },
        "Default": {
            "rainChance": 0.2,
            "snowChance": 0.01,
            "temperatureRange": (0,25),
            "mapWeight": 0.45
        }
    }

    @staticmethod
    def _getTotalWeights() -> float:
        return sum(map(lambda x: x["mapWeight"], WeatherManager.weatherTypes.values()))
    
    @staticmethod
    def getWeatherType() -> str:
        return choices(list(WeatherManager.weatherTypes.keys()), weights=map(lambda x: x["mapWeight"], WeatherManager.weatherTypes.values()), k=1)[0]
    
    @staticmethod
    def getWeatherValues(weatherType: str) -> dict:
        return WeatherManager.weatherTypes.get(weatherType)
    
    @staticmethod
    def getWeatherEvents(weatherType: str) -> dict:
        weatherValues = WeatherManager.getWeatherValues(weatherType)

        weatherEvents = {
            "isRaining": rng.getBoolEvent(weatherValues.get("rainChance")),
            "isSnowing": rng.getBoolEvent(weatherValues.get("snowChance")),
            "temperature": randrange(*weatherValues.get("temperatureRange"))
        }

        if weatherEvents["temperature"] > 3:
            weatherEvents["isSnowing"] = False

        if weatherEvents["isSnowing"]:
            weatherEvents["isRaining"] = False
        
        return weatherEvents