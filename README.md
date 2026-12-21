# PyOpenGL 3D Viewer

This is a small Python/OpenGL viewer for polygon meshes in Wavefront OBJ format. It loads the companion MTL materials and texture metadata, renders the scene with OpenGL lighting, and provides mouse and keyboard camera controls.

The included `example.obj` scene is a colored cube with a texture-capable material.

## Requirements

- Windows with an OpenGL-capable graphics driver
- Python 3.10 or newer

## Setup

From the repository directory, create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, use:

```powershell
.venv\Scripts\activate.bat
```

## Run

```powershell
python main.py
```

The viewer starts at the position defined by `example.cam`. It will use the scene bounds to calculate a camera position if the configured camera file is unavailable.

## Controls

| Key | Action |
| --- | --- |
| `W` / `S` | Move forward / backward |
| `A` / `D` | Move left / right |
| `R` / `F` | Move up / down |
| `Q` / `E` | Orbit horizontally |
| Arrow keys | Adjust the camera view |
| Middle mouse drag | Orbit around the scene |
| Right mouse drag | Pan the camera |
| Mouse wheel | Zoom in / out |
| Window close button | Exit |

## Use another scene

| Key | Action |
| --- | --- |
| `O` | Choose and load an OBJ scene |
| `C` | Choose and load a camera file |

Choosing an OBJ scene resets the camera to frame the new mesh. Camera files can be selected independently afterward.

To change the default scene and camera files, update `obj_file_path` and `cam_file_path` at the top of `main.py`, for example:

```python
obj_file_path = "path/to/scene.obj"
cam_file_path = "path/to/camera.cam"
```

The OBJ file is expected to use `v`, `vn`, `f`, `usemtl`, and `mtllib` records. The camera file contains eye position and target position on separate lines:

```text
0.0 0.0 5.0
0.0 0.0 0.0
```
