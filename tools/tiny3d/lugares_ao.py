"""La oclusión de los modelos de los lugares de la Carrera, horneada por vértice (Blender, gratis).

Los modelos de Meshy se piden con la textura sin la luz pintada (`remove_lighting`): el color llega parejo, sin la
sombra suave que en la imagen de diseño marca los huecos (entre las bandas del cofre, entre las ramas del coral,
debajo del sombrero de un hongo). En el juego no hay con qué reponerla sobre la marcha (el celular no tiene oclusión
de pantalla): Ezequiel, 21/12/2026, comparando los diseños con los modelos en el juego: "Siento que todo tiene una
iluminación básica". Acá se calcula una vez por modelo: desde cada vértice, cuánto aire libre tiene alrededor
(rayos repartidos por la media esfera de su normal; lo que tapa cerca pesa más que lo que tapa lejos).

Se corre con el Python de Blender, por su árbol de rayos (mathutils.bvhtree), pero sin importar el modelo a la
escena: se leen los números del .glb tal cual, así el orden de los vértices es el del archivo.

    blender -b --factory-startup --python tools/tiny3d/lugares_ao.py
    LUGARES_AO=mar,dulces/cupcake   solo esos lugares o cosas (sin la variable: todos menos `comun`)
    LUGARES_AO_RAYOS=96             rayos por punto
    LUGARES_AO_OTRA_VEZ=1           rehace también los que ya tienen su archivo

Escribe, al lado de cada art_source/carrera/<lugar>/<cosa>/modelo.glb, `oclusion.bin`: un byte por vértice, en el
orden del archivo (255 = al aire, 0 = tapado del todo). `build_assets.py --lugares` lo pasa al color de los vértices
del modelo del juego (`glb_listo`) y los shaders de los lugares lo leen (`luz_modelo`, en lugar.gdshaderinc).
"""
import json
import math
import os
import struct
import sys
import time
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "art_source" / "carrera"
RAYOS = int(os.environ.get("LUGARES_AO_RAYOS", "96"))
ALCANCE = 0.3     # hasta qué distancia tapa algo, en partes del tamaño del modelo (su lado más largo)
DESPEGUE = 0.004  # cuánto se separa el punto de la superficie antes de tirar los rayos (lo mismo)
SUAVE = 2         # pasadas de emparejar con los vecinos (la malla es liviana: punto por punto queda a manchas)


def leer(src: Path):
    """Las posiciones, las normales y los triángulos del .glb, en el orden del archivo."""
    data = src.read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    j = json.loads(data[20:20 + n])
    binario = data[20 + n + 8:]
    assert len(j["meshes"]) == 1 and len(j["meshes"][0]["primitives"]) == 1, src
    prim = j["meshes"][0]["primitives"][0]

    def vec3(nombre):
        acc = j["accessors"][prim["attributes"][nombre]]
        bv = j["bufferViews"][acc["bufferView"]]
        assert acc["componentType"] == 5126 and acc["type"] == "VEC3", (src, nombre)
        off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        paso = bv.get("byteStride") or 12
        if paso == 12:
            return np.frombuffer(binario, dtype="<f4", count=acc["count"] * 3, offset=off).reshape(-1, 3).astype(np.float64)
        return np.array([struct.unpack_from("<3f", binario, off + paso * k) for k in range(acc["count"])], dtype=np.float64)

    iacc = j["accessors"][prim["indices"]]
    ibv = j["bufferViews"][iacc["bufferView"]]
    tipo = {5121: "u1", 5123: "<u2", 5125: "<u4"}[iacc["componentType"]]
    idx = np.frombuffer(binario, dtype=tipo, count=iacc["count"], offset=ibv.get("byteOffset", 0) + iacc.get("byteOffset", 0))
    return vec3("POSITION"), vec3("NORMAL"), idx.astype(np.int64).reshape(-1, 3)


def muestras(n: int) -> np.ndarray:
    """Direcciones repartidas por la media esfera, más juntas cerca del polo (cada rayo pesa lo mismo)."""
    k = np.arange(n) + 0.5
    r = np.sqrt(k / n)
    fi = k * math.pi * (3.0 - math.sqrt(5.0))
    return np.stack([r * np.cos(fi), r * np.sin(fi), np.sqrt(1.0 - k / n)], axis=1)


def hornear(src: Path) -> np.ndarray:
    pos, nor, tris = leer(src)
    lado = float((pos.max(axis=0) - pos.min(axis=0)).max())
    # los vértices repetidos en las costuras de la textura son un solo punto: un valor para todos
    _, primero, grupo = np.unique(np.round(pos / (lado * 2e-5)).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    grupo = grupo.reshape(-1)
    g = len(primero)
    suma = np.zeros((g, 3))
    np.add.at(suma, grupo, nor)
    largo = np.linalg.norm(suma, axis=1)
    normal = np.where(largo[:, None] > 1e-6, suma / np.maximum(largo, 1e-9)[:, None], nor[primero])
    punto = pos[primero]
    arbol = BVHTree.FromPolygons([tuple(p) for p in pos.tolist()], [tuple(t) for t in tris.tolist()], all_triangles=True)
    base = muestras(RAYOS)
    alcance = ALCANCE * lado
    aire = np.ones(g)
    for i in range(g):
        nz = normal[i]
        eje = np.array([1.0, 0.0, 0.0]) if abs(nz[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
        tx = np.cross(nz, eje)
        tx /= np.linalg.norm(tx)
        ty = np.cross(nz, tx)
        giro = (i * 0.754877666) % 1.0 * 2.0 * math.pi  # (cada punto con las muestras giradas: sin dibujo repetido)
        co, si = math.cos(giro), math.sin(giro)
        dirs = np.outer(base[:, 0] * co - base[:, 1] * si, tx) + np.outer(base[:, 0] * si + base[:, 1] * co, ty) + np.outer(base[:, 2], nz)
        origen = tuple(punto[i] + nz * (DESPEGUE * lado))
        tapa = 0.0
        for d in dirs.tolist():
            toca = arbol.ray_cast(origen, d, alcance)
            if toca[0] is not None:
                tapa += 1.0 - toca[3] / alcance  # (lo que tapa cerca pesa más)
        aire[i] = 1.0 - tapa / RAYOS
    # emparejar con los vecinos de la malla
    t = grupo[tris]
    aristas = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0)
    aristas = aristas[aristas[:, 0] != aristas[:, 1]]
    for _ in range(SUAVE):
        s = np.zeros(g)
        c = np.zeros(g)
        np.add.at(s, aristas[:, 0], aire[aristas[:, 1]])
        np.add.at(s, aristas[:, 1], aire[aristas[:, 0]])
        np.add.at(c, aristas[:, 0], 1.0)
        np.add.at(c, aristas[:, 1], 1.0)
        aire = np.where(c > 0, 0.5 * aire + 0.5 * s / np.maximum(c, 1.0), aire)
    return np.clip(aire[grupo], 0.0, 1.0)


def main() -> None:
    pedido = [p for p in os.environ.get("LUGARES_AO", "").split(",") if p]
    otra_vez = bool(os.environ.get("LUGARES_AO_OTRA_VEZ"))
    hechos = 0
    for src in sorted(A.glob("*/*/modelo.glb")):
        lugar, cosa = src.parts[-3], src.parts[-2]
        if pedido:
            if lugar not in pedido and f"{lugar}/{cosa}" not in pedido:
                continue
        elif lugar == "comun":
            continue
        dst = src.with_name("oclusion.bin")
        if dst.exists() and not otra_vez and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        t0 = time.time()
        aire = hornear(src)
        dst.write_bytes(bytes(np.round(aire * 255.0).astype(np.uint8).tolist()))
        hechos += 1
        print(f"  {lugar}/{cosa}: {len(aire)} vértices · al aire {aire.mean():.2f} de promedio, el 5 % más tapado por debajo de "
              f"{np.percentile(aire, 5):.2f} · {time.time() - t0:.1f} s", flush=True)
    print(f"oclusión horneada: {hechos} modelos")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
