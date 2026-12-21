# inicio_rapido.py <video.mp4> ...: mueve el índice del MP4 (la caja moov) al principio del archivo, para que el
# navegador pueda empezar a reproducir sin ir a buscar el final ("faststart"). Blender lo deja al final y no tiene
# la opción. Corrige las posiciones de los datos (stco / co64), que se corren lo que mide el índice.
import struct
import sys


def cajas(b, ini, fin):
    p = ini
    while p + 8 <= fin:
        n, t = struct.unpack('>I4s', b[p:p + 8])
        h = 8
        if n == 1:
            n = struct.unpack('>Q', b[p + 8:p + 16])[0]
            h = 16
        elif n == 0:
            n = fin - p
        if n < h:
            break
        yield t, p, n, h
        p += n


def corregir(moov, ini, fin, corre):
    for t, p, n, h in cajas(moov, ini, fin):
        if t in (b'moov', b'trak', b'mdia', b'minf', b'stbl'):
            corregir(moov, p + h, p + n, corre)
        elif t == b'stco':
            cuantos = struct.unpack('>I', moov[p + 12:p + 16])[0]
            for k in range(cuantos):
                o = p + 16 + 4 * k
                struct.pack_into('>I', moov, o, struct.unpack('>I', moov[o:o + 4])[0] + corre)
        elif t == b'co64':
            cuantos = struct.unpack('>I', moov[p + 12:p + 16])[0]
            for k in range(cuantos):
                o = p + 16 + 8 * k
                struct.pack_into('>Q', moov, o, struct.unpack('>Q', moov[o:o + 8])[0] + corre)


for ruta in sys.argv[1:]:
    b = open(ruta, 'rb').read()
    arriba = list(cajas(b, 0, len(b)))
    moov = next(c for c in arriba if c[0] == b'moov')
    mdat = next(c for c in arriba if c[0] == b'mdat')
    if moov[1] < mdat[1]:
        print(ruta, ': ya tenía el índice al principio')
        continue
    indice = bytearray(b[moov[1]:moov[1] + moov[2]])
    corregir(indice, 0, len(indice), len(indice))
    nuevo = b[:mdat[1]] + bytes(indice) + b[mdat[1]:moov[1]] + b[moov[1] + moov[2]:]
    assert len(nuevo) == len(b)
    open(ruta, 'wb').write(nuevo)
    print(ruta, ':', [c[0].decode() for c in cajas(nuevo, 0, len(nuevo))])
