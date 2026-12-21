from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from camera import Camera, load_cam_file
from scene import Scene, compute_scene_bounds

WIDTH, HEIGHT = 800, 600
FOV = 80.0  # Field of view in degrees
cam_file_path = "example.cam"
obj_file_path = "example.obj"

window = None
scene = None
camera = None
dialog_root = None
active_mouse_button = None
last_mouse_position = None

def display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    camera.update()

    scene.draw()  # Draw the loaded scene
    # draw_test_cube()  # Draw a test cube for reference

    glutSwapBuffers()


def draw_test_cube():
    # glEnable(GL_COLOR_MATERIAL)
    # glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)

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
    key_code = ord(key.lower())
    if key_code == ord("o"):
        select_scene()
    elif key_code == ord("c"):
        select_camera()
    else:
        camera.handle_key(key_code, 1)

def select_scene():
    global scene, camera, obj_file_path

    filename = filedialog.askopenfilename(
        parent=dialog_root,
        title="Select OBJ scene",
        filetypes=[("Wavefront OBJ files", "*.obj"), ("All files", "*.*")],
    )
    if not filename:
        return

    try:
        new_scene = Scene()
        new_scene.load_obj(filename)
        if not new_scene.vertices or not new_scene.faces:
            raise ValueError("The selected OBJ file contains no renderable mesh.")
        bbox_min, bbox_max = compute_scene_bounds(new_scene)
    except (OSError, ValueError, IndexError) as error:
        messagebox.showerror("Unable to load scene", str(error), parent=dialog_root)
        return

    scene = new_scene
    camera = Camera.from_bbox(bbox_min, bbox_max)
    obj_file_path = filename
    glutPostRedisplay()

def select_camera():
    global camera, cam_file_path

    filename = filedialog.askopenfilename(
        parent=dialog_root,
        title="Select camera file",
        filetypes=[("Camera files", "*.cam"), ("All files", "*.*")],
    )
    if not filename:
        return

    try:
        new_camera = load_cam_file(filename)
    except (OSError, ValueError) as error:
        messagebox.showerror("Unable to load camera", str(error), parent=dialog_root)
        return

    camera = new_camera
    cam_file_path = filename
    glutPostRedisplay()

def special_keys(key, x, y):
    camera.handle_special_key(key, 1)  # 1 for press

def mouse(button, state, x, y):
    global active_mouse_button, last_mouse_position

    if button in (3, 4) and state == GLUT_DOWN:
        camera.zoom(0.9 if button == 3 else 1.1)
        glutPostRedisplay()
        return

    if button in (GLUT_MIDDLE_BUTTON, GLUT_RIGHT_BUTTON):
        if state == GLUT_DOWN:
            active_mouse_button = button
            last_mouse_position = (x, y)
        else:
            active_mouse_button = None
            last_mouse_position = None

def mouse_motion(x, y):
    global last_mouse_position

    if active_mouse_button not in (GLUT_MIDDLE_BUTTON, GLUT_RIGHT_BUTTON) or last_mouse_position is None:
        return

    dx = x - last_mouse_position[0]
    dy = y - last_mouse_position[1]
    if active_mouse_button == GLUT_RIGHT_BUTTON:
        camera.pan(dx, dy)
    elif active_mouse_button == GLUT_MIDDLE_BUTTON:
        camera.orbit(dx, dy)
    last_mouse_position = (x, y)
    glutPostRedisplay()

def idle():
    glutPostRedisplay()

def init():
    glEnable(GL_DEPTH_TEST)
    glShadeModel(GL_SMOOTH)  # shading by smooth interpolation

    glClearColor(0.2, 0.2, 0.2, 1.0)  # Background color

    glEnable(GL_NORMALIZE)  # Normalize vectors for lighting calculations

def setup_lighting():
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_LIGHT1)

    glLightfv(GL_LIGHT0, GL_POSITION, [1, 10, 1, 1])
    glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
    glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.5, 0.5, 0.5, 1.0])
    glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])

    glLightfv(GL_LIGHT1, GL_POSITION, [10, 0, 0, 1])
    glLightfv(GL_LIGHT1, GL_AMBIENT, [0.3, 0.3, 0.7, 1.0])
    glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.7, 0.0, 0.0, 1.0])
    glLightfv(GL_LIGHT1, GL_SPECULAR, [0.3, 1.0, 1.0, 1.0])

def main():
    global window, scene, camera, dialog_root

    dialog_root = tk.Tk()
    dialog_root.withdraw()
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIDTH, HEIGHT)
    window = glutCreateWindow(b"3D Viewer")

    glEnable(GL_DEPTH_TEST)

    # Load the scene
    scene = Scene()
    if os.path.exists(obj_file_path):
        scene.load_obj(obj_file_path)
    else:
        raise FileNotFoundError(f"Scene file '{obj_file_path}' not found.")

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
    glutMouseFunc(mouse)
    glutMotionFunc(mouse_motion)

    glutMainLoop()

if __name__ == "__main__":
    main()
