"""Compone la música y los efectos de sonido del juego (síntesis propia, sin samples).

Uso:  python tools/make_audio.py

Salida (WAV mono 22 kHz, Godot los comprime al importar):
- assets/audio/musica.wav      loop alegre tipo cajita de música, ~19 s, empalma sin corte
- assets/audio/sfx/<id>.wav    tap, flip, match, miss, snap, boing, win, pincel, pop, brillo
"""
import math
import random
import sys
import wave
from pathlib import Path

RATE = 22050
OUT = Path(__file__).resolve().parent.parent / "assets" / "audio"
random.seed(7)  # el shaker usa ruido: misma música en cada corrida


def midi(n: float) -> float:
    return 440.0 * 2 ** ((n - 69) / 12)


def add(buf: list, start: float, samples: list, gain: float = 1.0, wrap: bool = False) -> None:
    """Suma `samples` en `buf` desde `start` segundos; con wrap, la cola vuelve al principio (loop)."""
    i0 = int(start * RATE)
    n = len(buf)
    for k, s in enumerate(samples):
        i = i0 + k
        if i >= n:
            if not wrap:
                break
            i %= n
        buf[i] += s * gain


def bell(f: float, dur: float = 1.2) -> list:
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        a = min(1.0, t / 0.004)
        out.append(a * (math.sin(2 * math.pi * f * t) * math.exp(-3.2 * t)
                        + 0.35 * math.sin(2 * math.pi * 2 * f * t) * math.exp(-5 * t)
                        + 0.12 * math.sin(2 * math.pi * 3.01 * f * t) * math.exp(-8 * t)))
    return out


def pluck_bass(f: float, dur: float = 0.6) -> list:
    out = []
    for i in range(int(dur * RATE)):
        t = i / RATE
        a = min(1.0, t / 0.006) * math.exp(-4.5 * t)
        out.append(a * (math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * 3 * f * t)))
    return out


def pad(freqs: list, dur: float) -> list:
    out = []
    n = int(dur * RATE)
    for i in range(n):
        t = i / RATE
        a = min(1.0, t / 0.35) * min(1.0, (dur - t) / 0.35)
        out.append(a * sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs))
    return out


def noise_tick(dur: float = 0.05) -> list:
    return [random.uniform(-1, 1) * math.exp(-60 * i / RATE) for i in range(int(dur * RATE))]


def sweep(f0: float, f1: float, dur: float, decay: float = 6.0) -> list:
    out, phase = [], 0.0
    for i in range(int(dur * RATE)):
        k = i / (dur * RATE)
        phase += 2 * math.pi * (f0 + (f1 - f0) * k) / RATE
        out.append(math.sin(phase) * min(1.0, i / 80) * math.exp(-decay * k))
    return out


def save(path: Path, buf: list, peak: float = 0.8) -> None:
    m = max(abs(s) for s in buf) or 1.0
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(int(s / m * peak * 32767).to_bytes(2, "little", signed=True) for s in buf))


def music() -> list:
    bpm = 100
    beat = 60 / bpm
    bars = [  # (acorde, melodía como (nota MIDI, duración en tiempos))
        ([60, 64, 67], [(76, 1), (79, 1), (84, 1), (79, 1)]),
        ([55, 59, 62], [(74, 1), (79, 1), (83, 1), (79, 1)]),
        ([57, 60, 64], [(72, 1), (76, 1), (81, 1), (76, 1)]),
        ([53, 57, 60], [(77, 1), (81, 1), (84, 1), (81, 1)]),
        ([60, 64, 67], [(76, 1), (79, 0.5), (76, 0.5), (72, 1), (76, 1)]),
        ([55, 59, 62], [(74, 1), (71, 1), (74, 1), (79, 1)]),
        ([53, 57, 60], [(81, 1), (77, 1), (83, 1), (79, 1)]),
        ([60, 64, 67], [(84, 2), (79, 1), (76, 1)]),
    ]
    buf = [0.0] * int(len(bars) * 4 * beat * RATE)
    for b, (chord, melody) in enumerate(bars):
        t0 = b * 4 * beat
        add(buf, t0, pad([midi(n) for n in chord], 4 * beat), 0.10, wrap=True)
        for k in (0, 2):
            add(buf, t0 + k * beat, pluck_bass(midi(chord[0] - 12)), 0.30, wrap=True)
        t = t0
        for note, dur in melody:
            add(buf, t, bell(midi(note)), 0.32, wrap=True)
            t += dur * beat
        for k in range(8):
            if k % 2 == 1:
                add(buf, t0 + k * beat / 2, noise_tick(), 0.05, wrap=True)
    return buf


def sfx() -> dict:
    s = {}
    s["tap"] = sweep(900, 600, 0.07, 5)
    s["flip"] = [a * 0.6 + b * 0.4 for a, b in zip(sweep(500, 900, 0.12, 4), noise_tick(0.12))]
    match = [0.0] * int(0.9 * RATE)
    for k, n in enumerate([84, 88, 91, 96]):
        add(match, k * 0.07, bell(midi(n), 0.6), 0.5)
    s["match"] = match
    miss = [0.0] * int(0.45 * RATE)
    add(miss, 0.0, sweep(392, 370, 0.18, 5), 0.6)
    add(miss, 0.2, sweep(330, 300, 0.22, 5), 0.6)
    s["miss"] = miss
    s["snap"] = [a + 0.5 * b for a, b in zip(sweep(1400, 700, 0.08, 9), noise_tick(0.08))]
    s["boing"] = sweep(220, 660, 0.35, 3)
    win = [0.0] * int(2.2 * RATE)
    for k, n in enumerate([72, 76, 79, 84, 79, 84, 88]):
        add(win, k * 0.13, bell(midi(n), 1.2), 0.45)
    add(win, 0.95, pad([midi(n) for n in (60, 64, 67, 72)], 1.2), 0.25)
    s["win"] = win
    # Maquillaje: pincel suave (ruido filtrado que sube y baja), pop de sticker y brillito mágico.
    brush, low = [], 0.0
    n = int(0.16 * RATE)
    for i in range(n):
        low += 0.18 * (random.uniform(-1, 1) - low)       # ruido "rosado" casero: más suave
        brush.append(low * math.sin(math.pi * i / n) ** 2)
    s["pincel"] = brush
    s["pop"] = [a + 0.3 * b for a, b in zip(sweep(380, 1100, 0.09, 7), noise_tick(0.09))]
    sparkle = [0.0] * int(0.9 * RATE)
    for k, nt in enumerate([88, 91, 95, 100, 103]):
        add(sparkle, k * 0.05, bell(midi(nt), 0.5), 0.35)
    for k in range(10):
        add(sparkle, random.uniform(0, 0.5), noise_tick(0.03), 0.08)
    s["brillo"] = sparkle
    # Carrera: monedita (dos campanitas que suben), salto (un soplido que sube) y choque (un golpe blando que rebota).
    coin = [0.0] * int(0.32 * RATE)
    add(coin, 0.0, bell(midi(88), 0.2), 0.5)
    add(coin, 0.06, bell(midi(95), 0.26), 0.5)
    s["moneda"] = coin
    jump, low = [], 0.0
    n = int(0.26 * RATE)
    up = sweep(330, 820, 0.26, 3)
    for i in range(n):
        low += 0.3 * (random.uniform(-1, 1) - low)
        jump.append((0.55 * up[i] + 0.45 * low) * math.sin(math.pi * i / n) ** 0.7)
    s["salto"] = jump
    bump = [0.0] * int(0.42 * RATE)
    add(bump, 0.0, sweep(190, 90, 0.16, 7), 0.9)
    add(bump, 0.0, noise_tick(0.05), 0.25)
    add(bump, 0.12, sweep(260, 520, 0.26, 5), 0.4)
    s["choque"] = bump
    # ...y el corazón de la vida: tres campanitas cálidas que suben, con un colchón suave.
    life = [0.0] * int(0.8 * RATE)
    for k, nt in enumerate([79, 84, 91]):
        add(life, k * 0.09, bell(midi(nt), 0.5), 0.45)
    add(life, 0.1, pad([midi(nt) for nt in (67, 72, 76)], 0.6), 0.18)
    s["vida"] = life
    # ...y la deslizada: un soplido que baja y se apaga (ruido suave con un tono que cae).
    slide, low = [], 0.0
    n = int(0.42 * RATE)
    down = sweep(560, 190, 0.42, 2.5)
    for i in range(n):
        low += 0.22 * (random.uniform(-1, 1) - low)
        slide.append((0.35 * down[i] + 0.65 * low) * math.sin(math.pi * i / n) ** 0.6)
    s["desliza"] = slide
    # ...y los rollers: un soplido que sube (el envión) y cuatro campanitas que trepan rápido, con un colchón.
    roll, low = [0.0] * int(0.95 * RATE), 0.0
    n = int(0.5 * RATE)
    up = sweep(240, 980, 0.5, 2.0)
    for i in range(n):
        low += 0.28 * (random.uniform(-1, 1) - low)
        roll[i] += (0.4 * up[i] + 0.5 * low) * math.sin(math.pi * i / n) ** 0.8 * 0.7
    for k, nt in enumerate([76, 81, 85, 93]):
        add(roll, 0.16 + k * 0.07, bell(midi(nt), 0.42), 0.42)
    add(roll, 0.2, pad([midi(nt) for nt in (69, 73, 76)], 0.6), 0.15)
    s["rollers"] = roll
    return s


def olas(dur: float = 21.0) -> list:
    """PROVISORIO (21/12/2026): el fondo de la playa de la Carrera, sintetizado: olas que llegan, rompen y se van, y
    un viento leve. Es para probar el sistema de sonidos de fondo (scripts/ambiente.gd) hasta tener los definitivos.
    Empalma sin corte: los dos trenes de olas (cada 7 s y cada 10,5 s) y el vaivén del viento entran justo en 21 s, y
    los filtros arrancan ya "calentados" con el final."""
    rnd = random.Random(21)
    n = int(dur * RATE)
    ruido = [rnd.uniform(-1.0, 1.0) for _ in range(n)]
    out = [0.0] * n

    def ola(k: int, periodo: float, fase: float) -> float:  # de 0 a 1: llega despacio, rompe y se va más despacio
        u = ((k / RATE + fase) % periodo) / periodo
        return (u / 0.32) ** 2.2 if u < 0.32 else (1.0 - (u - 0.32) / 0.68) ** 1.6

    for periodo, fase, gan in ((7.0, 0.0, 1.0), (10.5, 3.1, 0.7)):
        y = 0.0
        for pasada in range(2):  # (la primera solo calienta el filtro con el último segundo: así empalma)
            for k in range(n - RATE if pasada == 0 else 0, n):
                e = ola(k, periodo, fase)
                y += (0.03 + 0.42 * e * e) * (ruido[k] - y)  # el filtro se abre cuando rompe: de grave a "shhh"
                if pasada == 1:
                    out[k] += y * (0.12 + 0.88 * e) * gan
    y = y2 = 0.0
    for pasada in range(2):
        for k in range(n - RATE if pasada == 0 else 0, n):
            y += 0.1 * (ruido[(k * 11 + 1234) % n] - y)  # (el mismo ruido en otro orden: no se suma al de las olas)
            y2 += 0.1 * (y - y2)
            if pasada == 1:
                t = k / RATE
                g = 0.55 + 0.3 * math.sin(2 * math.pi * t / dur * 2 + 1.0) + 0.15 * math.sin(2 * math.pi * t / dur * 5)
                out[k] += y2 * 1.6 * g
    return out


def main() -> None:
    only = sys.argv[1:]   # con nombres de efectos, escribe solo esos (los demás tienen azar: no se tocan)
    if not only:
        save(OUT / "musica.wav", music(), 0.7)
    for name, buf in sfx().items():
        if not only or name in only:
            save(OUT / "sfx" / f"{name}.wav", buf)
    if "olas" in only:  # (solo si se lo pide por su nombre: python tools/make_audio.py olas)
        save(OUT / "ambiente" / "playa" / "fondo.wav", olas(), 0.7)
    print("musica y efectos en", OUT)


if __name__ == "__main__":
    main()
