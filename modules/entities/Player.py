from typing import TypedDict

class PlayerInfo(TypedDict):
    name: str
    constitution: int
    intelect: int
    agility: int
    charisma: int
    strength: int
    senses: int

    skills: dict[str, int]

class Player:

    def __init__(self):
        
        self.name

        self.constitution = 0
        self.intelect = 0
        self.agility = 0
        self.charisma = 0
        self.strength = 0
        self.senses = 0

        self.lvl = 1
        
        self.skills = {
            "shootRangedWeapon" : { "proficiency": 0, "attributes": ("agi", "str") },
            "shootFireArm"      : { "proficiency": 0, "attributes": ("agi", "int") },
            "fightMeelee"       : { "proficiency": 0, "attributes": ("str", "con") },
            "fightMeeleeWeapon" : { "proficiency": 0, "attributes": ("str", "con", "agi") },
            "athletics"         : { "proficiency": 0, "attributes": ("con",) },
            "acrobatics"        : { "proficiency": 0, "attributes": ("con", "agi") },
            "survival"          : { "proficiency": 0, "attributes": ("int", "agi", "str") },
            "tinker"            : { "proficiency": 0, "attributes": ("int", "agi", "str") },
            "tatics"            : { "proficiency": 0, "attributes": ("int",) },
            "medicine"          : { "proficiency": 0, "attributes": ("int", "agi") },
            "investigation"     : { "proficiency": 0, "attributes": ("int", "sns") },
            "diplomacy"         : { "proficiency": 0, "attributes": ("chr",) },
            "intimidation"      : { "proficiency": 0, "attributes": ("chr", "str") },
            "furtivity"         : { "proficiency": 0, "attributes": ("agi", "int") }
        }

    def loadPlayerInfo(self, playerInfo: PlayerInfo) -> None:

        self.name = playerInfo["name"]

        self.constitution = playerInfo["constitution"]
        self.intelect = playerInfo["intelect"]
        self.agility = playerInfo["agility"]
        self.charisma = playerInfo["charisma"]
        self.strength = playerInfo["strength"]
        self.senses = playerInfo["senses"]

        for skillName, skillProficiency in playerInfo["skills"].values():
            try:
                self.skills[skillName]["proficiency"] = skillProficiency
            
            except KeyError:
                continue
    
    def getPlayerAttr(self, attrKey: str) -> int:
        attributes = {
            "con": self.constitution,
            "int": self.intelect,
            "agi": self.agility,
            "chr": self.charisma,
            "str": self.strength,
            "sns": self.senses
        }

        return attributes.get(attrKey, 0)

    def skill_check(self, attributes: tuple, skill_proficiency: int, goal: int, equipment_proficiency: int | None = None) -> True:

        if len(attributes) < 1 or len(attributes) > 2:
            raise ValueError("There must be at least one and at max two attributes")
        
        if len(attributes) == 1:
            main_attr_value: int = self.getPlayerAttr(attributes[0])
            secondary_attr_value: int = 0
        
        elif len(attributes) == 2:
            main_attr_value: int = self.getPlayerAttr(attributes[0])
            secondary_attr_value: int = self.getPlayerAttr(attributes[1])

        if equipment_proficiency:
            roll = skill_proficiency + (equipment_proficiency * main_attr_value) + secondary_attr_value

        else:
            roll = skill_proficiency + main_attr_value + secondary_attr_value

        return roll >= goal