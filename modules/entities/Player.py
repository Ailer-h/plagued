from typing import TypedDict, Literal

from modules.entities.PlayerClass import PlayerClass

SKILL_DEFINITIONS: dict[str, tuple[str, ...]] = {
    "shootRangedWeapon" : ("agi", "str"),
    "shootFireArm"      : ("agi", "int"),
    "fightMeelee"       : ("str", "con"),
    "fightMeeleeWeapon" : ("str", "con", "agi"),
    "athletics"         : ("con",),
    "acrobatics"        : ("con", "agi"),
    "survival"          : ("int", "agi", "str"),
    "tinker"            : ("int", "agi", "str"),
    "tatics"            : ("int",),
    "medicine"          : ("int", "agi"),
    "investigation"     : ("int", "sns"),
    "diplomacy"         : ("chr",),
    "intimidation"      : ("chr", "str"),
    "furtivity"         : ("agi", "int"),
}

class PlayerInfo(TypedDict):
    name: str
    con: int
    int: int
    agi: int
    chr: int
    str: int
    sns: int

    skills: dict[str, int]

    className: Literal["Fighter", "Hunter", "Survivalist"]

class Player:

    def __init__(self):
        
        self.name = None

        self.hp = 100
        self.className = None

        self.attributes = {
            "con": 0,
            "int": 0,
            "agi": 0,
            "chr": 0,
            "str": 0,
            "sns": 0
        }

        self.lvl = 1
        
        self.skills = {
            skillName: { "proficiency": 0, "attributes": attributes }
            for skillName, attributes in SKILL_DEFINITIONS.items()
        }

    def loadPlayerInfo(self, playerInfo: PlayerInfo) -> None:

        if self.className:
            raise AttributeError("Player already loaded")

        self.name = playerInfo["name"]

        self.attributes["con"] = playerInfo["con"]
        self.attributes["int"] = playerInfo["int"]
        self.attributes["agi"] = playerInfo["agi"]
        self.attributes["chr"] = playerInfo["chr"]
        self.attributes["str"] = playerInfo["str"]
        self.attributes["sns"] = playerInfo["sns"]

        # Loads skill proficiencies
        for skillName, skillProficiency in playerInfo["skills"].items():
            try:
                self.skills[skillName]["proficiency"] = skillProficiency
            
            except KeyError:
                continue

        self.className = playerInfo["className"]

        classPerks = PlayerClass.getClassPerks(self.className)

        self.hp += classPerks["healthIncrease"]

        # Loads bonus attributes
        for attr, value in classPerks["bonusAttributes"].items():
            try:
                self.attributes[attr] += value
            
            except KeyError:
                continue
            
    def skill_check(self, attributes: tuple, skill_proficiency: int, goal: int, equipment_proficiency: int | None = None) -> True:

        if len(attributes) < 1 or len(attributes) > 2:
            raise ValueError("There must be at least one and at max two attributes")
        
        if len(attributes) == 1:
            main_attr_value: int = self.attributes.get(attributes[0], 0)
            secondary_attr_value: int = 0
        
        elif len(attributes) == 2:
            main_attr_value: int = self.attributes.get(attributes[0], 0)
            secondary_attr_value: int = self.attributes.get(attributes[1], 0)

        if equipment_proficiency:
            roll = skill_proficiency + (equipment_proficiency * main_attr_value) + secondary_attr_value

        else:
            roll = skill_proficiency + main_attr_value + secondary_attr_value

        return roll >= goal