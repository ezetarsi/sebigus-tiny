"""Deja en export_presets.cfg el preset "Play": una copia del preset "Android" (el de prueba) que exporta el
paquete para subir a Google Play: un AAB de release, sin firmar (lo firma Ezequiel con su clave de subida, que no
está ni en el proyecto ni al alcance de las herramientas: ver CLAUDE.md, "Publicar en Google Play").

    python tools/play_preset.py

Hay que correrlo antes de cada exportación para Play: así el preset de Play lleva siempre lo mismo que el de prueba
(versión, filtros, íconos) y solo cambia en lo que tiene que cambiar (CAMBIOS).
"""
import io
import re
from pathlib import Path

CFG = Path(__file__).resolve().parent.parent / "export_presets.cfg"
# clave -> valor del preset de Play (lo demás, igual al de prueba)
CAMBIOS = {
    "name": '"Play"',
    "runnable": "false",                    # (uno solo por plataforma puede ser el que corre con un clic)
    "export_path": '"build/tiny-play.aab"',
    "gradle_build/export_format": "1",      # 1 = AAB (Android App Bundle), lo que pide Play
    "package/signed": "false",              # sin firmar: se firma aparte, con jarsigner
}


def main():
    texto = io.open(CFG, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in texto else "\n"
    lineas = texto.split(nl)
    desde = lineas.index("[preset.0]")
    hasta = next((i for i, l in enumerate(lineas) if re.match(r"\[preset\.[1-9]", l)), len(lineas))
    base = lineas[desde:hasta]
    while base and not base[-1].strip():
        base.pop()
    copia, vistos = [], set()
    for l in base:
        l = l.replace("[preset.0]", "[preset.1]").replace("[preset.0.options]", "[preset.1.options]")
        m = re.match(r"([A-Za-z0-9_/]+)=", l)
        if m and m.group(1) in CAMBIOS:
            l = f"{m.group(1)}={CAMBIOS[m.group(1)]}"
            vistos.add(m.group(1))
        copia.append(l)
    for clave, valor in CAMBIOS.items():    # (lo que el preset de prueba no trae escrito: va al final de las opciones)
        if clave not in vistos:
            copia.append(f"{clave}={valor}")
    salida = lineas[:desde] + base + ["", ""] + copia + [""]
    io.open(CFG, "w", encoding="utf-8", newline="").write(nl.join(salida))
    version = re.search(r'version/name="([^"]+)"', nl.join(base)).group(1)
    codigo = re.search(r"version/code=(\d+)", nl.join(base)).group(1)
    print(f'preset "Play" al día: versión {version}, código {codigo}')


if __name__ == "__main__":
    main()
