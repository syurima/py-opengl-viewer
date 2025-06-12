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

def calculate_normal(v1, v2, v3):
    edge1 = subtract_v(v2, v1)
    edge2 = subtract_v(v3, v1)
    normal = cross_product(edge2, edge1)
    return normalize_v(normal)