from dataclasses import dataclass

@dataclass
class Class:

    classes = {
        "fighter": {
            "healthIncrease": 25,
            "bonusAttributes": {
                "str": 1,
                "con": 1
            },
            "profficiencies": [],
            "baseSkills": [ ("fightMeelee", "fightMeeleeWeapon"), "intimidation" ],
            "skillPoints": 5
        },
        "hunter": {
            "healthIncrease": 0,
            "bonusAttributes": {
                "agi": 1,
                "sns": 1
            },
            "profficiencies": [],
            "baseSkills": [ ("shootRangedWeapon", "shootFireArm"), "survival", "furtivity" ],
            "skillPoints": 10
        },
        "survivalist": {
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
        
        if playerClass not in Class.classes:
            playerClass = "fighter"
        
        return Class.classes.get(playerClass)