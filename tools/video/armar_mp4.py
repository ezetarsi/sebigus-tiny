# video.py (Blender): arma un MP4 (H.264) con una tanda de cuadros PNG, sin sonido.
#   VID_DIR=<carpeta con los cuadros>  VID_DESDE=<n>  VID_HASTA=<n>  VID_OUT=<salida.mp4>  [VID_FPS=30] [VID_PASO=1]
# Los cuadros se toman en orden de nombre; DESDE y HASTA son posiciones en esa lista (0 = el primero).
import os
import sys
from pathlib import Path

import bpy

src = Path(os.environ["VID_DIR"])
out = os.environ["VID_OUT"]
fps = int(os.environ.get("VID_FPS", "30"))
paso = int(os.environ.get("VID_PASO", "1"))
todos = sorted(p for p in src.glob("*.png"))
desde = int(os.environ.get("VID_DESDE", "0"))
hasta = int(os.environ.get("VID_HASTA", str(len(todos) - 1)))
cuadros = todos[desde:hasta + 1:paso]
if not cuadros:
    print("VID sin cuadros en", src)
    sys.exit(1)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
img = bpy.data.images.load(str(cuadros[0]))
ancho, alto = img.size[0] - img.size[0] % 2, img.size[1] - img.size[1] % 2   # (H.264 pide medidas pares)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = ancho, alto, 100
sc.render.fps, sc.render.fps_base = fps, 1.0
sc.frame_start, sc.frame_end = 1, len(cuadros)
sc.view_settings.view_transform = "Standard"      # los colores, tal cual vienen
sc.render.use_sequencer = True
ed = sc.sequence_editor_create()
tiras = ed.strips if hasattr(ed, "strips") else ed.sequences
tira = tiras.new_image(name="cuadros", filepath=str(cuadros[0]), channel=1, frame_start=1)
for p in cuadros[1:]:
    tira.elements.append(p.name)
try:
    sc.render.image_settings.media_type = "VIDEO"
except Exception:
    pass
sc.render.image_settings.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"
sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = os.environ.get("VID_CALIDAD", "HIGH")
sc.render.ffmpeg.ffmpeg_preset = "GOOD"
sc.render.ffmpeg.gopsize = fps
sc.render.ffmpeg.audio_codec = "NONE"
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("VID listo", out, len(cuadros), "cuadros", ancho, "x", alto)
