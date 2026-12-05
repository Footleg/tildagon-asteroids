"""
# Vector object class used for vector graphics games.
#
# Copyright (C) 2026 Paul Fretwell - aka 'Footleg'
#
# Based on original code published under a GPL-3.0 license at 
# https://github.com/samneggs/pi-pico in 2021.
#
# Released under the [GPL-3.0 License](https://opensource.org/license/gpl-3.0).
"""
class Obj_Types():
    SHIP = 1
    ASTEROID = 2
    LETTER = 3
    NUMBER = 4

class Obj_Point():
    def __init__(self):
        self.x = 0
        self.y = 0

class Vector_Object():
    """ Used for all vector objects (ship, asteroids, letters for game messages) """
    def __init__(self, object_type, glyph, tumble, x, y, size, colour, backcolour):
        self.x = x                     # position x 
        self.y = y                     # position y
        self.ax = 0                    # accel x
        self.ay = 0                    # accel y 
        self.deg = 0                   # degrees obj is pointing
        self.size = size               # size of obj
        self.scale = 1.0               # scale of obj
        self.coll = self.size          # collision h and w (converted to mean radius using calc_coll later)
        self.exp = 0                   # explode progression
        self.pt = []                   # active points
        self.ptrad = glyph.rad         # radius - points
        self.ptdeg = glyph.deg         # degrees - points
        self.pts = len(glyph.rad) * 2  # number of points (double the number of glyph points as converted to lines between them)
        self.tumble = tumble           # degrees added for tumbling
        self.active = True             # show on screen, move...
        self.back_colour = backcolour
        self.colour = colour 
        self.type = object_type
        # Additional properties only for ships
        if object_type == 1:
            self.lives = 0
            self.self_destruct = 0
            self.spin_thrust = 0.0
            self.shields_on = False             # ship can take damage

        for i in range(0, self.pts):
            self.pt.append(Obj_Point())


    def calc_coll(self, scale=1.0):
        """ Sets collision radius to mean of object points radius """
        mean_rad = 0
        for i in range(len(self.ptrad)-1):
            mean_rad += self.ptrad[i];
        mean_rad = int(self.size * self.scale * scale * mean_rad) // ((len(self.ptrad)-1) * 4)
        self.coll = mean_rad

