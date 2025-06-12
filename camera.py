from OpenGL.GLU import *
from utils import cross_product, normalize_v, subtract_v, multiply_v, add_v

def load_cam_file(path):
    with open(path) as f:
        lines = [list(map(float, l.split())) for l in f if l.strip()]
    eye = lines[0]
    target = lines[1]
    return Camera(eye, target)

class Camera:
    speed = 0.1  # Movement speed

    def __init__(self, eye, target, up=[0, 1, 0]):
        self.eye = eye
        self.target = target
        self.up = up
        self.orbit_radius = normalize_v(subtract_v(self.eye, self.target))

    @staticmethod
    def from_bbox(minv, maxv):
        center = (minv + maxv) / 2
        diag = maxv - minv
        eye = center + diag
        return Camera(eye, center)

    def update(self):
        gluPerspective(45, 800/600, 0.1, 1000.0)
        gluLookAt(*self.eye[:3], *self.target[:3], *self.up[:3])

    def handle_key(self, key, action):
        if action != 1: return
        fwd = subtract_v(self.target, self.eye)
        fwd = normalize_v(fwd)
        fwd = multiply_v(fwd, self.speed)

        right = cross_product(fwd, self.up)
        right = normalize_v(right)
        right = multiply_v(right, self.speed)

        match key:
            case k if k == ord('w'):
                self.eye = add_v(self.eye, fwd)
                self.target = add_v(self.target, fwd)
                # print(f"Moving forward: {self.eye}, {self.target}") # Debugging output
            case k if k == ord('s'):
                self.eye = subtract_v(self.eye, fwd)
                self.target = subtract_v(self.target, fwd)
            case k if k == ord('a'):
                self.eye = subtract_v(self.eye, right)
                self.target = subtract_v(self.target, right)
                # print(f"Moving left: {self.eye}, {self.target}") # Debugging output
            case k if k == ord('d'):
                self.eye = add_v(self.eye, right)
                self.target = add_v(self.target, right)
            case k if k == ord('q'):
                self.eye = add_v(self.eye, self.up)
                self.target = add_v(self.target, self.up)
            case k if k == ord('e'):
                self.eye = subtract_v(self.eye, self.up)
                self.target = subtract_v(self.target, self.up)
            case 100:  # GLUT_KEY_LEFT
                self.target = subtract_v(self.target, right)
            case 102:  # GLUT_KEY_RIGHT
                self.target = add_v(self.target, right)
            case 101:  # GLUT_KEY_UP
                self.target = add_v(self.target, self.up)
            case 103:  # GLUT_KEY_DOWN
                self.target = subtract_v(self.target, self.up)
