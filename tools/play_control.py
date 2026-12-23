"""Control de un paquete de Google Play (AAB) después de exportarlo, sin bundletool.

    python tools/play_control.py build/Tiny-<versión>-sin-firmar.aab

Muestra: si está firmado (el que sale de Godot no tiene que estarlo), cuánto pesa cada parte y cuánto baja cada
celular, si las bibliotecas de arm64 están alineadas a 16 KB (Play lo exige), si se coló alguna textura comprimida
para la placa, y del manifiesto: versión, permisos, componentes que arrancan solos, y si dice `debuggable`, trae el
`PlayGamesInitProvider` o el permiso del identificador de publicidad (ninguna de las tres cosas tiene que estar).

El manifiesto de un AAB va en protobuf (el formato de aapt2): se lee acá mismo, con lo mínimo de ese formato.
"""
import struct
import sys
import zipfile
from collections import defaultdict

# lo que se muestra del manifiesto (lo demás son componentes internos de las bibliotecas)
CLAVES = ("<manifest", "uses-permission", "<application", "provider", "receiver", "meta-data", "<activity",
          "uses-sdk", "<service")


def varint(b, i):
    n = s = 0
    while True:
        c = b[i]
        i += 1
        n |= (c & 0x7F) << s
        if c < 0x80:
            return n, i
        s += 7


def campos(b):
    """(número, tipo, valor) de cada campo de un mensaje protobuf."""
    i, out = 0, []
    while i < len(b):
        k, i = varint(b, i)
        num, tipo = k >> 3, k & 7
        if tipo == 0:
            v, i = varint(b, i)
        elif tipo == 2:
            n, i = varint(b, i)
            v = b[i:i + n]
            i += n
        elif tipo == 1:
            v = b[i:i + 8]
            i += 8
        elif tipo == 5:
            v = b[i:i + 4]
            i += 4
        else:
            raise ValueError(f"tipo de campo {tipo}")
        out.append((num, tipo, v))
    return out


def elemento(b, nivel, lineas):
    """XmlElement: 3 = nombre, 4 = atributo (2 = nombre, 3 = valor), 5 = hijo."""
    nombre, attrs, hijos = "", [], []
    for num, tipo, v in campos(b):
        if num == 3 and tipo == 2:
            nombre = v.decode("utf-8", "replace")
        elif num == 4 and tipo == 2:
            a = {n: x for n, t, x in campos(v) if t == 2 and n in (2, 3)}
            attrs.append((a.get(2, b"").decode("utf-8", "replace"), a.get(3, b"").decode("utf-8", "replace")))
        elif num == 5 and tipo == 2:
            hijos.append(v)
    lineas.append("  " * nivel + "<" + nombre + " " + " ".join(f'{k}="{v}"' for k, v in attrs) + ">")
    for h in hijos:
        nodo(h, nivel + 1, lineas)


def nodo(b, nivel, lineas):
    """XmlNode: 1 = elemento."""
    for num, tipo, v in campos(b):
        if num == 1 and tipo == 2:
            elemento(v, nivel, lineas)


def manifiesto(datos):
    lineas = []
    nodo(datos, 0, lineas)
    return lineas


def alineacion(datos):
    """El menor p_align de los segmentos que se cargan (PT_LOAD) de un ELF de 64 bits."""
    if datos[:4] != b"\x7fELF" or datos[4] != 2:
        return None
    e_phoff = struct.unpack_from("<Q", datos, 0x20)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", datos, 0x36)
    menor = None
    for n in range(e_phnum):
        o = e_phoff + n * e_phentsize
        if struct.unpack_from("<I", datos, o)[0] == 1:
            p_align = struct.unpack_from("<Q", datos, o + 0x30)[0]
            menor = p_align if menor is None else min(menor, p_align)
    return menor


def main():
    ruta = sys.argv[1]
    z = zipfile.ZipFile(ruta)
    infos = z.infolist()
    print(f"{ruta}: {len(infos)} archivos")
    firma = [i.filename for i in infos if i.filename.startswith("META-INF/")]
    print("firma (META-INF):", firma if firma else "no hay: sin firmar")

    grupos = defaultdict(lambda: [0, 0, 0])
    for i in infos:
        p = i.filename.split("/")
        if p[0] == "base" and len(p) > 2 and p[1] == "lib":
            g = "base/lib/" + p[2]
        elif p[0] == "base" and len(p) > 1:
            g = "base/" + p[1]
        else:
            g = p[0]
        grupos[g][0] += 1
        grupos[g][1] += i.compress_size
        grupos[g][2] += i.file_size
    print("\nparte: archivos, MB comprimido, MB sin comprimir")
    for g in sorted(grupos):
        n, c, s = grupos[g]
        print(f"  {g}: {n}, {c / 1e6:.1f}, {s / 1e6:.1f}")
    total = sum(i.compress_size for i in infos)
    for abi in ("arm64-v8a", "armeabi-v7a"):
        otra = sum(i.compress_size for i in infos
                   if i.filename.startswith("base/lib/") and f"/{abi}/" not in i.filename)
        print(f"baja un celular {abi}: {(total - otra) / 1e6:.1f} MB "
              "(con los tamaños comprimidos del paquete: Play hace su propia cuenta)")

    print("\nbibliotecas de arm64 (tienen que estar alineadas a 0x4000 o más):")
    for i in infos:
        if i.filename.startswith("base/lib/arm64-v8a/") and i.filename.endswith(".so"):
            a = alineacion(z.read(i))
            print(f"  {i.filename.split('/')[-1]}: {hex(a) if a else '?'} {'bien' if a and a >= 0x4000 else 'MAL'}")

    malas = [i.filename for i in infos if ".etc2." in i.filename or ".astc." in i.filename]
    print("\ntexturas comprimidas para la placa:", malas[:10] if malas else "ninguna")

    lineas = manifiesto(z.read("base/manifest/AndroidManifest.xml"))
    print("\nmanifiesto:")
    for l in lineas:
        if any(c in l for c in CLAVES):
            print(l[:300])
    texto = "\n".join(lineas)
    print("\ndebuggable:", [l.strip()[:80] for l in lineas if "debuggable" in l] or "no figura")
    print("PlayGamesInitProvider:", "ESTÁ" if "PlayGamesInitProvider" in texto else "no está")
    print("permiso del identificador de publicidad (AD_ID):", "ESTÁ" if "AD_ID" in texto else "no está")
    print("módulos:", sorted({n.split("/")[0] for n in z.namelist()}))


if __name__ == "__main__":
    main()
