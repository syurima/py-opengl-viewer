from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import pywavefront
import os
from camera import Camera, load_cam_file
from utils import compute_scene_bounds, compute_avg_texture_color

WIDTH, HEIGHT = 800, 600
cam_file_path = "example.cam"
obj_file_path = "example.obj"

window = None
scene = None
camera = None

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    camera.update()

    draw_scene()

    glutSwapBuffers()

def draw_scene():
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

def reshape(width, height):
    glViewport(0, 0, width, height) # Set the viewport to the new window size
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity() # reset matrix to identity to clear any previous transformations
    gluPerspective(40.0, float(width) / float(height), 1.0, 120.0)
    glMatrixMode(GL_MODELVIEW)

def keyboard(key, x, y):
    camera.handle_key(ord(key), 1)  # 1 for press

def idle():
    camera.update()
    glutPostRedisplay()

def init():
    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)  # shading by smooth interpolation

    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)

    glClearColor(0.2, 0.2, 0.2, 1.0)  # Background color

    glEnable(GL_NORMALIZE)  # Normalize vectors for lighting calculations

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)

    glLightfv(GL_LIGHT0, GL_POSITION, [1, 1, 1, 0])
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])

def main():
    global window, scene, camera

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIDTH, HEIGHT)
    window = glutCreateWindow(b"3D Viewer")

    glEnable(GL_DEPTH_TEST)

    # Load the scene
    if not os.path.exists(obj_file_path):
        print(f"Error: '{obj_file_path}' not found.")
        return
    scene = pywavefront.Wavefront(obj_file_path, collect_faces=True, parse=True)
    print(f"Loaded {len(scene.mesh_list)} meshes with {len(scene.vertices)} vertices and {len(scene.materials)} materials.")
    
    bbox_min, bbox_max = compute_scene_bounds(scene)
    camera = load_cam_file(cam_file_path) if os.path.exists(cam_file_path) else Camera.from_bbox(bbox_min, bbox_max)

    init()
    setup_lighting()

    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)

    glutMainLoop()

if __name__ == "__main__":
    main()
