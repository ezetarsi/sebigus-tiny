"""Animaciones de la biblioteca de Meshy (API "Animation", https://docs.meshy.ai) para un modelo que ya tiene el
esqueleto de Meshy (meshy_rig.py). Cada acción cuesta 3 créditos: correrlo solo con OK escrito de Ezequiel.
  python tools/tiny3d/meshy_anim.py 4 caer=13 salto=466 festejo=44 espera=0      (15/11/2026)
  python tools/tiny3d/meshy_anim.py 4 valla=467                                 (15/11/2026: el salto en carrera)
Cada pedido se hace una sola vez (los ids quedan en art_source/tiny3d/meshy<N>/anim<N>.json); si ya está hecho, solo
se espera y se baja: tiny_meshy<N>_anim_<nombre>.glb. De ahí la toma meshy_pesos.py (una acción con ese nombre).
La biblioteca (678 acciones, con su número) se lista gratis: python tools/tiny3d/meshy_anim.py 4 --lista [texto]
Esa lista trae números que ya no se pueden pedir (el 15/11/2026, la 643: Meshy contesta 400 y no cobra); la vigente
está en https://docs.meshy.ai/en/api/animation-library.
El esqueleto de Meshy vence a los 3 días de pedido: después hay que pedirlo de nuevo (meshy_rig.py, 5 créditos).

Un movimiento que no está en la biblioteca (patinar) se pide a partir de un texto ("Text to Motion", 10 créditos en
modo prime) y se le aplica al esqueleto (3 más):
  python tools/tiny3d/meshy_anim.py 4 --movimiento patina 6 "A girl roller skating forward..."     (21/12/2026)
(nombre, segundos de 2 a 10, texto de hasta 400 caracteres). Meshy guarda el movimiento 3 días.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_tiny import OUT, call  # noqa: E402

API = "https://api.meshy.ai/openapi/v1/animations"
MOVIMIENTO = "https://api.meshy.ai/openapi/v1/text-to-motion"


def main():
    n = sys.argv[1] if len(sys.argv) > 1 else "4"
    out = OUT if n in ("", "2", "3") else OUT.parent / f"meshy{n}"
    if "--lista" in sys.argv:
        text = " ".join(a for a in sys.argv[2:] if a != "--lista").lower()
        lib = call("GET", API + "/library")
        (out / "animaciones_meshy.json").write_text(json.dumps(lib, ensure_ascii=False), encoding="utf-8")
        for a in lib:
            if text in (a.get("name") or "").lower() or text in (a.get("key") or "").lower():
                print(a["action_id"], "|", a.get("name"), "|", a.get("category"), "/", a.get("sub_category"))
        return
    rig = json.loads((out / f"rig{n}.json").read_text())["id"]
    book = out / f"anim{n}.json"
    tasks = json.loads(book.read_text()) if book.exists() else {}
    if "--movimiento" in sys.argv:  # un movimiento a partir de un texto, y aplicado al esqueleto
        i = sys.argv.index("--movimiento")
        name, segundos, texto = sys.argv[i + 1], float(sys.argv[i + 2]), sys.argv[i + 3]
        assert len(texto) <= 400 and 2.0 <= segundos <= 10.0, "el texto, hasta 400 caracteres; de 2 a 10 segundos"
        if name not in tasks:
            mov = call("POST", MOVIMIENTO, {"prompt": texto, "duration": segundos, "mode": "prime"})["result"]
            tasks[name] = {"movimiento": mov, "texto": texto, "segundos": segundos, "creado": time.strftime("%Y-%m-%d %H:%M")}
            book.write_text(json.dumps(tasks, indent=1))
            print("movimiento pedido:", name, mov)
        if "id" not in tasks[name]:
            while True:
                t = call("GET", f"{MOVIMIENTO}/{tasks[name]['movimiento']}")
                if t["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
                    break
                print(name, "movimiento:", t["status"], t.get("progress"), flush=True)
                time.sleep(10)
            if t["status"] != "SUCCEEDED":
                raise SystemExit("ERROR " + json.dumps(t.get("task_error", t))[:400])
            print("movimiento listo; créditos usados:", t.get("consumed_credits"))
            tasks[name]["id"] = call("POST", API, {"rig_task_id": rig, "motion_task_id": tasks[name]["movimiento"]})["result"]
            book.write_text(json.dumps(tasks, indent=1))
            print("pedido hecho:", name, tasks[name]["id"])
        wanted = {name: "movimiento"}
    else:
        wanted = dict(a.split("=") for a in sys.argv[2:])
    if not wanted:
        raise SystemExit("faltan las acciones: nombre=número (por ejemplo saltar=643)")
    for name, action in wanted.items():
        if action == "movimiento":
            continue
        if name not in tasks:
            tasks[name] = {"id": call("POST", API, {"rig_task_id": rig, "action_id": int(action)})["result"],
                           "accion": int(action), "creado": time.strftime("%Y-%m-%d %H:%M")}
            book.write_text(json.dumps(tasks, indent=1))
            print("pedido hecho:", name, tasks[name]["id"])
        else:
            print("pedido ya hecho:", name, tasks[name]["id"])
    for name in wanted:
        while True:
            t = call("GET", f"{API}/{tasks[name]['id']}")
            if t["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
                break
            print(name, "estado:", t["status"], t.get("progress"), flush=True)
            time.sleep(10)
        if t["status"] != "SUCCEEDED":
            print("ERROR", name, json.dumps(t.get("task_error", t))[:400])
            continue
        dst = out / f"tiny_meshy{n}_anim_{name}.glb"
        urllib.request.urlretrieve(t["result"]["animation_glb_url"], dst)
        print(dst.name, round(dst.stat().st_size / 1e6, 2), "MB; créditos usados:", t.get("consumed_credits"))
    print("saldo:", call("GET", "https://api.meshy.ai/openapi/v1/balance"))


if __name__ == "__main__":
    main()
