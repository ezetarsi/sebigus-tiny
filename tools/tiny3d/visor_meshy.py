"""Copia para el visor 3D (docs/visor) de un modelo de Meshy que todavía no tiene esqueleto: el cuerpo liviano
(tiny_meshy<N>_150k.glb, de meshy_achicar.py) más los mechones (tiny_meshy<N>_mechones.glb, de meshy_mechones.py),
quietos. Sale art_source/tiny3d/meshy<N>/tiny_meshy<N>_visor.glb y su base64 en docs/visor/tiny_meshy<N>_glb.txt (la
página baja el modelo como texto y lo vuelve a armar). Cada archivo publicado no puede pasar de 16 MB: avisa.
Si ya está la versión que corre (tiny_meshy<N>_corre.glb: cuerpo, mechones, esqueleto y animaciones), va esa tal cual.
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\visor_meshy.py
"""
import base64
import os
from pathlib import Path

import bpy

MODELO = os.environ.get("TINY_MODELO", "4")
ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "art_source" / "tiny3d" / ("meshy" if MODELO == "3" else f"meshy{MODELO}")
BODY = D / f"tiny_meshy{MODELO}_150k.glb"
CARDS = D / f"tiny_meshy{MODELO}_mechones.glb"
RUN = D / f"tiny_meshy{MODELO}_corre.glb"
DST = D / f"tiny_meshy{MODELO}_visor.glb"
TXT = ROOT / "docs" / "visor" / f"tiny_meshy{MODELO}_glb.txt"
LIMIT = 16_000_000


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rigged = False
    if RUN.exists():
        src = RUN     # el modelo completo que corre (meshy_mechones.py con MM_SRC=tiny_meshy<N>_pelo.glb)
        newer = [f.name for f in (BODY, CARDS) if f.exists() and f.stat().st_mtime > RUN.stat().st_mtime]
        if newer:
            print("OJO:", RUN.name, "es más viejo que", ", ".join(newer), "(¿falta rehacer la versión que corre?)")
    elif CARDS.exists():
        bpy.ops.import_scene.gltf(filepath=str(CARDS))
        rigged = any(o.type == "ARMATURE" for o in bpy.context.scene.objects)
    if RUN.exists():
        pass
    elif rigged:
        src = CARDS   # ya es el modelo completo, con esqueleto y carrera
    else:
        bpy.ops.import_scene.gltf(filepath=str(BODY))
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and o.name != "mechones":
                for n in o.active_material.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":   # como el pelo de Meshy 3 (más brilloso reflejaba rayas blancas)
                        n.inputs["Metallic"].default_value = 0.0
                        n.inputs["Roughness"].default_value = 0.8
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                                  export_image_format="JPEG", export_jpeg_quality=88, export_materials="EXPORT",
                                  export_animations=False, export_skins=False, export_vertex_color="ACTIVE")
        src = DST
    data = src.read_bytes()
    b64 = base64.b64encode(data)
    # el visor publicado acepta hasta 16 MB por archivo: Meshy 4, con todas sus animaciones, va en dos mitades
    # (tiny_meshy4_glb.txt y tiny_meshy4_glb_2.txt; la página las junta antes de decodificar)
    cut = (len(b64) // 2 + 3) // 4 * 4 if MODELO == "4" else len(b64)
    parts = [(TXT, b64[:cut])] + ([(TXT.with_name(TXT.stem + "_2.txt"), b64[cut:])] if cut < len(b64) else [])
    for path, part in parts:
        path.write_bytes(part)
    size = max(len(part) for _p, part in parts)
    print(f"visor: {src.name} {len(data) / 1e6:.2f} MB -> " + ", ".join(f"{q.name} {len(part) / 1e6:.2f} MB" for q, part in parts)
          + ("" if size < LIMIT else "  ¡PASA DE 16 MB: no se puede publicar así!"))


main()
