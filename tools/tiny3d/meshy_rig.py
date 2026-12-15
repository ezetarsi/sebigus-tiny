"""Esqueleto de Meshy (API "Rigging", https://docs.meshy.ai) para un modelo ya achicado (meshy_achicar.py). Cuesta
5 créditos y trae también las animaciones de caminar y correr. Correrlo solo con OK escrito de Ezequiel.
El pedido se hace una sola vez (id en art_source/tiny3d/meshy/rig[N].json); si el archivo existe solo se espera y
se baja: tiny_meshy[N]_rig.glb/.fbx (con esqueleto), _correr.glb/.fbx y _caminar.glb.
  python tools/tiny3d/meshy_rig.py 3
El esqueleto vence a los 3 días (después Meshy ya no lo conoce: 404) y hace falta uno vigente para pedir animaciones
(meshy_anim.py). Con --otra-vez se pide uno nuevo (otros 5 créditos) sin pisar nada: el pedido viejo queda en
rig<N>_<fecha>.json y lo que se baja va a la carpeta rig_<fecha>/ (el esqueleto y las animaciones con los que se
armó todo siguen siendo los primeros).
  python tools/tiny3d/meshy_rig.py 4 --otra-vez                                 (02/12/2026: para la deslizada)
"""
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_tiny import OUT, call  # noqa: E402

API = "https://api.meshy.ai/openapi/v1/rigging"


def main():
    n = sys.argv[1] if len(sys.argv) > 1 else "3"
    out = OUT if n in ("", "2", "3") else OUT.parent / f"meshy{n}"   # Meshy 4 tiene su carpeta (meshy4)
    src = out / f"tiny_meshy{n}_150k.glb"
    tarea = out / f"rig{n}.json"
    bajar = out
    if "--otra-vez" in sys.argv:
        if tarea.exists():
            vieja = json.loads(tarea.read_text())
            if vieja.get("otra_vez") != time.strftime("%Y-%m-%d"):      # (una sola vez por día: no pedir dos)
                tarea.rename(out / f"rig{n}_{vieja['creado'][:10].replace('-', '')}.json")
        bajar = out / ("rig_" + time.strftime("%Y%m%d"))
        bajar.mkdir(exist_ok=True)
    if tarea.exists():
        task_id = json.loads(tarea.read_text())["id"]
        print("pedido ya hecho:", task_id)
    else:
        uri = "data:application/octet-stream;base64," + base64.b64encode(src.read_bytes()).decode()
        task_id = call("POST", API, {"model_url": uri, "height_meters": 1.6})["result"]
        datos = {"id": task_id, "modelo": src.name, "creado": time.strftime("%Y-%m-%d %H:%M")}
        if "--otra-vez" in sys.argv:
            datos["otra_vez"] = time.strftime("%Y-%m-%d")
        tarea.write_text(json.dumps(datos))
        print("pedido hecho:", task_id)
    while True:
        t = call("GET", f"{API}/{task_id}")
        print("estado:", t["status"], t.get("progress"), flush=True)
        if t["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
            break
        time.sleep(15)
    (bajar / f"rig{n}_resultado.json").write_text(json.dumps(t, indent=1))
    if t["status"] != "SUCCEEDED":
        print("ERROR:", json.dumps(t.get("task_error", t))[:500])
        return
    r = t["result"]
    files = {f"tiny_meshy{n}_rig.glb": r.get("rigged_character_glb_url"),
             f"tiny_meshy{n}_rig.fbx": r.get("rigged_character_fbx_url")}
    ba = r.get("basic_animations") or {}
    files.update({f"tiny_meshy{n}_correr.glb": ba.get("running_glb_url"),
                  f"tiny_meshy{n}_correr.fbx": ba.get("running_fbx_url"),
                  f"tiny_meshy{n}_caminar.glb": ba.get("walking_glb_url")})
    for name, url in files.items():
        if url:
            urllib.request.urlretrieve(url, bajar / name)
            print(name, round((bajar / name).stat().st_size / 1e6, 2), "MB")
    print("créditos usados:", t.get("consumed_credits"))
    print("saldo:", call("GET", "https://api.meshy.ai/openapi/v1/balance"))


if __name__ == "__main__":
    main()
