"""Recorte de la cara de la ficha a doble resolución (sale de la versión x4 hecha con Real-ESRGAN).

Lo usa tiny_real.py para copiar los rasgos (cejas, pestañas, labios, nariz) como detalle sobre la piel
y el iris para los ojos. Uso: python tools/tiny3d/cara_recorte.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art_source" / "tiny3d" / "busto" / "textura_frente_x4.png"
OUT = ROOT / "art_source" / "tiny3d" / "real" / "cara_x2.png"
BOX = (250, 150, 750, 580)      # columnas y filas del busto (px de la ficha)


def main():
    im = Image.open(SRC).convert("RGB")
    c = im.crop(tuple(v * 4 for v in BOX))
    c = c.resize(((BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c.save(OUT)
    print("recorte:", OUT, c.size)


if __name__ == "__main__":
    main()
