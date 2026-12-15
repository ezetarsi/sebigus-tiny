"""Láminas, hojas de control y GIF de la ropa 3D (PIL; con el Python del sistema).
    python tools/tiny3d/ropa_lamina.py <look> [salida.jpg]
        las vistas que deja ropa_ajuste.py, en dos tiras (cuerpo entero y de cerca)
    python tools/tiny3d/ropa_lamina.py hoja <carpeta> <acción> <salida.jpg> [vistas]
        los cuadros que deja ropa_gif.py (o ROPA_VISTAS de ropa_conjunto.py), una fila por vista
    python tools/tiny3d/ropa_lamina.py gif <carpeta> <acción> <salida.gif> [vistas] [ms por cuadro] [ancho]
        lo mismo, como GIF en ronda con las vistas una al lado de la otra
"""
import glob
import os
import sys
from pathlib import Path

from PIL import Image

D = Path(__file__).resolve().parents[2] / "art_source" / "ropa3d"


def strip(d, names, bg=(150, 146, 160)):
    ims = [Image.open(d / f"vista_{n}.png").convert("RGBA") for n in names]
    o = Image.new("RGB", (sum(im.width for im in ims), max(im.height for im in ims)), bg)
    x = 0
    for im in ims:
        o.paste(im, (x, 0), im)
        x += im.width
    return o


def frames_of(folder, name, views):
    """Los cuadros de una acción: (números de cuadro, [[imagen por cuadro] por vista])."""
    nums = sorted({int(os.path.basename(p).split("_")[-2]) for p in glob.glob(f"{folder}/{name}_*_{views[0]}.png")})
    if not nums:
        raise SystemExit(f"no hay cuadros de {name} ({views[0]}) en {folder}")
    return nums, [[Image.open(f"{folder}/{name}_{f:03d}_{v}.png").convert("RGB") for f in nums] for v in views]


def sheet(folder, name, out, views):
    nums, ims = frames_of(folder, name, views)
    w, h = ims[0][0].size
    k = min(1.0, 2000 / (w * len(nums)))
    tw, th = round(w * k), round(h * k)
    o = Image.new("RGB", (tw * len(nums), th * len(views)), "white")
    for r, row in enumerate(ims):
        for c, im in enumerate(row):
            o.paste(im.resize((tw, th), Image.LANCZOS), (c * tw, r * th))
    o.save(out, quality=88)
    print(out, o.size, nums)


def gif(folder, name, out, views, ms=33, width=720):
    nums, ims = frames_of(folder, name, views)
    w, h = ims[0][0].size
    tw = width // len(views)
    th = round(h * tw / w)
    frames = []
    for i in range(len(nums)):
        o = Image.new("RGB", (tw * len(views), th), (150, 146, 160))
        for c in range(len(views)):
            o.paste(ims[c][i].resize((tw, th), Image.LANCZOS), (c * tw, 0))
        frames.append(o)
    # una sola paleta para todos los cuadros (sacada de una muestra): sin parpadeo de colores
    sample = Image.new("RGB", (frames[0].width, frames[0].height * min(len(frames), 6)))
    for j, i in enumerate(range(0, len(frames), max(len(frames) // 6, 1))[:6]):
        sample.paste(frames[i], (0, j * frames[0].height))
    pal = sample.quantize(colors=200, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
    q[0].save(out, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=False)
    print(out, f"{os.path.getsize(out) / 1e6:.2f} MB", frames[0].size, len(frames), "cuadros")


def main():
    if sys.argv[1] in ("hoja", "gif"):
        folder, name, out = sys.argv[2], sys.argv[3], sys.argv[4]
        views = (sys.argv[5] if len(sys.argv) > 5 else "tres,atras3").split(",")
        if sys.argv[1] == "hoja":
            sheet(folder, name, out, views)
        else:
            gif(folder, name, out, views, *(int(v) for v in sys.argv[6:8]))
        return
    look = sys.argv[1]
    d = D / look
    a = strip(d, ("frente", "tres", "perfil", "atras3", "espalda"))
    b = strip(d, ("cerca_frente", "cerca_tres", "cerca_atras"))
    b = b.resize((a.width, round(b.height * a.width / b.width)), Image.LANCZOS)
    o = Image.new("RGB", (a.width, a.height + b.height), "white")
    o.paste(a, (0, 0))
    o.paste(b, (0, a.height))
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else d / "lamina.jpg"
    o.save(out, quality=90)
    a.save(d / "lamina_cuerpo.jpg", quality=90)
    b.save(d / "lamina_cerca.jpg", quality=90)
    print(out, o.size)


if __name__ == "__main__":
    main()
