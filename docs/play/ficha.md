# Ficha de Google Play: Tiny

Material para completar la ficha de la app en Play Console. Los límites y formatos son los de la ayuda de Play
Console leída el 17/12/2026 ("Add preview assets to showcase your app" y "Create and set up your app").

**Actualizado el 28/12/2026 para la 0.29.1** (con la biblioteca de anuncios y el aviso de cada día), por decisión de
Ezequiel de monetizar el juego con anuncios. Las tablas de "Lo que cambia" del final quedan como registro: lo de los
anuncios y lo del aviso ya está aplicado acá; las tablas de posiciones y la compra, todavía no.

## Prueba interna (paquete 0.29.1, 23/12/2026)

Play deja empezar una prueba interna antes de terminar la ficha y las declaraciones, con hasta 100 testers (ayuda de
Play Console, "Set up an open, closed, or internal test", leída el 22/12/2026). El paquete está en
`build\Tiny-0.29.1-sin-firmar.aab` (versión 0.29.1, código 75; se controla con `python tools\play_control.py`).

1. **Firmar** (lo hace quien tiene la clave de subida): `powershell -ExecutionPolicy Bypass -File tools\firmar_play.ps1`.
   La primera vez crea la clave y pide elegir su contraseña; queda `build\Tiny-0.29.1.aab`.
2. **Subir:** en Play Console, la página de la prueba interna ("Test and release > Testing > Internal testing" en la
   ayuda en inglés), crear una versión y subir `build\Tiny-0.29.1.aab`. En una app nueva, Google genera la clave de
   firma de la app; el paquete que se sube va firmado con la clave de subida.
3. **Testers:** en la pestaña de testers de esa página, crear una lista de correos con las cuentas de Google de
   quienes van a probar, guardarla y copiar el enlace para compartir.
4. **Instalar:** abrir ese enlace en el celular, con una cuenta de la lista, y bajar el juego desde Play.

Qué trae esa versión:

- Los anuncios son los de prueba de Google (todavía no hay cuenta de AdMob). Para probar está bien; así no se publica.
- No hay tienda: la corona y los candados de lo premium no aparecen.
- **No se instala encima de una versión de prueba** instalada por cable: tiene otra firma, y Android pide
  desinstalar antes la que está, con lo que se borran los récords, la ropa elegida y las figuritas de ese celular.
- Baja unos 207 MB (cuenta hecha con los tamaños del paquete; el número de verdad lo muestra Play Console al subirlo).
  Desde los 200 MB Play avisa antes de bajar con datos móviles.

## Datos de la app

| Campo | Valor |
|---|---|
| Nombre del paquete | `ar.com.sebigus.tiny` (no se puede cambiar después) |
| Idioma predeterminado | Español (Latinoamérica), es-419 |
| App o juego | Juego |
| Gratuita o pagada | Gratuita |
| Categoría sugerida | Casual |
| Publicidad | Sí (anuncios que se eligen mirar) |
| Compras dentro de la app | No |

## Textos

**Nombre de la app** (hasta 30 caracteres; es el que ya está cargado en Play Console)

    Tiny: Juguemos juntas

**Descripción breve** (hasta 80 caracteres; sin emojis, símbolos ni llamados a jugar)

    Maquillaje, carrera, memotest y rompecabezas con Tiny, la muñeca de Sebigus

**Descripción completa** (hasta 4.000 caracteres)

    Tiny es un mundo para jugar: cuatro juegos con Tiny, la muñeca de Sebigus, pensados para chicas y chicos.

    MAQUILLAJE
    Tiny en 3D para maquillar paso a paso: labial, pelo de colores, sombras, delineador, máscara y rubor. El juego muestra cómo se hace cada paso y los colores son a elección. Al terminar se suman brillitos, stickers y accesorios. Antes de empezar se elige con cuál Tiny jugar, cada una con su ropa.

    CARRERA
    Tiny corre por un parque, la playa, un reino de dulces, la nieve en Navidad, un bosque de hadas, el fondo del mar y un show de noche. Hay que cambiar de carril, saltar y deslizarse para esquivar obstáculos y juntar moneditas. Cuatro niveles, un modo libre que no termina y cinco conjuntos de ropa para elegir.

    MEMOTEST
    Parejas para encontrar con cartas del mundo de Tiny. Cuatro niveles, de 4 a 16 cartas.

    ROMPECABEZAS
    Once ilustraciones de Tiny para armar, de 4 a 24 piezas. Las piezas se cortan distinto en cada partida.

    ÁLBUM DE FIGURITAS
    Con los sobres que se ganan jugando se completa un álbum de 135 figuritas, siempre sin repetidas.

    PENSADO PARA CHICOS
    - Botones grandes y casi sin texto.
    - Anuncios opcionales: se miran solo si se elige, para seguir una carrera. No hay carteles ni anuncios que aparezcan solos.
    - No pide datos personales ni crear una cuenta.
    - Se puede jugar sin conexión a internet.
    - Un aviso diario opcional, apagado de entrada, que prende una persona grande desde los ajustes.
    - La música y los sonidos se pueden bajar o apagar.
    - Los mejores tiempos y puntajes de cada juego quedan guardados en el dispositivo.

    Tiny es la línea de muñecas de Sebigus.

**Novedades de la versión** (hasta 500 caracteres; para la primera subida)

    Primera versión de Tiny: maquillaje, carrera, memotest y rompecabezas.

## Gráficos

| Archivo | Qué es | Formato |
|---|---|---|
| `icono_512.png` | Ícono de la app | PNG de 32 bits, 512 x 512 |
| `portada_1024x500.png` | Gráfico de funciones | PNG de 24 bits sin transparencia, 1024 x 500 |
| `captura_1_maquillaje.jpg` a `captura_8_inicio.jpg` | Capturas de teléfono, en el orden sugerido | JPEG de 1080 x 1920 (9:16) |

Play acepta de 2 a 8 capturas de teléfono. Para que un juego pueda aparecer recomendado pide al menos tres de 9:16
de 1080 x 1920 o más: las ocho lo cumplen. El ícono y la portada se rehacen con `python tools/play_graficos.py`.

## Declaraciones del contenido de la app

Lo que corresponde contestar según cómo está hecho el juego hoy. El texto exacto de cada pregunta lo pone Play
Console: si alguna no coincide con esta lista, se revisa en el momento.

| Declaración | Respuesta |
|---|---|
| Política de privacidad | https://github.com/ezetarsi/sebigus-tiny/blob/main/docs/play/privacidad.md |
| Anuncios | Sí contiene anuncios |
| Detalles de acceso (antes "Acceso a la app") | "¿Alguna parte de tu app está restringida?": No (no hay cuentas, pagos ni códigos) |
| Clasificación de contenido | Juego; sin violencia, sexo, lenguaje fuerte, drogas, apuestas ni compras; los jugadores no se comunican entre sí ni comparten ubicación |
| Público objetivo | Chicos y grandes (decisión de Ezequiel del 30/11/2026): las franjas de edad las marca él |
| Seguridad de los datos | Recopila y comparte, por la biblioteca de anuncios (guía de AdMob para esta declaración, leída el 28/12/2026): ubicación aproximada, interacciones en la app, registros de fallas, diagnóstico, y dispositivo u otros IDs. Para todos: no efímero, necesario, y con los fines estadísticas, publicidad y prevención de fraudes. Encriptados en tránsito; sin cuentas |
| ID de publicidad | No lo usa (el permiso se saca del manifiesto) |
| App de noticias, de salud, financiera o del gobierno | No |

La política de privacidad se publica desde este mismo repositorio (decisión de Ezequiel del 17/12/2026): esa
dirección es la que se carga en Play Console, así que `privacidad.md` no se mueve ni se renombra.

El paquete incluye la biblioteca de Google Play Games, apagada: no se inicia nunca mientras no haya tablas de
posiciones creadas. Si más adelante se prenden, hay que revisar la política de privacidad y la seguridad de los datos.

### Lo que cambia cuando entren los anuncios y las tablas

Decidido el 21/12/2026: el juego sigue gratis y va a llevar anuncios que el jugador elige mirar (el primero, para
retomar la Carrera al quedarse sin vidas), y tablas de posiciones de Play Games (ver `tablas.md`). **La versión
0.26.3 todavía no tiene nada de eso**: todo lo de arriba vale para ella. Con la primera versión que los traiga hay
que cambiar, antes de subirla:

| Qué | Hoy | Con anuncios y tablas |
|---|---|---|
| Declaración de anuncios | No contiene anuncios | Sí contiene anuncios |
| Descripción completa | Dice "Sin publicidad y sin compras" | Sacar "sin publicidad"; sigue sin compras |
| Política de privacidad | No recopila nada | Versión nueva: nombra a la red de anuncios y a Play Games, y qué recibe cada uno |
| Seguridad de los datos | No recopila ni comparte | Lo que declare la red de anuncios para pedidos dirigidos a chicos (se completa con su guía, al integrarla) |
| ID de publicidad | No lo usa | No lo usa: la versión con anuncios saca del paquete el permiso del identificador de publicidad y pide todos los anuncios con trato de chicos |
| Permisos | Ninguno | La biblioteca de anuncios suma acceso a internet y al estado de la red (y dos permisos internos de Android). La descripción dice "No pide datos personales ni permisos, y funciona sin conexión a internet": cambiar por "No pide datos personales" y "se puede jugar sin conexión" (sin conexión no aparece el botón del anuncio) |
| Clasificación de contenido | Los jugadores no se comunican | Se revisa: las tablas muestran el nombre de Play Games de otros jugadores |

Play recomienda avisarles a quienes ya juegan cuando una app empieza a usar anuncios.

### Lo que cambia cuando entre la compra (Tiny Premium)

Decidido el 22/12/2026: una compra única dentro de la app destraba todo lo premium, lo de hoy y lo que se sume. Con
la primera versión que traiga la tienda de verdad hay que cambiar, antes de subirla:

| Qué | Hoy | Con la compra |
|---|---|---|
| Compras en la app | No tiene | Sí: un producto único, que no se gasta (`tiny_premium`), creado en Play Console con su precio |
| Perfil de pagos | No hace falta | Lo carga Sebigus (datos fiscales y bancarios); sin él no se puede crear el producto |
| Descripción completa | Dice "sin compras" | Sacarlo, y decir qué es gratis y qué trae la compra |
| Permisos | Los de la biblioteca de anuncios | La biblioteca de facturación suma el suyo (`com.android.vending.BILLING`) |
| Quienes ya juegan | No aplica (sin publicar) | Si el juego ya estuviera publicado: Google pide avisarles que se empieza a usar compras |

La compra siempre pasa antes por una pantalla para grandes, y el cartel muestra el precio que da la tienda.

### Lo que cambia con el aviso de cada día

Desde la 0.29.1 el juego puede mostrar un aviso por día ("¡Tu sobre de figuritas de hoy te espera!"), apagado de
entrada: lo prende una persona grande desde los ajustes. Es un aviso local (una alarma del celular): no hay servidor
y no sale ningún dato, así que la política de privacidad y la seguridad de los datos no cambian. Sí cambia:

| Qué | Antes | Con el aviso |
|---|---|---|
| Permisos | Los de la biblioteca de anuncios | Se suman mostrar notificaciones (Android lo pregunta al prenderlos) y enterarse de que el celular se reinició (para volver a poner la alarma) |
| Descripción completa | No los nombra | Conviene decir que hay un aviso diario optativo, apagado de entrada |
