from dataclasses import dataclass

@dataclass
class PlayerClass:

    classes = {
        "Fighter": {
            "healthIncrease": 25,
            "bonusAttributes": {
                "str": 1,
                "con": 1
            },
            "profficiencies": [],
            "baseSkills": [ ("fightMeelee", "fightMeeleeWeapon"), "intimidation" ],
            "skillPoints": 5
        },
        "Hunter": {
            "healthIncrease": 0,
            "bonusAttributes": {
                "agi": 1,
                "sns": 1
            },
            "profficiencies": [],
            "baseSkills": [ ("shootRangedWeapon", "shootFireArm"), "survival", "furtivity" ],
            "skillPoints": 10
        },
        "Survivalist": {
            "healthIncrease": -5,
            "bonusAttributes": {
                "int": 1,
                "agi": 1
            },
            "profficiencies": [],
            "baseSkills": [ "survival", "medicine", ("tatics", "investigation"), ("tinker", "diplomacy") ],
            "skillPoints": 15
        },
    }

    @staticmethod
    def getClassPerks(playerClass: str) -> dict:

        if playerClass not in PlayerClass.classes:
            playerClass = "Fighter"

        return PlayerClass.classes.get(playerClass)