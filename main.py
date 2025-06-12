from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import pywavefront
import os
from camera import Camera
from utils import compute_scene_bounds, compute_avg_texture_color

WIDTH, HEIGHT = 800, 600
FOV = 80.0  # Field of view in degrees
cam_file_path = "////example.cam" # change
obj_file_path = "example.obj"

window = None
scene = None
camera = None

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    camera.update()

    draw_scene()
    draw_test_cube()  # Draw a test cube for reference

    glutSwapBuffers()

def draw_scene():
    for mesh in scene.mesh_list:
        for face in mesh.faces:
            if len(face) == 4:
                vertex_indices, _, _, material_name = face
            else:
                vertex_indices = face[0]
                material_name = mesh.materials[0] if mesh.materials else None

            # Ensure vertex_indices is always iterable
            if isinstance(vertex_indices, int):
                vertex_indices = [vertex_indices]

            material = scene.materials.get(material_name, None)
            if material:
                kd = material.diffuse
                # If the material has a texture, compute the average color and set as diffuse
                if hasattr(material, 'texture') and material.texture:
                    kd = compute_avg_texture_color(material.texture.path)
                glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, kd + [1.0]) # Set alpha to 1.0
            else:
                glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, [0.8, 0.8, 0.8, 1.0])

            glBegin(GL_TRIANGLES)
            for vertex_i in vertex_indices:
                v = scene.vertices[vertex_i]
                glVertex3f(*v)
            glEnd()

def draw_test_cube():
    # draw a red cube at the origin for reference   
    glPushMatrix()
    glTranslatef(0, 0, 0)
    glColor3f(1.0, 0.0, 0.0)  # Red color
    glutSolidCube(1.0)  # Draw a solid cube of size 1.0
    glPopMatrix()

def reshape(width, height):
    glViewport(0, 0, width, height) # Set the viewport to the new window size
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity() # reset matrix to identity to clear any previous transformations
    gluPerspective(FOV, float(width) / float(height), 1.0, 200.0)
    glMatrixMode(GL_MODELVIEW)

def keyboard(key, x, y):
    camera.handle_key(ord(key), 1)  # 1 for press

def special_keys(key, x, y):
    camera.handle_special_key(key, 1)  # 1 for press

def idle():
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

    glLightfv(GL_LIGHT0, GL_POSITION, [1, 10, 1, 1])
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])

def load_scene(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Scene file '{file_path}' not found.")
    scene = pywavefront.Wavefront(file_path, collect_faces=True, parse=True)

    print(f"Loaded {len(scene.mesh_list)} meshes with {len(scene.vertices)} vertices and {len(scene.materials)} materials.")
    return scene

def load_cam_file(path):
    with open(path) as f:
        lines = [list(map(float, l.split())) for l in f if l.strip()]
    eye = lines[0]
    target = lines[1]
    return Camera(eye, target)

def main():
    global window, scene, camera

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIDTH, HEIGHT)
    window = glutCreateWindow(b"3D Viewer")

    glEnable(GL_DEPTH_TEST)

    # Load the scene
    scene = load_scene(obj_file_path)

    # Load the camera
    if os.path.exists(cam_file_path):
        camera = load_cam_file(cam_file_path)
    else:
        bbox_min, bbox_max = compute_scene_bounds(scene)
        camera = Camera.from_bbox(bbox_min, bbox_max)

    init()
    setup_lighting()

    glutDisplayFunc(display)
    glutIdleFunc(idle)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)
    glutSpecialFunc(special_keys)

    glutMainLoop()

if __name__ == "__main__":
    main()
