from random import randrange
from modules.Managers.WeatherManager import WeatherManager
from modules.Managers.RGNManager import RNGManager as rng
from Types import BiomeWeathers

class Game:

    def __init__(self):
        
        self.currentDay: int = 0
        self.isNight: bool = False
        self.isRaining: bool = False
        self.isSnowing: bool = False
        self.temperatureInC: int = 0
        self.biomeWeather: int = ""

        self.player = None

    
    def elapseDay(self) -> None:
        """
        Function responsible for elapsing a new day on the playthrough.
        Runs RNG events for variety in the game.
        """

        self.currentDay += 1

        self.rollWeatherEvents()


    def newGame(self) -> None:
        
        self.currentDay = 1
        self.isNight = False

        self.biomeWeather = WeatherManager.getWeatherType()

        self.rollWeatherEvents()

    def rollWeatherEvents(self) -> None:
        weatherEvents = WeatherManager.getWeatherEvents(self.biomeWeather)

        self.isRaining = weatherEvents["isRaining"]
        self.isSnowing = weatherEvents["isSnowing"]
        self.temperatureInC = weatherEvents["temperature"]