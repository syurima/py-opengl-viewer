from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from utils import cross_product, normalize_v, subtract_v, multiply_v, add_v, calculate_center, rotation_matrix, rotate_point
import math


class Camera:
    speed = 0.1  # Movement speed
    rot_angle = 5.0  # Rotation angle in degrees

    eye = [0, 0, 0]  # Camera position
    target = [0, 0, -1]  # Camera target position
    up = [0, 1, 0]  # Up vector OY

    xres, yres = 800, 600  # Resolution of the viewport
    dU, dV = [], []  # offset between pixels in the viewport
    uL = [0.0, 0.0, 0.0]  # Upper left corner of the viewport

    def __init__(self, eye, target, xres, yres, uL, dU, dV):
        self.eye = eye
        self.target = target
        self.xres = xres
        self.yres = yres
        self.dU = dU
        self.dV = dV

    @staticmethod
    def from_bbox(min, max):
        center = calculate_center(min, max)
        # print(f"Camera center: {center}, min: {min}, max: {max}")  # Debugging output
        xres = max[0] - min[0]
        yres = max[1] - min[1]
        eye = max
        dL = [0, 0, 0]
        dU = [0, 0, 0]
        dV = [0, 0, 0]
        return Camera(eye, center, xres, yres, dL, dU, dV)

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
                rot_matrix = rotation_matrix(self.up, -self.rot_angle)
                self.eye = rotate_point(self.eye, self.target, rot_matrix)
            case k if k == ord('e'): # Orbit right
                rot_matrix = rotation_matrix(self.up, self.rot_angle)
                self.eye = rotate_point(self.eye, self.target, rot_matrix)

    def handle_special_key(self, key, action):
        if action != 1: return
        fwd = self.get_forward_vector()
        fwd = multiply_v(fwd, self.speed)

        right = self.get_right_vector()
        right = multiply_v(right, self.speed)

        up = multiply_v(self.up, self.speed)

        # Arrow keys for camera movement
        if key == GLUT_KEY_LEFT:
            rot_matrix = rotation_matrix(up, self.rot_angle)
            self.target = rotate_point(self.target, self.eye, rot_matrix)
        elif key == GLUT_KEY_RIGHT:
            rot_matrix = rotation_matrix(up, -self.rot_angle)
            self.target = rotate_point(self.target, self.eye, rot_matrix)
        elif key == GLUT_KEY_UP:
            rot_matrix = rotation_matrix(right, self.rot_angle)
            self.target = rotate_point(self.target, self.eye, rot_matrix)
        elif key == GLUT_KEY_DOWN:
            rot_matrix = rotation_matrix(right, -self.rot_angle)
            self.target = rotate_point(self.target, self.eye, rot_matrix)

def load_cam_file(path):
    with open(path) as f:
        lines = [list(map(float, l.split())) for l in f if l.strip()]
    eye = lines[0]
    target = lines[1]
    xres, yres = lines[2]

    uL = lines[3]
    dU = lines[4]
    dV = lines[5]

    return Camera(eye, target, xres, yres, uL, dU, dV)

def calculate_FOV(min, max):
    max_distance = math.max(min[0]-max[0], min[1]-max[1], min[2]-max[2])
    fov = 2 * math.atan(max_distance / 2)
    return math.degrees(fov)