import math

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from utils import cross_product, normalize_v, subtract_v, multiply_v, add_v

class Camera:
    speed = 0.05  # Movement speed

    def __init__(self, eye, target, up=[0, 1, 0]):
        self.eye = eye
        self.target = target
        self.up = up
        
    @staticmethod
    def from_bbox(min, max):
        center = add_v(min, max)
        center = multiply_v(center, 0.5)
        diag = subtract_v(max, min)
        eye = add_v(center, diag)
        up = [0, 1, 0]  # Default up vector OY
        return Camera(eye, center, up)

    def update(self):
        gluLookAt(*self.eye[:3], *self.target[:3], *self.up[:3])
        # print(f"Camera position: {self.eye}, Target: {self.target}, Up: {self.up}")  # Debugging output

    def get_right_vector(self):
        fwd = subtract_v(self.target, self.eye)
        fwd = normalize_v(fwd)
        right = cross_product(fwd, self.up)
        return normalize_v(right)
    
    def get_forward_vector(self):
        fwd = subtract_v(self.target, self.eye)
        return normalize_v(fwd)

    def orbit(self, dx, dy, sensitivity=0.005):
        offset = subtract_v(self.eye, self.target)
        distance = math.sqrt(sum(component ** 2 for component in offset))
        if distance == 0:
            return

        yaw = math.atan2(offset[0], offset[2]) - dx * sensitivity
        pitch = math.asin(max(-1.0, min(1.0, offset[1] / distance)))
        pitch = max(-math.pi / 2 + 0.01, min(math.pi / 2 - 0.01, pitch + dy * sensitivity))

        horizontal_distance = distance * math.cos(pitch)
        offset = [
            horizontal_distance * math.sin(yaw),
            distance * math.sin(pitch),
            horizontal_distance * math.cos(yaw),
        ]
        self.eye = add_v(self.target, offset)

    def pan(self, dx, dy, sensitivity=0.002):
        distance = math.sqrt(sum(
            component ** 2 for component in subtract_v(self.eye, self.target)
        ))
        right = self.get_right_vector()
        forward = self.get_forward_vector()
        camera_up = normalize_v(cross_product(right, forward))
        scale = distance * sensitivity
        movement = add_v(
            multiply_v(right, -dx * scale),
            multiply_v(camera_up, dy * scale),
        )
        self.eye = add_v(self.eye, movement)
        self.target = add_v(self.target, movement)

    def zoom(self, factor):
        offset = subtract_v(self.eye, self.target)
        distance = math.sqrt(sum(component ** 2 for component in offset))
        if distance == 0:
            return

        new_distance = max(0.05, distance * factor)
        self.eye = add_v(self.target, multiply_v(offset, new_distance / distance))

    def handle_key(self, key, action):
        if action != 1: return

        fwd = multiply_v(self.get_forward_vector(), self.speed)

        right = multiply_v(self.get_right_vector(), self.speed)

        up = multiply_v(self.up, self.speed)

        match key:
            case k if k == ord('w'): # Move forward
                self.eye = add_v(self.eye, fwd)
                self.target = add_v(self.target, fwd)
            case k if k == ord('s'): # Move backward
                self.eye = subtract_v(self.eye, fwd)
                self.target = subtract_v(self.target, fwd)
            case k if k == ord('a'): # Move left
                self.eye = subtract_v(self.eye, right)
                self.target = subtract_v(self.target, right)
            case k if k == ord('d'): # Move right
                self.eye = add_v(self.eye, right)
                self.target = add_v(self.target, right)
            case k if k == ord('r'): # Move up
                self.eye = add_v(self.eye, up)
                self.target = add_v(self.target, up)
            case k if k == ord('f'): # Move down
                self.eye = subtract_v(self.eye, up)
                self.target = subtract_v(self.target, up)
            case k if k == ord('q'): # Orbit left
                self.eye = subtract_v(self.eye, right)
            case k if k == ord('e'): # Orbit right
                self.eye = add_v(self.eye, right)

    def handle_special_key(self, key, action):
        if action != 1: return
        fwd = self.get_forward_vector()
        fwd = multiply_v(fwd, self.speed)

        right = self.get_right_vector()
        right = multiply_v(right, self.speed)

        up = multiply_v(self.up, self.speed)

        # Arrow keys for camera movement
        if key == GLUT_KEY_LEFT:
            self.target = subtract_v(self.target, right)
        elif key == GLUT_KEY_RIGHT:
            self.target = add_v(self.target, right)
        elif key == GLUT_KEY_UP:
            self.target = add_v(self.target, up)
        elif key == GLUT_KEY_DOWN:
            self.target = subtract_v(self.target, up)

def load_cam_file(path):
    with open(path) as f:
        lines = [list(map(float, l.split())) for l in f if l.strip()]
    if len(lines) < 2 or any(len(vector) < 3 for vector in lines[:2]):
        raise ValueError("Camera file must start with eye and target vectors of three numbers each.")
    eye = lines[0][:3]
    target = lines[1][:3]
    return Camera(eye, target)