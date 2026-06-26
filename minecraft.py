# ==============================
# MINECRAFT MINI - URSINA ENGINE
# ==============================

from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random
import math

app = Ursina()

# ==============================
# SETTINGS
# ==============================
CHUNK_SIZE = 8
WORLD_SIZE = 4   # số chunk mỗi chiều
BLOCK_TYPES = ['grass', 'dirt', 'stone', 'sand', 'brick']

# ==============================
# TEXTURES
# ==============================
grass_texture = load_texture('white_cube')
dirt_texture = load_texture('white_cube')
stone_texture = load_texture('white_cube')
sand_texture = load_texture('white_cube')
brick_texture = load_texture('white_cube')

textures = {
    'grass': grass_texture,
    'dirt': dirt_texture,
    'stone': stone_texture,
    'sand': sand_texture,
    'brick': brick_texture
}

# ==============================
# SOUND (placeholder)
# ==============================
place_sound = Audio('coin', loop=False, autoplay=False)
break_sound = Audio('hit', loop=False, autoplay=False)

# ==============================
# VOXEL CLASS
# ==============================
class Voxel(Button):
    def __init__(self, position=(0,0,0), texture=grass_texture):
        super().__init__(
            parent=scene,
            position=position,
            model='cube',
            origin_y=0.5,
            texture=texture,
            color=color.color(0, 0, random.uniform(0.9, 1)),
            scale=1
        )

    def input(self, key):
        if self.hovered:
            if key == 'left mouse down':
                break_sound.play()
                destroy(self)

            if key == 'right mouse down':
                place_sound.play()
                Voxel(position=self.position + mouse.normal, texture=current_texture)

# ==============================
# TERRAIN GENERATION
# ==============================
def generate_height(x, z):
    # pseudo noise (simple)
    return int((math.sin(x * 0.3) + math.cos(z * 0.3)) * 2 + 5)

def generate_chunk(cx, cz):
    for x in range(CHUNK_SIZE):
        for z in range(CHUNK_SIZE):
            world_x = cx * CHUNK_SIZE + x
            world_z = cz * CHUNK_SIZE + z

            height = generate_height(world_x, world_z)

            for y in range(height):
                if y == height - 1:
                    texture = grass_texture
                elif y > height - 4:
                    texture = dirt_texture
                else:
                    texture = stone_texture

                Voxel(position=(world_x, y, world_z), texture=texture)

# ==============================
# WORLD GENERATION
# ==============================
for cx in range(WORLD_SIZE):
    for cz in range(WORLD_SIZE):
        generate_chunk(cx, cz)

# ==============================
# PLAYER
# ==============================
player = FirstPersonController()
player.gravity = 0.5
player.jump_height = 1.5
player.speed = 5
player.cursor.visible = False

# ==============================
# SKY & LIGHT
# ==============================
Sky()
sun = DirectionalLight()
sun.look_at(Vec3(1,-1,-1))

# day-night cycle
time_of_day = 0

def update_day_night():
    global time_of_day
    time_of_day += time.dt * 5
    sun.rotation_x = time_of_day
    sun.rotation_y = time_of_day

# ==============================
# HOTBAR UI
# ==============================
hotbar = []
current_slot = 0
current_texture = grass_texture

for i, block in enumerate(BLOCK_TYPES):
    btn = Button(
        parent=camera.ui,
        model='quad',
        texture=textures[block],
        scale=0.08,
        position=(-0.3 + i * 0.12, -0.45)
    )
    hotbar.append(btn)

selector = Entity(
    parent=camera.ui,
    model='quad',
    color=color.white,
    scale=0.1,
    position=hotbar[0].position
)

def update_hotbar():
    global current_texture
    selector.position = hotbar[current_slot].position
    current_texture = textures[BLOCK_TYPES[current_slot]]

# ==============================
# CROSSHAIR
# ==============================
crosshair = Entity(
    parent=camera.ui,
    model='quad',
    color=color.black,
    scale=0.01
)

# ==============================
# MENU
# ==============================
menu = Entity(parent=camera.ui)

title = Text("MINECRAFT PYTHON", parent=menu, scale=2, y=0.3)

start_btn = Button(text='Start', parent=menu, y=0)
exit_btn = Button(text='Exit', parent=menu, y=-0.2)

def start_game():
    menu.disable()
    mouse.locked = True

def exit_game():
    application.quit()

start_btn.on_click = start_game
exit_btn.on_click = exit_game

# ==============================
# INPUT SYSTEM
# ==============================
def input(key):
    global current_slot

    if key in ['1','2','3','4','5']:
        current_slot = int(key) - 1
        update_hotbar()

    if key == 'escape':
        mouse.locked = False
        menu.enable()

# ==============================
# UPDATE LOOP
# ==============================
def update():
    update_day_night()

# ==============================
# RUN
# ==============================
app.run()