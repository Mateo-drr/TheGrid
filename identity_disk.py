from __future__ import annotations

import numpy as np
import random

class IdentityDisk:
    def __init__(self, heritage=None):

        # genes to add:
        #
        # skills:
        # tanks, cars, destroyers
        suit_colors = ("blue", "white", "green", "red", "orange")

        if heritage is None:
            self.genes = { # TODO add gender
                "suit": random.choice(suit_colors),
                "agility": random.randint(0, 9),
                "aggressiveness": random.randint(0, 9),
                "stamina": random.randint(0, 9),
                "charisma": random.randint(0, 9),
                "strength": random.randint(0, 9),
            }
        else:
            self.genes = heritage

        self.mutation_rate = 0.05 # environment should be able to affect this

        self.mutate()

        # TODO add skills dictionary

    def crossover(self, other_program: IdentityDisk):
        """Uniform crossover with another IdentityDisk"""
        # TODO add a way of weighing parent importance i.e. gene dominance
        offspring = {}
        for key in self.genes.keys():
            if random.random() < 0.5:
                offspring[key] = self.genes[key]
            else:
                offspring[key] = other_program.genes[key]

        return IdentityDisk(heritage=offspring)

    def mutate(self):
        """Randomly mutate each gene with a given probability."""
        for key in self.genes.keys():
            if key != "suit":
                if random.random() < self.mutation_rate:
                    self.genes[key] = random.randint(0,9)

class Program:
    def __init__(self, identity_disk: IdentityDisk, name: str, init_position: dict):

        self.identity_disk = identity_disk
        self.name = name
        self.position = init_position
        self.fov = {"y": 10, "x": 10}
        self.visible_grid = None
        self.visible_objects = None
        self.visible_programs = None

        self.health = 10
        self.hunger = 10

        self.ate = False
        self.derez = False


    def desire_move(self):
        # should i move?
        # TODO this should be a learned behaviour
        move_around = random.random() < 0.1
        return move_around

    def look(self, visible_grid: dict, visible_objects: dict, visible_programs: dict):
        self.visible_grid = visible_grid
        self.visible_objects = visible_objects
        self.visible_programs = visible_programs

    def can_see_food(self):
        for key, value in self.visible_objects.items():
            if value == "food" and self.visible_grid[key] != "water":
                return key
        return None

    def can_see_program(self):
        # keys are coords [(y,x)] and values are suit color
        for coords, suit in self.visible_programs.items():
            if suit == self.identity_disk.genes["suit"]:
                print(suit, self.identity_disk.genes["suit"])
                # random chance of approaching?
                if random.random() < 0.5:
                    return coords
        # if not same suit color ignore
        return None
            

    def move_towards(self, target_y, target_x):
        # WATER CHECK HAS TO BE DONE BEFORE CALLING THIS
        # Calculate direction to target
        dy = target_y - self.position["y"]
        dx = target_x - self.position["x"]

        # Move one step in that direction
        # np.sign() returns -1, 0, or 1
        move_y = np.sign(dy)
        move_x = np.sign(dx)

        # self.position["y"] += move_y
        # self.position["x"] += move_x

        return move_y, move_x

    def move(self):

        # check if any objects of interest were seen

        #TODO need to add some kind of priority, aggressiveness based?

        # food
        food_position = self.can_see_food()
        # other programs
        program_position = self.can_see_program()


        if food_position is not None:
            delta_y, delta_x = self.move_towards(food_position[0], food_position[1])
        elif program_position is not None: # ie sees a program of same suit color
            delta_y, delta_x = self.move_towards(program_position[0], program_position[1])
        else:
            delta_x = np.random.randint(low=-1,high=1+1)
            delta_y = np.random.randint(low=-1,high=1+1)

        new_x, new_y =  self.position["x"] + delta_x, self.position["y"] + delta_y
        match self.visible_grid[(new_y, new_x)]:
            case "land":
                self.position["x"] = new_x
                self.position["y"] = new_y
            case "water":
                pass # remain in the same position

    def update_state(self):
        # this should run at the end of all actions?
        if self.ate:
            self.hunger += 1
        else:
            self.hunger -= 0.1*random.random()

        if self.hunger < 0:
            # TODO consider health
            self.derez = True