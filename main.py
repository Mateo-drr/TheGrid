from identity_disk import Program, IdentityDisk
from grid_viewer import GridViewer
from world.the_grid import Grid
from world import objects
import random

def field_of_view(program: Program, grid):
    visible_terrain = {}
    visible_objects = {}
    visible_programs = {}
    for dy in range(-program.fov["y"], program.fov["y"]+1):
        for dx in range(-program.fov["x"], program.fov["x"]+1):
            check_x = program.position["x"] + dx
            check_y = program.position["y"] + dy

            # first check visible objects
            if (check_y, check_x) in grid.objects:
                visible_objects[(check_y, check_x)] = grid.objects[(check_y, check_x)]

            # check if terrain is land or water
            visible_terrain[(check_y, check_x)] = grid.terrain_generator(check_x, check_y)

    # use position in grid, not program's internal believed position
    for coords, other_program in grid.programs.items():
        if other_program is not program:  # don't see yourself
            dy = abs(coords[0] - program.position["y"])
            dx = abs(coords[1] - program.position["x"])
            if dy <= program.fov["y"] and dx <= program.fov["x"]:
                # will add name if known program... or smth
                visible_programs[coords] = other_program.identity_disk.genes["suit"]

    print(visible_programs, "end print")
    return visible_terrain, visible_objects, visible_programs

# init pygame
grid_viewer = GridViewer()

# init grid world
grid = Grid()

# Create the program
tron = Program(IdentityDisk(), init_position={"y":0, "x":0}, name="tron")
clu = Program(IdentityDisk(), init_position={"y":10, "x":10}, name="clu")
programs_list = [tron, clu]

# schedule placement in the grid
for program in programs_list:
    grid.place_program(program)

startup = True

offsprings = []

# Game loop
while grid_viewer.events["running"]:

    if startup:
        # place scheduled items in the grid
        grid_viewer.draw(grid)
        startup = False
        continue

    grid_viewer.process_events()


    # SPAWNING NEW ITEMS
    if random.random() < 0.1:
        # schedule spawn random food # TODO add an objects list
        grid.place_object(
            x=random.randint(-100,100),
            y=random.randint(-100,100),
            object_instance=objects.Food("fruit")
        )
    if random.random() < 0.01:
        new_program = Program(IdentityDisk(), init_position={"y":0,"x":0}, name="stray")
        # schedule program placement
        grid.place_program(new_program)


    # OBSERVATION LOOP
    for program in grid.programs.values():
        visible_terrain, visible_objects, visible_programs = field_of_view(program, grid)
        program.look(visible_terrain, visible_objects, visible_programs)


    # ACTION LOOP
    current_programs = list(grid.programs.values()) # TODO maybe this will break program comparison after?
    for program in random.sample(current_programs, len(current_programs)): # TODO replace order with agility gene

        current_position = (program.position["y"], program.position["x"])

        food_pos = program.can_see_food()
        print(program.hunger)

        if program.desire_move(): # TODO this should be learned
            program.move()

        # Desired new position
        desired_position = (program.position["y"], program.position["x"])

        if desired_position in grid.objects: # there is some object in the desired position

            if isinstance(grid.objects[desired_position], objects.Food):
                # Eat the food!
                grid.remove_object(y=program.position["y"], x=program.position["x"])
                program.ate = True

        elif desired_position in grid.programs: # there is another program in the desired position

            other_program = grid.programs[desired_position]
            if other_program == program:
                pass # program didn't move i.e. desired position == current position
            else:
                # TODO for now undoing movement
                print("undoing movement", desired_position, current_position)
                program.position["y"], program.position["x"] = current_position

                offspring_identity_disk = program.identity_disk.crossover(other_program=other_program.identity_disk)
                # TODO spawn next to parents once gender is added, need a way to block reproduction with child
                offspring = Program(identity_disk=offspring_identity_disk, name="child", init_position={"y":20, "x":20})

                print("THEY LIKE EACH OTHER <3")
                offsprings.append(offspring)


        print([p.position for p in grid.programs.values()])
        # schedule position update in grid
        grid.remove_program(y=current_position[0], x=current_position[1], program=program)
        grid.place_program(program)

        # update program stats
        program.update_state()

    # TODO this should only receive grid. update grid by place program?
    grid_viewer.draw(grid)

    # programs_list = [p for p in programs_list if not p.derez]
    for p in list(grid.programs.values()):
        if p.derez:
            grid.remove_program(x=p.position["x"], y=p.position["y"], program=p)

    for offspring in offsprings:
        grid.place_program(offspring)

# Quit pygame
grid_viewer.quit()
