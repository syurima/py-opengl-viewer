import numpy as np
import math
from PIL import Image

def compute_scene_bounds(scene):
    min_x = min(v[0] for v in scene.vertices)
    max_x = max(v[0] for v in scene.vertices)
    min_y = min(v[1] for v in scene.vertices)
    max_y = max(v[1] for v in scene.vertices)
    min_z = min(v[2] for v in scene.vertices)
    max_z = max(v[2] for v in scene.vertices)
    return np.array([min_x, min_y, min_z]), np.array([max_x, max_y, max_z])

def compute_avg_texture_color(path):
    try:
        img = Image.open(path).convert('RGB')
        pixels = np.array(img).reshape(-1, 3)
        avg = pixels.mean(axis=0) / 255.0
        return avg.tolist()
    except:
        return [0.8, 0.8, 0.8]
    
def cross_product(a, b):
    return [
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    ]

def normalize_v(v):
    norm = math.sqrt(sum(x**2 for x in v))
    if norm == 0:
        return v
    return [x / norm for x in v]

def subtract_v(a, b):
    return [a[i] - b[i] for i in range(len(a))]

def add_v(a, b):
    return [a[i] + b[i] for i in range(len(a))]

def multiply_v(v, scalar):
    return [x * scalar for x in v]
