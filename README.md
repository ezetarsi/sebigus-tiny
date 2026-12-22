<p align="center">
  <img src="docs/readme/portada.jpg" width="100%" alt="Cinco pantallas de Tiny: el Memotest, el Rompecabezas, el inicio, el Maquillaje y la Carrera">
</p>

# Tiny · Un mundo para jugar

Cuatro minijuegos para celular con **Tiny**, la línea de muñecas de Sebigus, pensados para chicas y chicos de menos de 9 años: un memotest, un rompecabezas, un salón de maquillaje con Tiny en 3D y una carrera por siete lugares.

- **Motor:** Godot 4.7 (GDScript), renderer Mobile con respaldo OpenGL ES 3 para celulares viejos.
- **Pantalla:** vertical, diseñada en 1080×1920 y adaptada a pantallas más altas (20:9).
- **Plataforma:** Android primero (arm64 y armv7, paquete `ar.com.sebigus.tiny`). iOS viene después.
- **Versión:** 0.29.1, de prueba. Todavía no está publicada en Google Play.

## Los juegos

### Memotest

<table>
  <tr>
    <td><img src="docs/readme/memotest_niveles.jpg" width="230" alt="Cartel para elegir cuántas cartas"></td>
    <td><img src="docs/readme/memotest_juego.jpg" width="230" alt="Partida de memotest con doce cartas"></td>
    <td><img src="docs/readme/memotest_festejo.jpg" width="230" alt="Tiny en 3D festejando al terminar"></td>
  </tr>
  <tr>
    <td align="center">Se elige cuántas cartas</td>
    <td align="center">Las cartas rotan de una partida a otra</td>
    <td align="center">Al terminar festeja Tiny</td>
  </tr>
</table>

- Cuatro dificultades: 4, 8, 12 y 16 cartas. El dorso cambia de color con cada una.
- 22 cartas con íconos de las muñecas. Salen de una bolsa mezclada, así en pocas partidas aparecen todas.
- Al terminar no hay cartel de texto: festeja Tiny en 3D, con el conjunto que se eligió en la Carrera.
- Se guarda el mejor tiempo de cada dificultad. Mientras se juega no hay reloj a la vista: el tiempo aparece recién al final, al lado del récord.

### Rompecabezas

<table>
  <tr>
    <td><img src="docs/readme/rompecabezas_elegir.jpg" width="230" alt="Cartel con las once ilustraciones para elegir"></td>
    <td><img src="docs/readme/rompecabezas_juego.jpg" width="230" alt="Rompecabezas de la sirena a medio armar"></td>
    <td><img src="docs/readme/rompecabezas_final.jpg" width="230" alt="Ilustración armada, con el tiempo y el récord"></td>
  </tr>
  <tr>
    <td align="center">Once ilustraciones para elegir</td>
    <td align="center">El corte cambia en cada partida</td>
    <td align="center">La imagen armada, en grande</td>
  </tr>
</table>

- Once ilustraciones de Diseño. Después de la dificultad se elige cuál armar; la carta del signo de pregunta elige una por vos.
- 4, 6, 12 o 24 piezas, con un corte nuevo cada vez: clásico, redondo u ondas.
- La imagen guía se ve de fondo, más tenue cuanto más difícil. La pieza que se suelta lejos vuelve sola a la bandeja.
- También guarda el mejor tiempo de cada dificultad.

### Maquillaje

<table>
  <tr>
    <td><img src="docs/readme/maquillaje_elegir.jpg" width="180" alt="Cartel con tres Tiny vestidas para elegir"></td>
    <td><img src="docs/readme/maquillaje_guia.jpg" width="180" alt="Maquillaje guiado: productos tildados y el que toca resaltado"></td>
    <td><img src="docs/readme/maquillaje_libre.jpg" width="180" alt="Tiny maquillada, con el pelo teñido, corona y stickers"></td>
    <td><img src="docs/readme/maquillaje_cuerpo.jpg" width="180" alt="Tiny de cuerpo entero con el conjunto ADVENTURE"></td>
  </tr>
  <tr>
    <td align="center">¿Con cuál jugamos?</td>
    <td align="center">Guiado, de a un paso</td>
    <td align="center">Después, todo libre</td>
    <td align="center">La ropa es un modelo 3D</td>
  </tr>
</table>

- Al entrar se elige una de tres Tiny ya vestidas, que van rotando.
- El maquillaje es guiado: seis pasos en orden (labial, pelo, sombra, delineador, máscara y rubor). En la bandeja solo se puede tocar el producto que toca; los demás quedan en gris. El color es libre, y un aro arriba muestra cuánto falta de cada paso.
- Al empezar cada paso, el producto se frota solo sobre la zona que toca para mostrar cómo se hace. Se va apenas alguien toca la pantalla y vuelve si pasan tres segundos sin que nadie toque nada; con algo ya pintado, pasa por lo que falta.

<p align="center">
  <img src="docs/readme/maquillaje_demo.gif" width="270" alt="La demostración del labial: el producto se frota solo sobre los labios">
</p>

- Se pinta con el dedo sobre el modelo. Cada trazo guarda su color y la zona se termina sola cuando está casi completa.
- Con los seis pasos hechos queda todo libre: brillitos, stickers, accesorios y la goma.
- Tiny gira 360°, se acerca con la lupa, parpadea y habla: la boca se mueve con la voz.

### Carrera

<img align="right" width="235" src="docs/readme/carrera_dulces.gif" alt="Tiny corriendo por el reino de dulces: pasa entre macarons y se desliza por debajo de una tira de golosinas">

- Tiny corre de espaldas por un camino de tres carriles. Deslizar el dedo a un costado cambia de carril, hacia arriba salta y hacia abajo se agacha y pasa deslizándose.
- Hay cuatro tipos de obstáculos: los que se esquivan, los que se saltan, los que vienen rodando de frente y los que cruzan de costado a la altura de la cabeza.
- Se juntan moneditas. Hay tres vidas y un corazón por carrera para recuperar una; al quedarse sin vidas no hay susto: Tiny frena, se da vuelta y se vuelve a intentar.
- En cada carrera hay un par de rollers: al juntarlos Tiny se los pone y patina unos segundos, mucho más rápido, y cada monedita vale por dos.
- Cuatro niveles, de 240 a 430 metros, con puntaje, estrellas y récord.
- Un modo libre sin llegada: cada 168 metros hay un puesto de control que sube la dificultad y cambia de lugar.
- Cinco conjuntos para elegir, modelados en 3D a partir de los looks de Diseño. Las polleras y el pelo se mueven con su propia física.

<br clear="right">

<table>
  <tr>
    <td><img src="docs/readme/carrera_niveles.jpg" width="230" alt="Cartel de la Carrera: conjuntos, cuatro niveles y modo libre"></td>
    <td><img src="docs/readme/carrera_cruce.jpg" width="230" alt="Tiny se desliza por debajo de un reno que cruza el camino"></td>
    <td><img src="docs/readme/carrera_llegada.jpg" width="230" alt="Tiny festeja en la llegada, con estrellas y puntaje"></td>
  </tr>
  <tr>
    <td align="center">Conjunto, nivel o modo libre</td>
    <td align="center">Agacharse para pasar por debajo</td>
    <td align="center">Llegada, estrellas y récord</td>
  </tr>
</table>

#### Siete lugares

<table>
  <tr>
    <td><img src="docs/readme/carrera_parque.jpg" width="180" alt="Carrera en el parque"></td>
    <td><img src="docs/readme/carrera_playa.jpg" width="180" alt="Carrera en la playa"></td>
    <td><img src="docs/readme/carrera_dulces.jpg" width="180" alt="Carrera en el reino de dulces"></td>
    <td><img src="docs/readme/carrera_nieve.jpg" width="180" alt="Carrera en la nieve, con el trineo de Papá Noel"></td>
  </tr>
  <tr>
    <td align="center">Parque</td>
    <td align="center">Playa</td>
    <td align="center">Reino de dulces</td>
    <td align="center">Navidad en la nieve</td>
  </tr>
  <tr>
    <td><img src="docs/readme/carrera_bosque.jpg" width="180" alt="Carrera en el bosque de hadas"></td>
    <td><img src="docs/readme/carrera_mar.jpg" width="180" alt="Carrera en el fondo del mar"></td>
    <td><img src="docs/readme/carrera_show.jpg" width="180" alt="Carrera en el show de noche"></td>
    <td></td>
  </tr>
  <tr>
    <td align="center">Bosque de hadas</td>
    <td align="center">Fondo del mar</td>
    <td align="center">Show de noche</td>
    <td></td>
  </tr>
</table>

Cada nivel tiene su lugar (Fácil el parque, Medio la playa, Difícil los dulces, Experta la nieve) y el modo libre pasa por los siete. Cada uno tiene su camino, su terreno, su cielo, un sol con sombras de verdad y algo flotando en el aire: pétalos, burbujas, esporas, papelitos.

## El álbum de figuritas

Cada día que se abre el juego hay un sobre de figuritas esperando al lado de Tiny, y la carrera del día (la ficha
"Hoy" de la Carrera: el mismo recorrido para todos ese día, cada día en un lugar distinto) da otro. Las figuritas
nunca vienen repetidas y van llenando un álbum de siete páginas: los looks de Tiny, sus cosas favoritas y los
objetos de cada lugar de la Carrera. Jugar varios días seguidos suma sobres dorados, más grandes. No hay monedas
ni castigos: si se falta un día, la racha sigue; si se corta, empieza otra y no se pierde nada de lo ganado.

![El álbum de figuritas: el sobre del día, cómo se abre y las páginas](docs/album_recompensas.jpg)

## Pensado para chicos

- Botones grandes y casi nada de texto: lo que hay que hacer se entiende por los dibujos y por la voz.
- Gratis y sin datos personales. Está decidida una compra única, optativa, que destraba el contenido premium (en el juego ya está la base, con una tienda de prueba que no cobra; la tienda de verdad todavía no). Los únicos anuncios son los que el jugador elige mirar (en la Carrera, al quedarse sin vidas, un botón para mirar uno y seguir): nada aparece solo. Todos los pedidos de anuncios van con trato de chicos y contenido para todo público. Los permisos son el acceso a internet que usa la biblioteca de anuncios y, para el aviso diario optativo (apagado de entrada: lo prende una persona grande desde los ajustes, y es un aviso local, sin servidor ni datos), el de mostrar notificaciones; se puede jugar sin conexión.
- Sin castigos y sin reloj a la vista mientras se juega.
- La música arranca apagada y se prende desde los ajustes.
- Los récords quedan guardados en el celular y se ven tocando el trofeo del inicio.

## Cómo está hecho

### Tiny en 3D

<p align="center">
  <img src="docs/tiny3d_meshy4_ropa.jpg" width="100%" alt="Dos looks de Diseño y, al lado, Tiny en 3D con esa ropa vista desde cinco ángulos">
</p>

- El modelo sale de la ficha de Diseño, generado con [Meshy](https://www.meshy.ai). Encima va todo lo demás, con scripts de Blender que están en `tools/tiny3d/`: el esqueleto con los pesos rehechos (hombros, axilas, codos y muñecas), los rasgos de la cara redibujados a partir de la ficha, los mechones finos del pelo y el pelo con cadenas de huesos y física horneada en cada animación.
- La ropa no está pintada sobre el cuerpo. Cada prenda y cada calzado es un modelo aparte que se le pone encima, ajustado a su cuerpo, con el relieve de la tela y su sombra propia. Arriba, el look de Diseño y cómo queda en 3D.
- Los shaders de Tiny no usan las luces del motor. La luz y el color salen de rampas medidas en la ficha, para que en el juego se vea como en el dibujo.

### Los objetos de cada lugar

<p align="center">
  <img src="docs/carrera_dulces_disenos.jpg" width="100%" alt="Las 22 imágenes de diseño del reino de dulces, de las que sale cada modelo 3D">
</p>

- Cada objeto se diseña primero como imagen y de ahí sale su modelo 3D. `tools/build_assets.py --lugares` lo deja a su medida en metros, apoyado en el piso y centrado, con la textura a su resolución original.
- Hoy tienen modelos la playa, los dulces y la nieve. El parque, el bosque, el mar y el show usan piezas armadas por código, que se reemplazan cuando llegan sus modelos. La lista completa está en [docs/carrera_modelos_por_mapa.md](docs/carrera_modelos_por_mapa.md).
- Los modelos se cargan en otro hilo y solo para el lugar en el que se va a correr, así en memoria hay un lugar por vez.
- En la Carrera Tiny no avanza: se mueve el mundo. El piso se recicla por tramos y un shader corre cada punto según la distancia, así el camino parece doblar y lo lejano asoma detrás de la loma.

### La interfaz

<p align="center">
  <img src="docs/readme/interfaz.jpg" width="100%" alt="Piezas de la interfaz: fichas de gelatina, botones redondos, productos de maquillaje, estrellas, corazones y moneditas">
</p>

- Todas las piezas se dibujan por código (`tools/ui_kit.py`, con PIL) con el estilo de los botones del inicio: fichas de gelatina, botones redondos con el ícono blanco y los productos del maquillaje dibujados como caramelos.
- El inicio es el diseño original separado en capas (`tools/home_layers.py`) y animado: el logo flota, Tiny respira, el corazón late.

### Sonido

- Voz con 32 frases, generada con ElevenLabs. La música baja sola mientras habla.
- Efectos sintetizados por código (`tools/make_audio.py`).
- La canción «Nuestra revolución»: cantada en el inicio y el menú, instrumental mientras se juega.

## Estructura del proyecto

| Ruta | Qué hay |
|---|---|
| `scenes/`, `scripts/` | El juego: `menu`, `memotest`, `puzzle`, `makeup`, `carrera` y lo común en `ui` |
| `scripts/game.gd`, `scripts/sfx.gd` | Cambio de pantalla, carga por adelantado, opciones de prueba; efectos, voz y música |
| `assets/` | Lo que usa el juego. Lo genera `tools/build_assets.py`: no se edita a mano |
| `tools/` | Herramientas: armado de `assets/`, piezas de la interfaz, sonidos y todo lo de Tiny 3D (`tools/tiny3d/`) |
| `addons/tiny_android/` | Plugin de Android propio para las tablas de Google Play Games (hecho y apagado) |
| `docs/` | Láminas, capturas y GIF de cada etapa |
| `CLAUDE.md` | La bitácora del proyecto: reglas, decisiones, mediciones y el estado de cada build |

Los originales de arte (`art_source/`, 3,9 GB) no están en el repositorio. Hacen falta para regenerar `assets/`, no para abrir ni correr el juego.

## Abrirlo y probarlo

Hace falta [Godot 4.7.2](https://godotengine.org/download/archive/). La primera vez hay que importar, que tarda unos minutos:

```sh
godot --path . --import
godot --path .
```

Hay opciones de prueba para entrar directo a una pantalla, hacer que el juego se juegue solo o guardar una captura:

```sh
godot --path . --resolution 477x1061 --scene=carrera --level=2 --autoplay=1
godot --path . --scene=puzzle --level=3 --autoplay=14 --shot=captura.png --wait=7.5
godot --path . --scene=makeup --tiny=lucy --autoplay=9
```

`--scene` acepta `menu`, `memotest`, `puzzle`, `makeup` y `carrera`; `--level` va de 0 a 3 (en la Carrera, 4 es el modo libre) y `--resolution 477x1061` muestra la proporción de un celular 20:9. La lista completa de opciones está en `CLAUDE.md`.

## Android

```sh
godot --path . --export-debug Android build/tiny-debug.apk
```

- Hacen falta el SDK de Android, Java 21 y las plantillas de exportación de Godot 4.7.2.
- Se exporta con Gradle. La carpeta `android/` no está en el repositorio: la primera vez se instala la plantilla de compilación sumando `--install-android-build-template`.
- Va sin `--headless`: los shaders se compilan al exportar y eso necesita el renderer de verdad.

## Estado

- [x] Memotest y Rompecabezas, con récords de tiempo.
- [x] Maquillaje guiado con Tiny en 3D y ropa modelada.
- [x] Carrera con cuatro niveles, modo libre, cinco conjuntos y siete lugares.
- [x] Modelos 3D en la playa, los dulces y la nieve.
- [ ] Modelos 3D para el parque, el bosque, el mar y el show.
- [ ] Tablas de posiciones con Google Play Games, solo para grandes y detrás de una pantalla de edad.
- [ ] Publicación en Google Play. Después, iOS.

## Créditos

- Tiny, las ilustraciones, los looks y los fondos: Diseño de Sebigus.
- Modelos 3D generados con Meshy; voz generada con ElevenLabs.
- Hecho con Godot y Blender, con el código y las herramientas desarrollados con Claude Code.

Tiny, sus personajes y su arte pertenecen a Sebigus. Este repositorio no tiene una licencia de código abierto.
