import os
from PIL import Image
from typing import List, Dict, Tuple
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from utils import calculate_normal

import numpy as np

class Material:
    name: str
    Ka: Tuple[float, float, float] = (0.2, 0.2, 0.2)
    Kd: Tuple[float, float, float] = (0.8, 0.8, 0.8)
    Ks: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    Ns: float = 0.0 # Shininess
    map_Kd: str = None  # Texture filename

class Face:
    vertices: List[Tuple[int, int, int]] = []
    normals: List[Tuple[int, int, int]] = []
    material: Material = None

    def __init__(self, vertices: List[int], normals: List[int], material: Material = None):
        self.vertices = vertices
        self.normals = normals
        self.material = material

class Scene:
    def __init__(self):
        self.faces = []
        self.vertices = []
        self.normals = []
        self.materials = {}

    def load_obj(self, filename):
        if not os.path.exists(filename):
            print(f"File not found: {filename}")
            return
        
        with open(filename, 'r') as file:
            current_material = None

            for line in file:
                if line.startswith('v '): # do not delete the space!!
                    parts = line.split()
                    self.vertices.append(tuple(map(float, parts[1:4])))
                elif line.startswith('vn'):
                    parts = line.split()
                    self.normals.append(tuple(map(float, parts[1:4])))
                elif line.startswith('f'):
                    vs, ns = [], []
                    for part in line.split()[1:]:
                        indices = part.split('//')
                        vs.append(int(indices[0]) - 1)
                        ns.append(int(indices[1]) - 1)
                    mat = self.materials.get(current_material, None)
                    self.faces.append(Face(vs, ns, mat))
                elif line.startswith('usemtl'):
                    current_material = line.split()[1].strip()
                elif line.startswith('mtllib'):
                    mtl_filename = line.split()[1].strip()
                    mtl_path = os.path.join(os.path.dirname(filename), mtl_filename)
                    self.materials = load_mtl(mtl_path)

    def draw(self):
        for face in self.faces:
            if face.material:
                # print(f"Material: {face.material.name}, Ambient: {face.material.Ka}, Diffuse: {face.material.Kd}, Specular: {face.material.Ks}, Shininess: {face.material.Ns}")
                glMaterialfv(GL_FRONT, GL_AMBIENT, list(face.material.Ka) + [1.0])
                glMaterialfv(GL_FRONT, GL_DIFFUSE, list(face.material.Kd) + [1.0])
                glMaterialfv(GL_FRONT, GL_SPECULAR, list(face.material.Ks) + [1.0])
                glMaterialf(GL_FRONT, GL_SHININESS, face.material.Ns)

            glBegin(GL_POLYGON)
            for v_idx, n_idx in zip(face.vertices, face.normals):
                try:
                    glNormal3fv(self.normals[n_idx])
                except IndexError:
                    glNormal3fv(calculate_normal(self.vertices[face.vertices[0]],
                                                self.vertices[face.vertices[1]],
                                                self.vertices[face.vertices[2]]))
                glVertex3fv(self.vertices[v_idx])
            glEnd()

def compute_avg_texture_color(path):
    try:
        img = Image.open(path).convert('RGB')
        pixels = np.array(img).reshape(-1, 3)
        avg = pixels.mean(axis=0) / 255.0
        return avg.tolist()
    except:
        return [0.8, 0.8, 0.8]

def load_mtl(mtl_path):
    materials = {}
    current = None

    if not os.path.isfile(mtl_path):
        return materials

    with open(mtl_path, "r") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            tokens = line.strip().split()
            if not tokens:
                continue

            if tokens[0] == "newmtl":
                current = Material()
                mat_name = tokens[1]
                current.name = mat_name
                materials[mat_name] = current
            elif tokens[0] == "Ka" and current:
                current.Ka = tuple(map(float, tokens[1:4]))
            elif tokens[0] == "Kd" and current:
                current.Kd = tuple(map(float, tokens[1:4]))
            elif tokens[0] == "Ks" and current:
                current.Ks = tuple(map(float, tokens[1:4]))
            elif tokens[0] == "Ns" and current:
                current.Ns = float(tokens[1])
            elif tokens[0] == "illum" and current:
                current.illum = int(tokens[1])
            elif tokens[0] == "map_Kd" and current:
                current.map_Kd = tokens[1]
                current.avg_Kd = compute_avg_texture_color(os.path.join(os.path.dirname(mtl_path), tokens[1]))

    return materials

def compute_scene_bounds(scene):
    min_x = min(v[0] for v in scene.vertices)
    max_x = max(v[0] for v in scene.vertices)
    min_y = min(v[1] for v in scene.vertices)
    max_y = max(v[1] for v in scene.vertices)
    min_z = min(v[2] for v in scene.vertices)
    max_z = max(v[2] for v in scene.vertices)
    return np.array([min_x, min_y, min_z]), np.array([max_x, max_y, max_z])