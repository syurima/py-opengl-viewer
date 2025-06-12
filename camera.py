import numpy as np
from OpenGL.GLU import *

class Camera:
    def __init__(self, eye, target, up=[0, 1, 0]):
        self.eye = np.array(eye, dtype=np.float32)
        self.target = np.array(target, dtype=np.float32)
        self.up = np.array(up, dtype=np.float32)
        self.speed = 0.1
        self.orbit_radius = np.linalg.norm(self.eye - self.target)

    @staticmethod
    def from_bbox(minv, maxv):
        center = (minv + maxv) / 2
        diag = maxv - minv
        eye = center + diag
        return Camera(eye, center)

    def look_at(self):
        gluPerspective(45, 800/600, 0.1, 1000.0)
        gluLookAt(*self.eye, *self.target, *self.up)

    def handle_key(self, key, action):
        if action != 1: return
        fwd = self.target - self.eye
        fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, self.up)
        right /= np.linalg.norm(right)

        if key == 87:  # W
            self.eye += self.speed * fwd
            self.target += self.speed * fwd
        elif key == 83:  # S
            self.eye -= self.speed * fwd
            self.target -= self.speed * fwd
        elif key == 65:  # A
            self.eye -= self.speed * right
            self.target -= self.speed * right
        elif key == 68:  # D
            self.eye += self.speed * right
            self.target += self.speed * right
        elif key == 81:  # Q
            self.eye += self.speed * self.up
            self.target += self.speed * self.up
        elif key == 69:  # E
            self.eye -= self.speed * self.up
            self.target -= self.speed * self.up
        elif key == 263:  # LEFT
            self.target -= self.speed * right
        elif key == 262:  # RIGHT
            self.target += self.speed * right
        elif key == 265:  # UP
            self.target += self.speed * self.up
        elif key == 264:  # DOWN
            self.target -= self.speed * self.up
