# Sonidos de fondo de los lugares de la Carrera

Cada lugar tiene su sonido propio, que suena todo el tiempo mientras se corre ahí: un **fondo** que se repite solo y
**sonidos sueltos** que aparecen cada tanto, al azar. Cómo funciona está en `scripts/ambiente.gd`; los archivos van
en `assets/audio/ambiente/<lugar>/` (`fondo.*` y `suelto_*.*`).

Hoy solo existe un fondo provisorio para la playa (olas y viento sintetizados con `tools/make_audio.py olas`).

## Lo que falta generar

Se generan con el modelo de efectos de sonido del generador de medios (`mirelo_text_to_audio`), que cobra 0,25
créditos por segundo: un fondo de 20 segundos son 5 créditos y un sonido suelto de 3 segundos, 0,75. **Gasta
créditos: se genera recién con el OK de Ezequiel.**

| Lugar | Fondo (20 s) | Sonidos sueltos (3 s cada uno) |
|---|---|---|
| Parque | brisa suave entre las hojas, pajaritos a lo lejos | un trino alegre; risas de chicos jugando a lo lejos |
| Playa | olas que llegan a la arena, agua, viento leve | una gaviota; dos gaviotas que se contestan |
| Dulces | burbujeo suave de un río de chocolate, campanitas mágicas | una burbuja grande que hace "plop"; un brillito de campanitas |
| Bosque de hadas | grillos, viento entre las hojas, un zumbido mágico suave | un búho; un destello de hadas |
| Fondo del mar | agua profunda y apagada, burbujas que suben | el canto lejano de una ballena; un chorro de burbujas |
| Nieve | viento de invierno suave, nieve que cae | cascabeles de trineo; campanitas de Navidad |
| Show de noche | público que murmura antes de un recital | un grito de festejo del público; aplausos |

Total: 7 fondos (35 créditos) y 14 sueltos (10,5): **45,5 créditos**. Si alguno no gusta, repetirlo cuesta lo mismo
que hacerlo.

## Cómo se aprueban

Quien genera no puede escucharlos, así que cada sonido se le manda a Ezequiel para que lo escuche antes de ponerlo
en el juego. Conviene empezar por la playa (6,5 créditos) y, si gusta el resultado, seguir con el resto.
