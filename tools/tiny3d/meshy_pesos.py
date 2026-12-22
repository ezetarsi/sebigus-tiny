r"""Pesos de la malla para el esqueleto de Meshy, recalculados en Blender (gratis).

Meshy 4 está modelada con los brazos al costado, pegados al cuerpo, y el esqueleto automático de Meshy (meshy_rig.py)
les dio a los huesos de los brazos buena parte del torso, la cadera y el short: al correr se estiraban como una
pollera. El esqueleto y las animaciones sí sirven. Acá se tiran esos pesos y se calculan de nuevo con los "pesos
automáticos" de Blender (calor que se reparte por la superficie: un hueso solo pesa en lo que tiene cerca sin otra
superficie en el medio), con el modelo en reposo.
  TINY_MODELO=4  tools\run_limited.ps1 <blender> -b -t 4 --factory-startup --python tools\tiny3d\meshy_pesos.py
Lee tiny_meshy<N>_correr.glb y, si están, tiny_meshy<N>_caminar.glb y tiny_meshy<N>_anim_<nombre>.glb (las acciones
que se pidieron aparte, meshy_anim.py); escribe tiny_meshy<N>_pesos.glb: la malla con las costuras soldadas, los
pesos nuevos y todas las acciones ("correr", "caminar", ...). De ahí sigue meshy_pelo4.py (el pelo).
Una acción que avanza (el salto en carrera, "valla": 2,8 m en 27 cuadros) queda en el lugar, como "correr" (in_place):
en la Carrera se mueve el mundo. Los m/s que avanzaba cada una y hacia dónde quedan en tiny_meshy<N>_pesos_avance.json
(es el aire que le llega al pelo: lo lee meshy_pelo4.py). Las claves de todas las acciones se llevan a cuadros enteros
(whole_frames): sin eso el exportador perdía la última de "caminar" y de "salto". Una acción pedida con un esqueleto
de Meshy posterior (vence a los 3 días y el nuevo no sale igual) se pasa al esqueleto de siempre (retarget). Con "correr" y "valla" arma además la ronda "corre_salta" (sequence):
casi tres vueltas de carrera y un salto, fundidos como los va a fundir el juego.
También repinta en la textura las manchitas de piel que quedaban en el short donde lo tocaban los dedos (clean_cloth):
la textura repintada va adentro del .glb y queda además en tiny_meshy<N>_pesos_textura.png. Con MP_DIAG=1 cuenta qué
encontró en cada paso.

La boca: fit_mouth corre el relieve de los labios (la malla) para que caiga debajo del labial pintado, y vuelve a tomar
el color de la zona del mismo lugar de frente (MP_SIN_BOCA=1 lo saltea). meshy_busto.py la usa también para el modelo
del juego (con su escala y repintando la orilla de las islas de la textura).
Hombros y axilas (el brazo nace soldado al torso hasta unos 11 cm debajo del hombro), en este orden:
  add_half_bones    un hueso de media rotación por articulación (hombro, codo, muñeca), después de los pesos automáticos;
  open_armpits      corta la unión debajo de la axila y cierra el ojal con malla fina (fill_patch): la cara de adentro
                    del brazo, el costado del torso y la tira que los une arriba;
  spread_weights    les da pesos a los vértices nuevos, cada tapa con los de su lado;
  reshape_armpits   redondea la cara de adentro del brazo, alisa el costado y apoya el brazo en él;
  refine_shoulders  afina la malla de la zona (cada triángulo en 16) y saca los triángulos sin área;
  refine_collar     afina la malla de la base del cuello, entre los dos hombros (después, collar_weights ordena cuánto
                    pesa ahí cada clavícula: nada en el medio, de a poco hacia su hombro);
  fair_armpits      alisa en reposo los bordes del corte, el fondo del pliegue y los pliegues de adelante y de atrás
                    (lo áspero de ahí se estira tres veces con el brazo arriba: filos y picos);
  tidy_uv           los triángulos sin textura propia (islitas de menos de un texel, esquinas lejanas en el atlas)
                    pasan a un solo color, para que los repintados los alcancen;
  clean_inner_arm, clean_side   repintan la cara de adentro del brazo y el costado (estaban uno contra el otro); la
                    tapa del costado, toda de tela;
  shoulder_weights  los pesos del hombro, por fórmula: un plano por la articulación y el fondo de la axila, las dos
                    hojas del pliegue abriéndose desde el fondo, y cada vez menos con la distancia al brazo;
  cut_armhole, clean_stretch   una sola regla para la sisa: lo que sigue al brazo es piel (con el tono de la axila) y
                    la tela queda donde el torso no se mueve; en las tapas la malla se corta por esa línea;
  hinge_weights     los pesos de codos y muñecas (con su hueso de media rotación);
  soft_limit        apaga de a poco los pesos chicos antes del recorte a cuatro huesos por vértice;
  raise_shoulders   (apagado, SHOULDER_UP = 0) subiría los hombros en la pose de reposo;
  fix_arms          en las animaciones, los hombros a su altura (Meshy los traía caídos) y los brazos más cerca del cuerpo;
  half_keys         las claves de los huesos de media rotación (la mitad del giro del hueso que acompañan);
  fill_atlas        rellena el fondo de las texturas (lo que no usa ningún triángulo) con el color de la isla de al lado;
  shade_fold        la piel de la axila con su propia sombra (un degradé en un lugar libre del atlas);
  fold_normals      las normales de la piel escondida de la axila, calculadas con el brazo levantado: el visor y el
                    juego llevan las normales desde el reposo (para verlo igual: ROPA_NORMALES=visor en ropa_gif.py).
Para probar solo hasta la forma de la axila: MP_SOLO_AXILAS=1 (no exporta); MP_AXILA_DIAG=1 describe el corte.
"""
import json
import math
import os
from pathlib import Path
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector, kdtree
from mathutils.bvhtree import BVHTree

MODELO = os.environ.get("TINY_MODELO", "4")
D = Path(__file__).resolve().parents[2] / "art_source" / "tiny3d" / ("meshy" if MODELO == "3" else f"meshy{MODELO}")
SRC = D / f"tiny_meshy{MODELO}_correr.glb"
WALK = D / f"tiny_meshy{MODELO}_caminar.glb"
DST = D / f"tiny_meshy{MODELO}_pesos.glb"
NO_DEFORM = ("head_end", "headfront")   # huesos de referencia de la cabeza: no mueven la malla
# Brazos y piernas, de la raíz a la punta. Cada uno solo puede mover la superficie que mira hacia afuera de sus
# propios huesos: con los brazos al costado, el calor se cuela de la mano al short y de un muslo al otro (donde las
# superficies se tocan o están pegadas), y al caminar el short se abría hacia las manos.
LIMBS = (("LeftArm", "LeftForeArm", "LeftHand"), ("RightArm", "RightForeArm", "RightHand"),
         ("LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase"), ("RightUpLeg", "RightLeg", "RightFoot", "RightToeBase"))
FACING = 0.1            # cuánto tiene que mirar hacia afuera del hueso (coseno) para ser de ese miembro
# Dónde termina cada hueso: en la cabeza de este otro. Al importar el .glb, Blender deja los huesos con la punta a
# metros de distancia (el del antebrazo "sigue" hasta más allá de los pies) y los pesos automáticos usan el hueso
# entero: el muslo quedaba pesado al antebrazo. Los pesos se calculan con una copia del esqueleto con los huesos del
# largo real (el original, con sus animaciones, no se toca).
ENDS = {"Hips": "Spine02", "Spine02": "Spine01", "Spine01": "Spine", "Spine": "neck", "neck": "Head", "Head": "head_end"}
for _s in ("Left", "Right"):
    ENDS.update({_s + "Shoulder": _s + "Arm", _s + "Arm": _s + "ForeArm", _s + "ForeArm": _s + "Hand",
                 _s + "UpLeg": _s + "Leg", _s + "Leg": _s + "Foot", _s + "Foot": _s + "ToeBase"})
FINGERS = 0.08          # m: hasta dónde, desde la línea del antebrazo y la mano, se buscan restos de dedos en el cuerpo
STUB_MAX = 600          # ...y de hasta cuántos vértices es una isla de piel para contar como resto
ARMPIT = 0.3            # de acá para abajo (parte del brazo de arriba: 0 hombro, 1 codo) el brazo se separa del costado
# La forma de la axila abierta (reshape_armpits). El círculo del brazo se ajusta con su superficie buena: entre qué
# partes del brazo de arriba (0 hombro, 1 codo), hasta qué ángulo alrededor del hueso (0 afuera, 180 adentro) y desde
# qué parte se toma toda la vuelta (pasada la axila el brazo ya está entero). La cara de adentro se redondea desde
# INNER[0] grados alrededor del centro del brazo (del todo desde INNER[1]). El costado del torso se alisa hasta
# SIDE[0] m del borde del corte (del todo hasta SIDE[1]), con SIDE[2] pasadas.
ARM_FIT = (0.3, 0.95, 80.0, 0.62)
INNER = (90.0, 120.0)
SIDE = (0.03, 0.015, 200)
FAIR = (0.010, 0.022, 80)   # fair_armpits: m desde las tapas y los pliegues hasta donde se alisa del todo, hasta donde nada; pasadas
STRETCH = (0.23, 0.27)    # clean_stretch: la tela que sigue al brazo más que esto pasa a piel (nada, del todo)
# La base del cuello (collar_zone): medio ancho desde el medio del pecho y de qué altura a qué altura, en m; el largo
# de arista desde el que se parte (refine_collar); desde dónde y hasta dónde, hacia su lado, va entrando el peso de cada
# clavícula (collar_weights), y las pasadas de emparejado.
COLLAR = (0.085, 1.15, 1.33)
COLLAR_EDGE = 0.0045
COLLAR_RAMP = (0.02, 0.06)
COLLAR_ROUNDS = 30
FOLD_SHADE = (0.80, 0.70, 0.70)     # shade_fold: el tono de la axila en lo más hondo, por canal, respecto del tono de la axila
FOLD_BAND = 0.25        # ...y hasta cuánto a cada lado de "sigue al brazo la mitad" llega la sombra
FOLD_POSE = 110.0       # fold_normals: grados que se abre el brazo de costado para calcular las normales de la axila
FOLD_HIDE = (0.006, 0.015)  # ...y a qué distancia tiene que haber otra piel enfrente para contar como escondida (del todo, nada), m
SOFT = 0.04             # soft_limit: a cada peso de cada vértice se le resta esto antes de recortar a cuatro huesos
REST_GAP = 0.001            # m de aire entre la cara de adentro del brazo y el costado del torso, en reposo
INNER_TEX = (95.0, 125.0)   # grados alrededor del hueso desde los que se repinta la cara de adentro del brazo (nada, todo)
# Los pesos del hombro (shoulder_weights), en m. La zona: hasta cuánto arriba de la articulación, hasta qué parte del
# brazo de arriba (0 hombro, 1 codo) y a qué distancia de su eje. SH_PLANE: el ancho de la franja de paso desde el
# plano que separa el brazo del torso, hacia el lado del brazo y hacia el del torso, y hasta cuánto debajo del fondo
# de la axila la cara de adentro del brazo y el costado (dos hojas pegadas) siguen unidas por los pesos. Y cuántas
# pasadas de emparejado sobre la malla.
SH_ZONE = (0.06, 0.75, 0.125)
SH_PLANE = (0.03, 0.06, 0.06)
SH_FAR = (0.07, 0.105)  # m del eje del brazo: hasta dónde el torso lo sigue como dice el plano, y desde dónde nada
SH_NEAR = 0.085         # m del eje del brazo: hasta dónde se empareja entre qué huesos del torso se reparte la piel
SH_HALF = 0.02          # m: media franja en la que el hueso de media rotación del hombro pasa de nada (axila) a todo (arriba)
# Huesos de media rotación: uno por articulación (hombro, codo, muñeca), en el mismo lugar que el hueso que gira e hijo
# del mismo padre, que en cada cuadro gira la mitad que él (half_keys). La piel del medio de cada franja de paso va
# pesada a ese hueso: con los pesos repartidos solo entre los dos huesos de la articulación, la piel del medio queda
# en la cuerda entre "sin girar" y "girado" (con el brazo a 150 grados, la axila se hunde y se pliega; la muñeca
# doblada se pellizca). Los nombres terminan en Arm o en Hand a propósito: en todos lados cuentan como brazo.
HALF = {"Arm": "HalfArm", "ForeArm": "HalfForeArm", "Hand": "HalfHand"}
# Codos y muñecas (hinge_weights): el hueso que gira, su padre y el medio ancho de la franja de paso (m)
HINGES = (("ForeArm", "Arm", 0.03), ("Hand", "ForeArm", 0.025))
SH_ROUNDS = 60
SH_CUTS = 2             # cuántas veces se parte en cuatro cada triángulo de la zona del hombro (refine_shoulders)
TIPS = {"Hand": 0.09, "ToeBase": 0.07}    # m: largo de los huesos de la punta (la mano sigue al antebrazo; el pie, adelante)
SPOT = 0.07             # textura: rojo menos verde de acá para arriba, sobre la tela, es piel de un dedo...
TINT = 0.035            # ...y de acá para abajo es tela limpia (entre los dos, la orilla de la mancha)
SPOT_MAX = 6.0          # cm2: hasta este tamaño, una mancha de piel sobre la tela es el resto de un dedo
VOX = 0.0015            # m: lado de los cubitos con que se agrupan los texels de una mancha
ADVANCE = 0.3           # m: si la cadera termina más lejos que esto de donde empezó, la acción avanza
# Hombros y brazos de las animaciones (fix_arms). Meshy deja las clavículas giradas hacia abajo (en "caminar", unos 19
# grados todo el tiempo: la articulación del hombro baja 3 cm respecto de la pose quieta) y compensa abriendo los
# brazos (unos 20 grados del cuerpo al caminar): Tiny parece de hombros caídos y tórax chico (Ezequiel, 16/11/2026:
# "es como que se bajan más los hombros... cuando está quieto el modelo, no se ve tan mal").
# Cuánto sube la articulación del hombro en la pose de reposo (raise_shoulders), en m. Va en 0 (como vino): medidos
# de frente y SIN el pelo, los hombros del modelo ya están a la altura de los de la ficha. Con 0.018 quedan 1,5 cm
# más arriba que en la ficha (se probó el 16/11/2026 y se deshizo).
SHOULDER_UP = 0.0
CLAV = 0.15             # cuánto queda del giro de la clavícula en los cuadros en que baja el hombro (1: como vino)
ARM_REST = 8.0          # grados: los brazos no se cierran más que hasta esta apertura (en reposo cuelgan a 4,8)
CLOSE = {"caminar": 14.0, "espera": 14.0, "correr": 18.0, "caer": 12.0}     # grados que se cierran como mucho, por acción
CLEAR = 1.5             # cm de aire entre el antebrazo o la mano y el cuerpo al cerrar los brazos
# Una ronda armada con dos acciones: nombre, el ciclo y cuántas vueltas da (la última, hasta el cuadro de entrada), la
# acción que va después, cuántos cuadros dura el fundido al entrar y al salir de esta, y en qué cuadro del ciclo
# entra. El salto entra en el cuadro 18 de la carrera (uno antes de que el ciclo vuelva a empezar), con el pie de
# pique todavía apoyado: entrando en el 0, el envión del salto se mezclaba con cuadros de la carrera en los que ese
# pie ya se levantó (quedaba a 6-9 cm del piso mientras la cadera aceleraba hacia arriba). Medido fuera de Blender
# con la piel puesta (scratchpad v10/valla/rev/mio/grid.py): entrando en el 18 el pie queda a 3,4-4,1 cm (al correr,
# apoyado, va de 2,6 a 3,4) y ninguna articulación acelera más que entrando en el 0; en el 17 y el 16 el pie apoya
# mejor pero las piernas pegan un tirón. Con 7 cuadros de salida (eran 6) la pierna que recoge acelera como al correr
SEQ = ("corre_salta", "correr", 3, "valla", 5, 7, 18)


def action_fcurves(act) -> list:
    try:
        return list(act.fcurves)
    except AttributeError:      # (acciones por capas)
        return [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]


def whole_frames(act) -> None:
    """Las claves, a cuadros enteros. Al importar, el tiempo por 30 llega en precisión simple (31,999998) y el
    exportador corta con int(): se perdía la última clave de "caminar" (la que cierra el ciclo) y de "salto"."""
    for fc in action_fcurves(act):
        for kp in fc.keyframe_points:
            d = round(kp.co.x) - kp.co.x
            if d:
                for q in (kp.handle_left, kp.handle_right, kp.co):
                    q.x += d
        fc.update()


# Acciones que quedan clavadas en el lugar: se les saca TODO lo que la cadera avanza o retrocede, cuadro por cuadro, y
# no solo el avance a velocidad pareja. La deslizada arranca con un envión y después frena: sacándole una velocidad
# pareja, Tiny se adelantaba más de un metro y volvía (en la Carrera el mundo pasa a velocidad pareja).
FLAT = ("desliza",)


# Un tramo de una acción que pasa a ser un ciclo: nombre -> (desde, hasta), en segundos. El movimiento de patinar que
# da Meshy a partir de un texto (meshy_anim.py --movimiento, 21/12/2026) dura 5 s, arranca de parada con un empujón
# de costado y hace una ese: se toma una vuelta entera (un empujón con cada pierna) del tramo en que ya va derecho
# (mirado en crudo con el scratchpad patina/ver.py: 120 cuadros a 24 por segundo). Cuál: el scratchpad patina/ciclo.py compara todos los pares de
# cuadros (pose y velocidad de cada articulación respecto de la cadera) y del 89 al 113 es el que mejor cierra de los
# que van derecho (3,9 cm de diferencia media); los de antes (65 a 92) cierran igual de bien pero ahí va cruzada, a
# 49 grados de hacia donde mira. Además el cuerpo viene girado unos 13 grados todo el movimiento: straighten().
CICLO = {"patina": (3.7083, 4.7083)}


def _hips_curves(act):
    rot = {fc.array_index: fc for fc in action_fcurves(act) if fc.data_path == 'pose.bones["Hips"].rotation_quaternion'}
    loc = {fc.array_index: fc for fc in action_fcurves(act) if fc.data_path == 'pose.bones["Hips"].location'}
    return rot, loc


def straighten(arm, act) -> float:
    """Endereza una acción: gira todo el cuerpo alrededor de la vertical para que el rumbo medio de la cadera (hacia
    dónde mira) sea el del reposo. Devuelve los grados que giró. Solo toca las curvas de la cadera, que es la raíz."""
    rot, loc = _hips_curves(act)
    if len(rot) < 4 or len(loc) < 3:
        return 0.0
    base = arm.matrix_world @ arm.data.bones["Hips"].matrix_local       # del hueso en reposo al mundo
    frames = sorted({int(round(kp.co.x)) for kp in rot[0].keyframe_points})

    def basis(f):
        m = Quaternion([rot[i].evaluate(f) for i in range(4)]).normalized().to_matrix().to_4x4()
        m.translation = Vector([loc[i].evaluate(f) for i in range(3)])
        return m

    sx = sy = 0.0
    for f in frames:        # el eje izquierda-derecha del mundo, llevado por el giro de la pose
        x = (base @ basis(f) @ base.inverted()).to_3x3() @ Vector((1.0, 0.0, 0.0))
        a = math.atan2(x.y, x.x)
        sx += math.cos(a)
        sy += math.sin(a)
    mean = math.atan2(sy, sx)
    fix = base.inverted() @ Matrix.Rotation(-mean, 4, "Z") @ base
    new, last = {}, None
    for f in frames:
        b = fix @ basis(f)
        q = b.to_quaternion()
        if last is not None and last.dot(q) < 0.0:
            q.negate()
        last = q
        new[f] = (q, b.to_translation())
    for curves, k in ((rot, 0), (loc, 1)):
        for i, fc in curves.items():
            for kp in fc.keyframe_points:
                v = new[int(round(kp.co.x))][k][i]
                d = v - kp.co.y
                for q in (kp.handle_left, kp.handle_right, kp.co):
                    q.y += d
            fc.update()
    return math.degrees(mean)


def center(arm, act) -> None:
    """La cadera, en promedio, sobre su lugar de reposo (en planta): un tramo recortado arranca donde estaba."""
    rot, loc = _hips_curves(act)
    if len(loc) < 3:
        return
    to_world = arm.matrix_world.to_3x3() @ arm.data.bones["Hips"].matrix_local.to_3x3()
    xs = [kp.co.x for kp in loc[0].keyframe_points]
    mean = sum((to_world @ Vector([loc[i].evaluate(x) for i in range(3)]) for x in xs), Vector()) / len(xs)
    mean.z = 0.0
    off = to_world.inverted() @ mean
    for i in range(3):
        for kp in loc[i].keyframe_points:
            for q in (kp.handle_left, kp.handle_right, kp.co):
                q.y -= off[i]
        loc[i].update()


def crop(act, f0: int, f1: int) -> None:
    """La acción pasa a ser su tramo [f0, f1], empezando en 0, con una clave por cuadro (se lee con evaluate: las
    claves pueden venir a otro ritmo que el de la escena)."""
    for fc in action_fcurves(act):
        vals = [fc.evaluate(f) for f in range(f0, f1 + 1)]
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(vals))
        for i, v in enumerate(vals):
            kp = fc.keyframe_points[i]
            kp.co = (i, v)
            kp.interpolation = "LINEAR"
        fc.update()


def close_cycle(act, blend: int = 7) -> float:
    """Cierra un ciclo: en los últimos `blend` cuadros cada curva se va acercando a su valor del primero, así el
    último cuadro repite al primero. Los giros (cuaterniones) se cierran contra el mismo giro con el signo que les
    queda más cerca. Devuelve lo más que hubo que corregir (en las unidades de las curvas: sirve de control)."""
    by_path = {}
    for fc in action_fcurves(act):
        by_path.setdefault(fc.data_path, []).append(fc)
    worst = 0.0
    for path, fcs in by_path.items():
        n = len(fcs[0].keyframe_points) - 1
        first = [fc.keyframe_points[0].co.y for fc in fcs]
        last = [fc.keyframe_points[n].co.y for fc in fcs]
        sign = -1.0 if path.endswith("rotation_quaternion") and sum(a * b for a, b in zip(first, last)) < 0.0 else 1.0
        for fc, a, b in zip(fcs, first, last):
            gap = b - sign * a
            worst = max(worst, abs(gap))
            for i in range(max(n - blend, 0), n + 1):
                u = (i - (n - blend)) / blend
                fc.keyframe_points[i].co.y -= gap * u * u * (3.0 - 2.0 * u)
            fc.update()
    return worst


# Postura de carrera para una acción. Ezequiel, 21/12/2026, sobre la de patinar que devolvió Meshy: "es como una
# animación de alguien que está paseando en vez de corriendo una carrera en rollers" (avanzaba a 0,91 m/s, con las
# rodillas casi sin doblar y los brazos colgando). Valores de race_pose: `baja` y `atras`, cuánto baja y se corre hacia
# atrás la cadera (en largos de pierna); `pelvis` y `lomo`, grados que se inclinan hacia adelante la cadera y cada
# hueso de la columna (de abajo arriba); `mira`, cuántos de esos grados conserva la cabeza (el resto lo devuelven el
# cuello y la cabeza: mira hacia adelante); `cuelga`, qué parte de la inclinación devuelve el brazo en el hombro (1 =
# cuelga vertical); `vaiven`, por cuánto se multiplica el vaivén del brazo hacia adelante y atrás; `codo`, grados que
# se flexiona el codo con el brazo atrás y con el brazo adelante (bombea: adelante va más doblado); `ancho`, por cuánto
# se separan los pies de la línea del medio; `zancada`, por cuánto se agranda el recorrido de cada pie alrededor de su
# lugar medio (el empujón más largo; lo que se levanta del piso, lo mismo).
# `abre` y `empuje` (21/12/2026, Ezequiel al ver la primera versión: "las piernas no me convencen, se abren mucho para
# los costados"; los pies llegaban a quedar a 61 cm uno del otro): con `abre` = (mínimo, máximo), en largos de pierna,
# cada pie queda de costado entre esas dos distancias de la línea de la cadera (el que apoya, debajo del cuerpo; el
# que empuja, hasta el máximo; los dos pies con el mismo recorrido, aunque el movimiento venga desparejo), y reemplaza
# a `ancho` y a la parte de costado de `zancada`; `empuje` es qué parte de lo que el pie deja de abrirse pasa a ir
# hacia atrás (el empujón sale en diagonal hacia atrás en vez de hacia el costado, y la pierna se sigue estirando).
# `braceo` (22/12/2026, Ezequiel: "Mueve los brazos muy rápido como si estuviera corriendo, debería balancearlos de
# otra manera, buscá referencias en internet"). Medido: con `vaiven` y `codo` los brazos iban con el codo doblado a
# unos 90 grados todo el ciclo y el brazo de arriba bombeando de 0 a 120 grados hacia atrás: el braceo de correr. El de
# una patinadora de velocidad (columnas de Bill Begg y de Helen Havam en inlineplanet.com) es un péndulo largo y
# suelto desde el hombro, brazo y pierna contrarios: atrás el brazo se estira hasta quedar casi paralelo al piso (unos
# 45 grados detrás de la línea de la espalda); al volver la mano roza la cadera, el codo se dobla y la mano sube
# cruzando hasta la altura de la cara, del otro lado de la nariz, con el codo cerca del cuerpo; sin girar los hombros.
# Con `braceo` los brazos ya no salen del movimiento que vino (reemplaza a `cuelga`, `vaiven` y `codo`): se arman
# enteros, en el espacio del mundo y al compás de las piernas (el primer armónico de qué pie va más atrás: cada brazo
# llega atrás cuando llega atrás la pierna contraria), los dos iguales y a medio ciclo uno del otro. Sus valores, en
# grados: `atras` y `adelante`, hasta dónde va el brazo de arriba (0 = colgando derecho); `codo`, la flexión del codo
# atrás y adelante, que empieza a doblarse recién a `dobla` del recorrido (0 atrás, 1 adelante); `gira`, cuánto gira
# el brazo hacia adentro al llegar adelante (lleva la mano a la línea del medio); `abre`, cuánto se separa del cuerpo
# atrás, al pasar junto a la cadera (a mitad del recorrido: abierto, la mano pasa por afuera de una pollera) y
# adelante (el codo cerca del cuerpo). La muñeca va derecha. Como el juego se ve de atrás y de arriba, el brazo de atrás
# va bien abierto: estirado derecho hacia la cámara casi no se vería.
POSTURA = {"patina": {"baja": 0.14, "atras": 0.05, "pelvis": 8.0, "lomo": (6.0, 7.0, 7.0), "mira": 10.0,
                      "cuelga": 0.8, "vaiven": 2.4, "codo": (18.0, 70.0), "ancho": 1.05, "zancada": 1.35,
                      "abre": (0.07, 0.34), "empuje": 0.35,
                      "braceo": {"atras": 85.0, "adelante": 58.0, "codo": (12.0, 80.0), "dobla": 0.45,
                                 "gira": 40.0, "abre": (24.0, 18.0, -2.0)}}}


def race_pose(sc, arm, act, cfg) -> dict:
    """Le da postura de carrera a una acción (ver POSTURA), cuadro por cuadro y en el espacio del mundo: la cadera baja
    y se inclina, la columna se echa hacia adelante, la cabeza sigue mirando al frente, los brazos bracean (con
    `braceo`, armados enteros como los de una patinadora; sin él, cuelgan y bombean con el codo flexionado), y las piernas se vuelven a calcular (dos huesos, por el teorema del coseno, con la
    rodilla hacia donde apuntaba) para que cada pie quede donde estaba, con su misma orientación: el patín pisa
    igual y la rodilla se dobla más. Si la acción era un ciclo cerrado, lo sigue siendo (cada cuadro sale solo de su
    pose). Devuelve cuánto se dobla la rodilla más cerrada, antes y después (grados), y la inclinación total."""
    names = sorted((b.name for b in arm.data.bones), key=lambda n: len(arm.data.bones[n].parent_recursive))
    rest = {n: arm.data.bones[n].matrix_local.copy() for n in names}
    parent = {n: (arm.data.bones[n].parent.name if arm.data.bones[n].parent else None) for n in names}
    mw = arm.matrix_world.copy()
    mwi = mw.inverted()
    keys = key_times(act)
    frames = list(range(int(round(min(keys))), int(round(max(keys))) + 1))
    was = (arm.animation_data.action, getattr(arm.animation_data, "action_slot", None), sc.frame_current)
    arm.animation_data.action = act
    if hasattr(arm.animation_data, "action_slot") and arm.animation_data.action_slot is None and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    cur = {}
    for f in frames:
        sc.frame_set(f)
        for n in names:
            cur[f, n] = mw @ arm.pose.bones[n].matrix
    lado = Vector((1.0, 0.0, 0.0))       # el eje de costado, en el mundo (mira hacia -y)
    frente = Vector((0.0, -1.0, 0.0))

    def pos(m):
        return m.to_translation()

    def about(p, grados):               # gira alrededor del eje de costado que pasa por p: positivo = hacia adelante
        return Matrix.Translation(p) @ Matrix.Rotation(math.radians(grados), 4, lado) @ Matrix.Translation(-p)

    def swing(f, s):                    # cuánto va hacia adelante el brazo (grados; 0 = colgando)
        d = pos(cur[f, s + "ForeArm"]) - pos(cur[f, s + "Arm"])
        return math.degrees(math.atan2(-d.y, -d.z))

    def knee(h, k, a):                  # ángulo de la rodilla (180 = pierna estirada)
        return math.degrees((h - k).angle(a - k))

    leg = ((pos(mw @ rest["LeftLeg"]) - pos(mw @ rest["LeftUpLeg"])).length
           + (pos(mw @ rest["LeftFoot"]) - pos(mw @ rest["LeftLeg"])).length)
    ciclo = frames[:-1] if len(frames) > 1 else frames
    medio = {s: sum(swing(f, s) for f in ciclo) / len(ciclo) for s in ("Left", "Right")}
    pie_medio = {s: sum((pos(cur[f, s + "Foot"]) for f in ciclo), Vector()) / len(ciclo) for s in ("Left", "Right")}
    pie_piso = {s: min(pos(cur[f, s + "Foot"]).z for f in ciclo) for s in ("Left", "Right")}
    zancada = cfg.get("zancada", 1.0)
    abre, lat = cfg.get("abre"), {}
    if abre:        # de cada pie: hacia qué lado queda y entre qué distancias de la cadera se mueve, de costado
        for s in ("Left", "Right"):
            ds = [pos(cur[f, s + "Foot"]).x - pos(cur[f, "Hips"]).x for f in ciclo]
            sg = 1.0 if sum(ds) >= 0.0 else -1.0
            lat[s] = (sg, min(sg * d for d in ds), max(sg * d for d in ds))
    sep = [0.0, 0.0]                    # lo más que se separan los pies, antes y después
    brc, brazo, compas = cfg.get("braceo"), {}, 0.0
    if brc:         # el braceo armado entero (ver POSTURA): cada brazo colgando derecho, y el compás de las piernas
        abajo = Vector((0.0, 0.0, -1.0))
        n_ciclo = len(ciclo)
        atras_izq = [pos(cur[f, "LeftFoot"]).y - pos(cur[f, "RightFoot"]).y for f in ciclo]     # (+y es hacia atrás)
        compas = math.atan2(-sum(g * math.sin(2.0 * math.pi * i / n_ciclo) for i, g in enumerate(atras_izq)),
                            sum(g * math.cos(2.0 * math.pi * i / n_ciclo) for i, g in enumerate(atras_izq)))
        neutro = {}
        for s in ("Left", "Right"):
            sh, el, wr = (pos(mw @ rest[s + b]) for b in ("Arm", "ForeArm", "Hand"))
            neutro[s] = ((el - sh).normalized().rotation_difference(abajo).to_matrix(),
                         (wr - el).normalized().rotation_difference(abajo).to_matrix(),
                         el - sh, 1.0 if sh.x >= 0.0 else -1.0)

        def giro(eje, grados, prueba, quiero):      # gira alrededor de `eje` hacia donde lleva `prueba` a `quiero`
            if (Matrix.Rotation(math.radians(1.0), 3, eje) @ prueba).dot(quiero) < 0.0:
                grados = -grados
            return Matrix.Rotation(math.radians(grados), 3, eje)

        def suave(v):
            v = min(max(v, 0.0), 1.0)
            return v * v * (3.0 - 2.0 * v)

        def bracea(s, i, hombro):       # el brazo de arriba y el antebrazo en el cuadro i del ciclo (en el mundo)
            r0, r1, d0, sg = neutro[s]
            c = math.cos(2.0 * math.pi * i / n_ciclo + compas)      # 1 = el pie izquierdo atrás del todo
            u = 0.5 + 0.5 * (c if s == "Left" else -c)              # 0 = el brazo atrás del todo, 1 = adelante
            th = -brc["atras"] + (brc["adelante"] + brc["atras"]) * u
            fl = brc["codo"][0] + (brc["codo"][1] - brc["codo"][0]) * suave((u - brc["dobla"]) / (1.0 - brc["dobla"]))
            ab = brc["abre"]
            ab = ab[0] + (ab[1] - ab[0]) * u / 0.5 if u < 0.5 else ab[1] + (ab[2] - ab[1]) * suave((u - 0.5) / 0.5)
            r = (giro(lado, th, abajo, frente) @ giro(Vector((0.0, 1.0, 0.0)), ab, abajo, lado * sg)
                 @ giro(Vector((0.0, 0.0, 1.0)), brc["gira"] * suave((u - 0.5) / 0.5), frente, lado * -sg))
            arriba = r @ r0
            abajo_ = r @ giro(lado, fl, abajo, frente) @ r1
            return (Matrix.Translation(hombro) @ (arriba @ (mw @ rest[s + "Arm"]).to_3x3()).to_4x4(),
                    Matrix.Translation(hombro + arriba @ d0) @ (abajo_ @ (mw @ rest[s + "ForeArm"]).to_3x3()).to_4x4())

    lomo = dict(zip(("Spine02", "Spine01", "Spine"), cfg["lomo"]))
    total = cfg["pelvis"] + sum(cfg["lomo"])
    vuelve = total - cfg["mira"]        # lo que devuelven el cuello y la cabeza
    tocados = {"Hips", "Spine02", "Spine01", "Spine", "neck", "Head"}
    for s in ("Left", "Right"):
        tocados |= {s + "Arm", s + "ForeArm", s + "UpLeg", s + "Leg", s + "Foot"}
        if brc:
            tocados.add(s + "Hand")
    last, antes, ahora = {}, 180.0, 180.0
    for f in frames:
        new = {}
        ph = pos(cur[f, "Hips"])
        pies = {}
        for n in names:
            p = parent[n]
            if p is None:
                m = cur[f, n].copy()
                if n == "Hips":
                    m = (Matrix.Translation(Vector((0.0, cfg["atras"] * leg, -cfg["baja"] * leg)))
                         @ about(ph, cfg["pelvis"]) @ m)
                new[n] = m
                continue
            m = new[p] @ cur[f, p].inverted() @ cur[f, n]       # lo que hereda de su padre
            if n in lomo:
                m = about(pos(m), lomo[n]) @ m
            elif n == "neck":
                m = about(pos(m), -0.35 * vuelve) @ m
            elif n == "Head":
                m = about(pos(m), -0.65 * vuelve) @ m
            elif brc and n in ("LeftArm", "RightArm"):
                m, brazo[n[:-3]] = bracea(n[:-3], f - frames[0], pos(m))
            elif brc and n in ("LeftForeArm", "RightForeArm"):
                m = brazo[n[:-7]]
            elif brc and n in ("LeftHand", "RightHand"):
                m = new[p] @ rest[p].inverted() @ rest[n]       # la muñeca, derecha
            elif n in ("LeftArm", "RightArm"):
                s = n[:-3]
                m = about(pos(m), -cfg["cuelga"] * total - (cfg["vaiven"] - 1.0) * (swing(f, s) - medio[s])) @ m
            elif n in ("LeftForeArm", "RightForeArm"):
                s = n[:-7]              # (cuánto va adelante el brazo, ya agrandado: de -25 a 35 grados, de 0 a 1)
                va = min(max((cfg["vaiven"] * (swing(f, s) - medio[s]) + 25.0) / 60.0, 0.0), 1.0)
                va = va * va * (3.0 - 2.0 * va)
                m = about(pos(m), -(cfg["codo"][0] + (cfg["codo"][1] - cfg["codo"][0]) * va)) @ m
            new[n] = m
        for s in ("Left", "Right"):
            up, lo, ft = s + "UpLeg", s + "Leg", s + "Foot"
            h0, k0, a0 = pos(cur[f, up]), pos(cur[f, lo]), pos(cur[f, ft])
            h = pos(new[up])
            a = a0.copy()
            a.x = pie_medio[s].x + (a0.x - pie_medio[s].x) * zancada
            a.y = pie_medio[s].y + (a0.y - pie_medio[s].y) * zancada
            a.z = pie_piso[s] + (a0.z - pie_piso[s]) * zancada
            a.x = ph.x + (a.x - ph.x) * cfg["ancho"]
            if abre:
                sg, d0, d1 = lat[s]
                d = sg * (a0.x - ph.x)
                nd = (abre[0] + (abre[1] - abre[0]) * (d - d0) / max(d1 - d0, 1e-6)) * leg
                a.x = ph.x + sg * nd
                a.y += cfg.get("empuje", 0.0) * (d - nd)        # (+y es hacia atrás)
            l1, l2 = (k0 - h0).length, (a0 - k0).length
            v = a - h
            dist = min(v.length, (l1 + l2) * 0.999)
            u = v.normalized()
            a = h + u * dist              # (si no llega, el pie queda en la línea, lo más lejos que da la pierna)
            polo = (k0 - h0) - (k0 - h0).project(a0 - h0) + frente * (0.35 * l1)
            polo = (polo - polo.project(u)).normalized()
            along = (l1 * l1 - l2 * l2 + dist * dist) / (2.0 * dist)
            k = h + u * along + polo * math.sqrt(max(l1 * l1 - along * along, 0.0))
            r1 = (k0 - h0).normalized().rotation_difference((k - h).normalized()).to_matrix().to_4x4()
            r2 = (a0 - k0).normalized().rotation_difference((a - k).normalized()).to_matrix().to_4x4()
            new[up] = Matrix.Translation(h) @ r1 @ cur[f, up].to_3x3().to_4x4()
            new[lo] = Matrix.Translation(k) @ r2 @ cur[f, lo].to_3x3().to_4x4()
            pie = cur[f, ft].copy()
            pie.translation = a
            new[ft] = pie
            pies[s] = (a0.x, a.x)
            for n in names:             # lo que cuelga del pie (la punta) lo sigue
                if parent[n] == ft:
                    new[n] = new[ft] @ cur[f, ft].inverted() @ cur[f, n]
            antes = min(antes, knee(h0, k0, a0))
            ahora = min(ahora, knee(h, k, a))
        sep = [max(sep[i], abs(pies["Left"][i] - pies["Right"][i])) for i in (0, 1)]
        want = {n: mwi @ new[n] for n in names}
        for n in names:
            if n not in tocados:
                continue
            p = parent[n]
            if p is not None:
                basis = (rest[p].inverted() @ rest[n]).inverted() @ (want[p].inverted() @ want[n])
            else:
                basis = rest[n].inverted() @ want[n]
            q = basis.to_quaternion()
            if n in last and last[n].dot(q) < 0.0:
                q.negate()
            last[n] = q
            pb = arm.pose.bones[n]
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if p is None:
                pb.location = basis.to_translation()
                pb.keyframe_insert("location", frame=f)
    arm.animation_data.action = was[0]
    if was[1] is not None:
        arm.animation_data.action_slot = was[1]
    sc.frame_set(was[2])
    return {"rodilla_antes": round(antes, 1), "rodilla_ahora": round(ahora, 1), "inclinacion": round(total, 1),
            "pies_antes_cm": round(sep[0] * 100.0, 1), "pies_ahora_cm": round(sep[1] * 100.0, 1),
            "braceo": bool(brc), "compas": round(math.degrees(compas))}


def in_place(arm, act, fps: float, flat: bool = False):
    """Si la acción avanza (la cadera termina lejos de donde empezó), le saca ese avance a velocidad pareja: queda
    en el lugar, como "correr", y conserva lo que la cadera sube, se ladea y se adelanta o se atrasa respecto de esa
    velocidad (en el aire Tiny va un poco más lento que al pisar). Devuelve (los m/s que avanzaba, hacia dónde: un
    vector de largo 1 en el espacio del esqueleto), o None si no avanzaba. Solo mira dónde empieza y dónde termina:
    una acción que va y vuelve no cuenta como que avanza."""
    hips = arm.data.bones["Hips"]
    loc = {fc.array_index: fc for fc in action_fcurves(act) if fc.data_path == 'pose.bones["Hips"].location'}
    if len(loc) < 3:
        if loc:
            print(f"OJO, {act.name}: la cadera tiene {len(loc)} curvas de posición de 3; no se mira si avanza")
        return None
    to_arm = hips.matrix_local.to_3x3()         # de la posición del hueso (su espacio de reposo) al del esqueleto
    to_world = arm.matrix_world.to_3x3() @ to_arm
    xs = [kp.co.x for kp in loc[0].keyframe_points]
    k0, k1 = min(xs), max(xs)
    travel = to_world @ Vector([loc[i].evaluate(k1) - loc[i].evaluate(k0) for i in range(3)])
    travel.z = 0.0          # (lo que sube o baja no es avance)
    if travel.length < ADVANCE or k1 <= k0:
        return None
    if hips.parent is not None:
        raise SystemExit(f"in_place: {act.name} avanza, pero Hips no es el hueso raíz (esta cuenta no sirve)")
    ramp = to_world.inverted() @ travel
    if flat:        # clavada: en cada clave, fuera lo que la cadera se corrió a lo largo del avance desde el comienzo
        along = ramp.normalized()
        start = Vector([loc[i].evaluate(k0) for i in range(3)])
        gone = {x: (Vector([loc[i].evaluate(x) for i in range(3)]) - start).dot(along) for x in xs}
        for i in range(3):
            for kp in loc[i].keyframe_points:
                d = gone.get(kp.co.x, 0.0) * along[i]
                for q in (kp.handle_left, kp.handle_right, kp.co):
                    q.y -= d
            loc[i].update()
        return travel.length / ((k1 - k0) / fps), tuple(round(q, 4) for q in (to_arm @ ramp).normalized())
    for i in range(3):
        for kp in loc[i].keyframe_points:
            for q in (kp.handle_left, kp.handle_right, kp.co):
                q.y -= ramp[i] * (q.x - k0) / (k1 - k0)
        loc[i].update()
    return travel.length / ((k1 - k0) / fps), tuple(round(q, 4) for q in (to_arm @ ramp).normalized())


def retarget(sc, arm, src, act) -> float:
    """Una acción pedida con OTRO esqueleto de Meshy pasa al de siempre. El esqueleto vence a los 3 días y, pedido de
    nuevo para el mismo modelo, no sale igual: el 02/12/2026 las articulaciones vinieron corridas hasta 8 mm y los
    ejes de algunos huesos girados (el pie derecho, 12 grados). Las claves de una acción son giros respecto del reposo
    de SU esqueleto: copiadas tal cual a otro, cada giro se haría alrededor de un eje un poco torcido. Acá, cuadro
    por cuadro, se mira cuánto movió la acción cada hueso en el espacio del esqueleto (su pose por la inversa de su
    reposo), se le pide ese mismo movimiento al hueso de `arm` y se vuelven a escribir las claves (el giro de cada
    hueso y, en la raíz, la posición). Los largos de los huesos son los de `arm`. Devuelve cuántos grados diferían
    los reposos como mucho, o 0 si los esqueletos son el mismo (entonces no toca nada)."""
    names = sorted((b.name for b in arm.data.bones if b.name in src.data.bones),
                   key=lambda n: len(arm.data.bones[n].parent_recursive))       # padres antes que hijos
    rest_a = {n: arm.data.bones[n].matrix_local.copy() for n in names}
    rest_s = {n: src.data.bones[n].matrix_local.copy() for n in names}
    size = max((rest_a[n].to_translation() - rest_a[names[0]].to_translation()).length for n in names) or 1.0
    turn = max(rest_a[n].to_quaternion().rotation_difference(rest_s[n].to_quaternion()).angle for n in names)
    shift = max((rest_a[n].to_translation() - rest_s[n].to_translation()).length for n in names) / size
    if turn < 1e-4 and shift < 1e-5:
        return 0.0
    keys = key_times(act)
    frames = range(int(round(min(keys))), int(round(max(keys))) + 1)
    was = (arm.animation_data.action, getattr(arm.animation_data, "action_slot", None), sc.frame_current)
    want = {}
    for f in frames:
        sc.frame_set(f)
        for n in names:
            want[f, n] = src.pose.bones[n].matrix @ rest_s[n].inverted() @ rest_a[n]
    arm.animation_data.action = act
    if hasattr(arm.animation_data, "action_slot") and arm.animation_data.action_slot is None and len(act.slots):
        arm.animation_data.action_slot = act.slots[0]
    last = {}
    for f in frames:
        for n in names:
            parent = arm.data.bones[n].parent
            if parent is not None and parent.name in rest_a:
                basis = (rest_a[parent.name].inverted() @ rest_a[n]).inverted() @ (want[f, parent.name].inverted() @ want[f, n])
            else:
                basis = rest_a[n].inverted() @ want[f, n]
            q = basis.to_quaternion()
            if n in last and last[n].dot(q) < 0.0:      # (q y -q son el mismo giro: sin saltos de signo entre claves)
                q.negate()
            last[n] = q
            pb = arm.pose.bones[n]
            pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if parent is None:
                pb.location = basis.to_translation()
                pb.keyframe_insert("location", frame=f)
    arm.animation_data.action = was[0]
    if was[1] is not None:
        arm.animation_data.action_slot = was[1]
    sc.frame_set(was[2])
    return math.degrees(turn)


def key_times(act) -> list:
    return sorted({round(kp.co.x, 4) for fc in action_fcurves(act) for kp in fc.keyframe_points})


def sequence(acts, name, loop, turns, shot, fade_in, fade_out, enter=0):
    """Una acción en ronda con `turns` vueltas de `loop` (un ciclo cuyo último cuadro repite el primero; la última
    vuelta llega hasta su cuadro `enter`) y una pasada de `shot`, fundidas como las funde un juego: al entrar, los
    primeros cuadros de `shot` se mezclan con el ciclo, que sigue de largo; al salir, los últimos se mezclan con el
    final del ciclo, que llega a su primer cuadro justo cuando `shot` termina. Así se ve (y se le simula el pelo) como en la Carrera: correr, saltar y seguir corriendo.
    Devuelve la acción nueva, o None si falta alguna de las dos."""
    by = {a.name: a for a in acts}
    if loop not in by or shot not in by:
        return None
    A, B = by[loop], by[shot]
    ca = {(fc.data_path, fc.array_index): fc for fc in action_fcurves(A)}
    cb = {(fc.data_path, fc.array_index): fc for fc in action_fcurves(B)}
    if set(cb) - set(ca):
        raise SystemExit(f"sequence: {shot} anima canales que {loop} no tiene: {sorted(set(cb) - set(ca))[:6]}")
    ta, tb = key_times(A), key_times(B)
    P = len(ta) - 1
    step = (ta[-1] - ta[0]) / P
    # la segunda acción se muestrea con el paso entre claves del ciclo (hoy las dos van a 30 por segundo)
    span = (tb[-1] - tb[0]) / step
    if abs(span - round(span)) > 0.01:
        print(f"OJO, sequence: {shot} dura {span:.2f} cuadros de {loop}; se toma hasta el cuadro {int(round(span))}")
    nb = int(round(span)) + 1
    tb = [tb[0] + step * i for i in range(nb)]
    if fade_in + fade_out >= nb:
        raise SystemExit(f"sequence: {shot} es más corta que los dos fundidos")
    rest = lambda path, i: 1.0 if path.endswith("scale") or (path.endswith("rotation_quaternion") and i == 0) else 0.0
    va = {k: np.array([fc.evaluate(t) for t in ta]) for k, fc in ca.items()}
    vb = {k: np.array([cb[k].evaluate(t) for t in tb]) if k in cb else np.full(nb, rest(*k)) for k in ca}
    if max(abs(v[0] - v[-1]) for v in va.values()) > 1e-3:
        raise SystemExit(f"sequence: {loop} no es un ciclo (su último cuadro no repite el primero)")
    smooth = lambda t: t * t * (3 - 2 * t)
    run = turns * P - (P - enter) % P       # cuadros de carrera antes de que entre la otra
    n = run + nb - 1
    src = []        # por cuadro: (cuadro del ciclo, cuadro de la otra, cuánto pesa la otra)
    for j in range(n + 1):
        v = j - run
        if v < 0:
            src.append((j % P, 0, 0.0))
        elif v < fade_in:
            src.append((j % P, v, smooth(v / fade_in)))
        elif v > nb - 1 - fade_out:
            src.append(((v - (nb - 1)) % P, v, 1.0 - smooth((v - (nb - 1 - fade_out)) / fade_out)))
        else:
            src.append((0, v, 1.0))
    out = {}
    for path in sorted({q for q, _i in ca}):
        idx = sorted(i for q, i in ca if q == path)
        a = np.array([va[(path, i)] for i in idx]).T      # (cuadros, componentes)
        b = np.array([vb[(path, i)] for i in idx]).T
        quat = path.endswith("rotation_quaternion") and len(idx) == 4
        rows, prev = [], None
        for ia, ib, w in src:
            if quat:
                qa, qb = Quaternion(a[ia]).normalized(), Quaternion(b[ib]).normalized()
                if qa.dot(qb) < 0:      # (por el camino corto)
                    qb.negate()
                q = qa.slerp(qb, w)
                if prev is not None and q.dot(prev) < 0:
                    q.negate()
                prev = q.copy()
                rows.append(np.array(q))
            else:
                rows.append(a[ia] * (1 - w) + b[ib] * w)
        for c, i in enumerate(idx):
            out[(path, i)] = np.array(rows)[:, c]
    C = A.copy()
    C.name = name
    C.use_fake_user = True
    x = ta[0] + step * np.arange(n + 1)
    for fc in action_fcurves(C):
        pts = fc.keyframe_points
        while len(pts):
            pts.remove(pts[-1], fast=True)
        pts.add(n + 1)
        co = np.empty(2 * (n + 1))
        co[0::2], co[1::2] = x, out[(fc.data_path, fc.array_index)]
        pts.foreach_set("co", co)
        for kp in pts:
            kp.interpolation = "LINEAR"
        fc.update()
    return C


def dominant(body) -> dict:
    """Hueso que más pesa en cada vértice -> cuántos vértices."""
    names = [g.name for g in body.vertex_groups]
    top = {}
    for v in body.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda e: e.weight)
            top[names[g.group]] = top.get(names[g.group], 0) + 1
    return dict(sorted(top.items(), key=lambda kv: -kv[1]))


def heads(arm) -> dict:
    """Cabeza de cada hueso en el mundo (m)."""
    A = np.array(arm.matrix_world)
    return {b.name: np.array(b.head_local) @ A[:3, :3].T + A[:3, 3] for b in arm.data.bones}


def tip(arm, name: str):
    """Dónde termina de verdad el hueso `name` (m): la cabeza del que sigue o, en las puntas, unos cm más allá."""
    h = heads(arm)
    if name in ENDS:
        return h[ENDS[name]]
    for end, length in TIPS.items():
        if name.endswith(end):
            if end == "Hand":       # sigue la dirección del antebrazo
                d = h[name] - h[name.replace("Hand", "ForeArm")]
            else:                   # el pie apunta adelante (-Y)
                d = np.array((0.0, -1.0, 0.0))
            return h[name] + d / max(float(np.linalg.norm(d)), 1e-9) * length
    return h[name] + np.array((0.0, 0.0, 0.03))


def real_bones(arm):
    """Una copia del esqueleto con cada hueso de su largo real (tip), para calcular los pesos."""
    tips = {b.name: tip(arm, b.name) for b in arm.data.bones}
    tmp = arm.copy()
    tmp.data = arm.data.copy()
    tmp.animation_data_clear()
    bpy.context.scene.collection.objects.link(tmp)
    inv = np.linalg.inv(np.array(arm.matrix_world))
    bpy.ops.object.select_all(action="DESELECT")
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in tmp.data.edit_bones:
        eb.use_connect = False
    for eb in tmp.data.edit_bones:
        t = tips[eb.name]
        eb.tail = tuple(float(v) for v in (np.append(t, 1.0) @ inv.T)[:3])
    bpy.ops.object.mode_set(mode="OBJECT")
    return tmp


def own_surface(body, arm) -> int:
    """Quita de cada vértice los pesos de los miembros (LIMBS) cuya superficie no es: la que mira hacia el hueso del
    miembro en vez de hacia afuera es de otra parte del cuerpo que lo tiene enfrente (el short frente a la mano, un
    muslo frente al otro, el costado del torso frente al brazo). Devuelve cuántos vértices cambiaron."""
    me = body.data
    W = np.array(body.matrix_world)
    hd = heads(arm)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    nr = np.array([v.normal for v in me.vertices]) @ W[:3, :3].T
    nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12)
    names = [g.name for g in body.vertex_groups]
    index = {n: i for i, n in enumerate(names)}
    wt = np.zeros((len(me.vertices), len(names)), np.float32)
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    before = wt.copy()
    for limb in LIMBS:
        # la línea quebrada del miembro: las cabezas de sus huesos y la punta del último
        pts = [hd[n] for n in limb] + [tip(arm, limb[-1])]
        best = np.full(len(co), np.inf)
        away = np.zeros((len(co), 3))
        for a, b in zip(pts, pts[1:]):
            ab = b - a
            t = np.clip(((co - a) @ ab) / max(float(ab @ ab), 1e-12), 0.0, 1.0)
            r = co - (a + t[:, None] * ab)
            d = np.linalg.norm(r, axis=1)
            closer = d < best
            best[closer] = d[closer]
            away[closer] = r[closer]
        facing = (nr * away).sum(1) / np.maximum(best, 1e-9)
        other = facing < FACING
        for n in limb:
            if n in index:
                wt[other, index[n]] = 0.0
    total = wt.sum(1)
    lost = total < 1e-4
    if lost.any():      # (se quedó sin nada: los pesos del vecino más cercano que sí tiene)
        kd = kdtree.KDTree(int((~lost).sum()))
        for i in np.nonzero(~lost)[0]:
            kd.insert(co[i], int(i))
        kd.balance()
        for i in np.nonzero(lost)[0]:
            wt[i] = wt[kd.find(co[i])[1]]
        total = wt.sum(1)
    wt /= total[:, None]
    changed = np.nonzero(np.abs(wt - before).max(1) > 1e-3)[0]
    for i in changed:
        for g in range(len(names)):
            if wt[i, g] > 1e-4:
                body.vertex_groups[g].add([int(i)], float(wt[i, g]), "REPLACE")
            elif before[i, g] > 0:
                body.vertex_groups[g].remove([int(i)])
    return len(changed)


def boundary_loops(edges) -> list:
    """Los bordes abiertos `edges`, ordenados en vueltas cerradas de vértices."""
    link = {}
    for e in edges:
        a, b = e.verts
        link.setdefault(a, []).append((b, e))
        link.setdefault(b, []).append((a, e))
    used, loops = set(), []
    for e in edges:
        if e in used:
            continue
        first, v = e.verts
        used.add(e)
        loop = [first]
        while v is not first and len(loop) <= len(edges):
            loop.append(v)
            nxt = next(((w, f) for w, f in link[v] if f not in used), None)
            if nxt is None:
                break
            used.add(nxt[1])
            v = nxt[0]
        if v is first and len(loop) >= 3:
            loops.append(loop)
    return loops


def keep_index(bm):
    """Guarda en una capa el índice que cada vértice tiene ahora (el de la malla y el de los arrays de numpy): al
    borrar vértices, o con algunas operaciones de bmesh, v.index se renumera y deja de servir para buscar ahí."""
    layer = bm.verts.layers.int.get("orig") or bm.verts.layers.int.new("orig")
    for v in bm.verts:
        v[layer] = v.index
    return layer


def drop_wires(bm, edges) -> None:
    """Borra las aristas que quedaron sin ninguna cara después de borrar caras (si no, siguen uniendo los dos lados
    de un corte: el suavizado de pesos pasaba por ellas)."""
    wires = [e for e in edges if e.is_valid and e.is_wire]
    if wires:
        bmesh.ops.delete(bm, geom=wires, context="EDGES")


def fill_split(bm, edges, label, orig, col=None, join=False) -> int:
    """Tapa los agujeros que forman los bordes abiertos `edges`. Cada vuelta se parte en tramos seguidos de vértices
    con la misma etiqueta (label[v.index]: a qué parte del cuerpo pertenece) y cada tramo se tapa por separado: así
    una tapa nunca vuelve a unir dos partes que se acaban de separar. Con join, si la vuelta tiene justo dos tramos,
    una tira más los une por los extremos (la axila, que sigue siendo una sola piel). Cada tapa lleva un solo color:
    el UV de uno de sus vértices en una cara vecina de las de antes (con col, el del vértice de color más parecido
    a la mediana de los de la tapa: con uno cualquiera, una sombra del borde o un mechón apoyado en el hombro dejaban
    la tapa gris o de color pelo) y queda orientada como su vecina. `orig`: la capa de keep_index. Devuelve cuántas
    tapas hizo."""
    uv = bm.loops.layers.uv.active
    fresh = []

    def cap(verts):
        if len(set(verts)) < 3:
            return
        try:
            f = bm.faces.new(verts)
        except ValueError:
            return
        f.smooth = True
        mid = np.median([col[v[orig]] for v in verts], axis=0) if col is not None else None
        one, far = None, 1e9
        for lp in f.loops:
            for other in lp.vert.link_loops:
                if other.face is not f and other.face not in fresh:
                    d = float(np.abs(col[lp.vert[orig]] - mid).sum()) if col is not None else 0.0
                    if d < far:
                        one, far = other[uv].uv.copy(), d
                    break
        if one is not None:
            for lp in f.loops:
                lp[uv].uv = one
        for lp in f.loops:      # el borde compartido con una cara de las de antes tiene que ir en sentido opuesto
            for other in lp.edge.link_loops:
                if other.face is not f and other.face not in fresh:
                    if other.vert is lp.vert:
                        f.normal_flip()
                    fresh.append(f)
                    return
        fresh.append(f)

    # (los bordes llegan de un conjunto, cuyo orden cambia de una corrida a otra: donde un vértice tiene más de dos
    # bordes abiertos, las vueltas salían distintas y con ellas las tapas; ordenados, sale siempre lo mismo)
    edges = sorted(edges, key=lambda e: tuple(sorted(v[orig] for v in e.verts)))
    loops = boundary_loops(edges)
    if os.environ.get("MP_DIAG"):
        print("   vueltas de borde:", len(loops), "de", len(edges), "aristas; largos", sorted((len(q) for q in loops), reverse=True)[:12],
              "; aristas en vueltas", sum(len(q) for q in loops))
    for loop in loops:
        lab = [label[v[orig]] for v in loop]
        if len(set(lab)) == 1:
            cap(loop)
            continue
        k = next(i for i in range(len(loop)) if lab[i] != lab[i - 1])
        loop, lab = loop[k:] + loop[:k], lab[k:] + lab[:k]
        runs = [[loop[0]]]
        for v, la, prev in zip(loop[1:], lab[1:], lab):
            if la == prev:
                runs[-1].append(v)
            else:
                runs.append([v])
        for run in runs:
            cap(run)
        if join and len(runs) == 2:
            cap([runs[0][-1], runs[1][0], runs[1][-1], runs[0][0]])
    done = [f for f in fresh if f.is_valid]
    if done:
        bmesh.ops.triangulate(bm, faces=done)
    return len(done)


def fill_patch(bm, run, orig, scale, uv_at, grid=0.006) -> tuple:
    """Tapa con una malla de triángulos chicos el hueco que deja abierto una fila de vértices del borde (`run`, en
    orden: su cuerda cierra el contorno). Los puntos de adentro van cada `grid` m sobre el plano que mejor ajusta la
    fila, y se triangula todo junto (Delaunay con el contorno como restricción). Con un solo polígono por tapa (como
    hace fill_split) quedaban triángulos larguísimos de un solo color: al abrir el brazo se veían como una cara
    plana con rayas. Los puntos de adentro siguen el alabeo del borde (cada uno, a la altura media de sus vecinos).
    `uv_at(punto)` da el UV (un solo color limpio) de cada triángulo según dónde cae su centro. `scale`: m por unidad
    de la malla. Devuelve las caras nuevas y los vértices nuevos (llevan orig = -1 y no tienen pesos: se los da
    spread_weights; la forma final de las tapas de la axila la da reshape_armpits)."""
    from mathutils import Vector as V2
    from mathutils.geometry import delaunay_2d_cdt
    uv = bm.loops.layers.uv.active
    P = np.array([v.co for v in run], float)
    c = P.mean(0)
    _u, _s, vt = np.linalg.svd(P - c)
    e1, e2 = vt[0], vt[1]
    Q = np.stack([(P - c) @ e1, (P - c) @ e2], 1)
    if float((Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]).sum()) < 0:      # el contorno, antihorario
        e2 = -e2
        Q[:, 1] = -Q[:, 1]
    n3 = np.cross(e1, e2)
    high = (P - c) @ n3
    h = grid / scale
    nb = len(Q)
    A, B = Q, np.roll(Q, -1, axis=0)

    def inside(pt):
        x, y = pt
        cross = ((A[:, 1] > y) != (B[:, 1] > y)) & (x < (B[:, 0] - A[:, 0]) * (y - A[:, 1]) / (B[:, 1] - A[:, 1] + 1e-30) + A[:, 0])
        if int(cross.sum()) % 2 == 0:
            return False
        ab = B - A
        tt = np.clip(((pt - A) * ab).sum(1) / np.maximum((ab * ab).sum(1), 1e-30), 0, 1)
        return float(np.linalg.norm(pt - (A + tt[:, None] * ab), axis=1).min()) > 0.6 * h

    lo, hi = Q.min(0), Q.max(0)
    inner = [np.array([x + (0.5 * h if j % 2 else 0.0), y]) for j, y in enumerate(np.arange(lo[1] + h / 2, hi[1], h * 0.866))
             for x in np.arange(lo[0] + h / 2, hi[0], h)]
    inner = [q for q in inner if inside(q)]
    pts = [tuple(q) for q in Q] + [tuple(q) for q in inner]
    out_v, _oe, out_f, orig_v, _a, _b = delaunay_2d_cdt([V2(q) for q in pts], [], [list(range(nb))], 1,
                                                         1e-5 * float((hi - lo).max()))
    m = len(out_v)
    src = [next((k for k in orig_v[i] if k < nb), -1) for i in range(m)]     # de qué vértice del borde sale cada uno
    fixed = np.array([k >= 0 for k in src])
    hgt = np.array([high[k] if k >= 0 else 0.0 for k in src])
    pe = np.array(sorted({(min(a_, b_), max(a_, b_)) for f in out_f for a_, b_ in zip(f, list(f[1:]) + [f[0]])}), int).reshape(-1, 2)
    cnt = np.maximum(np.bincount(pe.ravel(), minlength=m).astype(float), 1.0)
    for _ in range(300):        # el alabeo del borde: cada punto de adentro, a la altura media de sus vecinos
        mean = (np.bincount(pe[:, 0], hgt[pe[:, 1]], m) + np.bincount(pe[:, 1], hgt[pe[:, 0]], m)) / cnt
        hgt[~fixed] = mean[~fixed]
    verts, added = [], []
    for i, q in enumerate(out_v):
        if src[i] >= 0:
            verts.append(run[src[i]])
        else:
            nv = bm.verts.new((c + q[0] * e1 + q[1] * e2 + hgt[i] * n3).tolist())
            nv[orig] = -1
            verts.append(nv)
            added.append(nv)
    faces = []
    for f in out_f:
        ring = [verts[i] for i in f]
        if len(set(ring)) < 3:
            continue
        try:
            faces.append(bm.faces.new(ring))
        except ValueError:
            continue
    # orientación: el borde compartido con una cara de las de antes tiene que ir en sentido opuesto
    fresh = set(faces)
    flip = None
    for f in faces:
        for lp in f.loops:
            for other in lp.edge.link_loops:
                if other.face not in fresh:
                    flip = other.vert is lp.vert
                    break
            if flip is not None:
                break
        if flip is not None:
            break
    for f in faces:
        if flip:
            f.normal_flip()
        f.smooth = True
        one = uv_at(np.array(f.calc_center_median()))
        for lp in f.loops:
            lp[uv].uv = one
    return faces, added


def open_armpits(body, arm) -> tuple:
    """Separa cada brazo del costado del torso debajo de la axila. El modelo tiene los brazos pegados al cuerpo: la
    superficie del brazo se une a la del costado hasta unos 12 cm debajo del hombro y debajo no hay nada (ni la cara
    de adentro del brazo ni el costado). Al mover el brazo esa unión se estiraba (rayas sobre el top, o una membrana
    de piel). Acá se borran las caras de la unión de ARMPIT para abajo (parte del brazo de arriba: 0 hombro, 1 codo)
    y el tajo que queda se cierra con tres tapas: la cara de adentro del brazo, el costado del torso y una tira
    arriba, en la axila, que los sigue uniendo. Devuelve (caras borradas, tapas, los vértices nuevos del lado del
    brazo, los del lado del torso)."""
    me = body.data
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((len(me.vertices), len(names)), np.float32)
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    bm = bmesh.new()
    bm.from_mesh(me)
    orig = keep_index(bm)
    col = vertex_colors(body)
    n_cut, caps = 0, 0
    fresh = {True: [], False: []}       # los vértices nuevos: los del lado del brazo y los del lado del torso

    for s in ("Left", "Right"):
        limb = [i for i, n in enumerate(names) if n in (s + "Arm", s + "ForeArm", s + "Hand")]
        is_arm = wt[:, limb].sum(1) > 0.5
        a, b = hd[s + "Arm"], hd[s + "ForeArm"]
        ab = b - a
        t = ((co - a) @ ab) / float(ab @ ab)
        doomed = []
        for f in bm.faces:
            ids = [v[orig] for v in f.verts]
            if min(ids) < 0:        # (una cara nueva de la tapa del otro lado)
                continue
            of_arm = [i for i in ids if is_arm[i]]
            if of_arm and len(of_arm) < len(ids) and min(t[i] for i in of_arm) > ARMPIT:
                doomed.append(f)
        if not doomed:
            continue
        n_cut += len(doomed)
        rim = {e for f in doomed for e in f.edges}
        bmesh.ops.delete(bm, geom=doomed, context="FACES_ONLY")
        drop_wires(bm, rim)
        if os.environ.get("MP_AXILA_DIAG"):      # diagnóstico: la forma del corte
            edges_ = sorted([e for e in rim if e.is_valid and e.is_boundary], key=lambda e: tuple(sorted(v[orig] for v in e.verts)))
            loops_ = boundary_loops(edges_)
            print(f"   {s}: corte de {len(doomed)} caras; bordes abiertos {len(edges_)}; vueltas {[len(q) for q in loops_]}")
            for loop in loops_:
                lab = [bool(is_arm[v[orig]]) for v in loop]
                P = np.array([co[v[orig]] for v in loop])
                tt = t[[v[orig] for v in loop]]
                print(f"      vuelta de {len(loop)}: del brazo {sum(lab)}, del torso {len(lab) - sum(lab)}; a lo largo del brazo (0 hombro, 1 codo) de {tt.min():.2f} a {tt.max():.2f}; "
                      f"x {P[:, 0].min():.3f} a {P[:, 0].max():.3f}, y {P[:, 1].min():.3f} a {P[:, 1].max():.3f}, z {P[:, 2].min():.3f} a {P[:, 2].max():.3f}")
                k = next((i for i in range(len(loop)) if lab[i] != lab[i - 1]), 0)
                order = list(range(k, len(loop))) + list(range(k))
                print("      " + " ".join(f"{'B' if lab[i] else 'T'}({P[i, 0]:.3f},{P[i, 1]:.3f},{P[i, 2]:.3f})" for i in order[::max(len(order) // 40, 1)]))
        # El ojal de la axila (una vuelta con muchos vértices del brazo y muchos del torso): dos tapas de malla fina
        # (la cara de adentro del brazo y el costado del torso) y la tira de arriba que las une; cada triángulo, de
        # un color limpio (piel, o la tela del top donde el borde de al lado es tela). La forma se la da después
        # reshape_armpits. Las demás vueltas (las de la mano contra el short), como antes.
        edges_ = sorted([e for e in rim if e.is_valid and e.is_boundary], key=lambda e: tuple(sorted(v[orig] for v in e.verts)))
        rest_edges = []
        uvl = bm.loops.layers.uv.active
        scale = float(np.linalg.norm(W[:3, 0]))
        for loop in boundary_loops(edges_):
            lab = [bool(is_arm[v[orig]]) for v in loop]
            if os.environ.get("MP_DIAG"):
                print(f"   {s}: vuelta de {len(loop)} (del brazo {sum(lab)}, del torso {len(lab) - sum(lab)}; cambios de lado "
                      f"{sum(lab[i] != lab[i - 1] for i in range(len(lab)))})")
            if min(sum(lab), len(lab) - sum(lab)) < 12:
                rest_edges += [e for v in loop for e in v.link_edges if e.is_boundary]
                continue
            k = next(i for i in range(len(loop)) if lab[i] != lab[i - 1])
            loop, lab = loop[k:] + loop[:k], lab[k:] + lab[:k]
            cut_ = next(i for i in range(1, len(loop)) if lab[i] != lab[0])
            runs = [loop[:cut_], loop[cut_:]]
            if len({bool(is_arm[v[orig]]) for v in runs[1]}) != 1:       # (más de dos tramos: como antes)
                rest_edges += [e for v in loop for e in v.link_edges if e.is_boundary]
                continue
            ids = np.array([v[orig] for v in loop])
            is_cloth = (col[ids].max(1) - col[ids].min(1) < 0.14) & (col[ids].max(1) > 0.55)
            pos = np.array([v.co for v in loop], float)
            # un color limpio de piel y uno de tela: el del vértice de cada clase más parecido a la mediana de su clase
            near_arm = np.nonzero(is_arm & (t > 0.45) & (t < 0.9))[0]
            skin_i = near_arm[np.argmin(np.abs(col[near_arm] - np.median(col[near_arm], axis=0)).sum(1))]
            cl = np.nonzero((col.max(1) - col.min(1) < 0.10) & (col.max(1) > 0.8) & (np.linalg.norm(co - a, axis=1) < 0.16) & ~is_arm)[0]
            white_i = cl[np.argmin(np.abs(col[cl] - np.median(col[cl], axis=0)).sum(1))] if len(cl) else skin_i
            by_orig = {v[orig]: v for v in bm.verts if v[orig] in (int(skin_i), int(white_i))}
            uv_skin = by_orig[int(skin_i)].link_loops[0][uvl].uv.copy()
            uv_white = by_orig[int(white_i)].link_loops[0][uvl].uv.copy()
            # la cuerda que cierra cada tramo (de su último vértice al primero), con vértices cada 6 mm: los mismos
            # en las dos, para unirlas con una tira de cuadraditos
            n_mid = max(int(round(float(np.linalg.norm(np.array(runs[0][-1].co) - np.array(runs[0][0].co))) * scale / 0.006)) - 1, 0)
            chords = []
            for run in runs:
                a_, b_ = np.array(run[-1].co, float), np.array(run[0].co, float)
                pts = []
                for i_ in range(1, n_mid + 1):
                    nv = bm.verts.new((a_ + (b_ - a_) * i_ / (n_mid + 1)).tolist())
                    nv[orig] = -1
                    pts.append(nv)
                chords.append(pts)
                fresh[bool(is_arm[run[0][orig]])] += pts
            for run, pts in zip(runs, chords):
                arm_side = bool(is_arm[run[0][orig]])

                def uv_at(q, arm_side=arm_side):
                    if arm_side:
                        return uv_skin
                    j = int(np.argmin(np.linalg.norm(pos - q, axis=1)))        # el vértice del borde más cercano
                    lo_, hi_ = max(j - 2, 0), min(j + 3, len(loop))
                    return uv_white if is_cloth[lo_:hi_].mean() > 0.5 else uv_skin

                made, added = fill_patch(bm, run + pts, orig, scale, uv_at)
                fresh[arm_side] += added
                caps += len(made)
                if os.environ.get("MP_DIAG"):
                    open_ = sum(1 for f in made for e in f.edges if e.is_boundary)
                    print(f"      tapa fina del {'brazo' if arm_side else 'torso'}: fila de {len(run)} vértices y {len(pts)} en la cuerda, "
                          f"{len(made)} caras, {len(added)} vértices nuevos, bordes abiertos {open_}")
            # la tira de arriba, que sigue uniendo el brazo y el torso (la axila es una sola piel). Con un solo
            # cuadrado de punta a punta, al levantar el brazo se veía como un panel plano entre el brazo y el costado.
            top0 = [runs[0][-1]] + chords[0] + [runs[0][0]]
            top1 = [runs[1][0]] + chords[1][::-1] + [runs[1][-1]]
            strip = []
            for i_ in range(len(top0) - 1):
                try:
                    strip.append(bm.faces.new([top0[i_], top1[i_], top1[i_ + 1], top0[i_ + 1]]))
                except ValueError:
                    pass
            flip = None
            for f in strip:
                for lp in f.loops:
                    hit = [o for o in lp.edge.link_loops if o.face not in strip]
                    if hit:
                        flip = hit[0].vert is lp.vert
                        break
                if flip is not None:
                    break
            for f in strip:
                if flip:
                    f.normal_flip()
                f.smooth = True
                for lp in f.loops:
                    lp[uvl].uv = uv_skin
            if strip:
                bmesh.ops.triangulate(bm, faces=strip)
                caps += len(strip)
        if rest_edges:
            caps += fill_split(bm, [e for e in set(rest_edges) if e.is_valid and e.is_boundary], is_arm, orig, col=col, join=True)
    bm.verts.index_update()
    new_arm = np.array([v.index for v in fresh[True] if v.is_valid], np.int64)
    new_torso = np.array([v.index for v in fresh[False] if v.is_valid], np.int64)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    me.update()
    return n_cut, caps, new_arm, new_torso


def spread_weights(body, fresh_arm, fresh_torso) -> None:
    """Les da pesos a los vértices nuevos de las tapas de la axila (no tienen): los de sus vecinos por la malla, cada
    tapa con los de su lado (la del brazo, de la superficie del brazo; la del costado, de la del torso: en el espacio
    están una sobre la otra, y unidas por la tira de arriba). Primero de a una fila de vértices por vez, desde el
    borde, y después emparejados (cada uno, la media de sus vecinos). Llenados solo por filas quedaban saltos donde
    se encontraban dos frentes: con la clavícula de un lado del salto y la columna del otro, en el festejo el costado
    se estiraba en tiras."""
    me = body.data
    n = len(me.vertices)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    arms = [i for i, nm in enumerate(names) if nm.endswith(("Arm", "Hand"))]
    total = wt.sum(1)
    of_arm = wt[:, arms].sum(1) > 0.5 * np.maximum(total, 1e-9)
    in_arm, in_torso = np.zeros(n, bool), np.zeros(n, bool)
    in_arm[fresh_arm] = True
    in_torso[fresh_torso] = True
    for mine, other, cls in ((in_arm, in_torso, True), (in_torso, in_arm, False)):
        if not mine.any():
            continue
        known = (of_arm == cls) & (total > 1e-6) & ~mine & ~other
        e = ev[(known | mine)[ev[:, 0]] & (known | mine)[ev[:, 1]]]
        e = e[mine[e[:, 0]] | mine[e[:, 1]]]
        done = known.copy()
        while not done[mine].all():
            acc = np.zeros_like(wt)
            cnt = np.zeros(n)
            for i, j in ((e[:, 0], e[:, 1]), (e[:, 1], e[:, 0])):
                m = done[i] & ~done[j]
                np.add.at(acc, j[m], wt[i[m]])
                np.add.at(cnt, j[m], 1)
            got = cnt > 0
            if not got.any():
                break
            wt[got] = acc[got] / cnt[got][:, None]
            done |= got
        left = np.nonzero(mine & ~done)[0]
        if len(left):           # (sueltos: los del vértice de su lado más cercano)
            src = np.nonzero(known)[0]
            kd = kdtree.KDTree(len(src))
            for i in src:
                kd.insert(me.vertices[i].co, int(i))
            kd.balance()
            for i in left:
                wt[i] = wt[kd.find(me.vertices[i].co)[1]]
        cnt = np.maximum(np.bincount(e.ravel(), minlength=n).astype(float), 1.0)
        for _ in range(200):
            acc = np.zeros_like(wt)
            np.add.at(acc, e[:, 0], wt[e[:, 1]])
            np.add.at(acc, e[:, 1], wt[e[:, 0]])
            wt[mine] = acc[mine] / cnt[mine][:, None]
    for i in np.nonzero(in_arm | in_torso)[0]:
        for g in np.nonzero(wt[i] > 1e-4)[0]:
            body.vertex_groups[int(g)].add([int(i)], float(wt[i, g]), "REPLACE")


def reshape_armpits(body, arm, fresh_arm, fresh_torso) -> dict:
    """Le da forma a la axila abierta. Donde el brazo estaba soldado al torso, las dos superficies se iban una hacia
    la otra: el brazo, en vez de redondo, era una U abierta hacia el torso, y el torso levantaba un borde hacia el
    brazo. Con el brazo levantado se veían una aleta blanca saliendo de la sisa y la cara de adentro del brazo
    chata y con rebordes. Acá, en cada lado:
      - el brazo: con la parte buena de su superficie (la de afuera, y toda la vuelta pasada la axila: ARM_FIT) se
        ajusta un círculo por corte, con el centro y el radio cambiando parejo a lo largo; la cara de adentro (INNER:
        desde qué ángulo alrededor de ese centro), con su tapa, se lleva a ese círculo y se empareja;
      - el costado del torso: alrededor del borde del corte (SIDE) y con su tapa, se alisa como una membrana tendida
        entre lo que lo rodea (lo de más lejos, de a poco).
      - y el brazo se apoya en el costado: lo que de su redondez quedaría metido en el torso sale hasta la
        superficie del costado (a REST_GAP): en reposo, la cara de adentro del brazo queda chata contra el cuerpo.
    `fresh_arm`, `fresh_torso`: los vértices nuevos de las
    tapas, de cada lado (open_armpits). Devuelve, por lado: radio del brazo en tres cortes (cm), error del ajuste (mm), cuánto
    se movieron como mucho el brazo y el costado (cm) y cuántos vértices del brazo quedaron apoyados en el costado."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    loc = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", loc)
    co = loc.reshape(-1, 3).astype(np.float64) @ W[:3, :3].T + W[:3, 3]
    start = co.copy()
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    in_arm, in_torso = np.zeros(n, bool), np.zeros(n, bool)
    in_arm[fresh_arm] = True
    in_torso[fresh_torso] = True
    is_new = in_arm | in_torso
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))

    def mean_of(pos, edges):        # la media de los vecinos de cada vértice (por las aristas `edges`)
        acc = np.zeros_like(pos)
        np.add.at(acc, edges[:, 0], pos[edges[:, 1]])
        np.add.at(acc, edges[:, 1], pos[edges[:, 0]])
        cnt = np.bincount(edges.ravel(), minlength=n).astype(float)
        return acc / np.maximum(cnt, 1.0)[:, None], cnt > 0

    info = {}
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        L = float(np.linalg.norm(E - J))
        ax = (E - J) / L
        sx = 1.0 if J[0] > 0 else -1.0
        out = np.array([sx, 0.0, 0.0])
        out = out - ax * float(out @ ax)
        out /= np.linalg.norm(out)
        fr = np.cross(ax, out)
        limb = [i for i, nm in enumerate(names) if nm in (s_ + "Arm", s_ + "ForeArm", s_ + "Hand")]
        side = co[:, 0] * sx > 0.02
        armside = ((wt[:, limb].sum(1) / np.maximum(wt.sum(1), 1e-9) > 0.5) | in_arm) & ~in_torso
        new_arm, new_torso = in_arm & side, in_torso & side
        if not new_arm.any():
            continue

        def frame(pos):
            tm_ = (pos - J) @ ax
            rv = pos - J - tm_[:, None] * ax
            return tm_, rv @ out, rv @ fr

        # el brazo: un círculo por corte, ajustado a la superficie buena
        tm, u, v = frame(co)
        th = np.degrees(np.abs(np.arctan2(v, u)))
        tube = armside & side & (np.hypot(u, v) < 0.06) & ~is_new
        good = tube & (tm > ARM_FIT[0] * L) & (tm < ARM_FIT[1] * L) & ((th < ARM_FIT[2]) | (tm > ARM_FIT[3] * L))
        t_ = tm[good] / L
        M = np.stack([2 * u[good], 2 * u[good] * t_, 2 * v[good], 2 * v[good] * t_, np.ones(len(t_)), t_, t_ * t_], 1)
        k = np.linalg.lstsq(M, u[good] ** 2 + v[good] ** 2, rcond=None)[0]

        def circle(tm_):
            t = np.clip(tm_ / L, ARM_FIT[0], ARM_FIT[1])
            a_, b_ = k[0] + k[1] * t, k[2] + k[3] * t
            return a_, b_, np.sqrt(np.maximum(k[4] + k[5] * t + k[6] * t * t + a_ * a_ + b_ * b_, 1e-6))

        a_, b_, r_ = circle(tm)
        miss = float(np.sqrt(np.mean((np.hypot(u[good] - a_[good], v[good] - b_[good]) - r_[good]) ** 2)))
        ea = ev[armside[ev[:, 0]] & armside[ev[:, 1]]]

        def round_arm(pos):
            tm_, u_, v_ = frame(pos)
            a2, b2, r2 = circle(tm_)
            du, dv = u_ - a2, v_ - b2
            rad = np.hypot(du, dv)
            phi = np.degrees(np.abs(np.arctan2(dv, du)))        # 0 afuera, 180 adentro (alrededor del centro del brazo)
            g_ = sm(INNER[0], INNER[1], phi) * sm((ARMPIT - 0.08) * L, (ARMPIT + 0.02) * L, tm_) * sm(0.98 * L, 0.88 * L, tm_)
            g_ = np.where(armside & side & (rad < 0.065), g_, 0.0)
            g_[new_arm] = 1.0
            k_ = g_ * (r2 - rad) / np.maximum(rad, 1e-6)
            return pos + (du * k_)[:, None] * out + (dv * k_)[:, None] * fr, g_

        co, g = round_arm(co)
        for _ in range(6):          # emparejado de la cara de adentro (y de vuelta al círculo)
            mean, has = mean_of(co, ea)
            co = co + (0.5 * g * has)[:, None] * (mean - co)
            co, g = round_arm(co)
        moved_arm = float(np.linalg.norm(co - start, axis=1)[armside & side].max())
        pushed = np.zeros(n, bool)

        # el costado del torso: una membrana alrededor del borde del corte
        nb = np.zeros(n, bool)
        for i, j in ((ev[:, 0], ev[:, 1]), (ev[:, 1], ev[:, 0])):
            nb[j[new_torso[i]]] = True
        src = np.nonzero((nb & ~armside) | new_torso)[0]
        moved_side = 0.0
        if len(src):
            kd = kdtree.KDTree(len(src))
            for i in src:
                kd.insert(start[i], int(i))
            kd.balance()
            cand = np.nonzero(~armside & side & (np.linalg.norm(start - start[src].mean(0), axis=1) < 0.15))[0]
            d = np.full(n, 9.0)
            d[cand] = [kd.find(start[i])[2] for i in cand]
            et = ev[~armside[ev[:, 0]] & ~armside[ev[:, 1]]]

            def joined(reach_):     # lo que está unido al borde por la malla, hasta reach_ m (el pelo que cuelga cerca es otra pieza)
                got = np.zeros(n, bool)
                got[src] = True
                while True:
                    grow_ = np.zeros(n, bool)
                    grow_[et[got[et[:, 0]], 1]] = True
                    grow_[et[got[et[:, 1]], 0]] = True
                    grow_ &= (d < reach_) & ~got
                    if not grow_.any():
                        return got
                    got |= grow_

            zone = joined(SIDE[0])
            ez = et[zone[et[:, 0]] | zone[et[:, 1]]]
            flat = co.copy()
            for _ in range(SIDE[2]):
                mean, has = mean_of(flat, ez)
                flat[zone] = 0.5 * flat[zone] + 0.5 * mean[zone]
            f = sm(SIDE[0], SIDE[1], d)
            f[new_torso] = 1.0
            f[~zone] = 0.0
            co = co + f[:, None] * (flat - co)
            moved_side = float(np.linalg.norm(co - start, axis=1)[zone].max())
            # el brazo, apoyado en el costado: lo que del brazo redondo quedó metido en el torso sale hasta su
            # superficie (más REST_GAP). Metido adentro, al levantar el brazo esa parte salía atravesando el costado y
            # el pecho: la axila se veía hecha de astillas.
            me.calc_loop_triangles()
            tri = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", tri)
            tri = tri.reshape(-1, 3)
            wall = joined(0.10)[tri].all(1)
            bvh = BVHTree.FromPolygons([tuple(q) for q in co], tri[wall].tolist())
            for _ in range(3):
                for i in np.nonzero(armside & side & (g > 0))[0]:
                    loc_, nrm, _idx, _dist = bvh.find_nearest(tuple(co[i]), 0.06)
                    if loc_ is None:
                        continue
                    depth = REST_GAP - float((co[i] - np.array(loc_)) @ np.array(nrm))
                    if depth > 0:
                        co[i] += depth * np.array(nrm)
                        pushed[i] = True
        info[s_] = (tuple(round(float(circle(np.array([q * L]))[2][0]) * 100, 2) for q in (0.35, 0.6, 0.9)), round(miss * 1000, 1),
                    round(moved_arm * 100, 1), round(moved_side * 100, 1), int(pushed.sum()))
    Wi = np.linalg.inv(W)
    me.vertices.foreach_set("co", ((co - W[:3, 3]) @ Wi[:3, :3].T).astype(np.float32).ravel())
    me.update()
    return info


def refine_shoulders(body, arm) -> int:
    """Afina la malla alrededor de cada hombro (la zona SH_ZONE, lo que está unido al brazo): cada triángulo se parte
    en cuatro, SH_CUTS veces. El brazo de Meshy trae unos 480 vértices en esa zona (aristas de 6 a 8 mm): con el
    brazo levantado, cada arista junta 3 cm de diferencia de movimiento y el paso del torso al brazo se veía en
    escalones en zigzag. Como los pesos del hombro salen de una fórmula de la posición (shoulder_weights), con la
    malla más fina el paso queda parejo. La forma no cambia (los vértices nuevos van en el medio de cada arista, con
    su UV); de paso se sacan de la zona los triángulos sin área. Devuelve cuántos vértices agregó."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    keep, hinge = np.zeros(n, bool), np.zeros(n, bool)
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        L = float(np.linalg.norm(E - J))
        ax = (E - J) / L
        tm = (co - J) @ ax
        rho = np.linalg.norm(co - J - tm[:, None] * ax, axis=1)
        limb = [i for i, nm in enumerate(names) if nm in (s_ + "Arm", s_ + "ForeArm", s_ + "Hand")]
        of_arm = wt[:, limb].sum(1) > 0.5
        keep |= shoulder_zone(co, ev, of_arm, tm, rho, L, 1.0 if J[0] > 0 else -1.0)
        for child, parent, half_w in HINGES:        # codos y muñecas: la franja donde se dobla
            Jc, Jp = hd[s_ + child], hd[s_ + parent]
            Jn = hd[s_ + "Hand"] if child == "ForeArm" else tip(arm, s_ + "Hand")
            ax_ = unit3(unit3(Jc - Jp) + unit3(Jn - Jc))
            al = (co - Jc) @ ax_
            hinge |= of_arm & (np.abs(al) < 2 * half_w + 0.01) & (np.linalg.norm(co - Jc - al[:, None] * ax_, axis=1) < 0.07) & (co[:, 0] * J[0] > 0)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    inside = {bm.verts[i] for i in np.nonzero(keep)[0]}                 # los hombros: SH_CUTS veces
    wide = inside | {bm.verts[i] for i in np.nonzero(hinge)[0]}         # con codos y muñecas: una vez (la última)
    # Antes, afuera los triángulos sin área que trae la malla de Meshy (astillas con un lado de milésimas de mm): partidos
    # en cuatro se multiplican, y con ellos las normales de sus vértices salen para cualquier lado (la piel del hombro
    # quedaba picada de puntitos oscuros).
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5 / float(np.linalg.norm(W[:3, 0])),
                                  edges=[e for e in bm.edges if e.verts[0] in wide and e.verts[1] in wide])
    inside, wide = {v for v in inside if v.is_valid}, {v for v in wide if v.is_valid}
    n0 = len(bm.verts)
    for turn in range(SH_CUTS):
        zone_ = wide if turn == SH_CUTS - 1 else inside
        res = bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.verts[0] in zone_ and e.verts[1] in zone_],
                                        cuts=1, use_grid_fill=True, use_single_edge=True)
        mids = {g for key in ("geom_inner", "geom_split", "geom") for g in res.get(key, ()) if isinstance(g, bmesh.types.BMVert)}
        # En el borde de la zona quedan caras con un vértice nuevo en medio de un lado. Cada una se parte uniendo ese
        # vértice con el de enfrente: dejándoselo al triangulador, armaba un triángulo sin área con los tres puntos
        # alineados (y con él, normales para cualquier lado: puntitos oscuros en la piel).
        todo = [f for f in bm.faces if len(f.verts) > 3]
        while todo:
            f = todo.pop()
            vs = list(f.verts)
            m = next((i for i, v in enumerate(vs) if v in mids), None)
            if m is None or len(vs) < 4:
                continue
            got = bmesh.utils.face_split(f, vs[m], vs[(m + 2) % len(vs)])
            todo += [q for q in (f, got[0]) if q is not None and q.is_valid and len(q.verts) > 3]
        inside |= mids
        wide |= mids
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    added = len(bm.verts) - n0
    bm.to_mesh(me)
    bm.free()
    me.update()
    return added


def mark_fresh(body, fresh_arm, fresh_torso) -> None:
    """Anota en la malla (atributo "fresh" de cada vértice: 1 la tapa del brazo, -1 la del costado) cuáles son los
    vértices nuevos de la axila: al afinar la malla los índices cambian, y el atributo se reparte a los vértices que
    nacen en el medio de cada arista."""
    me = body.data
    att = me.attributes.get("fresh") or me.attributes.new("fresh", "FLOAT", "POINT")
    val = np.zeros(len(me.vertices), np.float32)
    val[fresh_arm] = 1.0
    val[fresh_torso] = -1.0
    att.data.foreach_set("value", val)


def fresh_marks(body):
    """El atributo "fresh" de cada vértice (mark_fresh); ceros si no está."""
    me = body.data
    val = np.zeros(len(me.vertices), np.float32)
    att = me.attributes.get("fresh")
    if att is not None:
        att.data.foreach_get("value", val)
    return val


def fair_armpits(body, arm) -> dict:
    """Alisa la forma de la axila en reposo, con la malla ya afinada. Lo que quedaba de abrirla: en el borde del corte
    el costado del torso hacía un escalón de 4 a 5 mm (el borde de donde estaba pegado el brazo); el fondo del
    pliegue era una lengüeta de dos hojas de 7 a 8 mm metida hacia adentro del cuerpo; y los pliegues de adelante y
    de atrás, donde el brazo sigue unido al pecho y a la espalda, una muesca en zigzag. En reposo casi no se ve
    (queda entre el brazo y el cuerpo), pero con el brazo arriba esa piel se estira unas tres veces y cada aspereza
    se vuelve un filo o un pico. Acá, de cada lado, se alisa (cada vértice hacia la media de sus vecinos, FAIR[2]
    pasadas) todo lo que está a menos de FAIR[0] m de las tapas nuevas o de la línea donde se unen brazo y torso, y
    de ahí cada vez menos hasta FAIR[1]. Al final lo que del brazo quedó metido en el costado vuelve a apoyarse en él
    (REST_GAP). Devuelve, por lado: vértices alisados, cuánto se movieron como mucho (mm) y cuántos se apoyaron."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    loc = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", loc)
    co = loc.reshape(-1, 3).astype(np.float64) @ W[:3, :3].T + W[:3, 3]
    start = co.copy()
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    mark = fresh_marks(body)
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    info = {}
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        L = float(np.linalg.norm(E - J))
        ax = (E - J) / L
        tm = (co - J) @ ax
        rho = np.linalg.norm(co - J - tm[:, None] * ax, axis=1)
        sx = 1.0 if J[0] > 0 else -1.0
        limb = [i for i, nm in enumerate(names) if nm in (s_ + "Arm", s_ + "ForeArm", s_ + "Hand")]
        armside = wt[:, limb].sum(1) > 0.5
        comp = shoulder_zone(co, ev, armside, tm, rho, L, sx)
        ec = ev[comp[ev[:, 0]] & comp[ev[:, 1]]]
        # de dónde se mide: las tapas nuevas y la línea donde el brazo sigue unido al torso (de la articulación para abajo)
        cross = ec[armside[ec[:, 0]] != armside[ec[:, 1]]]
        cross = cross[(tm[cross] > 0.01).all(1)]
        seed = (np.abs(mark) > 0.25) & comp
        seed[cross.ravel()] = True
        ids = np.nonzero(seed)[0]
        if not len(ids):
            continue
        kd = kdtree.KDTree(len(ids))
        for i in ids:
            kd.insert(co[i], int(i))
        kd.balance()
        zone = np.nonzero(comp)[0]
        d = np.full(n, 9.0)
        d[zone] = [kd.find(co[i])[2] for i in zone]
        m = sm(FAIR[1], FAIR[0], d)
        edge_out = ev[comp[ev[:, 0]] != comp[ev[:, 1]]]
        m[edge_out.ravel()] = 0.0          # (el borde de la zona no se mueve)
        m[~comp] = 0.0
        cnt = np.maximum(np.bincount(ec.ravel(), minlength=n).astype(float), 1.0)
        page = armside & comp & (tm > ARMPIT * L + 0.004) & (m > 0)
        wall_t = (~armside[tri]).all(1) & comp[tri].all(1) & (tm[tri] > ARMPIT * L - 0.004).all(1)
        pushed = np.zeros(n, bool)

        def rest_on_wall():
            bvh = BVHTree.FromPolygons([tuple(q) for q in co], tri[wall_t].tolist())
            for i in np.nonzero(page)[0]:
                loc_, nrm, _idx, _dist = bvh.find_nearest(tuple(co[i]), 0.012)
                if loc_ is None:
                    continue
                depth = REST_GAP - float((co[i] - np.array(loc_)) @ np.array(nrm))
                if depth > 0:
                    co[i] += depth * np.array(nrm)
                    pushed[i] = True

        for it in range(FAIR[2]):
            mean = np.stack([(np.bincount(ec[:, 0], co[ec[:, 1], k], n) + np.bincount(ec[:, 1], co[ec[:, 0], k], n)) / cnt for k in range(3)], 1)
            co += (0.5 * m)[:, None] * (mean - co)
            if it % 20 == 19:
                rest_on_wall()
        for _ in range(3):
            rest_on_wall()
        info[s_] = (int((m > 0).sum()), round(float(np.linalg.norm(co - start, axis=1)[comp].max()) * 1000, 1), int(pushed.sum()))
    Wi = np.linalg.inv(W)
    me.vertices.foreach_set("co", ((co - W[:3, 3]) @ Wi[:3, :3].T).astype(np.float32).ravel())
    me.update()
    return info


def soft_limit(body, tau: float) -> tuple:
    """Apaga de a poco los pesos chicos de cada vértice, en todo el cuerpo: a cada peso se le resta `tau` (los que
    no llegan quedan en cero) y se vuelve a repartir. El archivo admite cuatro huesos por vértice; recortando en seco
    a los cuatro mayores, donde un vértice tiene cinco o seis con el quinto de 2 a 4 %, a cada vecino le cae uno
    distinto: con la malla fina eso se veía como un zigzag de 1 mm (el pecho facetado en la espera, cerca de la
    clavícula). Así un hueso que pesa poco desaparece sin salto. Devuelve (vértices con más de cuatro huesos antes,
    después)."""
    me = body.data
    n, k = len(me.vertices), len(body.vertex_groups)
    wt = np.zeros((n, k))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    tot = wt.sum(1)
    has = tot > 1e-9
    wt[has] /= tot[has][:, None]
    before = int(((wt > 1e-4).sum(1) > 4).sum())
    cut = np.maximum(wt - tau, 0.0)
    cut[~has] = 0.0
    cut[has] /= np.maximum(cut[has].sum(1), 1e-9)[:, None]
    after = int(((cut > 1e-4).sum(1) > 4).sum())
    changed = np.nonzero(has & (np.abs(cut - wt).max(1) > 1e-5))[0]
    for i in changed:
        for g in np.nonzero((wt[i] > 0) | (cut[i] > 0))[0]:
            if cut[i, g] > 1e-5:
                body.vertex_groups[int(g)].add([int(i)], float(cut[i, g]), "REPLACE")
            else:
                body.vertex_groups[int(g)].remove([int(i)])
    return before, after


def collar_zone(body, arm):
    """La base del cuello y el pecho de arriba, de un hombro al otro (COLLAR: medio ancho y de qué altura a qué
    altura, en m): los vértices del cuerpo unidos por la malla a los que mueven las clavículas. El pelo que cuelga
    por ahí es otra pieza (unida al cuerpo solo en la línea donde nace) y además se lo saca por color. Devuelve
    (cuáles, posiciones, el x del medio entre las dos clavículas, aristas)."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    xc = 0.5 * float(hd["LeftShoulder"][0] + hd["RightShoulder"][0])
    names = [g.name for g in body.vertex_groups]
    clav = np.zeros(n)
    tot = np.zeros(n)
    idx = {names.index("LeftShoulder"), names.index("RightShoulder")}
    for v in me.vertices:
        for e in v.groups:
            tot[v.index] += e.weight
            if e.group in idx:
                clav[v.index] += e.weight
    clav /= np.maximum(tot, 1e-9)
    col = vertex_colors(body)
    box = (np.abs(co[:, 0] - xc) < COLLAR[0]) & (co[:, 2] > COLLAR[1]) & (co[:, 2] < COLLAR[2]) & ~(col[:, 1] - col[:, 2] > 0.1)
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    eb = ev[box[ev[:, 0]] & box[ev[:, 1]]]
    zone = box & (clav > 0.2)
    while True:
        grow_ = np.zeros(n, bool)
        grow_[eb[zone[eb[:, 0]], 1]] = True
        grow_[eb[zone[eb[:, 1]], 0]] = True
        grow_ &= ~zone
        if not grow_.any():
            return zone, co, xc, ev
        zone |= grow_


def refine_collar(body, arm) -> tuple:
    """Afina la malla de la base del cuello y del pecho de arriba (collar_zone): cada arista de más de COLLAR_EDGE m
    se parte al medio, hasta tres veces. Entre los dos hombros la malla de Meshy quedaba gruesa (triángulos de hasta
    3,7 cm: la zona de cada hombro se afina, pero el medio no), y en el festejo, cuando las clavículas giran hasta
    38 grados, esos triángulos grandes se plegaban uno sobre otro: un pliegue oscuro y facetado entre las clavículas.
    Devuelve (vértices agregados, la arista más larga que queda en mm)."""
    me = body.data
    n0 = len(me.vertices)
    longest = 0.0
    for _ in range(3):
        zone, co, _xc, ev = collar_zone(body, arm)
        inz = zone[ev[:, 0]] & zone[ev[:, 1]]
        length = np.linalg.norm(co[ev[:, 0]] - co[ev[:, 1]], axis=1)
        cut = np.nonzero(inz & (length > COLLAR_EDGE))[0]
        longest = float(length[inz].max()) if inz.any() else 0.0
        if not len(cut):
            break
        want = {(int(a), int(b)) for a, b in ev[cut]} | {(int(b), int(a)) for a, b in ev[cut]}
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        edges = [e for e in bm.edges if (e.verts[0].index, e.verts[1].index) in want]
        res = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True, use_single_edge=True)
        mids = {g for key in ("geom_inner", "geom_split", "geom") for g in res.get(key, ()) if isinstance(g, bmesh.types.BMVert)}
        # (como en refine_shoulders: una cara con un vértice nuevo en medio de un lado se parte uniéndolo con el de
        # enfrente; dejándosela al triangulador, armaba triángulos sin área)
        todo = [f for f in bm.faces if len(f.verts) > 3]
        while todo:
            f = todo.pop()
            vs = list(f.verts)
            m = next((i for i, v in enumerate(vs) if v in mids), None)
            if m is None or len(vs) < 4:
                continue
            got = bmesh.utils.face_split(f, vs[m], vs[(m + 2) % len(vs)])
            todo += [q for q in (f, got[0]) if q is not None and q.is_valid and len(q.verts) > 3]
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(me)
        bm.free()
        me.update()
    return len(me.vertices) - n0, round(longest * 1000, 1)


def collar_weights(body, arm) -> dict:
    """Cuánto pesa cada clavícula a lo ancho del pecho de arriba y de la base del cuello (collar_zone). Los pesos
    automáticos le daban a cada clavícula entre 30 y 50 % de la piel del medio (entre las dos, y hasta del otro
    lado): ahí la clavícula gira alrededor de su cabeza, a 2,5 cm del medio, y lo que queda del lado de adentro se
    mueve al revés. Acá cada clavícula no pesa nada hasta COLLAR_RAMP[0] m del medio hacia su lado y de ahí va
    llegando a lo que tenía en COLLAR_RAMP[1]; lo que pierde pasa a los huesos del tronco y del cuello que ya movían
    ese punto (a la columna de arriba, si no había ninguno). Arriba y abajo de la zona el cambio entra de a poco, y
    al final todo se empareja sobre la malla. Va después de shoulder_weights (que no toca cómo se reparte la piel
    entre los huesos del torso). Devuelve: vértices de la zona, cuántos cambiaron y cuánto pesaban las clavículas
    en el medio (a menos de 1 cm) antes y después."""
    me = body.data
    n = len(me.vertices)
    zone, co, xc, ev = collar_zone(body, arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    before = wt.copy()
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    iL, iR = names.index("LeftShoulder"), names.index("RightShoulder")
    trunk = [i for i, nm in enumerate(names) if nm in ("Hips", "Spine02", "Spine01", "Spine", "neck", "Head")]
    x = co[:, 0] - xc
    enter = sm(COLLAR[1], COLLAR[1] + 0.03, co[:, 2]) * sm(COLLAR[2], COLLAR[2] - 0.025, co[:, 2]) * sm(COLLAR[0], COLLAR[0] - 0.015, np.abs(x))
    moved = np.zeros(n)
    for i, ramp in ((iL, sm(COLLAR_RAMP[0], COLLAR_RAMP[1], x)), (iR, sm(COLLAR_RAMP[0], COLLAR_RAMP[1], -x))):
        take = np.where(zone, wt[:, i] * (1.0 - ramp) * enter, 0.0)
        wt[:, i] -= take
        moved += take
    share = before[:, trunk]
    ssum = share.sum(1)
    has = ssum > 0.05
    wt[np.ix_(np.nonzero(has)[0], trunk)] += (moved[has] / ssum[has])[:, None] * share[has]
    wt[~has, names.index("Spine")] += moved[~has]
    # emparejado sobre la malla (adentro de la zona; su borde queda como está)
    ez = ev[zone[ev[:, 0]] & zone[ev[:, 1]]]
    edge_out = ev[zone[ev[:, 0]] != zone[ev[:, 1]]]
    inner = zone.copy()
    inner[edge_out.ravel()] = False
    cnt = np.maximum(np.bincount(ez.ravel(), minlength=n).astype(float), 1.0)
    for k in [iL, iR] + trunk:
        if wt[zone, k].max() < 1e-4:
            continue
        for _ in range(COLLAR_ROUNDS):
            mean = (np.bincount(ez[:, 0], wt[ez[:, 1], k], n) + np.bincount(ez[:, 1], wt[ez[:, 0], k], n)) / cnt
            wt[inner, k] = 0.5 * wt[inner, k] + 0.5 * mean[inner]
    wt[zone] /= np.maximum(wt[zone].sum(1), 1e-9)[:, None]
    mid = zone & (np.abs(x) < 0.01)
    changed = np.nonzero(np.abs(wt - before).max(1) > 1e-3)[0]
    for i in changed:
        for g in range(len(names)):
            if wt[i, g] > 1e-3:
                body.vertex_groups[g].add([int(i)], float(wt[i, g]), "REPLACE")
            elif before[i, g] > 0:
                body.vertex_groups[g].remove([int(i)])
    clav_mid = lambda a: round(float((a[mid, iL] + a[mid, iR]).mean()), 2) if mid.any() else 0.0
    return {"zona": int(zone.sum()), "cambiados": int(len(changed)), "clavículas en el medio": (clav_mid(before), clav_mid(wt))}


def shade_fold(body, arm) -> dict:
    """La piel de la axila con su propia sombra. El visor y el juego no proyectan sombras, y la axila pintada de un
    solo tono claro (el de la piel de afuera del brazo) se leía blancuzca con el brazo arriba. Las tapas que siguen
    al brazo (las que clean_stretch dejó en el tono de la axila, PAGE_UV) pasan a un degradé: del tono de la axila a
    ese mismo tono oscurecido (FOLD_SHADE), más oscuro cuanto más cerca del fondo del pliegue (donde la piel sigue al
    brazo la mitad) y sin cambio donde termina la axila (FOLD_BAND, a cada lado de la mitad). El degradé se pinta en
    un lugar libre del atlas, uno por lado, en todas las texturas del material (en las de relieve y brillo, el valor
    de la tapa), y cada esquina de cada tapa apunta a su lugar en el degradé. Va después de fill_atlas (necesita
    saber qué parte del atlas queda libre). Devuelve, por lado, cuántas tapas cambió (y dónde quedó el degradé)."""
    me = body.data
    names = [g.name for g in body.vertex_groups]
    full = [i for i, nm in enumerate(names) if nm.endswith(("Arm", "Hand")) and not nm.endswith(HALF["Arm"])]
    half = [i for i, nm in enumerate(names) if nm.endswith(HALF["Arm"])]
    wv = np.zeros(len(me.vertices))
    for v in me.vertices:
        tot = sum(e.weight for e in v.groups)
        if tot > 1e-9:
            wv[v.index] = sum(e.weight * (1.0 if e.group in full else 0.5 if e.group in half else 0.0) for e in v.groups) / tot
    base = base_image(body)
    w, h = base.size
    nodes = body.active_material.node_tree.nodes
    images = [base] + [nd.image for nd in nodes if nd.type == "TEX_IMAGE" and nd.image and nd.image is not base and tuple(nd.image.size) == (w, h)]
    images = list(dict.fromkeys(images))
    # un lugar libre: lejos de todo lo que usa la malla (y de lo que rellenó fill_atlas alrededor)
    BW, BH, PAD = 72, 8, 6
    need_w, need_h = BW + 2 * PAD, 2 * (BH + 2 * PAD)
    own = uv_coverage(me, w, h)
    ys, xs = np.arange(0, h - need_h, 2), np.arange(0, w - need_w, 2)
    free, margin = [], 0
    for margin in (20, 12, 8, 5, 3):        # (con el mayor margen que haya: el atlas de Meshy tiene islitas por todos lados)
        busy = grow(own, margin)
        sat = np.zeros((h + 1, w + 1), np.int64)
        sat[1:, 1:] = busy.cumsum(0).cumsum(1)
        tot = sat[ys[:, None] + need_h, xs[None, :] + need_w] - sat[ys[:, None], xs[None, :] + need_w] - sat[ys[:, None] + need_h, xs[None, :]] + sat[ys[:, None], xs[None, :]]
        free = np.argwhere(tot == 0)
        if len(free):
            break
    if not len(free):
        return {"sin lugar libre en el atlas": 0}
    y0, x0 = int(ys[free[0][0]]), int(xs[free[0][1]])
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.calc_loop_triangles()
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tl = tl.reshape(-1, 3)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    pix = []
    for im in images:
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        pix.append(a.reshape(h, w, 4))
    info = {"degradé en": (x0, y0), "margen": margin}
    for row, sx in enumerate((1.0, -1.0)):
        if PAGE_UV.get(sx) is None:
            continue
        pu, pv = PAGE_UV[sx]
        px_, py_ = min(int(pu * w), w - 1), min(int(pv * h), h - 1)
        by = y0 + row * (BH + 2 * PAD)
        t = np.clip((np.arange(need_w) - PAD) / float(BW - 1), 0.0, 1.0)[None, :, None]
        for k, a in enumerate(pix):
            tone = a[py_, px_].copy()
            block = np.repeat(np.repeat(tone[None, None, :], BH + 2 * PAD, 0), need_w, 1)
            if k == 0:          # el color: del tono de la axila al oscurecido (el canal alfa, igual)
                dark = tone.copy()
                dark[:3] *= np.array(FOLD_SHADE, np.float32)
                block = (1.0 - t) * tone[None, None, :] + t * dark[None, None, :]
                block = np.repeat(block, BH + 2 * PAD, 0)
            a[by:by + BH + 2 * PAD, x0:x0 + need_w] = block
        # las tapas de la axila de este lado: las tres esquinas en el texel de la axila
        at = (np.abs(uv[tl] - np.array([pu, pv], np.float32)).max(2) < 1e-6).all(1)
        loops = tl[at].ravel()
        shade = sm(FOLD_BAND, 0.0, np.abs(wv[vi[loops]] - 0.5))
        uv[loops, 0] = (x0 + PAD + shade * (BW - 1) + 0.5) / w
        uv[loops, 1] = (by + PAD + BH // 2 + 0.5) / h
        info["Left" if sx > 0 else "Right"] = int(at.sum())
    me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    for im, a in zip(images, pix):
        im.pixels.foreach_set(a.ravel())
        if im.filepath_raw:
            im.save()
    return info


def fold_normals(body, arm) -> dict:
    """Las normales de la piel de la axila, para cómo se ve con el brazo levantado. El visor y el juego no vuelven a
    calcular las normales en cada cuadro: llevan la de reposo de cada vértice con la mezcla de sus huesos. En la
    axila eso falla: en reposo el costado mira hacia afuera y la cara de adentro del brazo hacia el cuerpo; con el
    brazo arriba esa piel es el hueco de la axila y mira hacia abajo, pero la normal llevada desde el reposo queda
    mirando hacia arriba, y la axila se veía blancuzca, como iluminada de lleno. Acá, de cada lado, se pone el brazo
    a FOLD_POSE grados (abierto de costado, con sus huesos de media rotación), se calculan las normales de verdad de
    esa forma y se traen de vuelta al reposo (por la inversa de la mezcla de huesos de cada vértice): con el brazo
    levantado el sombreado queda bien. Eso se usa solo en la piel escondida en reposo (la que tiene otra piel
    enfrente a menos de FOLD_HIDE m: entre el brazo y el costado); lo demás conserva su normal. Con el brazo abajo
    esa piel no se ve, y entreabierta queda algo más oscura, como una sombra. Va al final, con los pesos ya
    recortados a cuatro huesos. Devuelve, por lado: vértices con la normal cambiada y el giro medio en grados."""
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    loc = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", loc)
    co = loc.reshape(-1, 3).astype(np.float64) @ W[:3, :3].T + W[:3, 3]
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)))
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)

    def smooth_normals(P, t):
        """Normales parejas por vértice (cada cara pesa por su área) de los triángulos t con las posiciones P."""
        fn = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
        vn = np.zeros((n, 3))
        for k in range(3):
            np.add.at(vn, t[:, k], fn)
        return vn / np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]

    n0 = smooth_normals(co, tri)
    final = n0.copy()
    col = vertex_colors(body)
    hair = col[:, 1] - col[:, 2] > 0.1
    bvh = BVHTree.FromPolygons([tuple(q) for q in co], tri[~hair[tri].all(1)].tolist())
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    hd = heads(arm)
    info = {}
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        L = float(np.linalg.norm(E - J))
        ax = (E - J) / L
        sx = 1.0 if J[0] > 0 else -1.0
        out = np.array([sx, 0.0, 0.0])
        out = out - ax * float(out @ ax)
        out /= np.linalg.norm(out)
        fr = np.cross(ax, out)
        zone = (co[:, 0] * sx > 0.02) & (np.linalg.norm(co - (J + ax * ARMPIT * L), axis=1) < 0.13) & ~hair
        ids = np.nonzero(zone)[0]
        if not len(ids):
            continue
        # el brazo, abierto de costado: los huesos del brazo giran alrededor de la articulación; el de media rotación, la mitad
        ang = math.radians(FOLD_POSE)
        R = np.array(Matrix.Rotation(ang, 3, Vector(fr.tolist())))
        if float((R @ ax) @ out) < 0:
            ang = -ang
        full = np.array(Matrix.Rotation(ang, 3, Vector(fr.tolist())))
        mid = np.array(Matrix.Rotation(ang / 2, 3, Vector(fr.tolist())))
        Mv = np.repeat(np.eye(3)[None], len(ids), 0) * (1.0 - wt[ids][:, [i for i, nm in enumerate(names) if nm.startswith(s_) and nm.endswith(("Arm", "Hand"))]].sum(1))[:, None, None]
        moved = np.zeros((len(ids), 3))
        rest_share = np.ones(len(ids))
        for i, nm in enumerate(names):
            if not (nm.startswith(s_) and nm.endswith(("Arm", "Hand"))):
                continue
            Rk = mid if nm == s_ + HALF["Arm"] else full
            w_ = wt[ids, i]
            Mv += w_[:, None, None] * Rk[None]
            moved += w_[:, None] * ((co[ids] - J) @ Rk.T + J)
            rest_share -= w_
        P = co.copy()
        P[ids] = moved + rest_share[:, None] * co[ids]
        tz = tri[zone[tri].any(1)]
        n1 = smooth_normals(P, tz)[ids]
        # ...y de vuelta al reposo: la normal que, llevada con la mezcla de huesos del vértice, da la de esa pose
        fit = np.linalg.solve(Mv + 1e-3 * np.eye(3)[None], n1[:, :, None])[:, :, 0]
        fit /= np.maximum(np.linalg.norm(fit, axis=1), 1e-12)[:, None]
        # cuán escondido está cada punto en reposo: otra piel enfrente, a lo largo de su normal
        # (la piel de enfrente: una cara cercana que mira para el otro lado. Con un rayo por la normal no alcanzaba:
        # donde las dos hojas se cruzan apenas, la de enfrente queda del lado de atrás)
        hid = np.zeros(n)
        for i in ids:
            best = None
            for _loc, nrm_, _idx, dist in bvh.find_nearest_range(Vector(co[i].tolist()), FOLD_HIDE[1]):
                if float(np.array(nrm_) @ n0[i]) < -0.3 and (best is None or dist < best):
                    best = dist
            if best is not None:
                hid[i] = sm(FOLD_HIDE[1], FOLD_HIDE[0], best)
        ez = ev[zone[ev[:, 0]] & zone[ev[:, 1]]]
        cnt = np.maximum(np.bincount(ez.ravel(), minlength=n).astype(float), 1.0)
        for _ in range(6):
            mean = (np.bincount(ez[:, 0], hid[ez[:, 1]], n) + np.bincount(ez[:, 1], hid[ez[:, 0]], n)) / cnt
            hid[ids] = 0.5 * hid[ids] + 0.5 * mean[ids]
        m = hid[ids][:, None]
        mix = (1.0 - m) * n0[ids] + m * fit
        mix /= np.maximum(np.linalg.norm(mix, axis=1), 1e-12)[:, None]
        final[ids] = mix
        turned = np.degrees(np.arccos(np.clip((mix * n0[ids]).sum(1), -1.0, 1.0)))
        info[s_] = (int((turned > 5.0).sum()), round(float(turned[turned > 5.0].mean()) if (turned > 5.0).any() else 0.0, 1))
    local = final @ W[:3, :3]           # (a la malla: la inversa de un giro con escala pareja es su traspuesta, salvo la escala)
    local /= np.maximum(np.linalg.norm(local, axis=1), 1e-12)[:, None]
    me.normals_split_custom_set_from_vertices(local.tolist())
    return info


def region_texels(me, co, tris, w: int, h: int):
    """Los texels (fila, columna) cuyo centro cae en los triángulos `tris` (índices de me.loop_triangles), con el
    punto de la superficie que le toca a cada uno."""
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tl = tl.reshape(-1, 3)[tris]
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    q = uv.reshape(-1, 2).astype(np.float64)[tl] * (w, h)
    P = co[vi[tl]]
    x0 = np.floor(q[..., 0].min(1)).astype(np.int64)
    y0 = np.floor(q[..., 1].min(1)).astype(np.int64)
    size = np.maximum(np.ceil(q[..., 0].max(1)).astype(np.int64) - x0, np.ceil(q[..., 1].max(1)).astype(np.int64) - y0)
    (ax, ay), (bx, by), (cx, cy) = q[:, 0].T, q[:, 1].T, q[:, 2].T
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    ys, xs, ps = [], [], []
    lo = 0
    for cap in (2, 4, 8, 16, 32, 64, 128, 1 << 20):
        sel = np.nonzero((size > lo) & (size <= cap) & (np.abs(den) > 1e-9))[0]
        lo = cap
        if not len(sel):
            continue
        side = int(min(cap, size[sel].max()))
        off = np.arange(side) + 0.5
        for k0 in range(0, len(sel), max(int(1_000_000 // (side * side)), 1)):
            t = sel[k0:k0 + max(int(1_000_000 // (side * side)), 1)]
            gx = np.broadcast_to(x0[t, None, None] + off[None, None, :], (len(t), side, side))
            gy = np.broadcast_to(y0[t, None, None] + off[None, :, None], (len(t), side, side))
            d_ = den[t, None, None]
            w0 = ((by[t] - cy[t])[:, None, None] * (gx - cx[t, None, None]) + (cx[t] - bx[t])[:, None, None] * (gy - cy[t, None, None])) / d_
            w1 = ((cy[t] - ay[t])[:, None, None] * (gx - cx[t, None, None]) + (ax[t] - cx[t])[:, None, None] * (gy - cy[t, None, None])) / d_
            w2 = 1.0 - w0 - w1
            ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (gx > 0) & (gx < w) & (gy > 0) & (gy < h)
            ti = np.nonzero(ok)[0]
            ys.append((gy[ok] - 0.5).astype(np.int64))
            xs.append((gx[ok] - 0.5).astype(np.int64))
            ps.append(w0[ok][:, None] * P[t[ti], 0] + w1[ok][:, None] * P[t[ti], 1] + w2[ok][:, None] * P[t[ti], 2])
    if not ys:
        return np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros((0, 3))
    return np.concatenate(ys), np.concatenate(xs), np.concatenate(ps)


MOUTH_HEIGHT = 1.6        # m: el alto del modelo con esqueleto, sobre el que se midieron las distancias de fit_mouth


def fit_mouth(body, scale: float = 1.0, bleed: int = 0) -> dict:
    """El relieve de los labios, debajo del labial. En el modelo de Meshy la boca modelada (el surco entre los labios
    y los dos bultos) está 6 a 7 mm más arriba que la boca pintada, y es más recta: el labial, tanto el original
    como el rehecho según la ficha, cae sobre el labio de abajo y el mentón. El lugar bueno es el del dibujo (el de
    la ficha). Acá, mirando de frente: en cada columna se busca en el dibujo el labio de arriba, la línea oscura y el
    labio de abajo, y en la forma (qué tan adelante está la piel) los dos bultos y el surco; la malla se corre en
    alto para que surco y bultos caigan debajo de la línea y de los dos labios pintados (de a poco hacia la nariz y
    el mentón, y hacia las comisuras), y el color de la zona se vuelve a tomar del mismo lugar de frente: la cara se
    ve igual que antes, con el relieve donde está el labial. Va al principio (en reposo, antes de los pesos).
    scale: unidades del modelo por metro del modelo con esqueleto (1 acá; el modelo como vino de Meshy mide otra
    cosa: meshy_busto.py, que arma el del juego, pasa su alto / MOUTH_HEIGHT). Todas las distancias de adentro van
    en metros del modelo con esqueleto.
    bleed: cuántos texels de orilla se repintan alrededor de lo repintado. Los texels del borde de cada isla (los
    que toca un triángulo sin tener el centro adentro) y el margen de afuera se quedaban con el color de antes, y
    donde una costura cruza los labios se veía una rayita clara. Acá no hace falta (fill_atlas rellena al final todo
    lo que no usa ningún triángulo); el modelo del juego, que no pasa por fill_atlas, lo pide.
    Devuelve cuánto bajó el surco en el medio y como mucho (mm), vértices movidos y texels repintados."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    loc = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", loc)
    co = (loc.reshape(-1, 3).astype(np.float64) @ W[:3, :3].T + W[:3, 3]) / scale
    col = vertex_colors(body)
    Hh, z0 = float(np.ptp(co[:, 2])), float(co[:, 2].min())
    xm = float(np.median(co[:, 0]))
    lips = (co[:, 2] > z0 + 0.82 * Hh) & (co[:, 2] < z0 + 0.90 * Hh) & (col[:, 0] > 0.75) & (col[:, 0] - col[:, 1] > 0.38) & (np.abs(co[:, 0] - xm) < 0.022 * Hh)
    if int(lips.sum()) < 50:
        return {"sin labios": 0}
    lips &= co[:, 1] < np.percentile(co[lips, 1], 60) + 0.01 * Hh
    c = co[lips].mean(0)
    half_w, up, down = 0.045, 0.030, 0.034
    front = (np.abs(co[:, 0] - c[0]) < half_w) & (co[:, 2] > c[2] - down) & (co[:, 2] < c[2] + up) & (co[:, 1] < c[1] + 0.03)
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    tsel = np.nonzero(front[tri].all(1))[0]
    img = base_image(body)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    ty, tx, tp = region_texels(me, co, tsel, w, h)
    if len(ty) < 1000:
        return {"sin texels": int(len(ty))}
    # la vista de frente, en una grilla de RES m: el color pintado y qué tan adelante está la piel
    RES = 0.0002
    nx, nz = int(2 * half_w / RES), int((up + down) / RES)
    gx = np.clip(((tp[:, 0] - (c[0] - half_w)) / RES).astype(int), 0, nx - 1)
    gz = np.clip(((tp[:, 2] - (c[2] - down)) / RES).astype(int), 0, nz - 1)
    acc = np.zeros((nz, nx, 3))
    cnt = np.zeros((nz, nx))
    np.add.at(acc, (gz, gx), px[ty, tx, :3])
    np.add.at(cnt, (gz, gx), 1.0)
    fwd = np.full((nz, nx), -1e9)
    np.maximum.at(fwd, (gz, gx), -tp[:, 1])
    known = cnt > 0
    paint = acc / np.maximum(cnt, 1.0)[:, :, None]
    depth = np.where(known, fwd, 0.0)
    for _ in range(60):          # los huecos, con la media de los vecinos que ya tienen valor
        if known.all():
            break
        pk = np.pad(known, 1).astype(float)
        pp = np.pad(paint * known[:, :, None], ((1, 1), (1, 1), (0, 0)))
        pd = np.pad(depth * known, 1)
        sk = sum(pk[1 + dy:nz + 1 + dy, 1 + dx:nx + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        sp = sum(pp[1 + dy:nz + 1 + dy, 1 + dx:nx + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        sd = sum(pd[1 + dy:nz + 1 + dy, 1 + dx:nx + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        new = ~known & (sk > 0)
        paint[new] = sp[new] / sk[new][:, None]
        depth[new] = sd[new] / sk[new]
        known |= new

    def blur(a, sigma):          # gaussiana separable, en celdas
        r = max(int(3 * sigma), 1)
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
        k /= k.sum()
        b = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, mode="valid"), 0, a)
        return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, mode="valid"), 1, b)

    depth_s = blur(depth, 0.0005 / RES)
    red = (paint[:, :, 0] - paint[:, :, 1]) / np.maximum(paint.max(2), 1e-3)
    mask = blur((red > 0.36).astype(float), 0.0003 / RES) > 0.5       # (la piel da 0,27 a 0,30; el labio de abajo, el más claro, 0,38 a 0,45)
    dark = blur(paint.sum(2), 0.0003 / RES)
    zs = (np.arange(nz) + 0.5) * RES + (c[2] - down)
    xs_ = (np.arange(nx) + 0.5) * RES + (c[0] - half_w)
    # por columna: dibujo (labio de arriba, línea, labio de abajo) y forma (bulto, surco, bulto, y el hueco debajo del labio de abajo)
    lm = np.full((nx, 7), np.nan)
    for ix in range(nx):
        rows = np.nonzero(mask[:, ix])[0]
        if len(rows) < int(0.0025 / RES):
            continue
        # (el tramo seguido más largo: los labios. La punta de la nariz también es rojiza)
        cuts = np.nonzero(np.diff(rows) > 1)[0]
        runs = np.split(rows, cuts + 1)
        rows = max(runs, key=len)
        if len(rows) < int(0.0025 / RES):
            continue
        top, bot = rows.max(), rows.min()
        inner = np.arange(bot + int(0.2 * (top - bot)), top - int(0.15 * (top - bot)) + 1)
        line = inner[np.argmin(dark[inner, ix])]
        prof = depth_s[:, ix]
        a_, b_ = max(bot - int(0.004 / RES), 1), min(top + int(0.009 / RES), nz - 2)
        seg = np.arange(a_, b_ + 1)
        peaks = seg[(prof[seg] >= prof[seg - 1]) & (prof[seg] > prof[seg + 1])]
        if len(peaks) < 2:
            continue
        best = None
        for i_ in range(len(peaks) - 1):          # el surco más marcado entre dos bultos vecinos
            lo_, hi_ = peaks[i_], peaks[i_ + 1]
            g_ = lo_ + int(np.argmin(prof[lo_:hi_ + 1]))
            depth_g = min(prof[lo_], prof[hi_]) - prof[g_]
            if best is None or depth_g > best[0]:
                best = (depth_g, lo_, g_, hi_)
        if best is None or best[0] < 0.00015:
            continue
        # el hueco debajo del labio de abajo (entre el labio y el mentón), si se marca
        low = np.arange(max(bot - int(0.007 / RES), 1), best[1] + 1)
        v_ = low[np.argmin(prof[low])]
        hollow = zs[v_] if prof[best[1]] - prof[v_] > 0.0003 and v_ > low[0] else np.nan
        lm[ix] = (zs[top], zs[line], zs[bot], zs[best[3]], zs[best[2]], zs[best[1]], hollow)
    ok = ~np.isnan(lm[:, 0])
    if int(ok.sum()) < int(0.015 / RES):
        return {"sin referencias": int(ok.sum())}
    # cuánto hay que correr el surco y cada bulto, por columna (emparejado a lo ancho; hacia las comisuras, a cero)
    span = np.nonzero(ok)[0]
    x_lo, x_hi = xs_[span.min()], xs_[span.max()]
    # (el surco, debajo de la línea; el bulto de abajo, en el medio del labio de abajo pintado. El labio de arriba de
    # la malla no es un bulto, es un escalón de 2 a 3 mm sobre el surco: va con el surco. El "bulto" que se encuentra
    # arriba es la piel entre la nariz y la boca: no sirve de referencia)
    d_g = lm[:, 1] - lm[:, 4]
    d_up = d_g.copy()
    d_lo = 0.5 * (lm[:, 1] + lm[:, 2]) - lm[:, 5]
    lm[:, 3] = lm[:, 4] + 0.003
    # (el hueco de abajo, debajo del borde del labio pintado; donde no se marca, va con el bulto, 4 mm más abajo)
    none = np.isnan(lm[:, 6]) & ok
    d_bot = lm[:, 2] - lm[:, 6]
    d_bot[none] = d_lo[none]
    lm[none, 6] = lm[none, 5] - 0.004
    sig = 0.0015 / RES
    shifts = []
    for d_ in (d_up, d_g, d_lo, d_bot):
        filled = np.interp(np.arange(nx), span, d_[span])
        r = max(int(3 * sig), 1)
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
        k /= k.sum()
        shifts.append(np.convolve(np.pad(filled, r, mode="edge"), k, mode="valid"))
    lateral = np.clip(1.0 - np.maximum(np.maximum(x_lo - xs_, xs_ - x_hi), 0.0) / 0.008, 0.0, 1.0)
    lateral = lateral * lateral * (3 - 2 * lateral)
    ref = [np.convolve(np.pad(np.interp(np.arange(nx), span, lm[span, j]), int(3 * sig), mode="edge"),
                       (lambda k_: k_ / k_.sum())(np.exp(-0.5 * (np.arange(-int(3 * sig), int(3 * sig) + 1) / sig) ** 2)), mode="valid") for j in (3, 4, 5, 6)]

    def shift_at(x, z):
        """Cuánto se corre en alto el punto (x, z) de la superficie, visto de frente."""
        fx = np.clip((x - (c[0] - half_w)) / RES - 0.5, 0, nx - 1)
        i0 = np.floor(fx).astype(int)
        i1 = np.minimum(i0 + 1, nx - 1)
        f = fx - i0
        pick = lambda a: a[i0] * (1 - f) + a[i1] * f
        zu, zg, zl, zb = pick(ref[0]), pick(ref[1]), pick(ref[2]), pick(ref[3])
        su, sg, sl_, sb = pick(shifts[0]), pick(shifts[1]), pick(shifts[2]), pick(shifts[3])
        above, below = 0.012, 0.013
        out = np.zeros(len(x))
        m = z >= zu
        t = np.clip((z - zu) / above, 0.0, 1.0)
        out[m] = (su * (1 - t) * (1 - t) * (1 + 2 * t))[m]            # (hacia la nariz, a cero, sin quiebre)
        m = (z < zu) & (z >= zg)
        out[m] = (sg + (su - sg) * (z - zg) / np.maximum(zu - zg, 1e-6))[m]
        m = (z < zg) & (z >= zl)
        out[m] = (sl_ + (sg - sl_) * (z - zl) / np.maximum(zg - zl, 1e-6))[m]
        m = (z < zl) & (z >= zb)
        out[m] = (sb + (sl_ - sb) * (z - zb) / np.maximum(zl - zb, 1e-6))[m]
        m = z < zb
        t = np.clip((zb - z) / below, 0.0, 1.0)
        out[m] = (sb * (1 - t) * (1 - t) * (1 + 2 * t))[m]            # (hacia el mentón)
        return out * pick(lateral)

    # la malla
    ids = np.nonzero(front)[0]
    dz = shift_at(co[ids, 0], co[ids, 2])
    edge = np.minimum.reduce([(co[ids, 0] - (c[0] - half_w)) / 0.006, ((c[0] + half_w) - co[ids, 0]) / 0.006,
                              (co[ids, 2] - (c[2] - down)) / 0.006, ((c[2] + up) - co[ids, 2]) / 0.006, np.ones(len(ids))])
    dz *= np.clip(edge, 0.0, 1.0)
    moved = co.copy()
    moved[ids, 2] += dz
    Wi = np.linalg.inv(W)
    me.vertices.foreach_set("co", ((moved * scale - W[:3, 3]) @ Wi[:3, :3].T).astype(np.float32).ravel())
    me.update()
    # el color: cada texel, el que había de frente en el lugar adonde fue a parar
    tdz = shift_at(tp[:, 0], tp[:, 2])
    tedge = np.minimum.reduce([(tp[:, 0] - (c[0] - half_w)) / 0.006, ((c[0] + half_w) - tp[:, 0]) / 0.006,
                               (tp[:, 2] - (c[2] - down)) / 0.006, ((c[2] + up) - tp[:, 2]) / 0.006, np.ones(len(tp))])
    tdz *= np.clip(tedge, 0.0, 1.0)
    fx = np.clip((tp[:, 0] - (c[0] - half_w)) / RES - 0.5, 0, nx - 1.001)
    fz = np.clip((tp[:, 2] + tdz - (c[2] - down)) / RES - 0.5, 0, nz - 1.001)
    i0, j0 = np.floor(fx).astype(int), np.floor(fz).astype(int)
    f, g = (fx - i0)[:, None], (fz - j0)[:, None]
    samp = (paint[j0, i0] * (1 - f) * (1 - g) + paint[j0, i0 + 1] * f * (1 - g) + paint[j0 + 1, i0] * (1 - f) * g + paint[j0 + 1, i0 + 1] * f * g)
    mixt = np.clip(np.abs(tdz) / 0.0003, 0.0, 1.0)[:, None]
    px[ty, tx, :3] = (px[ty, tx, :3] * (1 - mixt) + samp * mixt).astype(np.float32)
    edge_texels = 0
    if bleed:
        own = uv_coverage(me, w, h)
        touched = np.zeros((h, w), bool)
        touched[ty[mixt[:, 0] > 0.0], tx[mixt[:, 0] > 0.0]] = True
        near = grow(touched, bleed + 1)
        done = own.copy()
        for _ in range(bleed):
            ey, ex = np.nonzero(grow(done, 1) & ~done & near)
            if not len(ey):
                break
            acc, cnt = np.zeros((len(ey), 3), np.float32), np.zeros(len(ey), np.float32)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = np.clip(ey + dy, 0, h - 1), np.clip(ex + dx, 0, w - 1)
                    ok_ = done[yy, xx]
                    acc[ok_] += px[yy[ok_], xx[ok_], :3]
                    cnt[ok_] += 1
            px[ey, ex, :3] = acc / np.maximum(cnt, 1.0)[:, None]
            done[ey, ex] = True
            edge_texels += len(ey)
    img.pixels.foreach_set(px.ravel())
    mid = np.abs(xs_ - c[0]) < 0.004
    if os.environ.get("MP_DIAG"):
        show = lambda a: [round(float(v) * 1000, 1) for v in a]
        cx_ = int(np.argmin(np.abs(xs_ - c[0])))
        print(f"   boca: centro {np.round(c, 4).tolist()}; columnas con referencias {int(ok.sum())} de {nx} (de {x_lo * 100:.1f} a {x_hi * 100:.1f} cm)")
        print(f"   en el medio (mm sobre el centro): dibujo arriba/línea/abajo {show(lm[cx_, :3] - c[2])}; forma bulto/surco/bulto {show(lm[cx_, 3:] - c[2])}")
        print(f"   corrimientos en el medio (mm): surco {shifts[1][cx_] * 1000:.1f}, bulto de abajo {shifts[2][cx_] * 1000:.1f}, hueco de abajo {shifts[3][cx_] * 1000:.1f}; "
              f"a 1,5 cm a cada lado: surco {shifts[1][int(np.argmin(np.abs(xs_ - c[0] + 0.015)))] * 1000:.1f} y {shifts[1][int(np.argmin(np.abs(xs_ - c[0] - 0.015)))] * 1000:.1f}")
    return {"surco en el medio, mm": round(float(shifts[1][mid].mean()) * 1000, 1), "máximo, mm": round(float(np.abs(dz).max()) * 1000, 1),
            "vértices": int((np.abs(dz) > 1e-5).sum()), "texels": int((mixt[:, 0] > 0.02).sum()), **({"orilla": edge_texels} if bleed else {})}


def add_half_bones(arm, body) -> list:
    """Agrega al esqueleto los huesos de media rotación (HALF) y sus grupos de vértices, vacíos. Cada uno nace en el
    lugar y con la orientación del hueso que acompaña, hijo del mismo padre. Va después de los pesos automáticos
    (no tienen que entrar en ese cálculo)."""
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    made = []
    for s_ in ("Left", "Right"):
        for child, half in HALF.items():
            src = arm.data.edit_bones[s_ + child]
            eb = arm.data.edit_bones.new(s_ + half)
            eb.head, eb.tail, eb.roll = src.head.copy(), src.tail.copy(), src.roll
            eb.parent = src.parent
            eb.use_connect = False
            eb.use_deform = True
            made.append(eb.name)
    bpy.ops.object.mode_set(mode="OBJECT")
    for name in made:
        arm.pose.bones[name].rotation_mode = "QUATERNION"
        if name not in body.vertex_groups:
            body.vertex_groups.new(name=name)
    return made


def half_keys(sc, arm, acts) -> int:
    """Las claves de los huesos de media rotación en cada acción: en cada cuadro, la mitad del giro (respecto del
    reposo) del hueso que acompañan. Va después de fix_arms (que cambia los giros de los brazos) y antes de armar la
    ronda. Devuelve cuántas claves puso."""
    from mathutils import Quaternion
    pb = arm.pose.bones
    count = 0
    for act in acts:
        arm.animation_data.action = act
        if hasattr(arm.animation_data, "action_slot") and arm.animation_data.action_slot is None and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
        last = {}
        for f in sorted({int(round(t)) for t in key_times(act)}):
            sc.frame_set(f)
            for s_ in ("Left", "Right"):
                for child, half in HALF.items():
                    q = Quaternion(pb[s_ + child].rotation_quaternion).normalized()
                    if q.w < 0:         # (la mitad, por el camino corto)
                        q.negate()
                    h = Quaternion((1.0, 0.0, 0.0, 0.0)).slerp(q, 0.5)
                    name = s_ + half
                    if name in last and h.dot(last[name]) < 0:
                        h.negate()
                    last[name] = h.copy()
                    pb[name].rotation_quaternion = h
                    pb[name].keyframe_insert("rotation_quaternion", frame=f)
                    count += 1
    arm.animation_data.action = None
    for b in pb:
        b.rotation_quaternion = (1, 0, 0, 0)
    return count


def hinge_weights(body, arm) -> dict:
    """Los pesos de codos y muñecas (HINGES), por fórmula: a lo largo del brazo, la piel pasa del hueso de arriba al
    de media rotación y de ese al de abajo, en una franja pareja centrada en la articulación (con los automáticos el
    paso era brusco y desparejo: al doblar la mano la muñeca se pellizcaba). Solo se reparte lo que ya era del brazo
    (lo demás, el short junto a la mano, no se toca). Va al final, después de cut_bridges (que decide por los pesos
    del antebrazo y de la mano qué es resto de mano pegado al cuerpo). Devuelve cuántos vértices tomó cada una."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)), np.float64)
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    before = wt.copy()
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    out = {}
    for s_ in ("Left", "Right"):
        chain = [names.index(s_ + b) for b in ("Arm", "ForeArm", "Hand")] + [names.index(s_ + h) for h in HALF.values()]
        sx = 1.0 if hd[s_ + "Arm"][0] > 0 else -1.0
        for child, parent, half_w in HINGES:
            Jc, Jp = hd[s_ + child], hd[s_ + parent]
            Jn = hd[s_ + "Hand"] if child == "ForeArm" else tip(arm, s_ + "Hand")
            ax = unit3(unit3(Jc - Jp) + unit3(Jn - Jc))
            along = (co - Jc) @ ax
            rho = np.linalg.norm(co - Jc - along[:, None] * ax, axis=1)
            total = wt[:, chain].sum(1)
            zone = (total > 0.5 * np.maximum(wt.sum(1), 1e-9)) & (np.abs(along) < 2 * half_w + 0.01) & (rho < 0.07) & (co[:, 0] * sx > 0.02)
            idx = np.nonzero(zone)[0]
            ph = sm(-half_w, half_w, along[idx])
            wt[np.ix_(idx, chain)] = 0.0
            wt[idx, names.index(s_ + parent)] = total[idx] * np.clip(1 - 2 * ph, 0.0, 1.0)
            wt[idx, names.index(s_ + HALF[child])] = total[idx] * (1 - np.abs(2 * ph - 1))
            wt[idx, names.index(s_ + child)] = total[idx] * np.clip(2 * ph - 1, 0.0, 1.0)
            out[s_ + child] = len(idx)
    for i in np.nonzero(np.abs(wt - before).max(1) > 1e-3)[0]:
        for g in range(len(names)):
            if wt[i, g] > 1e-3:
                body.vertex_groups[g].add([int(i)], float(wt[i, g]), "REPLACE")
            elif before[i, g] > 0:
                body.vertex_groups[g].remove([int(i)])
    return out


def shoulder_zone(co, ev, armside, tm, rho, L, sx):
    """Los vértices de la zona de un hombro (SH_ZONE): los que están unidos al brazo por la malla (el pelo que cuelga
    sobre el hombro es otra pieza y no entra). armside: cuáles son del brazo; tm, rho: dónde está cada uno a lo largo
    del brazo de arriba y a qué distancia de su eje; L: el largo del brazo de arriba; sx: de qué lado (1 o -1)."""
    n = len(co)
    region = (tm > -SH_ZONE[0]) & (tm < SH_ZONE[1] * L) & (rho < SH_ZONE[2]) & (co[:, 0] * sx > 0.02)
    er = ev[region[ev[:, 0]] & region[ev[:, 1]]]
    comp = region & armside & (tm > 0.2 * L) & (tm < 0.6 * L)
    while True:
        grow = np.zeros(n, bool)
        grow[er[comp[er[:, 0]], 1]] = True
        grow[er[comp[er[:, 1]], 0]] = True
        grow &= ~comp
        if not grow.any():
            return comp
        comp |= grow


def shoulder_weights(body, arm) -> int:
    """Los pesos de cada brazo alrededor del hombro, por fórmula (reemplazan a los automáticos en esa zona). El modelo
    tiene los brazos pegados al cuerpo y los pesos automáticos, más "cada miembro solo su superficie", dejaban el
    paso del torso al brazo en una fila de caras. En la zona SH_ZONE de cada hombro (la parte de la malla unida al
    brazo: el pelo que cuelga cerca no entra) cada punto tiene un número de 0 (queda con el torso) a 1 (sigue al
    brazo):
      - manda un plano que pasa por la articulación del hombro y por el fondo de la axila, de adelante hacia
        atrás: del lado de afuera es brazo (1), del lado de adentro torso (0), con una franja de paso a cada lado
        (SH_PLANE). Es una cuenta de la posición sola, sin mirar si el punto "es" del brazo o del torso: en los
        pliegues de adelante y de atrás de la axila los dos lados quedan parejos (cuando cada superficie tenía su
        regla, en los pliegues quedaba un salto y, con el brazo arriba, la axila se plegaba en aletas);
      - debajo del fondo de la axila el brazo y el costado son dos hojas pegadas, en el mismo lugar del espacio:
        ahí sí cuenta de quién es cada una. Las dos salen de 0,5 en el fondo: la del brazo sube a 1 y la del
        costado baja a 0 en SH_PLANE[2];
      - todo se empareja sobre la malla (SH_ROUNDS pasadas).
    Ese número se reparte entre tres huesos: de 0 a 0,5, del torso al hueso de media rotación del hombro (HALF); de
    0,5 a 1, de ese al brazo. La tela del top entra como cualquier otra superficie. Lo del torso se reparte entre
    sus huesos como estaba (donde no había con quién, como los vecinos por la malla). Fuera de la zona, lo que no es
    del brazo no lo sigue ni un poco. Devuelve cuántos vértices cambiaron."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((n, len(names)), np.float64)
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    before = wt.copy()
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)

    def spread(val, known, edges, rounds=400):
        """Llena `val` donde no se conoce con la media de los vecinos que sí, de a una fila de vértices por vez."""
        known = known.copy()
        for _ in range(rounds):
            acc = np.zeros_like(val)
            cnt = np.zeros(n)
            for i, j in ((edges[:, 0], edges[:, 1]), (edges[:, 1], edges[:, 0])):
                m = known[i] & ~known[j]
                np.add.at(acc, j[m], val[i[m]])
                np.add.at(cnt, j[m], 1)
            got = cnt > 0
            if not got.any():
                break
            val[got] = acc[got] / cnt[got][:, None]
            known |= got
        return known

    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    arms = [i for i, nm in enumerate(names) if nm.endswith(("Arm", "Hand"))]
    zone_any = np.zeros(n, bool)
    report = []
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        L = float(np.linalg.norm(E - J))
        ax = (E - J) / L
        tm = (co - J) @ ax
        rho = np.linalg.norm(co - J - tm[:, None] * ax, axis=1)
        sx = 1.0 if J[0] > 0 else -1.0
        limb = [i for i, nm in enumerate(names) if nm in (s_ + "Arm", s_ + "ForeArm", s_ + "Hand")]
        half = names.index(s_ + HALF["Arm"])
        other = [i for i in range(len(names)) if i not in limb and not names[i].endswith(tuple(HALF.values()))]
        armside = wt[:, limb].sum(1) > 0.5
        comp = shoulder_zone(co, ev, armside, tm, rho, L, sx)
        zone_any |= comp
        ec = ev[comp[ev[:, 0]] & comp[ev[:, 1]]]
        # El plano que separa el brazo del torso: pasa por la articulación y por el fondo de la axila (la tira que
        # une las dos tapas), y de adelante hacia atrás. De un lado sigue al brazo; del otro, al torso.
        cross = ec[armside[ec[:, 0]] != armside[ec[:, 1]]]
        jp = 0.5 * (co[cross[:, 0]] + co[cross[:, 1]])
        jt = (jp - J) @ ax
        roof = ARMPIT * L
        at_roof = jt > roof - 0.004            # la tira que une las dos hojas, de punta a punta
        out = np.array([sx, 0.0, 0.0])
        out = out - ax * float(out @ ax)
        out /= np.linalg.norm(out)
        apex = jp[at_roof].mean(0) if at_roof.any() else J + ax * roof - out * 0.025
        APEX[sx] = apex.copy()
        nrm = np.cross(apex - J, np.cross(ax, out))
        nrm /= np.linalg.norm(nrm)
        if float(nrm @ out) < 0:
            nrm = -nrm
        # (0 del lado del torso, 0,5 en el plano, 1 del lado del brazo; la franja es más ancha del lado del torso: el
        # pecho y la espalda acompañan de a poco, sin quebrarse en el borde del costado)
        # (sin meseta en el plano: de cada lado, 1 - (1 - t)^p, con la misma pendiente en el medio; del lado del
        # torso, más ancho, cae rápido al principio y sigue con una cola larga)
        across = (co - J) @ nrm
        ta = np.clip(across / SH_PLANE[0], 0.0, 1.0)
        tt = np.clip(-across / SH_PLANE[1], 0.0, 1.0)
        pt = 2.0 * SH_PLANE[1] / SH_PLANE[0]
        side_ = np.where(across < 0, 0.5 * (1.0 - tt) ** pt, 1.0 - 0.5 * (1.0 - ta) ** 2)
        # debajo de la axila el brazo y el costado son dos hojas pegadas (en el mismo lugar del espacio): la del
        # brazo va pasando a seguirlo del todo y la del costado a no seguirlo nada
        # (las dos se separan parejo desde el fondo, sin quedarse juntas un tramo: (1 - t)^2. Con una curva que
        # arranca plana, las dos hojas salían juntas del fondo como una cresta)
        # Se mide desde el fondo del pliegue que le queda más cerca a cada punto (después de alisar, el fondo no
        # está a la misma altura de punta a punta: midiendo desde una altura fija, las dos hojas ya llegaban al
        # fondo con pesos distintos y todo el estirón caía en la tira que las une).
        top = np.full(n, roof)
        if at_roof.any():
            kd_ = kdtree.KDTree(int(at_roof.sum()))
            for i_, q_ in enumerate(jp[at_roof]):
                kd_.insert(q_, i_)
            kd_.balance()
            jt_ = jt[at_roof]
            low = np.nonzero(comp & (tm > float(jt_.min()) - 0.002))[0]
            top[low] = [jt_[kd_.find(co[i_])[1]] for i_ in low]
        fade = (1.0 - np.clip((tm - top) / SH_PLANE[2], 0.0, 1.0)) ** 2
        w = wt[:, limb].sum(1)
        w[comp] = np.where(armside, 1.0 - (1.0 - side_) * fade, side_ * fade)[comp]
        # ...y cada vez menos con la distancia al brazo: el plano solo mide de costado, y el frente del busto (a 12 cm
        # delante de la axila, pero a su misma altura de costado) seguía al brazo un 40 % hasta el borde de la zona,
        # donde se cortaba en seco: con el brazo arriba, un filo vertical en el top
        w[comp] *= sm(SH_FAR[1], SH_FAR[0], rho)[comp]
        # emparejado sobre la malla; el borde de la zona queda como está (afuera sigue igual)
        edge_out = ev[comp[ev[:, 0]] != comp[ev[:, 1]]]
        border = np.zeros(n, bool)
        border[edge_out.ravel()] = True
        inner = comp & ~border
        cnt = np.maximum(np.bincount(ec.ravel(), minlength=n).astype(float), 1.0)
        for _ in range(SH_ROUNDS):
            mean = (np.bincount(ec[:, 0], w[ec[:, 1]], n) + np.bincount(ec[:, 1], w[ec[:, 0]], n)) / cnt
            w[inner] = 0.5 * w[inner] + 0.5 * mean[inner]
        # entre qué huesos se reparte lo que no sigue al brazo: como estaba; donde no había nada, como los vecinos
        O = wt[:, other].copy()
        osum = O.sum(1)
        has = osum > 0.05
        O[has] /= osum[has][:, None]
        got = spread(O, has | ~comp, ec)
        O[~got] = 0.0
        # ...y emparejado (cada vértice, la media de sus vecinos): llenado solo por filas, el reparto quedaba a
        # manchas (un vértice con la clavícula, el de al lado con la columna) y la piel del hombro se picaba de puntitos
        # (solo cerca del brazo: más lejos, hacia el medio del pecho, los pesos quedan como los dio el cálculo
        # automático. Emparejados también ahí, cada vértice juntaba cinco o seis huesos con pesos chicos; al
        # recortar a cuatro caía uno distinto en cada vértice y, en la espera, el pecho se veía facetado)
        used = np.nonzero(O[comp].sum(0) > 0)[0]
        close = inner & ((rho < SH_NEAR) | (w > 1e-3))
        for _ in range(SH_ROUNDS):
            for k in used:
                mean = (np.bincount(ec[:, 0], O[ec[:, 1], k], n) + np.bincount(ec[:, 1], O[ec[:, 0], k], n)) / cnt
                O[close, k] = 0.5 * O[close, k] + 0.5 * mean[close]
        # Del torso, donde la piel ya sigue algo al brazo, quedan los tres huesos que más pesan en la zona: con el de
        # media rotación son cuatro, lo que admite cada vértice. Con más, al recortar a cuatro caía un hueso distinto
        # en cada vértice y la piel estirada quedaba dentada.
        top3 = np.argsort(-O[comp].sum(0))[:3]
        drop = np.ones(O.shape[1], bool)
        drop[top3] = False
        O[:, drop] *= (1.0 - sm(0.0, 0.1, w))[:, None]
        osum = O.sum(1)
        ok = osum > 1e-9
        O[ok] /= osum[ok][:, None]
        # Lo que sigue al brazo va al hueso del brazo de arriba. Con una pizca de antebrazo en un vértice que sigue poco al brazo, cut_bridges lo toma por un resto
        # de la mano pegado al cuerpo y le saca todo el brazo: quedaban vértices sueltos, clavados al torso, y al
        # levantar el brazo la axila se abría en astillas.
        lw = wt[:, limb].copy()
        upper = (lw.sum(1) < 1e-4) | comp        # (toda la zona: de ahí para abajo reparte hinge_weights)
        lw[upper] = 0.0
        lw[upper, limb.index(names.index(s_ + "Arm"))] = 1.0
        lw /= lw.sum(1)[:, None]
        # de "cuánto sigue al brazo" a los tres huesos: hasta la mitad, del torso al de media rotación; de ahí, al brazo
        idx = np.nonzero(comp)[0]
        w_ = np.where(ok, w, 1.0)[idx]
        # El hueso de media rotación va solo arriba y afuera del hombro (del lado opuesto al fondo de la axila). Ahí
        # la piel queda del lado de adentro del pliegue y, mezclando derecho torso y brazo, el hombro se hunde. En
        # la axila es al revés: la piel tiene que ir derecho del costado a la cara de abajo del brazo, y el hueso de
        # media rotación la sacaba hacia afuera en arco, como una aleta debajo del brazo.
        a_dir = (apex - J) / np.linalg.norm(apex - J)
        g_ = sm(-SH_HALF, SH_HALF, -((co - J) @ a_dir))[idx]
        m_ = g_ * (1 - np.abs(2 * w_ - 1))
        wt[idx] = 0.0
        wt[np.ix_(idx, limb)] = (w_ - 0.5 * m_)[:, None] * lw[idx]
        wt[idx, half] = m_
        wt[np.ix_(idx, other)] = (1 - w_ - 0.5 * m_)[:, None] * O[idx]
        if os.environ.get("MP_DIAG"):        # el fondo del pliegue, y el salto en el borde de la zona (afuera queda como estaba)
            print(f"      fondo del pliegue: {int(at_roof.sum())} aristas, de {jt[at_roof].min() * 100:.1f} a {jt[at_roof].max() * 100:.1f} cm a lo largo del brazo" if at_roof.any() else "      sin tira")
            inside_ = np.where(comp[edge_out[:, 0]], edge_out[:, 0], edge_out[:, 1])
            print(f"      borde de la zona: lo que sigue al brazo del lado de adentro, hasta {w[inside_].max():.2f} (del torso: {w[inside_][~armside[inside_]].max():.2f})")
        jump = np.abs(w[ec[:, 0]] - w[ec[:, 1]])
        per_cm = jump / np.maximum(np.linalg.norm(co[ec[:, 0]] - co[ec[:, 1]], axis=1), 1e-6) / 100.0
        report.append(f"{s_}: brazo de {L * 100:.1f} cm, zona de {int(comp.sum())} vértices ({int((comp & armside).sum())} del brazo), "
                      f"axila a {ARMPIT * L * 100:.1f} cm de la articulación (fondo en {np.round(apex, 3).tolist()}, plano hacia {np.round(nrm, 2).tolist()}); mayor salto entre vecinos {jump.max():.2f} "
                      f"({np.percentile(per_cm, 99):.2f} por cm en el 1 % más empinado)")
    # fuera de las dos zonas, lo que no es del brazo no lo sigue ni un poco
    part = wt[:, arms].sum(1) / np.maximum(wt.sum(1), 1e-9)
    stray = np.nonzero((part > 0) & (part < 0.5) & ~zone_any)[0]
    wt[np.ix_(stray, arms)] = 0.0
    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    for line in report:
        print("   " + line)
    print(f"   fuera de las zonas, pesos del brazo sacados a {len(stray)} vértices")
    changed = np.nonzero(np.abs(wt - before).max(1) > 1e-3)[0]
    for i in changed:
        for g in range(len(names)):
            if wt[i, g] > 1e-3:
                body.vertex_groups[g].add([int(i)], float(wt[i, g]), "REPLACE")
            elif before[i, g] > 0:
                body.vertex_groups[g].remove([int(i)])
    return len(changed)


def base_image(body):
    """La imagen que entra al color del material: si trae también relieve y brillo, va la que llega a Base Color,
    aunque haya nodos en el medio (una mezcla con el color de los vértices, por ejemplo)."""
    nodes = body.active_material.node_tree.nodes
    for n in nodes:
        if n.type == "BSDF_PRINCIPLED":
            todo, seen = [k.from_node for k in n.inputs["Base Color"].links], set()
            while todo:
                m = todo.pop(0)
                if m.name in seen:
                    continue
                seen.add(m.name)
                if m.type == "TEX_IMAGE" and m.image:
                    return m.image
                todo += [k.from_node for i in m.inputs for k in i.links]
    return next(n.image for n in nodes if n.type == "TEX_IMAGE" and n.image)


def vertex_colors(body):
    """El color de la textura en cada vértice (el de su primer UV)."""
    me = body.data
    img = base_image(body)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    first = np.zeros(len(me.vertices), np.int64)
    first[vi[::-1]] = np.arange(len(vi))[::-1]
    u = uv[first]
    x = np.clip((u[:, 0] % 1.0) * w, 0, w - 1).astype(int)
    y = np.clip((u[:, 1] % 1.0) * h, 0, h - 1).astype(int)
    return px[y, x, :3]


def cut_bridges(body, arm) -> tuple:
    """Corta los puentes de la malla: donde una mano está pegada al short o al muslo, o un pie al otro, hay caras
    que unen dos partes que se mueven por separado y al caminar se estiraban en tiras (parecía que llevaba un palito
    en cada mano). Primero cada vértice que mueven el antebrazo o la mano queda de un lado o del otro (o es del
    brazo entero, o no es del brazo). Después se borran las caras con un vértice de cada lado, y las que mezclan las
    dos piernas; también lo que quedó del lado del cuerpo metido en el lugar de la mano (pedacitos de dedos pegados
    al muslo). Los agujeros que quedan se tapan (las tapas toman el UV del borde). Devuelve (vértices decididos,
    caras borradas, vértices de restos de dedos, tapas)."""
    me = body.data
    names = [g.name for g in body.vertex_groups]
    index = {n: i for i, n in enumerate(names)}
    wt = np.zeros((len(me.vertices), len(names)), np.float32)
    for v in me.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    before = wt.copy()

    def cols(*bones):
        return [index[b] for b in bones if b in index]

    for s in ("Left", "Right"):
        chain = cols(s + "Arm", s + "ForeArm", s + "Hand")
        low = wt[:, cols(s + "ForeArm", s + "Hand")].sum(1)
        rest = wt.sum(1) - wt[:, chain].sum(1)
        of_arm = (low > 0.5 * np.maximum(wt.sum(1), 1e-9)) & (rest > 1e-4)
        keep = np.zeros(len(names), bool)
        keep[chain] = True
        wt[np.ix_(of_arm, ~keep)] = 0.0
        not_arm = (low > 1e-4) & (wt[:, chain].sum(1) < 0.5 * np.maximum(wt.sum(1), 1e-9))
        wt[np.ix_(not_arm, keep)] = 0.0
    wt /= np.maximum(wt.sum(1), 1e-9)[:, None]
    decided = np.nonzero(np.abs(wt - before).max(1) > 1e-3)[0]
    for i in decided:
        for g in range(len(names)):
            if wt[i, g] > 1e-4:
                body.vertex_groups[g].add([int(i)], float(wt[i, g]), "REPLACE")
            elif before[i, g] > 0:
                body.vertex_groups[g].remove([int(i)])
    low = {s: wt[:, cols(s + "ForeArm", s + "Hand")].sum(1) for s in ("Left", "Right")}
    arm_ = {s: wt[:, cols(s + "Arm", s + "ForeArm", s + "Hand")].sum(1) for s in ("Left", "Right")}
    leg = {s: wt[:, cols(s + "UpLeg", s + "Leg", s + "Foot", s + "ToeBase")].sum(1) for s in ("Left", "Right")}

    def is_bridge(f) -> bool:      # (se usa antes de borrar nada: v.index todavía es el de la malla)
        ids = [v.index for v in f.verts]
        if leg["Left"][ids].max() > 0.5 and leg["Right"][ids].max() > 0.5:
            return True
        return any(low[s][ids].max() > 0.5 and arm_[s][ids].min() < 0.5 for s in ("Left", "Right"))

    # Restos de dedos: las puntas de los dedos estaban metidas en el short y, cortado el puente, quedaban pegadas a
    # él como bultitos de color piel. Son islas chicas de vértices de color piel que no son del brazo, cerca de
    # donde cuelga la mano (la piel del muslo es una isla enorme: no entra).
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    col = vertex_colors(body)
    skin = (col[:, 0] - col[:, 1] > 0.2) & (arm_["Left"] < 0.5) & (arm_["Right"] < 0.5)
    near = np.zeros(len(co), bool)
    for s in ("Left", "Right"):
        pts = [hd[s + "ForeArm"], hd[s + "Hand"], tip(arm, s + "Hand")]
        pts[-1] = pts[-1] + (pts[-1] - pts[-2]) * 0.25
        for a_, b_ in zip(pts, pts[1:]):
            ab = b_ - a_
            t = np.clip(((co - a_) @ ab) / float(ab @ ab), 0.0, 1.0)
            near |= np.linalg.norm(co - (a_ + t[:, None] * ab), axis=1) < FINGERS
    ev = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ev)
    ev = ev.reshape(-1, 2)
    ev = ev[skin[ev[:, 0]] & skin[ev[:, 1]]]
    link = {}
    for i, j in ev:
        link.setdefault(int(i), []).append(int(j))
        link.setdefault(int(j), []).append(int(i))
    stub = np.zeros(len(co), bool)
    seen = np.zeros(len(co), bool)
    for start in np.nonzero(skin & near)[0]:
        if seen[start]:
            continue
        # (la isla entera, siempre: cortando la búsqueda a medio recorrer una isla grande, la piel del muslo, quedaban
        # pedazos encerrados entre lo ya visto que después pasaban por islas chicas y se borraban)
        comp, queue = [], [int(start)]
        seen[start] = True
        while queue:
            i = queue.pop()
            comp.append(i)
            for j in link.get(i, ()):
                if not seen[j]:
                    seen[j] = True
                    queue.append(j)
        if len(comp) <= STUB_MAX:
            stub[comp] = True
    bm = bmesh.new()
    bm.from_mesh(me)
    orig = keep_index(bm)      # (se borran vértices: de acá en más, el índice de cada uno sale de esta capa)
    doomed = [f for f in bm.faces if is_bridge(f)]
    n_cut = len(doomed)
    caps = 0
    if doomed or stub.any():
        gone = [v for v in bm.verts if stub[v[orig]]]
        rim = {e for f in doomed for e in f.edges} | {e for v in gone for f in v.link_faces for e in f.edges}
        bmesh.ops.delete(bm, geom=doomed, context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[v for v in gone if v.is_valid], context="VERTS")
        drop_wires(bm, rim)
        # a qué parte pertenece cada vértice: 1 y 2 los brazos, 3 y 4 las piernas, 0 el resto
        part = np.zeros(len(wt), np.int8)
        part[leg["Left"] > 0.5] = 3
        part[leg["Right"] > 0.5] = 4
        part[arm_["Left"] > 0.5] = 1
        part[arm_["Right"] > 0.5] = 2
        caps = fill_split(bm, [e for e in rim if e.is_valid and e.is_boundary], part, orig, col=col)
        bm.to_mesh(me)
    bm.free()
    me.validate()
    me.update()
    return len(decided), n_cut, int(stub.sum()), caps


def seg_dist(p, a, b):
    """Distancia (m) de cada punto de p al segmento a-b."""
    ab = b - a
    t = np.clip(((p - a) @ ab) / float(ab @ ab), 0.0, 1.0)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


def grow(mask, n: int):
    """La máscara agrandada n texels (vecinos de lado y de esquina)."""
    for _ in range(n):
        p = np.pad(mask, 1)
        mask = (p[:-2, :-2] | p[:-2, 1:-1] | p[:-2, 2:] | p[1:-1, :-2] | p[1:-1, 1:-1] | p[1:-1, 2:]
                | p[2:, :-2] | p[2:, 1:-1] | p[2:, 2:])
    return mask


def zone_texels(body, arm, lines, radius, of_arm=False):
    """Los texels de la textura de color que caen en las caras que no son de ningún brazo (con of_arm, en las que
    son de un brazo; con of_arm=None, en todas) y están a menos de
    `radius` (m) de los segmentos `lines`, cada uno con el punto de la superficie que le toca. Devuelve None si no
    hay ninguno, o un objeto con: me (la malla), img, px (alto x ancho x 4, como los da la imagen), w, h; uv (por
    loop: se puede cambiar y volver a escribir en la malla), tl (los loops de cada triángulo), P (los vértices de
    cada triángulo, en el mundo), area3 (m2 de cada triángulo); reach(p) (a cuánto queda cada punto de las líneas);
    raster(t) (los texels cuyo centro cae en el triángulo t); owner (el triángulo de la zona dueño de cada texel,
    -1 si ninguno); ty, tx (fila y columna de cada texel de la zona), tt (su triángulo), tp (su punto); flat (los
    triángulos de la zona con el UV en un solo punto: las tapas)."""
    me = body.data
    img = base_image(body)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    nv = len(me.vertices)
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    W = np.array(body.matrix_world)
    co = co.reshape(-1, 3).astype(np.float64) @ W[:3, :3].T + W[:3, 3]
    arms = {g.index for g in body.vertex_groups if g.name.endswith(("Arm", "Hand"))}
    armw = np.zeros(nv, np.float32)
    for v in me.vertices:
        tot = sum(e.weight for e in v.groups)
        if tot > 1e-9:
            armw[v.index] = sum(e.weight for e in v.groups if e.group in arms) / tot

    def reach(p):       # a cuánto queda cada punto de las líneas
        return np.min([seg_dist(p, a_, b_) for a_, b_ in lines], axis=0)

    me.calc_loop_triangles()
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tl = tl.reshape(-1, 3)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2).astype(np.float64)
    tv = vi[tl]
    P = co[tv]
    area3 = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    pick = np.ones(len(tv), bool) if of_arm is None else ((armw[tv].min(1) >= 0.5) if of_arm else (armw[tv].max(1) < 0.5))
    cand = np.nonzero(pick & (reach(co)[tv].min(1) < radius))[0]

    def raster(t):
        """Los texels cuyo centro cae en el triángulo t: (filas, columnas, pesos de sus tres vértices)."""
        q = uv[tl[t]] * (w, h)
        x0, x1 = int(np.floor(q[:, 0].min())), int(np.ceil(q[:, 0].max()))
        y0, y1 = int(np.floor(q[:, 1].min())), int(np.ceil(q[:, 1].max()))
        (ax, ay), (bx, by), (cx, cy) = q
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if x1 <= x0 or y1 <= y0 or abs(den) < 1e-9:
            return None
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        w2 = 1.0 - w0 - w1
        ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (gx > 0) & (gx < w) & (gy > 0) & (gy < h)
        if not ok.any():
            return None
        return (gy[ok] - 0.5).astype(np.int64), (gx[ok] - 0.5).astype(np.int64), w0[ok], w1[ok], w2[ok]

    owner = np.full((h, w), -1, np.int32)
    ys, xs, ts, ps, flat = [], [], [], [], []
    for t in cand:
        if np.ptp(uv[tl[t]] * (w, h), axis=0).max() > 30.0 + 4000.0 * np.sqrt(area3[t]):     # (estirado en el atlas: no es dueño de lo que cruza)
            continue
        r = raster(t)
        if r is None:
            if np.ptp(uv[tl[t]] * (w, h), axis=0).max() < 0.05:     # el UV en un solo punto: una tapa
                flat.append(int(t))
            continue
        yy, xx, w0, w1, w2 = r
        free = owner[yy, xx] < 0
        if not free.any():
            continue
        yy, xx = yy[free], xx[free]
        owner[yy, xx] = t
        ys.append(yy)
        xs.append(xx)
        ts.append(np.full(len(yy), t, np.int64))
        ps.append(w0[free, None] * P[t, 0] + w1[free, None] * P[t, 1] + w2[free, None] * P[t, 2])
    if not ys:
        return None
    return SimpleNamespace(me=me, img=img, px=px, w=w, h=h, uv=uv, tl=tl, P=P, area3=area3, reach=reach, raster=raster,
                           owner=owner, ty=np.concatenate(ys), tx=np.concatenate(xs), tt=np.concatenate(ts),
                           tp=np.concatenate(ps), flat=np.array(flat, np.int64))


def repaint(body, z, idx, paint, tag="") -> None:
    """Escribe en todas las texturas del material (color, relieve y brillo: las del mismo tamaño) los texels `idx` de
    la zona `z` (zone_texels) con lo que devuelve paint(a) para cada imagen `a` (alto x ancho x 4). Lo que no es de
    ningún triángulo y queda pegado a lo repintado (el relleno entre isla e isla del atlas) toma también el color
    nuevo: si no, en las costuras asomaría un hilito del color de antes. Para saber qué texels tienen dueño alcanza
    con los triángulos que pasan cerca de lo repintado. Cada textura queda como imagen nueva (así el exportador
    escribe estos píxeles y no el archivo que vino), en tiny_meshy<N>_pesos_textura<tag><k>.png."""
    w, h, uv, tl, ty, tx = z.w, z.h, z.uv, z.tl, z.ty, z.tx
    nodes = body.active_material.node_tree.nodes
    tmask = np.zeros((h, w), bool)
    tmask[ty[idx], tx[idx]] = True
    near = grow(tmask, 3)
    sat = np.zeros((h + 1, w + 1), np.int64)
    sat[1:, 1:] = near.cumsum(0).cumsum(1)
    q = uv[tl] * (w, h)
    x0 = np.clip(np.floor(q[..., 0].min(1)).astype(int), 0, w)
    x1 = np.clip(np.ceil(q[..., 0].max(1)).astype(int), 0, w)
    y0 = np.clip(np.floor(q[..., 1].min(1)).astype(int), 0, h)
    y1 = np.clip(np.ceil(q[..., 1].max(1)).astype(int), 0, h)
    owned = z.owner >= 0
    for t in np.nonzero(sat[y1, x1] - sat[y0, x1] - sat[y1, x0] + sat[y0, x0] > 0)[0]:
        r = z.raster(t)
        if r is not None:
            owned[r[0], r[1]] = True
    images = [base_image(body)]
    for n in nodes:
        if n.type == "TEX_IMAGE" and n.image and n.image not in images and tuple(n.image.size) == (w, h):
            images.append(n.image)
    for k, old in enumerate(images):
        a = np.empty(w * h * 4, np.float32)
        old.pixels.foreach_get(a)
        a = a.reshape(h, w, 4)
        a[ty[idx], tx[idx]] = paint(a)
        filled = tmask.copy()
        for _ in range(2):
            ey, ex = np.nonzero(grow(filled, 1) & ~filled & ~owned)
            if not len(ey):
                break
            acc, cnt = np.zeros((len(ey), 4), np.float32), np.zeros(len(ey), np.float32)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = np.clip(ey + dy, 0, h - 1), np.clip(ex + dx, 0, w - 1)
                    ok = filled[yy, xx]
                    acc[ok] += a[yy[ok], xx[ok]]
                    cnt[ok] += 1
            a[ey, ex] = acc / cnt[:, None]
            filled[ey, ex] = True
        new = bpy.data.images.new(f"pesos{tag}_{k}", w, h, alpha=False)
        new.colorspace_settings.name = old.colorspace_settings.name
        new.pixels.foreach_set(a.ravel())
        new.filepath_raw = str(D / f"tiny_meshy{MODELO}_pesos_textura{tag}{k or ''}.png")
        new.file_format = "PNG"
        new.save()
        for n in nodes:
            if n.type == "TEX_IMAGE" and n.image == old:
                n.image = new


def tidy_uv(body, arm) -> tuple:
    """Ordena el mapeo de los triángulos que no tienen textura propia, alrededor de cada brazo de arriba (a menos de
    7 cm de su hueso: donde trabajan los repintados). Dos clases:
      - los que en el atlas ocupan menos de medio texel (ningún centro de texel cae adentro) y caen en un color
        pálido. El atlas de Meshy tiene islitas de menos de un píxel en los pliegues, pintadas de rosa casi blanco;
        como no son dueñas de ningún texel, ningún repintado las alcanzaba, y en el borde de la cara de adentro del
        brazo se veían como un arco de rayitas blancas (más notorio con la piel estirada);
      - los que tienen las esquinas en lugares lejanos del atlas (dibujan un diente con lo que haya en el camino y,
        al repintar, "ocupan" una franja que es de otras partes del cuerpo).
    Las dos pasan a un solo texel, el de su primera esquina: quedan como las tapas, y cada paso de repintado les da
    después su color. Devuelve (pálidos de menos de un texel, estirados)."""
    me = body.data
    me.calc_loop_triangles()
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tl = tl.reshape(-1, 3)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    img = base_image(body)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    W = np.array(body.matrix_world)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64) @ W[:3, :3].T + W[:3, 3]
    P = co[vi[tl]]
    area3 = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    q = uv[tl].astype(np.float64) * (w, h)
    area2 = 0.5 * np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1]))
    extent = np.ptp(q, axis=1).max(1)
    hd = heads(arm)
    cen = P.mean(1)
    zone = np.zeros(len(tl), bool)
    for s_ in ("Left", "Right"):
        if s_ + "Arm" in hd:
            J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
            zone |= seg_dist(cen, J, E + (E - J) * 0.1) < 0.07
    c0 = px[np.clip(q[:, 0, 1].astype(int), 0, h - 1), np.clip(q[:, 0, 0].astype(int), 0, w - 1), :3]
    pale = (c0[:, 0] - c0[:, 1] < 0.22) & (c0.max(1) > 0.5)
    tiny = zone & (extent >= 1e-4) & (extent < 3.0) & (area2 < 0.5) & (area3 > 1e-12) & pale
    wild = zone & (extent > 30.0 + 4000.0 * np.sqrt(area3))
    for t in np.nonzero(tiny | wild)[0]:
        uv[tl[t]] = uv[tl[t][0]]
    if (tiny | wild).any():
        me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    return int(tiny.sum()), int(wild.sum())


APEX = {}               # por lado (1 o -1): el fondo de la axila, en el mundo (shoulder_weights)
PAGE_UV = {}            # por lado (1 o -1): el texel de piel que llevan las tapas del brazo (clean_inner_arm); el costado usa el mismo


def clean_inner_arm(body, arm) -> tuple:
    """La textura de la cara de adentro de los brazos. Con los brazos pegados al cuerpo, Meshy pintó esa cara con lo
    que tenía al lado: vetas blancas del top, la sombra oscura de la unión y manchas; con el brazo levantado se veía
    sucia. Acá, en cada brazo de arriba, los texels de la cara de adentro (INNER_TEX: desde qué ángulo alrededor del
    hueso, 0 afuera y 180 adentro, y del todo desde cuál) toman el valor limpio de la piel de afuera del mismo brazo a
    su misma altura (la mediana por tramos de 1,5 cm, seguida a lo largo), en todas las texturas del material (color,
    relieve y brillo). La tapa de la axila del lado del brazo pasa entera a un texel ya repintado de la altura de
    su medio (con un texel por triángulo se veía a cuadritos). Va antes de shoulder_weights: todavía se sabe qué
    caras son del brazo (después, cerca
    del hombro, los pesos pasan de a poco). Devuelve (texels repintados, triángulos de tapa cambiados)."""
    hd = heads(arm)
    sides = [s_ for s_ in ("Left", "Right") if s_ + "Arm" in hd]
    z = zone_texels(body, arm, [(hd[s_ + "Arm"], hd[s_ + "ForeArm"] + (hd[s_ + "ForeArm"] - hd[s_ + "Arm"]) * 0.1) for s_ in sides],
                    0.07, of_arm=True)
    if z is None:
        return 0, 0
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    ty, tx, tp = z.ty, z.tx, z.tp
    mix = np.zeros(len(ty))             # cuánto se repinta cada texel
    binof = np.full(len(ty), -1)        # su tramo a lo largo del brazo (de los dos brazos, seguidos)
    frac = np.zeros(len(ty))            # y dónde cae dentro del tramo
    good = np.zeros(len(ty), bool)      # los texels limpios de referencia
    step, nb, base = 0.015, 0, 0
    flat_at = {}                        # por tapa: (lado, a qué altura del brazo está)
    fc = z.P[z.flat].mean(1) if len(z.flat) else np.zeros((0, 3))
    for s_ in sides:
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        L = float(np.linalg.norm(E - J))
        ax = (E - J) / L
        sx = 1.0 if J[0] > 0 else -1.0
        out = np.array([sx, 0.0, 0.0])
        out = out - ax * float(out @ ax)
        out /= np.linalg.norm(out)
        fr = np.cross(ax, out)
        tm = (tp - J) @ ax
        rv = tp - J - tm[:, None] * ax
        th = np.degrees(np.abs(np.arctan2(rv @ fr, rv @ out)))
        mine = (tp[:, 0] * sx > 0.02) & (tm > 0.15 * L) & (tm < 1.1 * L) & (np.linalg.norm(rv, axis=1) < 0.07)
        nb = int(np.ceil(1.1 * L / step)) + 1
        pos = np.clip(tm / step, 0, nb - 1.001)
        binof[mine] = base + np.floor(pos[mine]).astype(int)
        frac[mine] = (pos - np.floor(pos))[mine]
        mix[mine] = (sm(INNER_TEX[0], INNER_TEX[1], th) * sm(0.2 * L, 0.3 * L, tm) * sm(1.08 * L, 0.95 * L, tm))[mine]
        # ...y lo que rodea a la tapa nueva (hasta 1,2 cm), a cualquier ángulo: en el borde de donde el brazo estaba
        # pegado quedaban rayitas blancas del top, un arco de puntos claros en la cara de adentro del brazo
        fmine = fc[:, 0] * sx > 0.02
        if fmine.any():
            kdf = kdtree.KDTree(int(fmine.sum()))
            for k, q in enumerate(fc[fmine]):
                kdf.insert(q, k)
            kdf.balance()
            cand_ = np.nonzero(mine & (tm > 0.27 * L))[0]
            near = np.array([kdf.find(q)[2] for q in tp[cand_]])
            mix[cand_] = np.maximum(mix[cand_], sm(0.012, 0.005, near))
        good |= mine & (th < 75.0)
        for k in range(len(fc)):
            if fc[k, 0] * sx > 0.02:
                flat_at[k] = (s_, float((fc[k] - J) @ ax))
        base += nb
    idx = np.nonzero(mix > 0.02)[0]
    if not len(idx):
        return 0, 0
    ref_bins = np.unique(binof[good])

    def paint(a):
        vals = a[ty, tx].astype(np.float64)
        ref = np.zeros((base + 1, 4))
        have = np.zeros(base + 1, bool)
        for b in ref_bins:
            m = good & (binof == b)
            if int(m.sum()) >= 40:
                ref[b], have[b] = np.median(vals[m], axis=0), True
        known = np.nonzero(have)[0]
        for b in np.nonzero(~have)[0]:          # (un tramo sin referencia: la del tramo con referencia más cercano)
            ref[b] = ref[known[np.abs(known - b).argmin()]]
        b0 = binof[idx]
        target = ref[b0] + frac[idx, None] * (ref[np.minimum(b0 + 1, base)] - ref[b0])
        return (vals[idx] + mix[idx, None] * (target - vals[idx])).astype(np.float32)

    repaint(body, z, idx, paint, tag="_brazo")
    # las tapas: cada triángulo, al texel más repintado de su lado que tenga más cerca a lo largo del brazo
    moved = 0
    full = idx[mix[idx] > 0.98]
    if len(z.flat) and len(full):
        for s_ in sides:
            J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
            ax = (E - J) / float(np.linalg.norm(E - J))
            sx = 1.0 if J[0] > 0 else -1.0
            cand = full[tp[full, 0] * sx > 0.02]
            if not len(cand):
                continue
            ct = (tp[cand] - J) @ ax
            order = np.argsort(ct)
            ct, cand = ct[order], cand[order]
            mine = [k for k, (side, _at) in flat_at.items() if side == s_]
            if not mine:
                continue
            j = cand[min(int(np.searchsorted(ct, float(np.median([flat_at[k][1] for k in mine])))), len(cand) - 1)]
            z.uv[z.tl[z.flat[mine]].ravel()] = ((tx[j] + 0.5) / z.w, (ty[j] + 0.5) / z.h)
            PAGE_UV[sx] = ((tx[j] + 0.5) / z.w, (ty[j] + 0.5) / z.h)
            moved += len(mine)
        z.me.uv_layers.active.data.foreach_set("uv", z.uv.astype(np.float32).ravel())
    return len(idx), moved


def cut_armhole(body, arm) -> dict:
    """La sisa del top bajo cada axila, en los triángulos de un solo color (las tapas y las islitas de tidy_uv). La
    regla es una sola: lo que sigue al brazo más que el medio de STRETCH es piel; lo demás queda como estaba (la
    tapa del costado, tela). En la textura esa línea la pinta clean_stretch; en los triángulos de un solo color el
    borde caería en escalera, triángulo por triángulo (y con el brazo arriba esa piel se estira tres veces: un borde
    roto). Acá la malla se corta justo por esa línea: cada arista de esos triángulos que la cruza se parte en el
    cruce. Va después de shoulder_weights. Deja en la malla el atributo "sisa" (cuánto sigue al brazo menos el
    umbral; 9 fuera de la zona). Devuelve, por lado: vértices de la zona, aristas partidas."""
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    co = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]
    hd = heads(arm)
    names = [g.name for g in body.vertex_groups]
    full = [i for i, nm in enumerate(names) if nm.endswith(("Arm", "Hand")) and not nm.endswith(HALF["Arm"])]
    half = [i for i, nm in enumerate(names) if nm.endswith(HALF["Arm"])]
    wv = np.zeros(n)
    for v in me.vertices:
        tot = sum(e.weight for e in v.groups)
        if tot > 1e-9:
            wv[v.index] = sum(e.weight * (1.0 if e.group in full else 0.5 if e.group in half else 0.0) for e in v.groups) / tot
    val = np.full(n, 9.0, np.float32)
    info = {}
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        ax = (E - J) / float(np.linalg.norm(E - J))
        sx = 1.0 if J[0] > 0 else -1.0
        near = (co[:, 0] * sx > 0.02) & ((co - J) @ ax > -0.01) & (seg_dist(co, J, J + (E - J) * 0.6) < SH_ZONE[2])
        val[near] = (wv - 0.5 * (STRETCH[0] + STRETCH[1]))[near]
        info[s_] = [int(near.sum()), 0]
    att = me.attributes.get("sisa") or me.attributes.new("sisa", "FLOAT", "POINT")
    att.data.foreach_set("value", val)
    # el corte: cada arista de la tapa que cruza la línea se parte en el cruce, y cada cara, por sus dos cruces
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.verts.layers.float["sisa"]
    uvl = bm.loops.layers.uv.active
    news = set()
    for e in list(bm.edges):
        a, b = e.verts
        va, vb = a[lay], b[lay]
        if va > 8.0 or vb > 8.0 or (va < 0) == (vb < 0):
            continue
        # (solo las aristas de caras de la tapa: las de un solo color, con el UV en un punto)
        if not any(max((lp[uvl].uv - f.loops[0][uvl].uv).length for lp in f.loops) < 1e-6 for f in e.link_faces):
            continue
        fac = min(max(va / (va - vb), 0.08), 0.92)
        side_ = "Left" if (W @ np.append(np.array(a.co), 1.0))[0] > 0 else "Right"
        _ne, nv = bmesh.utils.edge_split(e, a, fac)
        nv[lay] = 0.0
        news.add(nv)
        if side_ in info:
            info[side_][1] += 1
    todo = [f for f in bm.faces if len(f.verts) > 3]
    while todo:
        f = todo.pop()
        vs = list(f.verts)
        hit = [i for i, v in enumerate(vs) if v in news]
        if len(vs) < 4 or not hit:
            continue
        if len(hit) >= 2 and (hit[1] - hit[0]) % len(vs) not in (1, len(vs) - 1):
            got = bmesh.utils.face_split(f, vs[hit[0]], vs[hit[1]])
        else:           # una cara vecina con un vértice nuevo en medio de un lado: se une con el de enfrente
            got = bmesh.utils.face_split(f, vs[hit[0]], vs[(hit[0] + 2) % len(vs)])
        todo += [q for q in (f, got[0]) if q is not None and q.is_valid and len(q.verts) > 3]
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me)
    bm.free()
    me.update()
    return {k: tuple(v) for k, v in info.items()}


def clean_side(body, arm) -> tuple:
    """El costado del torso bajo cada axila: la tapa nueva y la franja de 1,2 cm que la rodea, que estaba contra el
    brazo (Meshy la pintó con la sombra de la unión y con piel corrida sobre la tela). La tapa se había pintado
    triángulo por triángulo según el borde más cercano: el paso del top a la piel quedaba dentado, y al correr o
    levantar el brazo se veía un parche rosado de borde roto sobre el top. Acá, de cada lado, cada punto mira qué
    tiene alrededor (hasta 3 cm de la tapa; pesa más lo más cercano): donde manda la tela pasa al color limpio de la
    tela y donde manda la piel, al de la piel (la mediana de cada uno alrededor), en todas las texturas del material,
    emparejando hacia afuera con lo que había. Así el borde entre el top y la piel sigue la sisa (la axila queda de
    piel, el costado de tela) y sale parejo. Va después de afinar la malla (cada triángulo de la tapa lleva un solo
    color). Devuelve (texels repintados, triángulos de tapa cambiados)."""
    hd = heads(arm)
    lines = []
    for s_ in ("Left", "Right"):
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        ax = (E - J) / float(np.linalg.norm(E - J))
        lines.append((J + ax * (ARMPIT * float(np.linalg.norm(E - J)) - 0.01), J + ax * 0.6 * float(np.linalg.norm(E - J))))
    z = zone_texels(body, arm, lines, 0.07)
    if z is None or not len(z.flat):
        return 0, 0
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    ty, tx, tp = z.ty, z.tx, z.tp
    fc = z.P[z.flat].mean(1)                # el centro de cada triángulo de tapa
    # cuáles son de la tapa del costado (los que tienen algún vértice nuevo de ese lado: mark_fresh)
    vi_ = np.empty(len(z.me.loops), np.int32)
    z.me.loops.foreach_get("vertex_index", vi_)
    fs = fresh_marks(body)[vi_[z.tl[z.flat]]]
    # Todo se mide desde la tapa del costado (los triángulos con algún vértice en ella), no desde cualquier triángulo
    # de un solo color: las islitas que ordena tidy_uv están por toda la zona y, midiendo desde ellas, la franja que
    # se repinta llegaba hasta el pelo que cuelga al lado.
    of_patch = (fs < -0.25).any(1)
    if not of_patch.any():
        return 0, 0
    kd = kdtree.KDTree(int(of_patch.sum()))
    for k, q in enumerate(fc[of_patch]):
        kd.insert(q, k)
    kd.balance()
    dist = np.array([kd.find(q)[2] for q in tp])
    fdist = np.array([kd.find(q)[2] for q in fc])
    c = z.px[ty, tx, :3]
    cloth = (c.max(1) - c.min(1) < 0.14) & (c.max(1) > 0.55)
    skin = c[:, 0] - c[:, 1] > 0.24          # (la piel de verdad: el pelo, que cuelga al lado, da 0,15 a 0,2)
    mix = np.zeros(len(ty))                 # cuánto se repinta cada texel
    to_cloth = np.zeros(len(ty))            # y hacia qué: 1 la tela, 0 la piel
    ref = {}                                # por lado: los texels de referencia de la tela y de la piel
    flat_uv = []
    for sx in (1.0, -1.0):
        mine, fmine = tp[:, 0] * sx > 0.02, (fc[:, 0] * sx > 0.02) & (fdist < 0.012)
        ring = mine & (dist > 0.012) & (dist < 0.03)
        if not fmine.any() or int((ring & skin).sum()) < 50:
            continue
        src = np.nonzero(mine & (dist < 0.03) & (cloth | skin))[0]
        src = src[::max(len(src) // 6000, 1)]
        sp, sc = tp[src], cloth[src].astype(np.float64)

        def cover(q):           # cuánta tela hay alrededor de cada punto (0 piel, 1 tela): pesa más lo más cercano
            out = np.empty(len(q))
            for k0 in range(0, len(q), 64):
                d2 = ((q[k0:k0 + 64, None, :] - sp[None, :, :]) ** 2).sum(2)
                wgt = np.exp(-d2 / (2 * 0.006 ** 2)) + 1e-12
                out[k0:k0 + 64] = (wgt * sc).sum(1) / wgt.sum(1)
            return out

        band = mine & (dist <= 0.012)
        mix[band] = sm(0.012, 0.006, dist[band])
        to_cloth[band] = sm(0.4, 0.6, cover(tp[band]))
        ref[sx] = (np.nonzero(ring & cloth)[0], np.nonzero(ring & skin)[0], band)
        # las tapas: cada triángulo, a un texel de referencia (el más parecido a la mediana) de la tela o de la piel
        # (la tapa, toda de tela: el costado del top. La parte que sigue al brazo, la axila, pasa después a piel,
        # con la malla cortada por esa línea: cut_armhole y clean_stretch. Los triángulos de un solo color de
        # alrededor, como lo que tienen cerca; la piel, con el tono de la tapa del brazo)
        low = np.zeros(len(fc), bool)
        low[fmine] = np.where(of_patch[fmine], True, cover(fc[fmine]) > 0.5)
        for want_cloth in (True, False):
            pool = ref[sx][0 if want_cloth else 1]
            tris = np.nonzero(fmine & (low == want_cloth))[0]
            if not len(pool) or not len(tris):
                continue
            j = pool[np.abs(c[pool] - np.median(c[pool], axis=0)).sum(1).argmin()]
            uv_ = ((tx[j] + 0.5) / z.w, (ty[j] + 0.5) / z.h)
            if not want_cloth and PAGE_UV.get(sx) is not None:
                uv_ = PAGE_UV[sx]
            flat_uv.append((z.flat[tris], uv_))
    idx = np.nonzero(mix > 0.02)[0]
    if len(idx):
        def paint(a):
            vals = a[ty, tx].astype(np.float64)
            out = vals[idx].copy()
            for cl, sk, band in ref.values():
                m = band[idx]
                c_ref = np.median(vals[cl], axis=0) if len(cl) else np.median(vals[sk], axis=0)
                target = to_cloth[idx][m, None] * c_ref + (1.0 - to_cloth[idx][m, None]) * np.median(vals[sk], axis=0)
                out[m] = vals[idx][m] + mix[idx][m, None] * (target - vals[idx][m])
            return out.astype(np.float32)

        repaint(body, z, idx, paint, tag="_costado")
    moved = 0
    for tris, uv_ in flat_uv:
        z.uv[z.tl[tris].ravel()] = uv_
        moved += len(tris)
    if moved:
        z.me.uv_layers.active.data.foreach_set("uv", z.uv.astype(np.float32).ravel())
    return len(idx), moved


def uv_coverage(me, w: int, h: int):
    """Qué texels usa la malla: los que tienen el centro dentro de algún triángulo en UV (alto x ancho, bool). Los
    triángulos se agrupan por tamaño y cada grupo se resuelve de una vez."""
    me.calc_loop_triangles()
    tl = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    q = uv.reshape(-1, 2).astype(np.float64)[tl.reshape(-1, 3)] * (w, h)          # (T, 3, 2)
    x0 = np.floor(q[..., 0].min(1)).astype(np.int64)
    y0 = np.floor(q[..., 1].min(1)).astype(np.int64)
    size = np.maximum(np.ceil(q[..., 0].max(1)).astype(np.int64) - x0, np.ceil(q[..., 1].max(1)).astype(np.int64) - y0)
    (ax, ay), (bx, by), (cx, cy) = q[:, 0].T, q[:, 1].T, q[:, 2].T
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    own = np.zeros((h, w), bool)
    lo = 0
    for cap in (2, 4, 8, 16, 32, 64, 128, 256, 512, 1 << 20):
        sel = np.nonzero((size > lo) & (size <= cap) & (np.abs(den) > 1e-9))[0]
        lo = cap
        if not len(sel):
            continue
        side = int(min(cap, size[sel].max()))
        batch = max(int(2_000_000 // (side * side)), 1)
        off = np.arange(side) + 0.5
        for k0 in range(0, len(sel), batch):
            t = sel[k0:k0 + batch]
            gx = x0[t, None, None] + off[None, None, :]
            gy = y0[t, None, None] + off[None, :, None]
            d_ = den[t, None, None]
            w0 = ((by[t] - cy[t])[:, None, None] * (gx - cx[t, None, None]) + (cx[t] - bx[t])[:, None, None] * (gy - cy[t, None, None])) / d_
            w1 = ((cy[t] - ay[t])[:, None, None] * (gx - cx[t, None, None]) + (ax[t] - cx[t])[:, None, None] * (gy - cy[t, None, None])) / d_
            ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (1.0 - w0 - w1 >= -1e-6) & (gx > 0) & (gx < w) & (gy > 0) & (gy < h)
            yy = np.broadcast_to(gy, ok.shape)[ok]
            xx = np.broadcast_to(gx, ok.shape)[ok]
            own[(yy - 0.5).astype(np.int64), (xx - 0.5).astype(np.int64)] = True
    return own


def fill_atlas(body, reach: int = 16) -> int:
    """Rellena el fondo de las texturas del material (color, relieve y brillo: las del mismo tamaño): cada texel que
    no usa ningún triángulo y está a menos de `reach` px de uno usado toma el color de los usados que tiene al lado.
    El atlas de Meshy deja entre isla e isla un fondo blanco y casi sin margen: al achicar la textura (mipmaps) o al
    estirarse la piel, ese blanco se colaba en los bordes de cada isla y las costuras se veían como rayitas o arcos
    de puntos blancos (en la cara de adentro del brazo, cerca del codo y de la axila). Va al final de los repintados:
    deja las imágenes definitivas en tiny_meshy<N>_pesos_textura<k>.png. Devuelve cuántos texels rellenó."""
    me = body.data
    base = base_image(body)
    w, h = base.size
    own = uv_coverage(me, w, h)
    nodes = body.active_material.node_tree.nodes
    images = [base]
    for n in nodes:
        if n.type == "TEX_IMAGE" and n.image and n.image not in images and tuple(n.image.size) == (w, h):
            images.append(n.image)
    # el orden en que se van llenando los anillos (igual para todas las imágenes)
    rings, filled = [], own.copy()
    for _ in range(reach):
        ey, ex = np.nonzero(grow(filled, 1) & ~filled)
        if not len(ey):
            break
        rings.append((ey, ex))
        filled[ey, ex] = True
    total = int(sum(len(r[0]) for r in rings))
    for k, old in enumerate(images):
        a = np.empty(w * h * 4, np.float32)
        old.pixels.foreach_get(a)
        a = a.reshape(h, w, 4)
        done = own.copy()
        for ey, ex in rings:
            acc, cnt = np.zeros((len(ey), 4), np.float32), np.zeros(len(ey), np.float32)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = np.clip(ey + dy, 0, h - 1), np.clip(ex + dx, 0, w - 1)
                    ok = done[yy, xx]
                    acc[ok] += a[yy[ok], xx[ok]]
                    cnt[ok] += 1
            a[ey, ex] = acc / np.maximum(cnt, 1.0)[:, None]
            done[ey, ex] = True
        new = bpy.data.images.new(f"pesos_relleno_{k}", w, h, alpha=False)
        new.colorspace_settings.name = old.colorspace_settings.name
        new.pixels.foreach_set(a.ravel())
        new.filepath_raw = str(D / f"tiny_meshy{MODELO}_pesos_textura{k or ''}.png")
        new.file_format = "PNG"
        new.save()
        for n in nodes:
            if n.type == "TEX_IMAGE" and n.image == old:
                n.image = new
    return total


def clean_stretch(body, arm) -> int:
    """La tela del top no sigue al brazo. Alrededor de cada hombro, los texels de tela (blancos o grises) que caen
    donde la piel sigue al brazo más de STRETCH (del todo desde el segundo valor) pasan al tono de piel de la axila
    (el de las tapas, PAGE_UV), en todas las texturas del material. Por la espalda el blanco del top llegaba hasta
    el pliegue del brazo: con el brazo arriba ese blanco se estiraba sobre la axila y la cara de abajo del brazo,
    una mancha lila de borde roto ("la piel quemada"). Así el borde del top queda donde el torso casi no se mueve,
    en una línea pareja (la de los pesos, que son suaves), y todo lo que se estira es piel. Va después de
    shoulder_weights. De la articulación para arriba no toca nada (los breteles). Devuelve los texels repintados."""
    hd = heads(arm)
    sides = [s_ for s_ in ("Left", "Right") if s_ + "Arm" in hd]
    z = zone_texels(body, arm, [(hd[s_ + "Arm"], hd[s_ + "Arm"] + (hd[s_ + "ForeArm"] - hd[s_ + "Arm"]) * 0.6) for s_ in sides],
                    SH_ZONE[2], of_arm=None)
    if z is None:
        return 0
    sm = lambda lo, hi, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0.0, 1.0))
    me = z.me
    nv = len(me.vertices)
    names = [g.name for g in body.vertex_groups]
    full = [i for i, nm in enumerate(names) if nm.endswith(("Arm", "Hand")) and not nm.endswith(HALF["Arm"])]
    half = [i for i, nm in enumerate(names) if nm.endswith(HALF["Arm"])]
    wv = np.zeros(nv)
    for v in me.vertices:
        tot = sum(e.weight for e in v.groups)
        if tot > 1e-9:
            wv[v.index] = sum(e.weight * (1.0 if e.group in full else 0.5 if e.group in half else 0.0) for e in v.groups) / tot
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    ty, tx, tp = z.ty, z.tx, z.tp
    # cuánto sigue al brazo cada texel: lo de los tres vértices de su triángulo, según dónde cae adentro
    P = z.P[z.tt]
    e0, e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], tp - P[:, 0]
    d00, d01, d11 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1)
    d20, d21 = (e2 * e0).sum(1), (e2 * e1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-18)
    b1 = np.clip((d11 * d20 - d01 * d21) / den, 0.0, 1.0)
    b2 = np.clip((d00 * d21 - d01 * d20) / den, 0.0, 1.0)
    tw = wv[vi[z.tl[z.tt]]]
    w_tex = (1.0 - b1 - b2) * tw[:, 0] + b1 * tw[:, 1] + b2 * tw[:, 2]
    c = z.px[ty, tx, :3]
    # (cuánto más rojo que verde, respecto de su brillo: la piel da 0,27 a 0,30 también en sombra; la tela, casi 0)
    rg = (c[:, 0] - c[:, 1]) / np.maximum(c.max(1), 1e-3)
    not_skin = sm(0.20, 0.12, rg)            # (1: tela o gris; 0: piel)
    # lo desteñido: ni tela ni piel (el rosa casi blanco que trae la textura junto a los pliegues)
    haze = sm(0.05, 0.08, rg) * sm(0.19, 0.15, rg) * (c.max(1) > 0.5)
    follow = sm(STRETCH[0], STRETCH[1], w_tex)
    # a cuánto queda cada texel de la tapa del costado (los triángulos de un solo color con algún vértice nuevo de ese lado)
    pdist = np.full(len(ty), 9.0)
    if len(z.flat):
        fpatch = (fresh_marks(body)[vi[z.tl[z.flat]]] < -0.25).any(1)
        if fpatch.any():
            kdp = kdtree.KDTree(int(fpatch.sum()))
            for k_, q_ in enumerate(z.P[z.flat[fpatch]].mean(1)):
                kdp.insert(q_, k_)
            kdp.balance()
            pdist = np.array([kdp.find(q_)[2] for q_ in tp])
    mix = np.zeros(len(ty))             # cuánto pasa a piel
    to_cloth = np.zeros(len(ty))        # cuánto pasa a tela
    side_of = np.zeros(len(ty))
    for s_ in sides:
        J, E = hd[s_ + "Arm"], hd[s_ + "ForeArm"]
        ax = (E - J) / float(np.linalg.norm(E - J))
        sx = 1.0 if J[0] > 0 else -1.0
        mine = (tp[:, 0] * sx > 0.02) & ((tp - J) @ ax > -0.01)
        mix[mine] = (follow * not_skin)[mine]
        side_of[mine] = sx
        if APEX.get(sx) is not None:
            # Cerca de la axila, lo desteñido que no sigue al brazo pasa a tela (el borde del top subía con un
            # degradé blancuzco); y por detrás, junto a la tapa del costado, también la piel corrida sobre el top
            # (un parche rosado de borde roto debajo del brazo).
            near = mine & (np.linalg.norm(tp - APEX[sx], axis=1) < 0.08)
            to_cloth[near] = ((1.0 - follow) * haze)[near]
            back = near & (tp[:, 1] > APEX[sx][1]) & (pdist < 0.025)
            to_cloth[back] = np.maximum(to_cloth[back], ((1.0 - follow) * sm(0.10, 0.20, rg))[back])
    idx = np.nonzero((mix > 0.02) | (to_cloth > 0.02))[0]
    if not len(idx):
        return 0

    def paint(a):
        vals = a[ty[idx], tx[idx]].astype(np.float64)
        out = vals.copy()
        for sx in (1.0, -1.0):
            m = side_of[idx] == sx
            if not m.any():
                continue
            if PAGE_UV.get(sx) is not None:
                u_, v_ = PAGE_UV[sx]
                target = a[min(int(v_ * z.h), z.h - 1), min(int(u_ * z.w), z.w - 1)].astype(np.float64)
            else:
                sk = (side_of == sx) & (rg > 0.2) & (w_tex > 0.3)
                target = np.median(a[ty[sk], tx[sk]].astype(np.float64), axis=0) if sk.any() else vals[m].mean(0)
            cl = (side_of == sx) & (rg < 0.05) & (c.max(1) > 0.7) & (w_tex < 0.1)
            cloth = np.median(a[ty[cl], tx[cl]].astype(np.float64), axis=0) if int(cl.sum()) > 50 else vals[m].mean(0)
            out[m] = vals[m] + mix[idx][m, None] * (target - vals[m]) + to_cloth[idx][m, None] * (cloth - vals[m])
        return out.astype(np.float32)

    repaint(body, z, idx, paint, tag="_sisa")
    # ...y las tapas (triángulos de un solo color) que siguen al brazo: todas al tono de la axila, tengan el color
    # que tengan (las islitas de menos de un texel traían blanco, rosa pálido y hasta el color del pelo de al lado)
    moved = 0
    if len(z.flat):
        fw = wv[vi[z.tl[z.flat]]].mean(1)
        fc_ = z.P[z.flat].mean(1)
        for s_ in sides:
            sx = 1.0 if hd[s_ + "Arm"][0] > 0 else -1.0
            if PAGE_UV.get(sx) is None:
                continue
            ax = hd[s_ + "ForeArm"] - hd[s_ + "Arm"]
            below = (fc_ - hd[s_ + "Arm"]) @ (ax / np.linalg.norm(ax)) > -0.01
            hit = np.nonzero((fc_[:, 0] * sx > 0.02) & below & (fw > 0.5 * (STRETCH[0] + STRETCH[1])))[0]
            z.uv[z.tl[z.flat[hit]].ravel()] = PAGE_UV[sx]
            moved += len(hit)
        if moved:
            me.uv_layers.active.data.foreach_set("uv", z.uv.astype(np.float32).ravel())
    print(f"   tapas que siguen al brazo, al tono de la axila: {moved}")
    return len(idx)


def clean_cloth(body, arm) -> tuple:
    """Manchitas de piel en el short. Donde los dedos tocaban el short, la textura de Meshy quedó pintada de color
    piel: sacados los dedos, quedaban unas manchitas rosadas en el costado. Se buscan en la textura, texel por texel,
    en las caras que no son del brazo y están cerca de donde cuelga la mano; se agrupan por cercanía en el espacio
    (el atlas de Meshy parte la superficie en islas: en la textura no son vecinos) y las manchas chicas que quedan
    enteras adentro de esa zona se repintan con la tela limpia más cercana, en todas las texturas del material
    (color, relieve y brillo). La piel del muslo, que sigue más allá de la zona, no se toca. Las tapas que quedaron
    sobre la tela pasan al color de la tela de alrededor. Devuelve (manchas, texels repintados, tapas cambiadas)."""
    hd = heads(arm)
    lines = []
    for s in ("Left", "Right"):         # donde cuelga cada mano: de la muñeca a un poco más allá de la punta
        a_, b_ = hd[s + "Hand"], tip(arm, s + "Hand")
        lines.append((a_, b_ + (b_ - a_) * 0.25))
    z = zone_texels(body, arm, lines, FINGERS + 0.05)
    if z is None:
        return 0, 0, 0
    me, px, w, h, uv, tl, P, area3 = z.me, z.px, z.w, z.h, z.uv, z.tl, z.P, z.area3
    reach, ty, tx, tt, tp, flat = z.reach, z.ty, z.tx, z.tt, z.tp, z.flat
    c = px[ty, tx, :3]
    d = c[:, 0] - c[:, 1]
    cloth = (d <= SPOT) & (c.mean(1) > 0.72)        # tela, limpia o apenas teñida (no piel ni sombra cerrada)
    ta = area3[tt] / np.bincount(tt, minlength=len(tl))[tt]         # m2 de superficie por texel
    flat = np.array(flat, np.int64)
    fq = uv[tl[flat, 0]] if len(flat) else np.zeros((0, 2))
    fc = px[np.clip((fq[:, 1] * h).astype(int), 0, h - 1), np.clip((fq[:, 0] * w).astype(int), 0, w - 1), :3]
    si = np.nonzero(d > SPOT)[0]
    fi = np.nonzero(fc[:, 0] - fc[:, 1] > SPOT)[0]          # las tapas rosadas
    pts, par = tp[si], ta[si]                               # los texels rosados y la superficie de cada uno
    far = reach(pts) if len(pts) else np.zeros(0)
    diag = os.environ.get("MP_DIAG")
    if diag:
        print(f"   texels de la zona: {len(d)}; de tela {int(cloth.sum())}; teñidos {int(((d >= TINT) & (d <= SPOT)).sum())}; "
              f"rosados {len(si)}; tapas {len(flat)}, rosadas {len(fi)}")

    def cells_of(p) -> dict:    # cubitos de VOX de lado -> los puntos que caen en cada uno
        out = {}
        for n, key in enumerate(map(tuple, np.floor(p / VOX).astype(np.int64).tolist())):
            out.setdefault(key, []).append(n)
        return out

    OFF = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]
    cells, allc = cells_of(pts), cells_of(tp)
    seen, groups = set(), []
    for key in cells:           # manchas: cubitos con algo rosado que se tocan
        if key in seen:
            continue
        seen.add(key)
        comp, queue = [], [key]
        while queue:
            a = queue.pop()
            comp.append(a)
            for o in OFF:
                b = (a[0] + o[0], a[1] + o[1], a[2] + o[2])
                if b in cells and b not in seen:
                    seen.add(b)
                    queue.append(b)
        groups.append(comp)
    # La piel de verdad: lo rosado de las manchas grandes o que siguen más allá de la zona (el muslo, debajo del
    # dobladillo). Nada que quede a su altura o más abajo se toca: un pedacito de muslo encerrado entre dos tapas
    # de dedos, o una tapa a caballo del dobladillo, pasarían por mancha y quedarían blancos sobre la piel.
    members = [np.array([n for key in comp for n in cells[key]], np.int64) for comp in groups]
    small = [far[m].max() < FINGERS and float(par[m].sum()) * 1e4 <= SPOT_MAX for m in members]
    real = [si[m] for m, ok in zip(members, small) if not ok]
    real = np.concatenate(real) if real else np.zeros(0, np.int64)
    real = tp[real[d[real] > 0.15]]

    def on_skin(q) -> bool:     # ¿los puntos q (n x 3) llegan a la altura de la piel de verdad que tienen debajo?
        under = ((real[:, :2] >= q[:, :2].min(0) - 0.015) & (real[:, :2] <= q[:, :2].max(0) + 0.015)).all(1)
        under &= real[:, 2] < q[:, 2].max()
        return bool(under.any()) and float(q[:, 2].min()) <= float(real[under, 2].max()) + 0.002

    T_i, N_i, N_w, spots, moved = [], [], [], 0, 0
    for comp, m in zip(groups, members):
        size = float(par[m].sum()) * 1e4
        if diag and size < 40:
            print(f"   mancha de {size:.2f} cm2 en {np.round(pts[m].mean(0), 3).tolist()}, hasta {far[m].max():.3f} m "
                  f"de la mano, {len(m)} puntos")
        if far[m].max() >= FINGERS or size > SPOT_MAX:
            continue
        if on_skin(pts[m]):
            if diag:
                print("      (queda: está a la altura de la piel del muslo)")
            continue
        around = {(a[0] + o[0], a[1] + o[1], a[2] + o[2]) for a in comp for o in OFF}
        tex = np.array([n for key in around for n in allc.get(key, ())], np.int64)
        tex = tex[d[tex] > TINT]                    # la mancha y su orilla
        # de dónde sale el color: la tela de alrededor, tal como está (cerca de donde estaba la mano tiene un
        # tinte rosado suave; con tela bien blanca de más lejos, lo repintado quedaba azulado al lado)
        ok = cloth & ((tp >= pts[m].min(0) - 0.015) & (tp <= pts[m].max(0) + 0.015)).all(1)
        ok[tex] = False
        src = np.nonzero(ok)[0]
        if len(src) < 8:
            continue
        kd = kdtree.KDTree(len(src))
        for j, i in enumerate(src):
            kd.insert(tp[i], j)
        kd.balance()
        for i in tex:           # cada texel de la mancha y de su orilla: el promedio de los 8 limpios más cercanos
            got = kd.find_n(tp[i], 8)
            T_i.append(int(i))
            N_i.append([int(src[j]) for _co, j, _d in got])
            N_w.append([1.0 / (dist + 3e-4) for _co, _j, dist in got])
        spots += 1
    T_i, N_i = np.array(T_i, np.int64), np.array(N_i, np.int64).reshape(-1, 8)
    N_w = np.array(N_w, np.float32).reshape(-1, 8)
    c2 = c.copy()                   # el color de cada texel de la zona, con lo repintado
    if len(T_i):
        c2[T_i] = (N_w[..., None] * c[N_i]).sum(1) / N_w.sum(1)[:, None]
    d2 = c2[:, 0] - c2[:, 1]
    cloth2 = (d2 <= SPOT) & (c2.mean(1) > 0.72)
    # Las tapas que quedaron sobre la tela. Una tapa entera lleva el color de un solo punto de su borde, y ese punto
    # podía caer en una mancha o en un texel raro (una de 12 cm2, donde la mano tocaba el short, quedaba celeste).
    # Cada una pasa al color de la tela que la rodea: el texel más parecido a la mediana de los que están a menos
    # de 8 mm de su borde. Las que están rodeadas de piel (en el muslo) no se tocan.
    whole = {}
    for k in range(len(flat)):
        whole.setdefault(tuple(np.round(fq[k], 5).tolist()), []).append(int(flat[k]))
    for tris in whole.values():
        pc = np.unique(P[tris].reshape(-1, 3), axis=0)
        if reach(pc.mean(0)[None])[0] >= FINGERS or on_skin(pc):     # (el centro: una tapa grande llega más lejos)
            continue
        box = np.nonzero(((tp >= pc.min(0) - 0.015) & (tp <= pc.max(0) + 0.015)).all(1))[0]
        gap = np.full(len(box), 1e9)            # a cuánto queda cada texel del borde de la tapa
        for v in pc:
            gap = np.minimum(gap, np.linalg.norm(tp[box] - v, axis=1))
        ring = box[gap < 0.008]
        src = ring[cloth2[ring]]
        if len(src) < 8:
            ring = box[gap < 0.015]
            src = ring[cloth2[ring]]
        if diag:
            print(f"   tapa de {len(tris)} caras en {np.round(pc.mean(0), 3).tolist()}: alrededor {len(ring)} texels, "
                  f"{len(src)} de tela, {int((d2[ring] > 0.15).sum())} de piel")
        if len(src) < 8 or (d2[ring] > 0.15).sum() > 0.4 * len(ring):
            continue
        best = src[np.abs(c2[src] - np.median(c2[src], axis=0)).sum(1).argmin()]
        uv[tl[tris].ravel()] = ((tx[best] + 0.5) / w, (ty[best] + 0.5) / h)
        moved += len(tris)
    if moved:
        me.uv_layers.active.data.foreach_set("uv", uv.astype(np.float32).ravel())
    if not len(T_i):
        return spots, 0, moved
    repaint(body, z, T_i, lambda a: (N_w[..., None] * a[ty[N_i], tx[N_i]]).sum(1) / N_w.sum(1)[:, None])
    return spots, len(T_i), moved


def raise_shoulders(arm, body) -> dict:
    """Sube los hombros en la pose de reposo (SHOULDER_UP m en la articulación). No se usa (SHOULDER_UP = 0): queda
    por si hace falta cambiar la altura de los hombros. Cada clavícula gira hacia arriba alrededor de su cabeza lo
    que hace falta para subir la
    articulación; el brazo conserva su orientación (sube derecho, sin abrirse); la malla se deforma con sus pesos
    ya terminados y esa pose pasa a ser el reposo del esqueleto. Las animaciones no se tocan: son giros respecto del
    reposo, así que en todas el hombro queda esa misma altura más arriba (lo que la caminata lo bajaba ya lo corrige
    fix_arms, que va después). El pelo apoyado en los hombros sube con la piel que tiene debajo (con sus propios
    pesos se quedaba en la cabeza y el hombro lo atravesaba). Devuelve los grados que giró cada clavícula y cuántos
    vértices de pelo acompañaron al hombro."""
    from mathutils import Matrix
    me = body.data
    n = len(me.vertices)
    W = np.array(body.matrix_world)
    before = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", before)
    before = before.reshape(-1, 3).astype(np.float64)
    saved = arm.animation_data.action if arm.animation_data else None
    if arm.animation_data:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    up = (arm.matrix_world.to_3x3().inverted() @ Vector((0.0, 0.0, 1.0))).normalized()     # arriba, en el espacio del esqueleto
    rise = SHOULDER_UP / float(arm.matrix_world.to_scale()[2])       # (el esqueleto de Meshy viene en otra escala: en sus unidades)
    info = {}
    for s_ in ("Left", "Right"):
        clav, upper = arm.pose.bones[s_ + "Shoulder"], arm.pose.bones[s_ + "Arm"]
        rest_c, rest_a = clav.bone.matrix_local.copy(), upper.bone.matrix_local.copy()
        head_c, head_a = rest_c.translation.copy(), rest_a.translation.copy()
        d = head_a - head_c
        flat = d - up * d.dot(up)
        # el ángulo que sube la articulación SHOULDER_UP (gira hacia arriba alrededor de la cabeza de la clavícula)
        a0 = math.atan2(d.dot(up), flat.length)
        a1 = math.asin(min((d.dot(up) + rise) / d.length, 1.0))
        turn = Matrix.Rotation(a1 - a0, 4, flat.cross(up).normalized())
        clav.matrix = Matrix.Translation(head_c) @ turn @ Matrix.Translation(-head_c) @ rest_c
        bpy.context.view_layer.update()
        upper.matrix = Matrix.Translation(head_c + turn.to_3x3() @ d) @ rest_a.to_3x3().to_4x4()
        bpy.context.view_layer.update()
        info[s_] = round(math.degrees(a1 - a0), 1)
    # la malla, con esa pose
    ev_ = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    posed = ev_.to_mesh()
    after = np.empty(n * 3, np.float32)
    posed.vertices.foreach_get("co", after)
    ev_.to_mesh_clear()
    after = after.reshape(-1, 3).astype(np.float64)
    # el pelo apoyado en los hombros, con la piel de abajo
    co0 = before @ W[:3, :3].T + W[:3, 3]
    move = (after - before) @ W[:3, :3].T
    col = vertex_colors(body)
    hair = col[:, 1] - col[:, 2] > 0.1
    zj = float(heads(arm)["LeftArm"][2])
    zone = (np.abs(co0[:, 0]) > 0.02) & (co0[:, 2] > zj - 0.12) & (co0[:, 2] < zj + 0.12)
    src = np.nonzero(~hair & zone & (np.linalg.norm(move, axis=1) > 1e-5))[0]
    carried = 0
    if len(src):
        kd = kdtree.KDTree(len(src))
        for k, i in enumerate(src):
            kd.insert(co0[i], k)
        kd.balance()
        for i in np.nonzero(hair & zone)[0]:
            _co, k, dist = kd.find(co0[i])
            f = float(np.clip((0.06 - dist) / 0.03, 0.0, 1.0))
            if f > 0:
                move[i] = (1 - f) * move[i] + f * move[src[k]]
                carried += 1
    me.vertices.foreach_set("co", (before + move @ np.linalg.inv(W[:3, :3]).T).astype(np.float32).ravel())
    me.update()
    # ...y esa pose pasa a ser el reposo
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if arm.animation_data:
        arm.animation_data.action = saved
    bpy.context.view_layer.update()
    info["pelo"] = carried
    return info


def fix_arms(sc, arm, body, acts) -> dict:
    """Corrige los hombros y los brazos de cada acción (ver CLAV, ARM_REST, CLOSE). En cada cuadro:
      1. si la clavícula baja el hombro respecto del reposo (medido en el marco del pecho), su giro se achica a CLAV;
         donde lo sube (los saltos, con los brazos arriba) queda como vino;
      2. el brazo conserva la orientación que tenía en el espacio del esqueleto (si no, al enderezar la clavícula se
         abriría todavía más) y además se cierra hacia el cuerpo, alrededor del eje de adelante del torso, lo que
         pida la acción (CLOSE), sin bajar de ARM_REST de apertura y sin que el antebrazo o la mano se acerquen al
         cuerpo a menos de CLEAR (se mide contra la malla de ese cuadro); lo que se cierra se suaviza entre cuadros.
    Devuelve, por acción, cuánto bajaba el hombro (cm) y cuánto se cerraron los brazos (grados)."""
    from mathutils import Matrix, Quaternion, Vector
    Wa = np.array(arm.matrix_world)
    unit_cm = 100.0 * float(np.linalg.norm(Wa[:3, 0]))          # cm por unidad del esqueleto
    names = [g.name for g in body.vertex_groups]
    wt = np.zeros((len(body.data.vertices), len(names)), np.float32)
    for v in body.data.vertices:
        for e in v.groups:
            wt[v.index, e.group] = e.weight
    arms_g = [i for i, n in enumerate(names) if n.endswith(("Arm", "Hand", "Shoulder"))]
    solid = np.nonzero(wt[:, arms_g].sum(1) < 0.05)[0][::2]      # el cuerpo sin los brazos ni los hombros (uno de cada dos)
    Mb = np.array(arm.matrix_world.inverted() @ body.matrix_world)
    pb = arm.pose.bones
    rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
    zup = np.array([0.0, 0.0, 1.0])
    sides = []
    for side, sgn in (("Left", 1.0), ("Right", -1.0)):
        sh, ar = pb[side + "Shoulder"], pb[side + "Arm"]
        par = sh.parent.name
        Pr = rest[par]
        j0 = np.linalg.inv(Pr) @ np.append(np.array(ar.bone.head_local), 1.0)         # la articulación, en el marco del padre
        up_l = np.linalg.inv(Pr[:3, :3]) @ zup                                           # "arriba", en ese marco
        rel = np.linalg.inv(Pr) @ rest[sh.name]                                          # la clavícula respecto de su padre
        tail = np.linalg.inv(rest[sh.name]) @ np.append(np.array(ar.bone.head_local), 1.0)
        sides.append((side, sgn, sh, ar, par, j0, up_l, rel, tail))
    out = {}
    for act in acts:
        arm.animation_data.action = act
        if hasattr(arm.animation_data, "action_slot") and arm.animation_data.action_slot is None and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
        frames = sorted({int(round(t)) for t in key_times(act)})
        want = CLOSE.get(act.name, 0.0)
        data = {side: [] for side, *_r in sides}
        for f in frames:                                # 1. lo que hay en cada cuadro y cuánto se puede cerrar
            sc.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            ev = body.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            ev.to_mesh_clear()
            B = (co.reshape(-1, 3)[solid] @ Mb[:3, :3].T + Mb[:3, 3])
            up = unit3(np.array(pb["neck"].head) - np.array(pb["Hips"].head))
            lat = np.array(pb["LeftArm"].head) - np.array(pb["RightArm"].head)
            lat = unit3(lat - up * (lat @ up))
            fwd = np.cross(lat, up)
            for side, sgn, sh, ar, par, j0, up_l, rel, tail in sides:
                P = np.array(pb[par].matrix)
                Jo = np.array(ar.head)
                drop = float((j0[:3] - (np.linalg.inv(P) @ np.append(Jo, 1.0))[:3]) @ up_l) * unit_cm
                k = 1.0 - (1.0 - CLAV) * float(np.clip(drop / 0.8, 0.0, 1.0)) ** 2 * (3 - 2 * float(np.clip(drop / 0.8, 0.0, 1.0)))
                q = Quaternion(sh.rotation_quaternion)
                qn = Quaternion(q.to_exponential_map() * k)
                Jn = (P @ rel @ np.array(qn.to_matrix().to_4x4()) @ tail)[:3]
                A = np.array(ar.matrix)[:3, :3]
                A = A / np.linalg.norm(A, axis=0)
                elbow, wrist = np.array(pb[side + "ForeArm"].head), np.array(pb[side + "Hand"].head)
                d = unit3(elbow - Jo)
                abd = math.degrees(math.atan2(sgn * float(d @ lat), -float(d @ up)))
                hand_dir = unit3(wrist - elbow)
                pts = np.concatenate([elbow + np.linspace(0.25, 1.0, 5)[:, None] * (wrist - elbow),
                                      wrist + np.linspace(0.25, 1.0, 4)[:, None] * hand_dir * (9.0 / unit_cm)]) + (Jn - Jo)
                rad = np.concatenate([np.linspace(3.4, 2.6, 5), np.full(4, 3.0)]) / unit_cm

                def closed(deg):
                    R = np.array(Matrix.Rotation(math.radians(deg), 3, Vector(fwd)))
                    return R

                # hacia qué lado gira "cerrar" (el que achica la apertura)
                sign = 1.0
                dd = closed(5.0) @ d
                if math.degrees(math.atan2(sgn * float(dd @ lat), -float(dd @ up))) > abd:
                    sign = -1.0

                def air(deg):
                    Q = Jn + (pts - Jn) @ closed(sign * deg).T
                    dist = np.sqrt(((Q[:, None, :] - B[None, :, :]) ** 2).sum(2)).min(1)
                    return float((dist - rad).min()) * unit_cm

                goal = float(np.clip(abd - ARM_REST, 0.0, want))
                ok = 0.0
                if goal > 0.2:
                    if air(goal) >= CLEAR:
                        ok = goal
                    elif air(0.0) >= CLEAR:
                        lo, hi = 0.0, goal
                        for _ in range(7):
                            mid = (lo + hi) / 2
                            lo, hi = (mid, hi) if air(mid) >= CLEAR else (lo, mid)
                        ok = lo
                data[side].append({"f": f, "k": k, "A": A, "ok": ok, "drop": drop, "abd": abd, "sign": sign, "fwd": fwd})
        cyc = act.name in ("correr", "caminar", "espera")
        for side, sgn, sh, ar, par, j0, up_l, rel, tail in sides:      # 2. lo que se cierra, suave entre cuadros, y a las claves
            rows = data[side]
            c = np.array([r["ok"] for r in rows])
            if cyc:                     # (un ciclo: su último cuadro repite el primero y no cuenta)
                c = c[:-1]
            n = len(c)
            if n > 4 and c.max() > 0:
                def sh_(v, kk):
                    if cyc:
                        return np.roll(v, kk)
                    o = np.empty_like(v)
                    if kk > 0:
                        o[kk:], o[:kk] = v[:-kk], v[0]
                    else:
                        o[:kk], o[kk:] = v[-kk:], v[-1]
                    return o
                low = np.min([sh_(c, kk) for kk in (-2, -1, 1, 2)] + [c], axis=0)        # nunca más de lo que se puede
                for _ in range(3):
                    low = 0.25 * sh_(low, 1) + 0.5 * low + 0.25 * sh_(low, -1)
                c = np.minimum(low, c)
            if cyc:
                c = np.append(c, c[0])
            for r, deg in zip(rows, c):
                r["c"] = float(deg)
        last, first = {}, {}
        for i, f in enumerate(frames):
            sc.frame_set(f)
            if cyc and i == len(frames) - 1:        # el cuadro que cierra el ciclo: los mismos valores que el primero
                for side, sgn, sh, ar, par, j0, up_l, rel, tail in sides:
                    for b in (sh, ar):
                        b.rotation_quaternion = first[b.name]
                        b.keyframe_insert("rotation_quaternion", frame=f)
                continue
            for side, sgn, sh, ar, par, j0, up_l, rel, tail in sides:
                r = data[side][i]
                q = Quaternion(sh.rotation_quaternion)
                qn = Quaternion(q.to_exponential_map() * r["k"])
                if sh.name in last and qn.dot(last[sh.name]) < 0:
                    qn.negate()
                last[sh.name] = qn.copy()
                first.setdefault(sh.name, qn.copy())
                sh.rotation_quaternion = qn
                sh.keyframe_insert("rotation_quaternion", frame=f)
            bpy.context.view_layer.update()
            for side, sgn, sh, ar, par, j0, up_l, rel, tail in sides:
                r = data[side][i]
                R = np.array(Matrix.Rotation(math.radians(r["sign"] * r["c"]), 3, Vector(r["fwd"])))
                M = Matrix.Identity(4)
                rot = R @ r["A"]
                for a_ in range(3):
                    for b_ in range(3):
                        M[a_][b_] = float(rot[a_, b_])
                M.translation = ar.matrix.translation
                ar.matrix = M
                qa = Quaternion(ar.rotation_quaternion)
                if ar.name in last and qa.dot(last[ar.name]) < 0:
                    qa.negate()
                    ar.rotation_quaternion = qa
                last[ar.name] = qa.copy()
                first.setdefault(ar.name, qa.copy())
                ar.keyframe_insert("rotation_quaternion", frame=f)
        allr = [r for side in data for r in data[side]]
        out[act.name] = (round(max(r["drop"] for r in allr), 1), round(float(np.mean([r["c"] for r in allr])), 1),
                         round(max(r["c"] for r in allr), 1), round(float(np.mean([r["abd"] for r in allr])), 1))
    arm.animation_data.action = None
    for b in pb:
        b.rotation_quaternion = (1, 0, 0, 0)
    return out


def unit3(v):
    return v / max(float(np.linalg.norm(v)), 1e-12)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = 30, 1.0
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    for o in list(sc.objects):
        if o.type == "MESH" and len(o.data.vertices) < 100:   # la esfera auxiliar que trae el archivo
            bpy.data.objects.remove(o, do_unlink=True)
    body = max((o for o in sc.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    run = arm.animation_data.action
    run.name = "correr"
    whole_frames(run)
    acts = [run]
    # las demás acciones de Meshy: caminar (viene con el esqueleto) y las que se pidieron aparte (meshy_anim.py)
    more = ([("caminar", WALK)] if WALK.exists() else [])         + [(q.stem.split("_anim_")[1], q) for q in sorted(D.glob(f"tiny_meshy{MODELO}_anim_*.glb"))]
    bpy.context.view_layer.update()
    speeds = {}
    for name, path in more:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        new = [o for o in bpy.data.objects if o not in before]
        src_arm = next(o for o in new if o.type == "ARMATURE")
        act = src_arm.animation_data.action
        act.name = name
        act.use_fake_user = True
        if name in CICLO:       # un tramo que pasa a ser un ciclo (se toma antes de redondear las claves)
            cuadros = [round(t * sc.render.fps / sc.render.fps_base) for t in CICLO[name]]
            crop(act, *cuadros)
            print(f"{name}: se toma el tramo de {cuadros[0]} a {cuadros[1]} ({cuadros[1] - cuadros[0]} cuadros)")
        whole_frames(act)
        apart = retarget(sc, arm, src_arm, act)
        if apart:
            print(f"{name}: viene con otro esqueleto de Meshy (los reposos difieren hasta {apart:.1f} grados): "
                  "pasada al esqueleto de siempre")
        if name in CICLO:
            print(f"{name}: enderezada {straighten(arm, act):.1f} grados")
        moved = in_place(arm, act, sc.render.fps / sc.render.fps_base, name in FLAT)
        if moved:
            speeds[name] = {"velocidad": round(moved[0], 2), "hacia": moved[1]}
        if name in CICLO:
            center(arm, act)
            print(f"{name}: ciclo cerrado (lo más que hubo que corregir en una curva: {close_cycle(act):.3f})")
        if name in POSTURA and not os.environ.get("MP_SIN_POSTURA"):
            print(f"{name}: postura de carrera:", race_pose(sc, arm, act, POSTURA[name]))
        acts.append(act)
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
    print("acciones:", [a.name for a in acts])
    print("avanzaban y quedaron en el lugar (m/s y hacia dónde, en el espacio del esqueleto):", speeds)
    (D / f"tiny_meshy{MODELO}_pesos_avance.json").write_text(json.dumps(speeds))
    print("pesos de Meshy (vértices donde manda cada hueso):", dominant(body))

    # costuras soldadas (el .glb repite los vértices donde cambia el UV): el calor tiene que poder cruzarlas
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    n0 = len(body.data.vertices)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-6)
    bpy.ops.object.mode_set(mode="OBJECT")
    print(f"costuras: {n0} -> {len(body.data.vertices)} vértices")
    if not os.environ.get("MP_SIN_BOCA"):
        print("el relieve de los labios, debajo del labial:", fit_mouth(body))
    # Sin las normales que trae el archivo: van guardadas por esquina y, donde después cambia la malla (las tapas de
    # la axila, los hombros afinados), quedaban apuntando a cualquier lado: puntitos oscuros en la piel. Con todas
    # las caras suaves, las que calcula Blender son las mismas en el resto.
    if body.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()

    # sin los pesos de Meshy, y de nuevo con los automáticos, en reposo
    for m in list(body.modifiers):
        if m.type == "ARMATURE":
            body.modifiers.remove(m)
    body.vertex_groups.clear()
    world = body.matrix_world.copy()
    body.parent = None
    body.matrix_world = world
    for b in arm.data.bones:
        if b.name in NO_DEFORM:
            b.use_deform = False
    arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    tmp = real_bones(arm)
    tmp.data.pose_position = "REST"
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    # la malla vuelve al esqueleto de verdad (los grupos de vértices van por nombre de hueso)
    for m in body.modifiers:
        if m.type == "ARMATURE":
            m.object = arm
    world = body.matrix_world.copy()
    body.parent = arm
    body.matrix_parent_inverse = arm.matrix_world.inverted()
    body.matrix_world = world
    bpy.data.objects.remove(tmp, do_unlink=True)
    arm.data.pose_position = "POSE"

    # los vértices que quedaron sin peso (si el cálculo no llegó a alguna parte) toman los del vecino más cercano
    me = body.data
    names = [g.name for g in body.vertex_groups]
    empty = [v.index for v in me.vertices if not any(e.weight > 1e-6 for e in v.groups)]
    if empty:
        full = [v.index for v in me.vertices if any(e.weight > 1e-6 for e in v.groups)]
        kd = kdtree.KDTree(len(full))
        for i in full:
            kd.insert(me.vertices[i].co, i)
        kd.balance()
        for i in empty:
            _co, j, _d = kd.find(me.vertices[i].co)
            for e in me.vertices[j].groups:
                body.vertex_groups[e.group].add([i], e.weight, "REPLACE")
    print(f"pesos automáticos: {len(names)} grupos; vértices sin peso: {len(empty)} (tomaron los del vecino)")
    print("huesos de media rotación:", add_half_bones(arm, body))
    print("cada miembro, solo su propia superficie:", own_surface(body, arm), "vértices corregidos")
    n_cut, n_caps, fresh_arm, fresh_torso = open_armpits(body, arm)
    print("axilas abiertas (caras borradas, tapas, vértices nuevos del brazo y del torso):", (n_cut, n_caps, len(fresh_arm), len(fresh_torso)))
    spread_weights(body, fresh_arm, fresh_torso)
    print("la axila, con forma (por lado: radio del brazo en tres cortes, cm; error del ajuste, mm; cuánto se movieron el "
          "brazo y el costado, cm; vértices del brazo apoyados en el costado):", reshape_armpits(body, arm, fresh_arm, fresh_torso))
    mark_fresh(body, fresh_arm, fresh_torso)
    print("malla de los hombros, más fina (vértices agregados):", refine_shoulders(body, arm))
    print("malla de la base del cuello, más fina (vértices agregados, arista más larga que queda en mm):", refine_collar(body, arm))
    print("la axila, alisada en reposo (por lado: vértices, cuánto se movieron como mucho en mm, apoyados en el costado):",
          fair_armpits(body, arm))
    print("triángulos sin textura propia, a un solo color (pálidos de menos de un texel, estirados):", tidy_uv(body, arm))
    print("la cara de adentro de los brazos, repintada (texels, triángulos de tapa):", clean_inner_arm(body, arm))
    print("el costado bajo las axilas, repintado (texels, triángulos de tapa):", clean_side(body, arm))
    if os.environ.get("MP_SOLO_AXILAS"):
        raise SystemExit("solo las axilas")
    print("pesos del hombro (vértices cambiados):", shoulder_weights(body, arm))
    print("clavículas en la base del cuello:", collar_weights(body, arm))
    print("la sisa en los triángulos de un solo color (por lado: vértices de la zona, aristas partidas):", cut_armhole(body, arm))
    print("la tela que seguía al brazo, a piel (texels):", clean_stretch(body, arm))
    print("puentes cortados (vértices decididos, caras borradas, restos de dedos, tapas):", cut_bridges(body, arm))
    print("manchitas de piel en el short (manchas, texels repintados, tapas cambiadas):", clean_cloth(body, arm))
    print("codos y muñecas, por fórmula (vértices):", hinge_weights(body, arm))
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    print("pesos chicos, apagados de a poco (vértices con más de cuatro huesos: antes, después):", soft_limit(body, SOFT))
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    print("pesos nuevos (vértices donde manda cada hueso):", dominant(body))
    if SHOULDER_UP and not os.environ.get("MP_SIN_SUBIR"):
        print("hombros más arriba en reposo (grados que gira cada clavícula; vértices de pelo que suben con el hombro):",
              raise_shoulders(arm, body))
    if not os.environ.get("MP_SIN_BRAZOS"):
        print("hombros y brazos de las animaciones (por acción: cuánto bajaba el hombro en cm; grados que se cierran los "
              "brazos, medio y máximo; apertura media que traían):", fix_arms(sc, arm, body, acts))
    print("claves de los huesos de media rotación:", half_keys(sc, arm, acts))
    seq = sequence(acts, *SEQ)      # (después de corregir las acciones: la ronda se arma con las corregidas)
    if seq is not None:
        acts.append(seq)
        print(f"ronda armada: {seq.name}, {SEQ[2]} vueltas de {SEQ[1]} (la última, hasta su cuadro {SEQ[6]}) y {SEQ[3]}: "
              f"{int(round(seq.frame_range[1] - seq.frame_range[0]))} cuadros")

    # las acciones, cada una en su pista (así se exportan todas). Sin las pistas que deja el importador: con ellas
    # "correr" salía con cada canal dos veces
    arm.animation_data.action = None
    while arm.animation_data.nla_tracks:
        arm.animation_data.nla_tracks.remove(arm.animation_data.nla_tracks[0])
    for act in acts:
        track = arm.animation_data.nla_tracks.new()
        track.name = act.name
        track.strips.new(act.name, int(act.frame_range[0]), act)
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    arm.select_set(True)
    print("fondo de las texturas, rellenado (texels):", fill_atlas(body))
    print("la axila, con su sombra (tapas por lado):", shade_fold(body, arm))
    print("normales de la piel escondida de la axila, para el brazo levantado (por lado: vértices, giro medio):", fold_normals(body, arm))
    for name in ("fresh", "sisa"):          # (anotaciones de este paso: no van al archivo)
        if body.data.attributes.get(name) is not None:
            body.data.attributes.remove(body.data.attributes[name])
    bpy.ops.export_scene.gltf(filepath=str(DST), export_format="GLB", use_selection=True, export_apply=False,
                              export_image_format="JPEG", export_jpeg_quality=95, export_materials="EXPORT",
                              export_animations=True, export_skins=True, export_animation_mode="ACTIONS")
    print("exportado:", DST.name, round(DST.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
