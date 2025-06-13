import numpy as np
import math
from PIL import Image
    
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

def rotate_v(v, angle, axis):
    angle_rad = math.radians(angle)
    cos_angle = math.cos(angle_rad)
    sin_angle = math.sin(angle_rad)
    
    if axis == 'x':
        rotation_matrix = [
            [1, 0, 0],
            [0, cos_angle, -sin_angle],
            [0, sin_angle, cos_angle]
        ]
    elif axis == 'y':
        rotation_matrix = [
            [cos_angle, 0, sin_angle],
            [0, 1, 0],
            [-sin_angle, 0, cos_angle]
        ]
    elif axis == 'z':
        rotation_matrix = [
            [cos_angle, -sin_angle, 0],
            [sin_angle, cos_angle, 0],
            [0, 0, 1]
        ]
    else:
        raise ValueError("Axis must be 'x', 'y', or 'z'.")

    return [
        sum(rotation_matrix[i][j] * v[j] for j in range(3)) for i in range(3)
    ]

def calculate_normal(v1, v2, v3):
    edge1 = subtract_v(v2, v1)
    edge2 = subtract_v(v3, v1)
    normal = cross_product(edge2, edge1)
    return normalize_v(normal)

def calculate_center(v1, v2):
    return [(v1[i] + v2[i]) / 2 for i in range(len(v1))]

def rotation_matrix(axis, angle):
    axis = normalize_v(axis)
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    x, y, z = axis

    return [
        [c + (1 - c)*x*x, (1 - c)*x*y - s*z, (1 - c)*x*z + s*y],
        [(1 - c)*y*x + s*z, c + (1 - c)*y*y, (1 - c)*y*z - s*x],
        [(1 - c)*z*x - s*y, (1 - c)*z*y + s*x, c + (1 - c)*z*z]
    ]

def rotate_point(point, pivot, rot_matrix):
    translated = subtract_v(point, pivot)
    rotated = [
        sum(rot_matrix[i][j] * translated[j] for j in range(3))
        for i in range(3)
    ]
    return add_v(rotated, pivot)