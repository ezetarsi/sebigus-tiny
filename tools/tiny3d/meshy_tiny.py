"""Tiny en 3D con Meshy (API "Multi-Image to 3D", https://docs.meshy.ai). Cada pedido cuesta créditos de Meshy:
correrlo solo con OK escrito de Ezequiel (ver CLAUDE.md).
- prueba 1 (30 créditos): 4 vistas de cuerpo entero de la ficha (frente, 3/4 derecha y los dos perfiles), pose A
  (para el esqueleto de la Carrera), textura 2K, sin mejora de imagen ni malla rehecha.
- prueba 2 (35): igual, más la textura guiada por vistas del busto (la cara más del doble de grande), textura 4K,
  forma con detalle fino (+5), mejora de imagen de Meshy, y la malla rehecha en cuadrados (~40 mil, para animar en
  el celular) guardando también la original. Rehecha perdió el relieve de ojos y boca.
- prueba 3 (30): como la que Ezequiel hizo en la página (la que mejor salió): una sola imagen (la ficha de frente
  de cuerpo entero, "Image to 3D"), Meshy 7, forma estándar, textura 2K, mejora de imagen, sin rehacer la malla
  (~600 mil triángulos), pero en pose A (para el esqueleto).

El pedido se hace una sola vez: el id queda en art_source/tiny3d/meshy/tarea[N].json y si el archivo existe solo
se espera el resultado y se baja (así un corte no cobra dos veces). Resultado en art_source/tiny3d/meshy/
(tiny_meshy[N].glb, .fbx, la original y las vistas de muestra). La clave sale de la variable MESHY_API_KEY.
  python tools/tiny3d/meshy_tiny.py [1|2|3]
"""
import base64
import io
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source" / "tiny3d"
OUT = SRC / "meshy"
API = "https://api.meshy.ai/openapi/v1/multi-image-to-3d"
VIEWS = ("frente", "tres_cuartos_der", "perfil_der", "perfil_izq")


def api_key():
    key = os.environ.get("MESHY_API_KEY")
    if not key and sys.platform == "win32":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            key = winreg.QueryValueEx(k, "MESHY_API_KEY")[0]
    return key


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + api_key(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def data_uri(name, busto=False):
    """Una vista de la ficha en JPEG: la de cuerpo entero recortada al costado de la figura (alto completo), o la
    del busto entera (cabeza y torso, la cara más grande)."""
    im = Image.open((SRC / "busto" if busto else SRC) / f"{name}.png").convert("RGB")
    if not busto:
        box = im.convert("L").point(lambda v: 255 if v < 245 else 0).getbbox()
        cx = (box[0] + box[2]) // 2
        im = im.crop((max(cx - 600, 0), 0, min(cx + 600, im.width), im.height))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=92)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


API_IMG = "https://api.meshy.ai/openapi/v1/image-to-3d"


def png_uri(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def api_for(n):
    return API_IMG if n == 3 else API


def body_for(n):
    if n == 3:
        return {"image_url": png_uri(SRC / "frente.png"), "ai_model": "latest", "geometry_resolution": "standard",
                "should_texture": True, "texture_resolution": "2k", "pose_mode": "a-pose", "image_enhancement": True,
                "should_remesh": False, "target_formats": ["glb", "fbx"], "multi_view_thumbnails": True}
    body = {"image_urls": [data_uri(v) for v in VIEWS], "ai_model": "latest", "should_texture": True,
            "texture_resolution": "2k", "enable_pbr": False, "pose_mode": "a-pose", "should_remesh": False,
            "image_enhancement": False, "target_formats": ["glb", "fbx"], "multi_view_thumbnails": True}
    if n == 2:
        # textura guiada por la cara grande (busto de frente y 3/4) y el cuerpo entero (frente y perfil)
        body.update({"texture_model": "meshy-7",
                     "texture_image_urls": [data_uri("frente", True), data_uri("tres_cuartos_der", True),
                                            data_uri("frente"), data_uri("perfil_der")],
                     "texture_resolution": "4k", "geometry_resolution": "2k", "image_enhancement": True,
                     "should_remesh": True, "topology": "quad", "target_polycount": 40000,
                     "save_pre_remeshed_model": True})
    return body


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    suf = "" if n == 1 else str(n)
    OUT.mkdir(parents=True, exist_ok=True)
    tarea = OUT / f"tarea{suf}.json"
    if tarea.exists():
        task_id = json.loads(tarea.read_text())["id"]
        print("pedido ya hecho:", task_id)
    else:
        task_id = call("POST", api_for(n), body_for(n))["result"]
        tarea.write_text(json.dumps({"id": task_id, "prueba": n, "creado": time.strftime("%Y-%m-%d %H:%M")}))
        print("pedido hecho:", task_id)
    while True:
        t = call("GET", f"{api_for(n)}/{task_id}")
        print("estado:", t["status"], t.get("progress"), flush=True)
        if t["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
            break
        time.sleep(20)
    (OUT / f"resultado{suf}.json").write_text(json.dumps(t, indent=1))
    if t["status"] != "SUCCEEDED":
        print("ERROR:", json.dumps(t.get("task_error", t))[:500])
        return
    names = {"glb": f"tiny_meshy{suf}.glb", "fbx": f"tiny_meshy{suf}.fbx",
             "pre_remeshed_glb": f"tiny_meshy{suf}_original.glb"}
    for fmt, url in t.get("model_urls", {}).items():
        if fmt in names:
            urllib.request.urlretrieve(url, OUT / names[fmt])
    for side, url in (t.get("thumbnail_urls") or {"frente": t.get("thumbnail_url")}).items():
        if url:
            urllib.request.urlretrieve(url, OUT / f"muestra{suf}_{side}.png")
    print("créditos usados:", t.get("consumed_credits"))
    for f in sorted(OUT.iterdir()):
        print(f.name, round(f.stat().st_size / 1e6, 2), "MB")
    print("saldo:", call("GET", "https://api.meshy.ai/openapi/v1/balance"))


if __name__ == "__main__":
    main()
