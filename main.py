from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import numpy as np
import pywavefront
import os
from camera import Camera
from utils import load_cam_file, compute_scene_bounds, compute_avg_texture_color

WIDTH, HEIGHT = 800, 600
cam_file_path = "example.cam"

window = None
scene = None
camera = None

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    camera.look_at()

    for name, material in scene.materials.items():
        kd = material.diffuse
        if hasattr(material, 'texture') and material.texture:
            kd = compute_avg_texture_color(material.texture.path)
        glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, kd + [1.0])

    for mesh in scene.mesh_list:
        glBegin(GL_TRIANGLES)
        for face in mesh.faces:
            for vertex_i in face:
                v = scene.vertices[vertex_i]
                glVertex3f(*v)
        glEnd()

    glutSwapBuffers()

def reshape(width, height):
    glViewport(0, 0, width, height) # Set the viewport to the new window size
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity() # reset matrix to identity to clear any previous transformations
    gluPerspective(40.0, float(width) / float(height), 1.0, 120.0)
    glMatrixMode(GL_MODELVIEW)

def keyboard(key, x, y):
    camera.handle_key(ord(key), 1)  # 1 for press

def main():
    global window, scene, camera

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIDTH, HEIGHT)
    window = glutCreateWindow(b"3D Viewer")

    glEnable(GL_DEPTH_TEST)

    scene = pywavefront.Wavefront("example.obj", collect_faces=True, parse=True)
    bbox_min, bbox_max = compute_scene_bounds(scene)
    camera = load_cam_file(cam_file_path) if os.path.exists(cam_file_path) else Camera.from_bbox(bbox_min, bbox_max)

    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glLightfv(GL_LIGHT0, GL_POSITION, [1, 1, 1, 0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1, 1, 1, 1])

    glutDisplayFunc(display)
    glutIdleFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)

    glutMainLoop()

if __name__ == "__main__":
    main()
