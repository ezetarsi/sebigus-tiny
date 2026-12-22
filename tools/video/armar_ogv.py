# armar_ogv.py (Blender): arma un video Ogg Theora (.ogv, el que reproduce Godot) con una tanda de cuadros PNG, sin sonido.
#   VID_DIR=<carpeta con los cuadros>  VID_OUT=<salida.ogv>  [VID_FPS=30] [VID_KBPS=600]
# Los cuadros se toman en orden de nombre, a su medida. Es para las previews de las tarjetas del menú (ver
# tools/video/preview_cuadros.py): en la PC no hay ffmpeg y Blender trae el suyo, con Theora.
import os
import sys
from pathlib import Path

import bpy

src = Path(os.environ["VID_DIR"])
out = os.environ["VID_OUT"]
fps = int(os.environ.get("VID_FPS", "30"))
cuadros = sorted(src.glob("*.png"))
if not cuadros:
    print("VID sin cuadros en", src)
    sys.exit(1)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
img = bpy.data.images.load(str(cuadros[0]))
ancho, alto = img.size[0] - img.size[0] % 2, img.size[1] - img.size[1] % 2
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
sc.render.ffmpeg.format = "OGG"
sc.render.ffmpeg.codec = "THEORA"
sc.render.ffmpeg.video_bitrate = int(os.environ.get("VID_KBPS", "600"))
sc.render.ffmpeg.maxrate = 2 * sc.render.ffmpeg.video_bitrate
sc.render.ffmpeg.gopsize = fps
sc.render.ffmpeg.audio_codec = "NONE"
sc.render.filepath = out
bpy.ops.render.render(animation=True)
print("VID listo", out, len(cuadros), "cuadros", ancho, "x", alto, "a", fps, "por segundo")
