import numpy as np
from PIL import Image
from camera import Camera

def load_cam_file(path):
    with open(path) as f:
        lines = [list(map(float, l.split())) for l in f if l.strip()]
    eye = np.array(lines[0])
    target = np.array(lines[1])
    return Camera(eye, target)

def compute_scene_bounds(scene):
    vertices = np.array(scene.vertices)
    return vertices.min(axis=0), vertices.max(axis=0)

def compute_avg_texture_color(path):
    try:
        img = Image.open(path).convert('RGB')
        pixels = np.array(img).reshape(-1, 3)
        avg = pixels.mean(axis=0) / 255.0
        return avg.tolist()
    except:
        return [0.8, 0.8, 0.8]
