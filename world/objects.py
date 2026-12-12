
from abc import ABC
from enum import Enum


class FoodType(Enum):

    MEAT = (2, False, 1)
    FRUIT = (1, True, 1)

    def __init__(self, calory_points, farmable, weight):
        self.calory_points = calory_points
        self.farmable = farmable
        self.weight = weight

    @staticmethod
    def is_valid_food_type(name: str) -> bool:
        return name.upper() in FoodType.__members__


class Object(ABC):

    def __init__(self):
        self.name: str
        self.weight: float


class Consumable(Object, ABC):

    def __init__(self):
        super().__init__()
        self.calory_points: float
        self.farmable: bool
        # TODO maybe add secondary effects


class Food(Consumable):

    def __init__(self, name: str):
        super().__init__()

        if not FoodType.is_valid_food_type(name):
            raise ValueError(f"Food type {name} is not valid")

        self.food_type = FoodType[name.upper()]
        self.calory_points = 1
        self.farmable = False


class Drink(Consumable):

    def __init__(self):
        super().__init__()
        self.calory_points = 1
        self.farmable = False
