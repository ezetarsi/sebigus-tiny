# Tiny — juego para celular

Minijuegos de **Tiny**, la línea de muñecas propia de Sebigus, para chicos y chicas de menos de 9 años.
Primero Android; iOS cuando la versión de Android esté aprobada.

- Motor: **Godot 4.7** (GDScript, renderer Mobile, vertical 1080×1920 con `stretch=canvas_items`, `aspect=expand`).
- Orden acordado con Ezequiel: **Memotest y Rompecabezas primero**; Maquillaje 3D y Carrera 3D **al final**
  (el Maquillaje ya está; la Carrera se empezó el 23/11/2026).

## Reglas

- **CPU de la PC: nunca más del 70%.** (25/11/2026: con otros programas activos, tres corridas de Blender
  marcaron 70, 71 y 106 %, y una importación de Godot 119 %; el contador que usa `run_limited.ps1` pasa de 100
  con el procesador acelerado, y lo que se lanza con él no puede usar más de 6 de 22 núcleos. Si vuelve a pasar,
  bajar Blender a `-t 2`. Esa tarde, con java, Chrome y node activos, la PC ya estaba al 58 a 88 % antes de que
  yo arrancara nada: unas miniaturas con Python marcaron 129 %, una importación 71 %, una captura 80 % y la
  exportación 83 %.) Todo lo pesado (Godot, Python, Gradle) se corre con
  `tools/run_limited.ps1`: prioridad baja, ~30% de los núcleos, y al final informa el pico y quién lo causó.
  No lanzar tareas pesadas en paralelo. Si la PC ya está cargada por otros programas (el 13/11 corrían las pruebas
  de otro proyecto, `C:\walden\erp`, y el navegador: entre todo se llegó a picos de más del 70%), antes de arrancar
  espera hasta 2 minutos a que baje del 40%.
- Diseño para chicos: botones grandes, casi sin texto, sin castigos ni reloj, sin publicidad ni compras
  y sin datos personales (requisitos de Google Play Familias / Apple Kids). Excepción decidida por Ezequiel
  (24/11/2026): en la Carrera hay tres vidas y sin vidas la carrera termina (sin susto: Tiny frena, se da vuelta
  y se vuelve a intentar). Sigue sin reloj. Otra excepción suya (30/11/2026): en el Memotest y el Rompecabezas
  se guarda el tiempo de cada partida como récord por dificultad. No hay reloj a la vista mientras se juega
  (decisión mía): el tiempo aparece al terminar, con el récord al lado. Y otra (02/12/2026): en el Maquillaje hay
  desafíos con tiempo ("Que se pueda elegir "Libre" u "Objetivos con tiempo""): ahí sí hay un reloj a la vista, como
  una barrita sin números; no se pierde nada cuando se acaba, y Libre sigue sin reloj. (Desde la 0.23.0 esos
  desafíos están apagados, por decisión suya: "Dejalos apagados"; la entrada del Maquillaje es la guía, sin reloj.)
  **Público que se declara en Play Console: chicos y grandes** (decisión de Ezequiel, 30/11/2026, para poder
  competir con otros jugadores: ver la build 0.16.0). La política de Familias se aplica igual: todo lo de arriba
  sigue valiendo; lo que no está aprobado para chicos (el inicio de sesión de Play Games) va detrás de una
  pantalla de edad neutral y nunca hace falta para jugar. **Pedir lo mínimo** (Ezequiel, ese día: "poner la
  fecha completa de nacimiento suena invasivo"): nunca el día de nacimiento, y de lo que se pregunta se guarda
  solo el resultado.
- **Gratis, con anuncios que el jugador elige mirar, y tablas con todos y con amigos** (Ezequiel, 21/12/2026,
  después de pedir "Quiero que moneticemos la app" y de ver las opciones: "La app gratis, pero podríamos poner
  anuncios en diferentes partes como en el de carreras cuando el jugador pierde, que pueda ver un anuncio para
  retomar la carrera. Además quiero que haya una tabla de resultados donde estén todos los jugadores y otra tabla
  para competir con amigos/as"). Reemplaza el "sin publicidad" de la regla de arriba; ese día seguía sin compras
  (**desde el 22/12/2026 hay una, única: ver la regla que sigue**) y sin pedir datos. Yo le había recomendado una
  compra única y eligió anuncios; al día siguiente la trajo él, además de los anuncios. Cómo se aplica (lo que no es cita suya es decisión mía, y se puede cambiar):
  - Solo anuncios que se eligen: un botón que se toca si se quiere y da algo a cambio. Nada de carteles fijos, nada
    que aparezca solo entre pantallas, nada al abrir el juego. Si él pide otro formato, se revisa contra la política.
  - Sin apurar: sin reloj, sin cuenta regresiva y sin que Tiny lo pida (la política de Familias prohíbe "shocking or
    emotionally manipulative tactics to encourage ads viewing").
  - El botón solo aparece si hay un anuncio listo; si no, el juego se ve como siempre.
  - Red de anuncios: la de Google (AdMob), que está en la lista de autocertificadas para Familias
    (`play-services-ads` 19.0.0 o más); todos los jugadores se tratan como chicos (cada pedido con tratamiento
    `CHILD` y contenido `G`), sin anuncios por intereses. La cuenta de AdMob la crea él; bajar el SDK necesita su OK.
  - Las tablas son las de Play Games (cada tabla trae la vista pública y la de amigos): solo para quien pasa la
    pantalla de edad como grande. Los menores de 13 no entran: para ellos haría falta una tabla propia, sin decidir.
  Ver Estado, "Monetizar la app", y `docs/play/tablas.md`.
- **Una compra única destraba todo lo premium** (Ezequiel, 22/12/2026, a mi pregunta de si lo premium se ganaba
  jugando o era pago: "La app gratis pero una unica compra de $5000 destraba todo el contenido premium actual y el
  futuro"; y minutos después: "el premium habilita 1 revive gratis (sin video) para cada carrera nueva"). Cambia el
  "sigue sin compras" de la regla de arriba: ahora hay **una** compra, única (no se gasta ni se repite; nada de
  monedas del juego ni de compras de a una). La trajo él: ya no corre lo de "no volver a proponérsela". Los anuncios
  que se eligen mirar siguen como están para quien no compró (no dijo que se vayan). Cómo se aplica (lo que no es
  cita suya es decisión mía, y se puede cambiar):
  - Tomé "$5000" como pesos argentinos (no lo aclaró). El precio se carga en Play Console y el juego muestra el que
    le da la tienda (`Premium.precio()`; `PRECIO_DE_MUESTRA` es solo para la tienda de prueba).
  - Lo premium que no se tiene se ve con un candado. El cartel del pase nunca se abre solo (lo abre un candado o la
    corona del inicio), sin reloj, sin cuenta regresiva y sin que Tiny lo pida. Antes de la tienda va una pantalla
    para grandes (una cuenta): Google no la exige, Apple sí en su categoría Niños.
  - Seguir gratis: una vez por carrera, como con el anuncio (no se suma después un segundo "seguir" con anuncio).
  - **Qué es premium todavía no está decidido** (`Premium.CONTENIDO` está vacío). El juego no está publicado: parte
    de lo de hoy puede salir premium sin sacarle nada a nadie. Propuesta mía, sin contestar: gratis, los cuatro
    juegos con todos sus niveles y lugares, dos conjuntos (ADVENTURE y LUCY_TEEN) y seis rompecabezas; premium, los
    otros tres conjuntos (galaxia, color y bailarina), cinco rompecabezas (sirena, estrella pop, vaquera, pastelera y
    fashion), todo lo nuevo que se sume y el seguir gratis.
  - La tienda de verdad (la biblioteca de facturación de Google Play, en un plugin de Android como el de los
    anuncios) necesita su OK para bajarla, el producto creado en Play Console y el perfil de pagos de Sebigus.
    Mientras tanto la tienda es simulada y no cobra.
  Ver `scripts/premium.gd` y Estado, build 0.28.8.
- **Las recompensas son un álbum de figuritas** (Ezequiel, 22/12/2026, pidió "un sistema de recompensas por jugar
  una carrera diaria, por conectarse 1 día, 1 semana seguida, 1 mes seguido, etc. Notificaciones para que el usuario
  entre todos los días a cumplir el objetivo"; a mi propuesta: "Sí, el álbum"). Lo que sigue es lo que le propuse y
  aceptó así, en una línea; los números son míos y se pueden cambiar: no hay moneda del juego (el premio es siempre
  un sobre de figuritas, nunca repetidas); un sobre por cada día que se entra y otro por la carrera del día, se
  llegue o no; sobres dorados en las rachas; **sin castigo**: un día faltado por semana no corta la racha, y si se
  corta empieza otra sin perder nada ni decir que se perdió algo; las notificaciones, a lo sumo una por día, apagadas de entrada y
  prendidas por una persona grande (hechas en la 0.29.1, sin probar en el celular: ver `scripts/avisos.gd`). Lo premium y las figuritas no se mezclan: lo
  premium se compra, las figuritas se ganan. Ver `scripts/recompensas.gd` y Estado, build 0.29.0.
- **Maquillaje: nunca la ropa blanca y nada marcado sobre Tiny** (Ezequiel, 02/12/2026, al ver la 0.23.0 en su
  celular: "Nunca ofrecer el skin base de tiny (ropa blanca) y no marcar con un circulo en la cara o pelo lo que hay
  que pintar, ya el maquillaje y su logo es bastante (o tiene que ser) claro"). El conjunto base (`deportiva`: su top
  y su short blancos) no se ofrece en el cartel de las Tiny ni se ve al entrar; lo que guía es el producto de la
  bandeja, con su dibujo: si un ícono no se entiende solo, se mejora el ícono, no se agregan marcas sobre ella. **En
  la Carrera tampoco** (Ezequiel, 04/12/2026, a mi pregunta de si ahí la dejaba: "Sacala en la carrera también"): el
  selector de conjuntos y el festejo del Memotest no la ofrecen (`CarreraTiny.NUNCA`). Ningún selector de variantes
  de Tiny ofrece la ropa blanca.
  **La demostración sí va** (Ezequiel, 16/12/2026: "nunca subiste el cambio que te pedí que era señalar el área en
  donde se tenía que colorear con el maquillaje activo. Cada vez que se empieza con un maquillaje nuevo, tiene que
  señalarse de alguna manera como se tiene que maquillar esa zona / parte. La demostración puede mover el "cursor" con
  el icono del maquillaje y frotarse solo sobre la zona que corresponda. hasta que el jugador empiece a hacerlo por su
  cuenta, si pasan 3 segundos sin actividad, que otra vez muestre lo que tiene que hacer o donde"). Ese pedido no
  estaba anotado (lo anotado era lo contrario, lo de los círculos); desde la 0.26.0 está hecho: `MakeupDemo`. Lo que
  sigue sin ir son marcas fijas sobre Tiny (aros, flechas, resaltados que se quedan): la demostración es un gesto
  que pasa y se va, con el mismo cursor que sigue al dedo.
- **Git: commitear y pushear siempre** (Ezequiel, 15/12/2026: "Sí, commitea y pushea tu trabajo siempre de acá en
  adelante"). Desde ese día el proyecto es un repositorio con `origin` en `git@github.com:ezetarsi/sebigus-tiny.git`
  (rama `main`; lo armó otra sesión suya, "SebiDev"). Al cerrar cada tanda de trabajo: `git add -A`, un commit con un
  mensaje en castellano que diga qué cambió, y `git push`. Quedan fuera (`.gitignore`): `art_source/` (los originales
  de arte, 3,9 GB: **solo están en esta PC**, también lo que baja de Meshy), `android/`, `build/` y `.godot/`. El
  repo tiene `core.autocrlf=false`.
- Identidad: lila/violeta, rosa chicle y turquesa (`scripts/ui/ui.gd`); fondos de Diseño; lema «Juguemos juntas» (el home de Diseño trae escrito «Un mundo para jugar»: es el que usan el
  gráfico de portada y los textos de la ficha de Play; sin preguntarle a Ezequiel cuál de los dos vale).
- Créditos del generador de medios: no gastar sin OK escrito de Ezequiel y antes ver el costo con `get_cost`
  (plan gratis; quedan 3,9 de 10 el 04/11/2026, después de la voz del maquillaje; el 16/12/2026 el plan es
  Starter y había 109,46 créditos; después de las pruebas de voz con Luna, Remy y Chloe, 107,66). El servicio de voz a veces
  rechaza pedidos seguidos (429): de a uno anda.
- Meshy (modelos 3D por API, https://docs.meshy.ai): la clave está en la variable de entorno de usuario
  `MESHY_API_KEY` (no va al proyecto). Mismo criterio: ver el costo y OK escrito de Ezequiel antes de cada pedido.
  El 07/11/2026: 125 créditos (110 del mes, se renuevan el 1/12; 15 fijos). Varias vistas a 3D con textura 2K/4K
  = 30 (solo malla 20), esqueleto 5, animación 3 por acción, rehacer la malla 5. Prueba del 07/11 (OK de Ezequiel):
  `tools/tiny3d/meshy_tiny.py` (4 vistas de cuerpo entero, pose A, textura 2K, 30 créditos; quedan 95) →
  `art_source/tiny3d/meshy/` (`tiny_meshy.glb`, 1,9 M triángulos); en el visor como "Meshy 1". Pelo con la
  forma de la ficha y mechones marcados; cara menos fiel que la nuestra (ojos chicos y sombreados). Prueba 2
  (`meshy_tiny.py 2`, 35 créditos; quedan 60): textura guiada por el busto (cara más grande), 4K, forma fina, mejora
  de imagen y malla rehecha en cuadrados → `tiny_meshy2.fbx` (36.787 cuadrados; el .glb la guarda en triángulos)
  y `tiny_meshy2_original.glb` (sin rehacer); "Meshy 2" en el visor. Mucho mejor: ojos grandes con pestañas, pelo
  suave con jopo y raya, cuerpo entero coherente de espalda. Rehacer la malla a 40 mil borra el relieve de ojos y
  boca (la original, 490 mil triángulos, viene sin textura). Ezequiel hizo en la página una que salió mejor
  (Image to 3D con una sola imagen, Meshy 7, estándar, textura 2K, mejora de imagen, sin pose ni malla rehecha:
  628 mil triángulos; no la puede bajar con el plan gratis). Prueba 3 (`meshy_tiny.py 3`, 30 créditos; quedan 30):
  esas mismas opciones con la ficha de frente de cuerpo entero, pero en pose A (para el esqueleto) →
  `tiny_meshy3.glb`/`.fbx` (930 mil triángulos); "Meshy 3" en el visor. Esqueleto (OK de Ezequiel): Meshy acepta
  hasta 380 mil triángulos, así que se achica gratis en Blender (`tools/tiny3d/meshy_achicar.py` → 150 mil) y se
  manda con `tools/tiny3d/meshy_rig.py 3` (5 créditos; quedan 25): 24 huesos (Hips, Spine, Head, brazos, piernas,
  pies) y ya trae caminar y correr (ciclo de 17 cuadros) → `tiny_meshy3_rig.*`, `_correr.*`, `_caminar.glb`. En el
  visor corre con el botón "Correr" (copia sin la esfera auxiliar que trae el archivo).
  Mechones (gratis, `tools/tiny3d/meshy_mechones.py`, Blender): 1.100 tiras finas con hebras y transparencia sobre
  el pelo de Meshy 3; siguen las hebras pintadas en su textura (tensor de estructura llevado al 3D con el UV de cada
  triángulo), toman el color del pelo de abajo y dejan puntas sueltas donde termina el pelo; pesos copiados del
  cuerpo, así corren con ella → `tiny_meshy3_mechones.glb`; "Meshy 3 + mechones" en el visor; lámina
  `docs/tiny3d_meshy3_mechones.jpg`. Cada tira tiene que mirar hacia afuera (con las caras al revés, el visor las
  sombrea de espaldas: rayones oscuros). Los pesos de los mechones salen solo de las caras de pelo (con el cuerpo
  entero, las puntas sueltas seguían a la espalda).
  Pelo que se mueve (gratis, `tools/tiny3d/meshy_pelo.py` → `tiny_meshy3_pelo.glb`; los mechones van encima con
  `MM_SRC=tiny_meshy3_pelo.glb`): Meshy había pegado casi la mitad del pelo a los brazos (al correr se arrugaba sobre
  los hombros). El pelo es una cáscara aparte, 5-8 cm detrás de la espalda: 7 cadenas (27 huesos) colgadas de la
  cabeza, el pelo pesado a la cabeza y a las cadenas (por ángulo y alto, igual en los vértices repetidos de las
  costuras), y un balanceo simulado horneado en "correr": resortes amortiguados que siguen una mezcla cabeza/pecho
  sacada del cuerpo de cada instante (si el destino se mete en el cuerpo, el resorte y el choque pelean y se vuelve
  loco), un poco de aire que lleva las puntas atrás, cadenas vecinas acopladas (si no, el brazo pliega el pelo) y
  choques que quitan la velocidad hacia adentro. La carrera pasó a cuadros enteros a 30 por segundo (0-19, sin el
  saltito de cada vuelta). GIF antes/ahora: `docs/tiny3d_meshy3_pelo_correr.gif`; en el visor, "Meshy 3 + mechones".
  **Meshy 4 (13/11/2026):** Ezequiel hizo otro modelo en la página de Meshy y lo bajó ("es la Tiny más linda"):
  `art_source/tiny3d/meshy4/tiny_meshy4.glb` (ver Estado). Ese día el saldo era de 160 créditos (145 del mes + 15
  fijos; a la mañana había 195: el modelo de la página costó 35). **Esqueleto de Meshy 4 (13/11/2026, con el OK de Ezequiel: "Sí, pedilo"):**
  `python tools/tiny3d/meshy_rig.py 4`, 5 créditos; quedan 155 (140 del mes + 15 fijos). Lo que devolvió y lo que
  hubo que rehacer (los pesos) está en Estado. **15/11/2026: la cuenta de Meshy pasó a Pro** (Ezequiel: "mi cuenta
  de meshy ya es la pro, así que podemos hacer cualquier cosa mejor"): 1.155 créditos (1.140 del mes + 15 fijos).
  Sigue el mismo criterio: ver el costo y OK escrito antes de cada pedido. Animaciones: 3 créditos por acción
  (`tools/tiny3d/meshy_anim.py`, hasta 10 por pedido; la biblioteca de 678 acciones se lista gratis). El esqueleto
  pedido el 13/11 vence el 16/11/2026 a las 18:04: después hay que pedir otro (5 créditos) antes de animar.
  El 15/11, con el OK de Ezequiel ("Sí a lo que solicitaste con Meshy y sus costes"), cuatro animaciones (12
  créditos): quedan 1.143 (1.128 del mes + 15 fijos). La biblioteca que lista la API trae números que ya no se
  pueden pedir (Meshy los rechaza sin cobrar): la lista vigente está en la documentación. Ver Estado.
  El 15/11, con el OK de Ezequiel ("Sí, pedilo"), el salto en carrera (acción 467, 3 créditos): quedan 1.140
  (1.125 del mes + 15 fijos). Según la documentación de ese día: un pedido puede llevar hasta 10 acciones
  (`action_ids`, se cobra cada una); `post_process` solo cambia los cuadros por segundo o el formato (no mejora
  nada); y hay "Text to Motion" (un movimiento a partir de un texto, de 2 a 10 s: 10 créditos en modo `prime`, 3 en
  `swift`), que se le aplica al esqueleto con `motion_task_id` (más los 3 de la animación). Sin probar.
  Ropa en 3D (15/11, OK de Ezequiel: "ok", con tope de 150 créditos para las dos primeras prendas): 106 créditos
  (53 por prenda: 9 la imagen de Tiny vestida, 9 la de la prenda sola, las dos con Image to Image `nano-banana-pro`,
  y 35 el modelo con Image to 3D, Meshy 7.1, geometría Ultra y textura 4K con PBR); quedan 1.034 (1.019 del mes +
  15 fijos). Ver Estado, "Prendas modeladas". Ese mismo día, al pedir las botas, las correcciones y la física,
  Ezequiel: "No importa el consumo de créditos". Para la ropa 3D (prendas, calzado, texturas, correcciones) se pide
  lo que haga falta sin frenar por un OK en cada pedido, informando después lo gastado y sin derrochar (el tope del
  script, `BUDGET`, quedó en 600); para un gasto de otro tipo siguen el costo a la vista y el OK. Gastado después:
  107 créditos (las botas chatas que Ezequiel rechazó, 53; la retextura del tutú, 10, que le cambió los colores y no
  se usa; la bota con taco, 44: 9 la imagen y 35 el modelo). Quedan 927 (912 del mes + 15 fijos).
  El 24/11/2026, las zapatillas de correr de la Carrera (44: 9 la imagen y 35 el modelo; Ezequiel: "las zapas las
  quiero perfectas en 3D, no pintadas solamente"): quedan 883 (868 del mes + 15 fijos). Ese día, para las skins
  de la Carrera, el vestido del look FASHION_COLOR: 67 (9 la Tiny vestida, 9 + 9 el vestido solo, que la primera
  vez salió con breteles, 35 el modelo y 5 la malla rehecha). Quedan 816 (801 del mes + 15 fijos). Y el conjunto
  ADVENTURE entero en una pieza (Ezequiel: "Sí, ADVENTURE"): 53 (9 + 9 + 35). Quedan 763 (748 del mes + 15 fijos).
  Y el look LUCY_TEEN (Ezequiel: "Seguí con LUCY_TEEN"): 159. En pose A, 62 (9 la Tiny vestida, 9 + 9 la ropa
  sola, que la primera vez salió con la pollera larga, y 35 el modelo, que no sirvió: ver "Skins"); en pose T, 53
  (9 + 9 + 35); y las zapatillas lilas, 44 (9 + 35). Quedan 604 (589 del mes + 15 fijos). El tope del script
  (`BUDGET`) pasó de 600 a 1.000: iban 536.
  **01/12/2026:** el saldo sigue en 604 y los créditos del mes se renuevan el **14/12/2026** (no el 1: lo dice
  `monthly_resets_at` del saldo). Precios de ese día (docs.meshy.ai/en/api/pricing): imagen con
  `nano-banana-pro` 9 (Text to Image o Image to Image; `nano-banana-2` 6, `nano-banana` 3); Image to 3D con
  Meshy 7.1: solo malla 20, con textura 2K o 4K 30, 8K 35, y 5 más con la geometría Ultra
  (`geometry_resolution` 2k o 4k); rehacer la malla va gratis dentro del pedido (`should_remesh` +
  `target_polycount`) o 5 aparte; Text to 3D 20 + 10; retexturar 10; esqueleto 5; animación 3 por acción.
  **Modelos de los lugares de la Carrera** (`tools/tiny3d/meshy_escena.py`, tope propio de 600; también la
  monedita y el corazón, en `comun`: 78, pedidos el 01/12/2026 con su OK): 39 por cosa
  (9 la imagen, 30 el modelo). Para la playa, 12 cosas = **468, pedidas el 01/12/2026 con el OK de Ezequiel**
  ("OK, pedilos"): cobró justo lo previsto y no hubo que repetir ninguna. **Quedan 136 (121 del mes + 15
  fijos) hasta el 14/12/2026.** Después de la monedita y el corazón (78): **quedan 58 (43 del mes + 15 fijos).**
  El tope de `meshy_escena.py` (`BUDGET` 600) va en 546.
  **02/12/2026, la deslizada de la Carrera** (8 créditos; a mi pregunta de si pedía las dos animaciones de
  deslizarse, 11, o solo la baja, 8, Ezequiel: "La de deslizarse corriendo nomas"): esqueleto nuevo (5; el del 13/11
  ya no existe para Meshy: 404) y la acción 517, "Slide Right" (3). **Quedan 50 (35 del mes + 15 fijos) hasta el
  14/12/2026.** El esqueleto nuevo vence el 05/12/2026 (para otra animación después de esa fecha, otros 5). Se pide
  con `python tools/tiny3d/meshy_rig.py 4 --otra-vez`, que no pisa nada: el pedido viejo queda en
  `rig4_<fecha>.json` y lo que baja va a `rig_<fecha>/`. **Un esqueleto pedido de nuevo no sale igual al anterior**
  (ver la build 0.21.0): las acciones nuevas pasan al esqueleto de siempre en `meshy_pesos.py` (`retarget`).
  **15/12/2026: Dulces, Nieve y lo que cruza en la playa (1.482 créditos).** Ese día el saldo era de 1.515 (1.000
  del mes, que se renuevan el 14/01/2027, y 515 fijos: eran 15; no sé de dónde salieron los otros 500). Le mostré
  la lista entera por mapa con su costo (`docs/carrera_modelos_por_mapa.md`: 103 modelos, 4.017 créditos entre los
  siete lugares) y contestó: "El parque dejalo bien lindo. Y sí, pedí". Pedido: 22 cosas de Dulces, 15 de Nieve y
  las gaviotas de la playa, 38 x 39 = 1.482 (342 las imágenes, 1.140 los modelos); salieron todas bien a la
  primera, sin repetir ninguna. **Quedan 33 (0 del mes + 33 fijos) hasta el 14/01/2027.** El tope de
  `meshy_escena.py` (`BUDGET`) pasó a 2.028 y quedó completo. Precios confirmados ese día en la página (imagen 9,
  modelo con textura 2K 30); `"ai_model": "latest"` de Image to 3D ya es meshy-7.5. **Lo que sigue, cuando haya
  créditos:** primero el Parque (lo pidió "bien lindo" y es el primer nivel): los 12 de la lista (468) y los 8 de
  las piezas nuevas que se le sumaron ese día (banco, farol, fuente, cantero, molinete, calesita, glorieta y globo
  aerostático: 312), 780 en total; sus 20 descripciones ya están en `COSAS["parque"]` de `meshy_escena.py` (con el
  tope completo, el script no deja pedir nada: para pedir hay que subir `BUDGET` con su OK). Después Bosque (13,
  507), Show (13, 507) y Mar (27, 1.053). Ezequiel, ese día, con el saldo en 33: "continuá con los modelos"; le
  avisé que sin créditos no se podía pedir más y seguí con lo que no cuesta.
- **Las texturas no se achican nunca** (Ezequiel, 01/12/2026, cuando yo estaba pasando las de los modelos de la
  playa de 2048 a 1024 px: "No achiques texturas nunca, dejemoslo original y testeamos"). Van a la resolución
  con la que vinieron; si pesan (memoria, fluidez), se mide en el celular y se le muestra el número antes de
  tocar nada. (Godot las guarda en el APK con pérdida, WebP 0,9, como todas las texturas de los modelos: eso
  no cambia la resolución.)
- **Escenarios con modelos lindos y luz de verdad** (Ezequiel, 01/12/2026, cuando yo iba a armar la playa con
  formas simples como el parque: "Usemos modelos bien lindos para las cosas, linda agua, linda arena, lindos
  objetos, sombrillas, pelotas de playa, palmeras, verano playa! [...] Pero usá modelos lindos. Iluminación
  dinámica, etc"). Los lugares nuevos, sus obstáculos y su decorado van con modelos de verdad (Meshy, con el
  costo a la vista y su OK), materiales trabajados y un sol con sombras; las formas simples, solo de piezas
  provisorias mientras llegan los modelos. Lo que cuesta se mide en el celular.
- **Los modelos, lo más parecido posible a sus diseños** (Ezequiel, 21/12/2026, al ver la lámina de las 27
  imágenes del Mar: "Que los modelso sean lo MÁS parecido posible a tus diseños, están increíbles tus diseños"; y
  preguntó: "Cuando pasas el prompt para el modelo 3D, pasás solo la descripción o también esa imagen que
  armaste?"). El 3D se pide **solo con la imagen** (Image to 3D, sin texto; la descripción es para generar la
  imagen). Cada modelo se compara en el juego con su imagen de diseño (forma, colores, brillo) antes de darlo por
  bueno, y lo que se aleje se corrige: primero gratis (el material del juego: saturación, brillo, luz), después
  con créditos si hace falta (rehacer la malla con más triángulos, 5; repetir el modelo, 30). Lo que juega en
  contra, a tener a la vista: la malla liviana (`caras`), que se pide así por el celular; `remove_lighting`, que
  saca de la textura el sombreado suave del diseño (el juego pone su luz), e `image_enhancement`, con el que
  Meshy retoca la imagen antes de modelar. Vale para todos los lugares, también los ya hechos.
  **La luz también cuenta** (Ezequiel, ese mismo día, comparando en el juego: "Siento que todo tiene una iluminación
  básica, puede ser? Lo noto cuando comparo las imágenes boceto que armaste contra los modelos in game"). Un modelo
  no está "como su diseño" porque calcen el color y la claridad promedio: se mide también cuánta sombra tiene (el
  10 % más oscuro y el 10 % más claro) y se mira si se leen los huecos. Ver Estado, build 0.28.1.
- **La mejor configuración, siempre** (Ezequiel, 15/11/2026: "Siempre usá la mejor configuración posible, la de
  mejor resultados, no escatimes"): en Meshy, en los renders y en las simulaciones se elige y se propone la opción
  que da el mejor resultado, no la más barata ni la más rápida. Siguen en pie el costo a la vista y su OK escrito
  antes de cada pedido que gasta créditos, y el tope de CPU (la calidad se gana con más tiempo, no con más carga).
- **La ropa, fiel al look de Diseño** (15/11/2026: hice las botas chatas para que calzaran en el pie apoyado de
  Tiny y Ezequiel las rechazó: "no son ni parecidas las botas, tienen taco las originales"). Cada prenda y cada
  calzado tiene que reconocerse como el del dibujo (forma, taco, largo, color, brillo): antes de pedirlo se mira de
  cerca el recorte del original, y la imagen que da Meshy se compara con él antes de gastar en el 3D. Si el diseño
  no calza en el cuerpo de Tiny se adapta el calce (el pie queda escondido dentro de la bota), no el diseño.
- Programas de afuera: Blender 5.2 (winget) y Real-ESRGAN (`%LOCALAPPDATA%\realesrgan`, gratis, GitHub v0.2.5.0,
  usa la placa de video). A Blender pasarle `-t 4` además de `run_limited.ps1`.

## Material gráfico

| Origen | Qué hay | Se copia a |
|---|---|---|
| `H:\z.Eze Tarsi\TINY_APP\` | Lo que entrega **Diseño** (fondos, ilustraciones del rompecabezas, etc.) | `art_source/diseno/` |
| `H:\z.Eze Tarsi\TINY_APP\PUZZLE\Tiny Sin logo\` | Las 11 ilustraciones del rompecabezas **sin el logo de Tiny** (`1.png` a `11.png`, 7678×11445, 36 a 54 MB cada una; cuál es cada una está en `PUZZLES` de `build_assets.py`). Son las que usa el juego. Las `TINY_*.jpg` de `PUZZLE\` son las mismas con el logo arriba: de ahí solo se usa `TINY_EN SU CUARTO.jpg`, para el fondo del Maquillaje (`ROOM_SRC`) | `art_source/diseno/PUZZLE/Tiny Sin logo/` |
| `C:\odoo19\entregas\tiny_referencias\` | Logos, banners y fotos de producto (lo juntó la sesión "Devi") | `art_source/referencias/` |
| `X:\DISEÑO Y COMUNICACIÓN\TINY\TINY MUÑECAS\RECURSOS\ASSETS\PNG + PSD EDITABLES\` (en la PC de Ezequiel; acá `X:` es otro recurso: `\\192.168.1.100\compartido4\DISEÑO Y COMUNICACIÓN\...`) | Íconos de Diseño de las muñecas: ~700 PNG de 2000 px con transparencia en 41 temas (azafata, cocina, hadas...) + PSD. De ahí eligió Ezequiel las cartas del memotest | — |
| `C:\Users\Ezequiel Tarsitano\Downloads\Definido\` | Las 22 cartas del memotest que eligió Ezequiel | `art_source/memotest/` (a 1024 px) |
| `C:\Users\Ezequiel Tarsitano\Downloads\` | Música: "Versión antigüa - Nuestra revolución (1).mp3" (cantada, menú) y "Version instrumental.mpeg" (es un MP3; jugando) | `art_source/musica/menu.mp3`, `juego.mp3` |

Solo se copia a `art_source/` lo que el juego usa (lista en `tools/build_assets.py`). `art_source/` tiene
`.gdignore`: Godot no importa los originales. De ahí, `build_assets.py` genera `assets/` (versiones livianas).
Para sumar un archivo nuevo de Diseño: agregarlo a la lista en `build_assets.py`, correr `--sync` y después sin argumentos.

## Sonido

- `Sfx` (autoload): `play(id)` efectos, `say(id)` / `say_one([...])` voz, `set_level("musica" | "sonidos", 0-5)`
  (se guarda en `user://ajustes.cfg`). La música baja sola mientras habla la voz; `say(id, true)` encola en vez de cortar.
- **Volumen (0.8.1):** en los ajustes del menú (engranaje), una fila para la música y otra para los sonidos (efectos
  y voz): un botón redondo que lo apaga o lo prende y cinco barritas que se tocan o se arrastran (`VolumeBars` en
  `main_menu.gd`). Buses: "Sonidos" (su volumen es el nivel), "Voz" (manda a Sonidos; se mide antes de ese volumen,
  así la boca de Tiny se mueve igual aunque esté bajito) y "Musica". La música viene en el nivel 4 (como sonaba; el
  5 es más fuerte) y los sonidos en el 5. Prueba: `--scene=menu --ajustes`.
- **Música apagada de entrada (02/12/2026,** Ezequiel, después de una reunión con Santi: "Música off por defecto,
  activable desde el menú si se quiere"): el nivel de la música arranca en 0 (`levels` en `sfx.gd`) y al prenderla
  desde el engranaje va al 4. A quien ya tenía ajustes guardados se le apaga una sola vez (`AJUSTES_VERSION` = 2: el
  juego mismo reescribe `user://ajustes.cfg` la primera vez que abre; después queda como la deje). Los sonidos y la
  voz siguen en 5. **Ojo al comparar los archivos de Ezequiel después de instalar la 0.23.0: `files/ajustes.cfg`
  cambia solo, por esto.**
- **Voz:** "Annie" (ElevenLabs, generador de medios), 32 frases con voseo (12 son de Tiny en el maquillaje,
  `maq_*`). La voz va por su propio bus ("Voz"): `Sfx.voice_level()` dice cuánto suena y mueve la boca de Tiny;
  `Sfx.say_soon(id)` espera si ya está hablando. Guion en `VOZ_GUION` de
  `tools/build_assets.py`; originales en `art_source/voz/`. Para cambiar la voz (o usar una grabada) basta con
  reemplazar cada mp3 con el mismo nombre y correr `build_assets.py`.
- **Dónde se escuchan y se eligen las voces** (16/12/2026, Ezequiel: "Quizás quiero cambiar la voz de Tiny, cuál
  era la página con todas sus variantes para elegir?" y "Creo que lo hice desde la página, ademas solo veía las de
  mujer no de hombre"): en la página del generador de medios (Higgsfield), https://higgsfield.ai/audio → "Texto a
  voz" → el recuadro "Subir multimedia" → pestaña "Voces" → "Filtrar" → Género "Femenina" (también filtra por edad:
  joven, mediana edad, mayor). Cada voz tiene su botón de reproducir; la lista se ve sin iniciar sesión. Ahí eligió
  "Annie" el 03/11/2026. Son las mismas 115 voces (70 de mujer, 45 de hombre) que da `list_voices` del conector,
  en el mismo orden. "Annie" es la `voice_id` `f2801b0f-e345-598e-86f5-8364d886d96b` (`voice_type` "preset") y las
  frases se pidieron con el modelo `text2speech_v2`, variante `elevenlabs`: 0,15 créditos por frase en noviembre
  (las 32, unos 4,8). Para cambiarla: él dice el nombre de la que le gusta, se le manda una frase de prueba con esa
  voz y, con el costo a la vista y su OK, se regeneran las 32 de a una, `build_assets.py`, importar y exportar.
  **Pruebas con Luna y Remy (16/12/2026,** Ezequiel: "Probá hacer las voces con Luna y Remy y dame previews para
  ver como suenan"; 1,2 créditos: 8 frases a 0,15): cuatro frases del guion con cada una (`hola`, `casi`,
  `memo_gane`, `maq_lista`), en `art_source/voz/pruebas/<luna|remy>/<id>.mp3` (mismo nombre y mismo formato que las
  del juego, 128 kbps mono: si elige una, esas cuatro ya sirven y faltan 28, 4,2 créditos); en
  `pruebas/escuchar/` están las copias que se le mandaron por el chat, con las mismas cuatro de Annie para comparar.
  Luna es la `voice_id` `375a3398-e3b4-4f91-845d-42181e352899` y Remy la `b9c5c5db-4eb7-468a-a0b7-d06423af0335`
  (las dos, "preset", mujer joven). Pedidas de a dos por tanda (`generate_audio_batch`), ninguna rechazada.
  Ese mismo día sumó una tercera ("y agregá a Chloe"; 0,6 créditos): las mismas cuatro frases en
  `pruebas/chloe/`; Chloe es la `voice_id` `e9cfbbf0-4476-46be-b396-596eb774b165` ("preset", mujer joven).
  `build_assets.py` solo copia los mp3 sueltos de `art_source/voz/`: lo que hay en `pruebas/` no va al juego.
  Sin decidir cuál queda (yo no puedo escuchar audio: la pronunciación y el voseo los juzga él).
- **Música:** la canción "Nuestra revolución" (cantada) en el inicio y el menú y su instrumental mientras se juega
  (`assets/audio/musica/menu.mp3`, `juego.mp3`; `Sfx.music_for(pantalla)`, que llama `Game` al cambiar de pantalla).
- **Sonidos de fondo de cada lugar de la Carrera (desde el 21/12/2026).** Pedido de Ezequiel: "Tiene que haber
  sonidos característicos de fondo todo el tiempo, en el de la playa por ejemplo, gabiotas, sonido de olas y agua,
  leve viento". `scripts/ambiente.gd` (`Ambiente`; lo crea `Sfx`: `Sfx.ambiente(lugar)`, "" lo apaga): de cada
  lugar, en `assets/audio/ambiente/<lugar>/`, un `fondo.<wav|mp3|ogg>` que suena siempre (se repite solo, fundiendo
  su final con su principio: el archivo no tiene que empalmar) y los `suelto_*.<ext>` que haya (una gaviota, un
  trino), que suenan cada 5 a 13 s al azar, con el volumen y el tono apenas cambiados. Un lugar sin archivos queda
  en silencio. Bus "Ambiente" (-9 dB), que manda a "Sonidos": lo regula y lo apaga el volumen de los sonidos. La
  Carrera lo llama al entrar (el parque, detrás del cartel de niveles), en cada cambio de lugar (`_ambiente`: se
  funden en 1,6 s) y al salir. En las capturas (`--shot`) no suena; sin ventana escribe `ambiente: playa · fondo sí
  (21.0 s) · sueltos 0`. **Hoy solo hay un fondo, provisorio y sintetizado: el de la playa** (olas y viento:
  `python tools/make_audio.py olas`); se lo mandé para escuchar. **De dónde sacar los definitivos:** el catálogo
  de efectos del conector (Epidemic Sound) **no sirve**: su licencia es por sonido y por video ("One download
  covers one track in one video"), no para un juego publicado. Sí se pueden generar con el modelo
  `mirelo_text_to_audio` del generador de medios ("Text-to-audio sound effect generation... Game pipeline only"):
  0,25 créditos por segundo (10 s = 2,5; 3 s = 0,75, cotizado ese día con `estimate_audio_cost`). Propuesta: por
  lugar, un fondo de 20 s (5) y dos sueltos de 3 s (1,5): 6,5 por lugar, unos 46 para los siete. **Gasta
  créditos: falta su OK.** Yo no puedo escucharlos: los juzga él.
- **Efectos:** síntesis propia con `tools/make_audio.py` (16 efectos: los 10 de siempre y, para la Carrera, `moneda`,
  `salto`, `choque`, `vida`, `desliza` y `rollers`; con nombres, `make_audio.py moneda salto`, escribe solo esos: los demás tienen azar y no se
  tocan; también hace la cajita musical de 19 s que se
  usaba de música: ya no se usa y no va al APK).

## Estructura

| Ruta | Qué es |
|---|---|
| `scripts/game.gd` | Autoload `Game`: cambio de pantalla (`go`, `fade_to`, `heart_to` con el corazón), carga por adelantado (`warm_up`), botón Atrás de Android, opciones de prueba, `mark()` (tiempos, solo en versiones de prueba); `recuerdos` (lo que una pantalla guarda mientras el juego está abierto, como la bolsa de las Tiny del Maquillaje: ahí y no en una `static var` de su script, ver la build 0.23.0) |
| `scripts/sfx.gd` | Autoload `Sfx`: efectos, voz y música |
| `scripts/ranking.gd` | `Ranking`: competir con otros jugadores (las tablas de Google Play Games), solo para quien pasó la pantalla de edad como grande. **El servicio es un plugin de Android propio, `TinyPlayGames`** (desde la 0.17.1; `Ranking` le habla directo, `_play`: `iniciar`, `entrar`, `mandar`, `abrirTablas` y la señal `sesion`), pero `disponible()` da falso mientras `TABLAS` no tenga ningún id: el plugin está en el APK y no se inicia nunca, y en el juego no aparece nada de esto. En la PC, el simulacro de prueba (`--ranking=simulado`). `TABLAS` = el id de cada una de las 13 tablas (vacíos hasta crearlas en Play Console). Guarda en `user://ranking.cfg` solo si se contestó como grande o no. `Game` llama a `Ranking.arrancar()` al abrir: el servicio se inicia solo si ya se contestó como grande. `scripts/ui/edad.gd` (`Edad`: la pantalla de edad neutral; `PREGUNTA` = "anios", cuántos años tenés, o "mes_anio") y `scripts/ui/records_panel.gd` (`RecordsPanel`: "mis récords", el cartel que abre el trofeo del home; su botón del mundo solo aparece si `Ranking.ofrecer()`) |
| `scripts/anuncios.gd` | `Anuncios` (desde el 21/12/2026): los anuncios que el jugador elige mirar. `disponible()`, `hay()` (hay uno listo ahora: solo entonces se ofrece el botón) y `ver(sobre, al_volver)`, que llama a `al_volver(gano)` cuando el anuncio se cierra (`gano` = se lo miró entero). **En el celular, desde la 0.27.4, los muestra el plugin de Android `TinyAnuncios`** (`tools/tiny_android/src/.../TinyAnuncios.java`, con el SDK de anuncios de Google, `play-services-ads` 25.6.0: `iniciar(unidad)`, `hay()`, `mostrar()` y las señales `listo` y `cerrado(gano)`; cada pedido va con trato de chicos y contenido G). `Anuncios.arrancar()` lo inicia al entrar a la Carrera. **Mientras `Anuncios.UNIDAD` esté vacío se pide el anuncio de prueba de Google** (`UNIDAD_DE_PRUEBA`) y el id de la app es el de muestra de Google (opción del preset `tiny_android/admob_app_id`, vacía): con la cuenta de AdMob de Ezequiel van ahí los suyos. En la PC, el simulacro (`Anuncios.Simulado`: `--anuncios=simulado`, el anuncio dura 2,5 s y da el premio; `simulado,cierra` se cierra antes, sin premio; `simulado,nada` no hay anuncio). Sin `static var`. Primer uso: la Carrera, al quedarse sin vidas (`carrera.gd`: `fin_seguir`, el botón redondo rosa con el ícono `video` y un corazón; `_pedir_seguir`, `_seguir`; `VIDAS_AL_SEGUIR`, `SEGUIR_INMUNE`; `CarreraTiny.retomar()`); prueba: `--level=0 --autoplay=2 --anuncios=simulado --seguir` (`--seguir` toca el botón con un toque de verdad cuando aparece). Scratchpad `anuncios/t.sh <nombre> <espera> <opciones>` |
| `scripts/premium.gd` | `Premium` (desde el 22/12/2026): lo premium, que se destraba con una compra única (ver Reglas). `tiene()` (ya se compró), `hay_tienda()`, `precio()`, `es(tipo, id)`, `bloqueado(tipo, id)` y `se_ofrece(tipo, id)` (tipos: "conjunto" y "puzzle"; **`CONTENIDO` dice qué es premium y hoy está vacío**), `ofrecer(sobre, al_cerrar)` (abre el cartel del pase) y `comprar(sobre, al_volver)`. Lo comprado queda en `user://premium.cfg`. **La tienda de verdad todavía no está**: es simulada (`Premium.Simulada`: una hoja que dice "Compra de prueba" y no cobra) en la PC con `--premium=simulado` y, sola, en las versiones de prueba del celular; en una versión de publicación sin plugin no hay tienda, y lo premium que no se tiene directamente no se ofrece (nunca un candado que no se puede abrir). `scripts/ui/premium_panel.gd` (`PremiumPanel`: el cartel del pase, con miniaturas de lo premium, tres renglones, "Una sola compra, para siempre" y el botón con el precio; ya comprado, "¡Ya es tuyo!") y `scripts/ui/para_grandes.gd` (`ParaGrandes`: la pantalla para grandes, una multiplicación de dos cifras por una con el teclado de `Edad`; mal contestada se cierra sin decir nada). Dónde engancha: los candados (la pieza `candado` de `ui_kit.py`) en las tarjetas del selector de la Carrera (`SkinCarta.candado`), del menú de rompecabezas (`Carta.candado`, al final de la grilla; "la que toque" nunca saca una con candado) y de las Tiny del Maquillaje (`MakeupElegir.sortear`: de las tres, a lo sumo una con candado y nunca la primera); `CarreraTiny.elegido` no arranca con un conjunto con candado; la corona del inicio (`main_menu.gd`, `CORONA`: solo si hay tienda o ya se compró; ícono `corona` de `ui_kit.py`); y en la Carrera, seguir gratis sin anuncio (`_pedir_seguir`: el botón muestra un corazón en vez de la pantalla del video). Sin `static var`; `Game` llama a `Premium.arrancar()` al abrir. Scratchpad `premium/c.sh <nombre> <espera> <opciones>` y `premium/lamina.py <salida>` |
| `scripts/recompensas.gd` | `Recompensas` (desde el 22/12/2026): el álbum de figuritas (ver Reglas). La cuenta de los días (`avanzar(estado, día)`, sin nada del juego alrededor: racha, día de descanso, hitos), `entrar()` (lo llama el menú al aparecer y al volver de segundo plano: si es otro día deja el sobre), `sobres()`, `abrir_sobre()` (saca al azar figuritas que faltan: `POR_SOBRE`, 3 el del día y el de la carrera, 6 el dorado), `racha()`, `proximo_hito()`, `paginas()`, `tengo(id)`, y la carrera del día: `carrera_hecha()`, `anotar_carrera()`, `semilla_del_dia()` y `lugar_del_dia()` (uno por día, en ronda: `LUGARES_DEL_DIA`). Hitos: sobre dorado a los 3, 7, 14 y 30 días seguidos y después cada 30 (`HITOS`, `HITO_CADA`), y a los 10, 25, 50, 100, 200 y 365 días jugados en total (`HITOS_TOTAL`); un día faltado no corta la racha si el descanso anterior fue hace 7 días o más (`DESCANSO_CADA`). Lo guardado va a `user://recompensas.cfg` (es del jugador: no se borra). Sin `static var`. `scripts/ui/album_panel.gd` (`AlbumPanel`: arriba la racha, con un sol por día de la semana en curso y el día del próximo sobre dorado, y cuántas figuritas se tienen; el botón del sobre y el de la carrera del día; y el álbum, una página por tema con flechas, en cuatro o cinco columnas según cuántas figuritas tenga; la que falta se ve como su silueta, con su número: `silueta.gdshader`; `Abre` es el sobre que se sacude, se rompe y muestra las figuritas de a una). En el menú (`main_menu.gd`): `Regalo`, el sobre que flota a la izquierda de Tiny (`REGALO`; sin sobres, el libro del álbum), que abre el panel; con un sobre esperando, se abre solo. En la Carrera (`carrera.gd`): la ficha "Hoy" al lado de "Libre" (`start_del_dia`, `del_dia`, `DEL_DIA_NIVEL` = las medidas de Medio; no deja récords ni va a las tablas; el cartel del final muestra el sobre ganado, `fin_sobre`); prueba: `--level=hoy`. Piezas de `ui_kit.py`: `sobre`, `sobre_dorado`, `album`, `sol` y `sol_vacio`. Scratchpad `album/c.sh <nombre> <espera> <opciones>`, `album/lamina.py <salida>` y `album/recorte.py` (prueba del recorte del fondo) |
| `scripts/avisos.gd` | `Avisos` (desde el 22/12/2026): el aviso de cada día, "¡Tu sobre de figuritas de hoy te espera!" (`TEXTO`; a las 17:30: `HORA`, `MINUTO`). Lo muestra el plugin de Android propio `TinyAvisos` (`tools/tiny_android/src/.../TinyAvisos.java` y `TinyAvisosReceiver.java`: una alarma inexacta del celular y un aviso local; sin servidor, sin Firebase, sin ningún dato; `permitidos()`, `pedirPermiso()` y la señal `permiso`, `activos()`, `programar(hora, minuto, título, texto)` y `cancelar()`). Apagado de entrada: lo prende una persona grande con la campana de los ajustes del inicio (`main_menu.gd`, `_fila_avisos`), después de la pantalla para grandes, y recién ahí Android pide su permiso. A lo sumo uno por día y solo si ese día no se abrió el juego (`Avisos.al_entrar()`, que llama el menú, corre el próximo a mañana y saca el de hoy); si se ignoran tres seguidos, se calla hasta que se vuelva a abrir el juego; al reiniciar el celular la alarma se repone sola. La exportación (`addons/tiny_android/export_plugin.gd`) suma los permisos `POST_NOTIFICATIONS` y `RECEIVE_BOOT_COMPLETED`, el receptor (no exportado), la marca del plugin y el ícono chico del aviso (un corazón blanco que dibuja ahí mismo: `res/drawable-xxhdpi/ic_stat_tiny.png`). Íconos de `ui_kit.py`: `campana` y `campana_off`. En la PC, el simulacro: `--avisos=simulado` (`si`: ya prendidos; `niega`: Android no da el permiso; `prende`: toca la campana, con `--grandes=ok`). **Nunca corrió en un celular.** Scratchpad `avisos/c.sh` |
| `tools/build_assets.py --album` | Las figuritas del álbum: `assets/album/<página>_<id>.png` (280 px, con el borde blanco de una figurita troquelada; Godot las importa con pérdida, 0,88) y `album.json` (las páginas: `ALBUM`). Hoy son 135 en 7 páginas, todas de arte que ya había: los 16 looks de Diseño (`art_source/ropa`), los 22 íconos del memotest (`art_source/memotest`) y las 97 imágenes de diseño de los modelos de los lugares de la Carrera (`art_source/carrera/<lugar>/<cosa>/imagen*.png`, la última si se repitió), con el fondo liso recortado (`album_recorte`: lo parecido al color del marco y conectado con el marco; el fondo viene con un degradé de arriba a abajo y se mide fila por fila). Para sumar una página: una carpeta con PNG con transparencia en `art_source/` y una línea en `ALBUM`; después, importar. **Los íconos de Diseño de las muñecas (unos 700 en 41 temas) todavía no están: hay que pedirle la carpeta a Ezequiel** |
| `scripts/ambiente.gd` | `Ambiente` (desde el 21/12/2026): los sonidos de fondo de cada lugar de la Carrera (ver Sonido). Un fondo que se repite con fundido y sonidos sueltos al azar, de `assets/audio/ambiente/<lugar>/`; `Sfx.ambiente(lugar)` |
| `scripts/records.gd` | `Records`: los mejores tiempos del Memotest y del Rompecabezas por dificultad (`user://records.cfg`; las pruebas no lo escriben). `scripts/ui/marcador.gd` (`Marcador`) los muestra al terminar: el reloj con el tiempo y la coronita con el récord |
| `scripts/splash.gd` | Pantalla de inicio: logo con brillo, destellos y barrita de carga mientras precarga el menú. Arranca igual que `assets/brand/boot_splash.png` (imagen de arranque de Godot, modo "cubrir"); si se mueve el logo, cambiar también `SPLASH_LOGO` en `build_assets.py` |
| `scripts/ui/` | Estilos (`UI`: `ficha()` = ficha de gelatina como las miniaturas del home, `level_tile()` y `level_grid()` = las fichas de los niveles de a dos, `volver()` = el botón de volver de arriba a la izquierda, `pieza()` y `draw_pieza()` = los dibujitos de caramelo), fondo, `Overlay` (cartel: una ficha blanca), `IconButton` (botón redondo con el ícono blanco), `Festejo` (el final del Memotest: Tiny en 3D festejando, el marcador y los tres botones, sin cartel; el del Rompecabezas es `Final`, en `puzzle.gd`: la imagen armada grande con brillitos y después los botones), `Fx` (confeti), dibujos (`Doodles`: hoy solo los usan las herramientas del Maquillaje). `GridIcon` y las muñecas animadas (`DollShowcase`) quedaron sin usar |
| `addons/tiny_android/` y `tools/tiny_android/` | Lo propio del APK de Android (plugin del editor activado en `project.godot`, `[editor_plugins]`). `tools/tiny_android/src/.../TinyPlayGames.java` es el plugin de Android para las tablas de Play Games: no toca nada de Play Games hasta que el juego llama a `iniciar()`. Se compila sin Gradle con `python tools/tiny_android/build.py` (javac contra `android.jar`, las clases de Godot de `android/build/libs` y las bibliotecas de Google que Gradle ya bajó a `~/.gradle`) → `addons/tiny_android/bin/tiny_android.jar`. `addons/tiny_android/export_plugin.gd` lo mete en el APK (`_get_android_libraries`), pide `play-services-games-v2` 21.0.0, escribe el id del juego (opción del preset `tiny_android/play_games_id`; hoy "0", de relleno) en `android/build/res/values/strings.xml` y pone en el manifiesto: la marca que registra el plugin (`org.godotengine.plugin.v2.TinyPlayGames`), la del id (`com.google.android.gms.games.APP_ID`) y la que saca el `PlayGamesInitProvider` de la biblioteca de Google, que iniciaría Play Games solo al abrir la app. El plugin bajado (`GodotPlayGameServices` v3.4.0) se sacó en la 0.17.1: ver esa build |
| `tools/ui_kit.py` y `assets/ui/` | Las piezas de la interfaz, dibujadas con PIL con el estilo de los botones del home (no son recortes del diseño): `ficha_<color>.png` y `fichita_<color>.png` (se estiran como 9 partes; si cambian sus medidas hay que cambiar `FICHA_*` y `FICHITA_*` en `ui.gd`), `redondo_<color>.png`, `icono_<id>.png` (blancos, con su sombra), `estrella`, `corazon`, `moneda`, `corona`, `flecha` (y sus vacías) y `nivel_memotest_<n>.png` / `nivel_puzzle_<n>.png` (el dibujo de cada nivel). Colores: rosa, turquesa, violeta, lila, amarillo, verde y blanco. `assets/home/boton_<color>.png` y `panel_<color>.png` (los recortes de antes) ya no se usan. Desde la 0.22.0, además: los íconos blancos de la bandeja del Maquillaje (`iconos_maquillaje`: labial, ojos, rubor, pelo, brillos, vestido, goma, sombra, delineador, mascara, brillitos, stickers, accesorios, ropa y reloj), las pastillas de color en dos piezas para pintarlas de cualquier color en el juego (`pastilla_base`, `pastilla_brillo`) y un séptimo color, coral (`UI.CORAL`). Desde la 0.26.2 el del pelo es una cabecita rubia con mechas de color (ver esa build). Desde la 0.23.0: los productos del Maquillaje dibujados a color, como caramelos (`maquillajes()`: `maq_<id>.png` y su versión apagada `maq_<id>_gris.png`, de labial, sombra, delineador, mascara, rubor, pelo, brillos, brillitos, stickers y goma; van sobre `redondo_blanco.png`) |
| `scripts/menu/` | Home animado (`main_menu.gd`): las capas de `assets/home/` se mueven todo el tiempo (logo que flota y brilla, lema en ola, Tiny que respira, corazón que late, miniaturas que flotan con el ícono aparte, engranaje que gira y abre los ajustes: volumen de la música y de los sonidos); shaders `brillo`, `ola` y `fondo_home`. Desde la 0.28.7 cada miniatura muestra adentro un video corto del juego (`_preview`, `assets/home/previews/<juego>.ogv`, shader `preview`) y su ícono va de insignia en la esquina |
| `scripts/memotest/` | Memotest (4 niveles) y la carta: las cartas elegidas (`assets/cards/`), repartidas de una bolsa para que roten; el frente muestra el ícono entero con un halo del color del nivel; el dorso, el diseño de Ezequiel, de un color por nivel (`assets/memotest/dorso_<color>.jpg`) |
| `scripts/puzzle/` | Rompecabezas: `PuzzleCutter` (corte al azar), `PuzzlePiece`, pantalla y tablero. Las ilustraciones son todas las que haya en `assets/puzzle/` y salen de una bolsa mezclada (`_next_image`, `static var _bag`): no se repite ninguna hasta que salieron todas, aunque se vuelva al menú. **Desde la 0.23.0, después de la dificultad se elige cuál armar** (`pick_panel`, `_elegir_imagen`, `Carta`: una carta por ilustración, de a cuatro, con las miniaturas de `assets/puzzle_mini/`, que arma `build_assets.py --puzzle`; la última carta, un signo de pregunta, arma la que toque de la bolsa); "repetir" y "el que sigue" del final también pasan por ahí. El final (`Final`) muestra los botones al segundo (`ESPERA` 1,1; eran 3,4) |
| `scripts/makeup/` | Maquillaje: Tiny 3D = un modelo de Meshy con mechones; hoy **Meshy 4** (`assets/models/tiny_meshy4/`, cuerpo entero en una malla), antes Meshy 3 (`assets/models/tiny_meshy/`, busto + piernas aparte): la carpeta la da `Game.tiny_dir()` (`TINY_MODEL`; prueba: `--modelo=3`), con el mismo juego de archivos. Lo propio de cada modelo va en su `tiny_busto.json` (`pie` = fila de los pies; `ajustes` = uniformes del shader, como cuánto se marcan las hebras del pelo). Shaders `tiny_meshy.gdshader` (cuerpo) y `tiny_meshy_mechones.gdshader` (tiras), sin las luces del motor: la luz y el color salen de `tiny_brillo.gdshaderinc` (rampas de sombra a luz por material medidas en la ficha; luz de base = la de la ficha, en el canal A de `zonas.png` (piel y remera) y de `zonas2.png` (pelo); encima, brillos que se mueven al girar). La malla dice qué es cada punto (color de los vértices: R pelo, G remera, B cuánto aire le llega, A cuánto mira de frente). Pintura en SubViewports con el espacio de la vista de frente de la ficha: cada trazo guarda su color (`trazo.gdshader`), 3 capas (labios/sombra/rubor; delineador y tiza; máscara), y al terminarse sola una zona se rellena por debajo (`rellenar.gdshader`, con una foto de la capa); celdas por zona en `celdas.json`. Párpado que baja (`ojos.png`, `parpados.png`) y boca que habla (`boca.png` + `boca_color.png`), recortes en `rostro.json`; accesorios en `accessory_art.gd`. La pantalla se arma por pasos y avisa con `listo`. El calco de antes (`tiny_calco.gdshader`, `assets/models/tiny/`) queda en el proyecto pero no va al APK (`exclude_filter`) |
| `scripts/makeup/makeup_tray.gd` | La bandeja de abajo del Maquillaje (`MakeupTray`). **Rehecha otra vez en la 0.23.0** (Ezequiel, después de la reunión con Santi: "Mejores diseños de interfaz y logos más claros de maquillaje"; la de la 0.22.0, con íconos blancos sobre botones de color, grupo "ojos" y ropa, está en `docs/maquillaje_bandeja_nueva.jpg`). Abajo, siempre a la vista, una fila de siete botones blancos con el producto dibujado a color (`IconButton.con_dibujo`, piezas `maq_<id>.png` de `ui_kit.py`): labial, pelo, sombra, delineador, máscara, rubor y adornos (`GROUPS`: cada producto de la cara tiene su botón; desde la 0.24.0, en el orden de la guía). Tocar uno deja ese producto en la mano y abre arriba su repisa, una ficha de gelatina de su color, con los colores en pastillas grandes; la de los adornos tiene además una fila con sus tres productos (brillitos, stickers y accesorios). Tocar el que está abierto cierra la repisa. A los costados, justo arriba de la bandeja, flotan girar (dos botones), la lupa (uno: acerca o aleja) y la goma (`GOMA`, a la izquierda). Ya no hay ropa en la bandeja (la Tiny se elige vestida al entrar: `makeup_elegir.gd`). **Maquillaje guiado:** `set_guia({herramienta: "hecho" | "toca" | "espera"})` deja cada botón con un tilde verde, con un aro rosa que late o en grises (`IconButton.hecho`, `late`, `apagado`) y `_permitida` no deja tocar lo que no toca (suena "boing" y rebota el que sí); con un diccionario vacío, todo libre. El alto sigue siendo un solo número animado (`shown_h`, lo lee `_apply_camera`). Para las pruebas quedan `_on_tab` ("ropa" = cuerpo entero, sin pintar), `_on_look` y `apply_test` (`--grupo=<boca|sombra|delineador|mascara|piel|pelo|adornos|accesorios|goma|ropa>`; "ojos" vale por sombra). `makeup.gd` conserva `_select_tool(i)`, `swatch_row` y `tool_buttons` (mismos índices). El Atrás de Android cierra la repisa (`BackCatcher`, grupo `cierra_con_atras`) |
| `scripts/makeup/makeup_elegir.gd` | `MakeupElegir` (desde la 0.23.0): el cartel del Maquillaje, "¿Con cuál jugamos?": tres Tiny ya vestidas (los conjuntos de `assets/ropa/looks.json`, con sus miniaturas) que van rotando con una bolsa mezclada (`Game.recuerdos["maquillaje_tinys"]`); el conjunto base no se ofrece nunca (`NUNCA` = deportiva, la ropa blanca: ver Reglas). `sortear(info)` elige las tres (`ofrecidas`; en modo captura, siempre las tres primeras) y `abrir()` muestra el cartel. **Tiny entra ya vestida con la primera** (`makeup.gd`, `_ready`: se la pone detrás del telón, antes de avisar `listo`; desde la 0.23.3 las tres se sortean apenas empieza `_ready` y las prendas de la primera se cargan en otro hilo mientras se arma la pantalla: `_pedir_look`, `_pedir_corte`, `_cargando_looks`). Al elegir (`_on_tiny_elegida`), si es otra se carga en otro hilo y aparece con su saltito, y arranca la guía: `_empezar_guia`, `GUIA` (el orden de los objetivos), `GUIA_PARTE` (cuánto pelo teñido alcanza), `_objetivo_cumplido`, `_zoom_guia`. Se vuelve al cartel, con otras tres, con el botón de los cuatro cuadraditos de arriba. Ver Estado, builds 0.23.0 y 0.23.1 |
| `scripts/makeup/makeup_avance.gd` | `MakeupAvance` (desde la 0.24.0): el avance del objetivo que toca en la guía del Maquillaje, arriba al medio, entre los botones de la barra: el producto que toca dentro de un aro que se va llenando y, abajo, el número ("78%"). `mostrar(pieza)` al cambiar de objetivo y `poner(parte)` cuando cambia lo pintado (`makeup.gd`: `avance_objetivo()` = lo pintado de la zona sobre lo que hace falta para cumplirla, `_avance_al_dia()`). Hasta que el objetivo se cumple muestra 99 como mucho; al cumplirse, 100, el aro verde y un tilde. Ver Estado, build 0.24.0 |
| `scripts/makeup/makeup_demo.gd` | `MakeupDemo` (desde la 0.26.0): la demostración de la guía del Maquillaje. Al empezar cada objetivo (un segundo después), el cursor con el producto (una burbuja blanca con el dibujo `maq_<id>` y una gotita del color elegido, con una punta) se frota solo por la zona que toca, ida y vuelta, y deja un rastro suave del color que se va en un segundo; se repite con una pausa hasta que alguien toca la pantalla, y vuelve cuando pasan 3 s sin que nadie toque nada (`DEMO_ESPERA`, `DEMO_AL_EMPEZAR` en `makeup.gd`). No pinta nada. Solo en la guía, con el objetivo sin cumplir y sin carteles abiertos (`_demo_zona`); `_demo_tick` (en cada cuadro) lleva la cuenta de la quietud (`_quieto`; `_actividad()` la pone en cero: cualquier toque, cada trazo, girar) y, antes de mostrarla, vuelve a Tiny de frente si quedó girada más de 25° y, para el pelo, aleja la cámara si estaba en la cara. **Por dónde pasa** (`_demo_partes`): por las celdas de la zona que todavía no se pintaron (al principio, toda; con algo pintado, muestra dónde falta), en grupos de celdas pegadas (`_demo_grupos`: hasta dos, los dos ojos o las dos mejillas, de izquierda a derecha, con un saltito entre uno y otro); cada grupo, con pasadas que siguen su forma (`_demo_pasadas`: por arriba y por abajo si es alto, como los labios; por la línea si es fino, como el delineador). El pelo se muestra de a un pedazo de cada lado de la cara, donde más falte (`_demo_ventana`, de la altura de los ojos para abajo: arriba está la barra). Los puntos son de la superficie de Tiny (`_en_tiny`) y se llevan a la pantalla en cada cuadro (`_a_pantalla`): la seña acompaña a Tiny cuando se mece o cambia el zoom. **El cursor que sigue al dedo** (`ToolCursor`) es esa misma burbuja (`MakeupDemo.burbuja`), ya no el dibujito de contorno oscuro. Sin `static var` (la mancha del rastro es del nodo). Ver Estado, build 0.26.0 |
| `scripts/makeup/makeup_desafio.gd` | Los desafíos del Maquillaje, "Copiá el look" (`MakeupDesafio`, desde la 0.22.0), y el cartel de "¿Cómo jugamos?" (Libre o Desafíos) que sale al entrar y con el botón de los cuatro cuadraditos de arriba. `NIVELES`: qué se pide en cada dificultad y cuántos segundos; `PARTE`: qué parte de cada zona tiene que quedar del color pedido; el récord de cada dificultad queda en `user://maquillaje.cfg`. El Maquillaje lleva la cuenta de con qué color quedó cada celda de cada zona (`cell_color`, `color_n`, `parte_con_color`), los stickers pegados (`stickers_n`) y deja lugar arriba para el pedido (`top_bar`). Ver Estado, build 0.22.0. **Desde la 0.23.0 están apagados** (la entrada es el maquillaje guiado): quedan en el código y solo se llega con las opciones de prueba `--desafio=<n>` y `--modos`; sus pedidos ya no incluyen ropa |
| `scripts/carrera/` | Carrera (4 niveles): Tiny corre de espaldas por un paseo de tres carriles, esquiva, salta, se agacha (se desliza por el piso para pasar por debajo de lo que cruza de costado: ver la build 0.21.0) y junta moneditas. `carrera.gd` (pantalla, controles, cámara, carteles), `carrera_mundo.gd` (`CarreraMundo`: piso que se recicla, decorado, recorrido, choques y moneditas), `carrera_tiny.gd` (`CarreraTiny`: el modelo con esqueleto y sus animaciones; `NUNCA` = el conjunto base, la ropa blanca, que no se ofrece: `conjuntos()` da los que sí, y `elegido()` con cuál arranca), `formas.gd` (`Formas`: mallas armadas con formas simples y el color en los vértices) y los shaders `mundo`, `sombra` y `tiny_carrera*` (cuerpo y peluca, mechones, `tiny_carrera_prenda` para la ropa, con el relieve de la tela y su sombra propia, y `tiny_carrera_calzado` para el calzado) (sin luces del motor; el camino "dobla" corriendo cada punto según la distancia). Ver Estado, "Carrera". **Lugares** (01/12/2026): `CarreraMundo.LUGARES` dice qué hay en cada uno (niebla, cielo y lo que se dibuja en él, `cielo_extra`; si lleva luz de verdad; lo que flota en el aire; obstáculos altos, bajos y los que vienen de frente, `moviles`); cada nivel tiene el suyo (`"lugar"` en `LEVELS`: Fácil = parque, Medio = playa, Difícil = dulces, Experta = nieve) y en el modo libre cambia en cada puesto de control (`LIBRE_LUGARES`: parque, playa, dulces, bosque, mar, nieve, pop; `_tramos`, `lugar_en`). El **parque** sigue como era (formas de un color, luz pintada en `mundo.gdshader`, sombras redondas). Los demás son lugares con luz de verdad: `carrera_lugar.gd` (`CarreraLugar`: el piso en tres superficies, el borde del camino, las cosas y el decorado; lo propio de cada uno está en `DEFS`: colores de la luz y de la sombra, terreno, líquido, camino, los cuatro colores de las chispas, qué se pone a los costados y a qué altura) con un sol (`DirectionalLight3D`, `sol` en `carrera.gd`, prendido solo donde hace falta: `mundo.con_luz`) y los shaders `lugar_terreno` (arena, nieve, pasto: granito, brillitos, granas, luces del agua), `lugar_liquido` (mar, río de leche, lago helado), `lugar_camino` (`estilo`: 0 tablas, 1 galletitas, 2 nieve, 3 sendero con piedras de luz, 4 pasarela de luces, 5 arena del fondo del mar), `lugar_cosa` (las cosas: textura del modelo o color de los vértices; con la transparencia del color por debajo de 0,75, luz propia), `lugar_fx` (las chispas: estrellas que titilan, esporas, burbujas y chispas que suben, resplandores; `Formas.chispa`), `lugar_haz` (haces de luz que barren; `Formas.haz`), `lugar_nada` (lo que nada de un lado al otro o flota: peces, medusas, el trineo) y lo común en `lugar.gdshaderinc` (la forma del terreno, `alto_terreno`, que tiene que ser la misma cuenta que `CarreraLugar.alto`; la luz `luz_lugar`: lo que no recibe sol va al color de sombra del lugar, no a negro). La **playa** es `carrera_playa.gd` (`CarreraPlaya`, hija de `CarreraLugar`): sus cosas son 11 modelos de Meshy de `assets/carrera/playa/` (pedidos en otro hilo al abrir la Carrera, `pedir()`), más la pelota y la copa de las sombrillas, que se arman por cuenta. En los otros cinco (nieve, dulces, bosque, mar, pop) las cosas son piezas armadas a mano con `Formas` (`carrera_piezas.gd`, `CarreraPiezas`: una pieza es una `Formas` o varias partes, cada una con su material: `base`, `mece`, `fx`, `haz`, `nada`, `flota`) hasta tener los modelos de Meshy, que las reemplazan con el mismo nombre. Con sol prendido Tiny hace sombra de verdad (`CarreraTiny.sombra_real`). El cielo (`Cielo`, en `carrera.gd`) dibuja en 2D lo propio de cada lugar: aurora, luna, rayos de luz, fuegos artificiales con reflectores, arcoíris. Ver Estado, "Lugares de la Carrera". **Desde la 0.24.1:** `Formas` guarda las formas base del motor (`_bases`: la esfera, la caja, el cilindro y la rosca de medida 1, una por tipo) y lo que cambia va en la escala: pedirle cada una al motor la subía a la placa de video y la volvía a leer; la pantalla se arma en pasos (`carrera.gd`, `_ready`) y Tiny en otro hilo, fuera del árbol (`_armar_tiny`; `CarreraTiny.precargar`, `cargando`, `retirar`, `despejar`, `soltar`); el conjunto elegido lo trae `Game.heart_to` cargado mientras se cierra el telón (`Game.de_paso`, `CarreraTiny.rutas_de_entrada`). Ver Estado, build 0.24.1. **Desde la 0.25.0:** (1) **el parque es un lugar con luz como los demás** (`DEFS["parque"]` en `carrera_lugar.gd`, sus piezas en `CarreraPiezas.de("parque")`, camino `estilo` 6, pétalos en el aire; en `CarreraMundo` quedan solo los avisos, lo que se junta, los banderines y la llegada); (2) **Dulces y Nieve usan modelos de Meshy** (`assets/carrera/<lugar>/`), que se cargan solo para el lugar en el que se va a correr: `CarreraMundo.pedir_modelos(cuales)` y `modelos_listos()`; en `CarreraLugar`: `tiene_modelos`, `pedir_modelos`, `modelos_cargados`, `poner_modelos`, `sacar_modelos`; mientras no están, el lugar se ve con sus piezas armadas a mano (`_a_mano`), del mismo tamaño. `RECETAS`: las piezas que salen de copias de un modelo (variantes de color con `matiz` en `lugar_cosa.gdshader`, pilas, grupos, la dona que flota, el trineo que cruza el cielo). Al elegir un nivel, el cartel queda con un corazón que late hasta que cargan (`start_level`, `_esperar`); en el modo libre se piden al pasar cada puesto. Desde la 0.25.1 la playa va igual (`CarreraPlaya.pedir()` recién al elegir un nivel que pasa por ella; fuera de uso, `CarreraMundo.pedir_modelos` la suelta entera: no tiene piezas armadas a mano). Ver Estado, builds 0.25.0 y 0.25.1. **Desde la 0.28.0, los rollers:** un par que se junta en el camino (`CarreraMundo._rollers`, `_rollers_malla`, `juntar_rollers`), Tiny se los pone y patina (`CarreraTiny.rollers(si)`, `_armar_rollers`, la animación "patina"), y en `carrera.gd` la velocidad, el doble de puntos, el "x2" (`Multi`) y las rayitas de velocidad (`Rapido`): `ROLLERS_*`, `_con_rollers`, `_ponerse_rollers`, `_sacar_rollers`. Ver Estado, build 0.28.0. **Desde la 0.28.1, la luz de los modelos de Meshy** (`luz_modelo`, en `lugar.gdshaderinc`; la usan `lugar_cosa` y `lugar_nada` cuando hay textura): luz de cielo por arriba y rebote del piso por abajo en lo que no recibe sol, sombras del color del propio material, la oclusión horneada en los vértices (`aire`; `tools/tiny3d/lugares_ao.py`), un brillo ancho y otro fino, y un borde de luz. Sus valores son uniformes (`modelo_tinte`, `modelo_hueco`, `modelo_sombra`, `modelo_sol`, `modelo_brillo`, `modelo_borde`) y cada lugar puede llevar los suyos (`"modelo"` y `"viveza_modelo"` en `DEFS`; `CarreraLugar.viveza_modelo()`), medidos contra sus diseños. Las piezas de receta copian el color de los vértices del modelo (`_armar_receta`). Ver Estado, build 0.28.1 |
| `scripts/makeup/tiny_prenda.gdshader` y `assets/ropa/` | La ropa modelada del Maquillaje: de cada conjunto, `<id>.glb` (prendas y calzado quietos, en px de la ficha, con color, relieve y la sombra propia en el color de los vértices), `<id>_mascara.png` (rojo: qué parte del cuerpo no se dibuja, el juego la lee como datos y le saca esos triángulos a la malla; verde: la sombra que la ropa le hace al cuerpo), `mini_<id>.png` y `looks.json`; `cuerpo_piel.png` (el cuerpo con la remera repintada como piel, para debajo de los vestidos) y, desde la 0.24.0, `cuerpo_liso.json` (el cuerpo "limado": sin el relieve de la remera y con la luz de esa piel en el borde; lo calcula `tools/tiny3d/maq_liso.py`, en Blender, y el juego lo aplica al armar la malla recortada de un conjunto "sin remera": `makeup.gd`, `_buscar_liso`; ver Estado, build 0.24.0). Los arma `build_assets.py --ropa` con lo que exporta `tools/tiny3d/ropa_conjunto.py` con `ROPA_MAQ=1`. Ver Estado, "Ropa modelada en el Maquillaje" |
| `tools/ropa.py` | **Descartada el 13/11/2026** (Ezequiel: "no sirve esto, hay que modelar la ropa"): `build_assets.py` ya no la llama y `assets/ropa/looks.json` queda vacío; sirve de referencia para alinear las imágenes de Diseño. Los 16 looks de Diseño (`RECURSOS WEB`, copiados a `art_source/ropa/` por `build_assets.py --sync`) llevados al busto: busca los ojos de cada imagen (lo azul del iris; si da una escala rara, avisa: pasarlos con `eyes=`), la alinea con la vista de frente del modelo (misma separación entre ojos), abre un poco los brazos entre el hombro y el codo (`open_arms`, corrimiento continuo: por franjas dejaba dientes de sierra) y se queda solo con la prenda, hasta la fila 1660 (el busto termina en la 1650): sin piel por color, sin pelo por matiz/saturación/brillo, y con la tabla `LOOKS` por look (`x_lim`, `y_top`, `region`, `cut`, `fill` = parches donde había una mano delante de la prenda, `bottom` = dónde termina una prenda corta, `skin`, `skin_bottom`, `hair`, `hair_bottom`, `neck`, `core`, `waist`). Sale `assets/ropa/<id>.png` (RGBA de la prenda), `mini_<id>.png` (la tarjeta) y `looks.json` (orden, recorte, color y cintura de cada una); un look que falla se informa y no corta los demás. Corrido solo deja los `.import` con pérdida y con `--hoja` escribe la hoja de control `docs/ropa_hoja.jpg`. El shader de Tiny (`ropa`, `ropa_rect`, `ropa_on`, `ropa_cintura`) la proyecta de frente sobre lo que no es pelo, también en lo que mira de costado (girada, la prenda da la vuelta): la remera blanca de Tiny pasa a piel; el short queda blanco donde la prenda no lo tapa (de la cintura para abajo: si pasara a piel, Tiny quedaría desvestida); la prenda lleva una luz casi pareja (ya trae su sombreado). Es una proyección sobre el busto (sin volumen propio): tutú, alas y colas no sobresalen; para eso harían falta prendas modeladas en 3D |
| `tools/rasgos.py` | Los rasgos de la cara de un modelo de Meshy rehechos a partir de la ficha (cejas, labios, iris, contorno de los ojos y pestañas): `python tools/rasgos.py 4` → `busto/rasgos.png` y `rasgos_bajo_pelo.png` (ver Estado, "Rasgos de la cara rehechos"). También le da al juego las líneas del ojo (`blink_lines`, `lid_top`) y dibuja los ojos de `ojos_color.png`: lo importa `build_assets.py`. `tools/tiny3d/meshy_cara.py` (Blender) lo pasa a la textura del modelo |
| `scripts/ui/heart_iris.gdshader` | Telón de la transición del corazón (`Game.heart_to`), se usa para entrar al Maquillaje: se cierra hacia un corazón blanco que late (`LoadingHeart`), la pantalla nueva se arma mientras el corazón está quieto entre latido y latido, y se abre |
| `tools/home_layers.py` | Separa el diseño del home (`PAGINA INICIO.jpg` de Diseño) en capas con transparencia (fondo limpio, plataforma, logo, lema, Tiny, corazón, rayitos, botones y miniaturas con el ícono aparte) + `home.json` con el lugar de cada una. Lo llama `build_assets.py`; las zonas de cada parte están arriba del archivo |
| `tools/tiny3d/` | Tiny 3D: `busto_vistas.py` (vistas, siluetas, texturas), `nitidez.cmd` (agranda la textura de frente con Real-ESRGAN), `tiny_calco.py` (Blender: talla, calcula visibilidad y color de relleno por vértice, exporta `assets/models/tiny/`), `tiny_model.py` (primera prueba descartada); modelo nuevo: `tiny_real.py` (cabeza, ojos, piel), `cuerpo.py`, `pelo.py`, `sdf.py`, `cara_recorte.py`; `visor_app.py` (la Tiny calco de la app, horneada para el visor); Meshy: `meshy_tiny.py`, `meshy_achicar.py`, `meshy_rig.py`, `meshy_pelo.py`, `meshy_mechones.py`, `meshy_busto.py` (el busto del Maquillaje: suelda las costuras, achica la malla, marca en los vértices qué es pelo o remera, cuánto aire le llega y cuánto mira de frente, suaviza las normales de la cara y agrega la forma liviana para tocar, "toque-colonly"). Las de Meshy aceptan `TINY_MODELO=3` (por defecto) o `4`: `meshy_busto.py` (perfiles: Meshy 4 sale de cuerpo entero y, si todavía no hay mechones, sin ellos), `meshy_mechones.py` (con Meshy 4 trabaja sobre la malla quieta, sin esqueleto, y exporta solo las tiras), `meshy_achicar.py`, `meshy_rig.py <N>` (gasta créditos), `meshy_pesos.py` (Meshy 4: rehace en Blender los pesos del esqueleto de Meshy, separa las manos, rehace hombros, axilas, codos y muñecas (con huesos de media rotación) y endereza los hombros de las animaciones; además deja en el lugar las acciones que avanzan y arma la ronda "corre_salta"; de ahí siguen `meshy_pelo4.py`, el pelo con cadenas y física, y `meshy_mechones4.py`, los mechones y el modelo entero que corre, ver Estado), `meshy_anim.py` (pide animaciones a Meshy: gasta créditos); `meshy_piernas.py` (las piernas de Meshy 3 como pieza aparte) y `visor_meshy.py` (la copia para el visor y su base64) |
| `tools/build_assets.py --lugares` | Deja listos para el juego los modelos de los lugares de la Carrera (`LUGARES_COSAS`: la medida de cada cosa en metros): de `art_source/carrera/<lugar>/<cosa>/modelo.glb` a `assets/carrera/<lugar>/<cosa>.glb`, a su tamaño, apoyado en el piso y centrado en su base, con la textura tal cual vino (`glb_listo`, sin Blender); además `cosas.json` con las medidas. Con modelos nuevos: correrlo, importar, correrlo otra vez e importar. Opciones de cada cosa (desde la 0.25.0): `alto` o `ancho` (la medida en metros), `max_ancho` (los obstáculos altos no pasan de 1,42), `piso` (a qué altura queda lo más bajo: lo que cruza de costado), `gira` (grados alrededor del eje vertical, si el modelo vino mirando para otro lado), `estira`, `de` (el modelo es el de otro lugar: el bastón de Dulces es el de Nieve). Las medidas de Dulces y Nieve son las de la pieza armada a mano que reemplazan (`art_source/carrera/medidas_piezas.json`, del scratchpad `meshy/medir_piezas.gd`) |
| `tools/tiny3d/meshy_escena.py` | Los modelos de los lugares de la Carrera pedidos a Meshy (gasta créditos; `--lista` es gratis: qué falta y cuánto costaría): por cosa, `imagen` (Text to Image, 9) y `modelo` (Image to 3D con Meshy 7.1, textura 2K sin la luz pintada y malla rehecha liviana, 30). Las descripciones están en `COSAS`; todo queda en `art_source/carrera/<lugar>/<cosa>/`. `MUNDOS`: el mundo, la paleta y el fondo de la imagen de cada lugar (el de Nieve no es blanco: nieve blanca sobre fondo blanco pierde el borde al pasar a 3D); `"ser": True` en una cosa saca el "sin personas ni animales" (el osito, Papá Noel, el reno, las gaviotas). Con `MESHY_SIN_ORIGINAL=1` no baja el modelo "como salió" (47 MB por cosa, que el juego no usa). Para pedir muchas de una vez: scratchpad `meshy/lote.sh <imagen o modelo> <cuántas a la vez> <lugar/cosa> ...` (retoma solo lo ya creado si se corta la conexión; nunca vuelve a crear un pedido por su cuenta) |
| `tools/video/` | Video del juego sin ffmpeg (con Blender): `armar_mp4.py` e `inicio_rapido.py` (los MP4 de la página de presentación: ver "Grabar video del juego") y, desde la 0.28.7, `preview_cuadros.py` (recorta, achica y deja en ciclo los cuadros de una grabación) y `armar_ogv.py` (el .ogv, Ogg Theora, que reproduce Godot): con ellos se arman los videos cortos de las tarjetas del home, `assets/home/previews/<juego>.ogv` (ver la build 0.28.7). Esos .ogv no los genera `build_assets.py`: se rehacen a mano |
| `tools/tiny3d/sombra_silueta.py` | La malla de sombra de Tiny en la Carrera, una por conjunto (Blender, gratis; 20 segundos cada una; desde la 0.28.6): con `art_source/ropa3d/<id>/skin_<id>.glb` y `tiny_meshy4_corre.glb` arma `art_source/ropa3d/<id>/sombra_<id>.glb` (el cuerpo, el pelo, las prendas y el calzado alivianados y con sus pesos, más el esqueleto del conjunto, sin animaciones). `SOMBRA_LOOK=<id>[,<id>]` hace solo esos; `SOMBRA_VISTAS=<carpeta>` guarda la silueta de frente y de costado, en negro. De ahí, `build_assets.py --carrera` (lo copia a `skins/<id>_sombra.glb`) e importar; la primera vez de cada archivo, las dos cosas dos veces. Con un conjunto nuevo o rehecho: correrlo después de `ropa_conjunto.py` |
| `tools/tiny3d/rollers_modelo.py` | El modelo de los rollers listo para el juego (Blender, gratis): de `art_source/ropa3d/rollers/remallada.glb` (el patín de Meshy con la malla rehecha a 9 mil triángulos; se pide con `meshy_ropa.py rollers prenda|modelo|remalla`) a `art_source/carrera/comun/rollers/modelo.glb`, parado, centrado, con la punta hacia donde mira Tiny y la textura de color tal cual vino (4096 px). De ahí, `build_assets.py --lugares` (`LUGARES_COSAS["comun"]["rollers"]`: 22 cm de alto, tamaño real) e importar |
| `tools/tiny3d/lugares_ao.py` | La oclusión de los modelos de los lugares de la Carrera, horneada por vértice (Blender, gratis; medio segundo por modelo; desde la 0.28.1): desde cada vértice, cuánto aire libre tiene alrededor (96 rayos por la media esfera de su normal, hasta 0,3 del tamaño del modelo; lo que tapa cerca pesa más), emparejada con los vecinos de la malla. Lee los números del .glb sin importarlo a la escena (el orden de los vértices es el del archivo) y escribe al lado de cada `art_source/carrera/<lugar>/<cosa>/modelo.glb` un `oclusion.bin` (un byte por vértice: 255 al aire, 0 tapado). `build_assets.py --lugares` (`glb_listo`) lo pasa al color de los vértices del modelo del juego y los shaders de los lugares lo leen (`aire`, en `luz_modelo`). **Con modelos nuevos: correrlo antes de `--lugares`.** `comun` (monedita, corazón, rollers) no lleva. `LUGARES_AO=<lugar>[/<cosa>],...` hace solo esos; `LUGARES_AO_OTRA_VEZ=1` rehace los que ya tienen su archivo |
| `tools/tiny3d/meshy_ropa.py` y `ropa_*.py` | La ropa en 3D, todo sobre `art_source/ropa3d/`: `meshy_ropa.py` le pide a Meshy cada prenda (gasta créditos); `ropa_vistas.py` (la Tiny de referencia), `ropa_caja.py` (dónde va la prenda), `ropa_piel.py` (las texturas del cuerpo que va debajo), `ropa_cuerpo.py` (lo común: cargar a Tiny con la textura del look y sin el relieve del top, la piel más cercana, soldar, alivianar, vistas), `ropa_ajuste.py` (pone una prenda sobre el cuerpo y pega lo ajustado), `ropa_calzado.py` (las botas y las zapatillas bajas de la Carrera), `ropa_fisica.py` (cadenas de huesos y simulación de faldas y tutús), `ropa_conjunto.py` (arma el conjunto con sus animaciones y lo exporta para el visor), `ropa_gif.py` + `ropa_lamina.py` (cuadros, hojas, GIF y láminas) y `ropa_control.py` (cuánta tela queda metida en el cuerpo). Ver Estado, "Prendas modeladas" |
| `assets/` | Generado por `tools/build_assets.py` (no editar a mano) |
| `docs/` | Capturas de cada versión (ignorado por Godot) |
| `README.md`, `docs/readme/` y `tools/readme_imagenes.py` | El README del repositorio (15/12/2026, pedido de Ezequiel: "Hacé un buen readme descriptivo con imágenes y subilo al repo"; **el repo es público** y así queda, por decisión suya del 16/12/2026, avisado de que este archivo de notas también se ve: "Dejalo público"; no volver a proponerle pasarlo a privado. Nada de datos personales, rutas internas ni claves en el README ni en archivos nuevos). Sus imágenes están en `docs/readme/`: 21 capturas del juego en 20:9 (JPG), la portada (cinco pantallas sobre un degradé), la hoja de la interfaz (armada con las piezas de `assets/ui/`) y un GIF de la Carrera en Dulces (270 px, sin tramado: 2,4 MB). Las arma `python tools/readme_imagenes.py <carpeta de capturas>`; qué captura es cada una y con qué opciones se sacó está en el encabezado del script. Además usa dos láminas de `docs/` (`tiny3d_meshy4_ropa.jpg`, `carrera_dulces_disenos.jpg`). Cuando cambie algo que se ve (una pantalla, un lugar con modelos nuevos, la versión), rehacer la captura que corresponda y el texto |
| `tools/play_preset.py`, `tools/firmar_play.ps1`, `tools/play_control.py`, `tools/play_graficos.py` y `docs/play/` | Lo de publicar en Google Play (desde el 17/12/2026; ver Android, "Publicar en Google Play"). `play_control.py <paquete.aab>` (desde el 23/12/2026) controla un paquete exportado sin bundletool: firma, tamaño de cada parte y lo que baja cada celular, alineación de las bibliotecas, texturas comprimidas para la placa y, leyendo el manifiesto (que en un AAB va en protobuf), versión, permisos y componentes. `play_preset.py` deja en `export_presets.cfg` el preset "Play": una copia del preset "Android" que exporta un AAB de release sin firmar (`CAMBIOS`: lo único en que difieren). `firmar_play.ps1` lo corre Ezequiel: crea su clave de subida la primera vez y firma el paquete (la contraseña la escribe él). `play_graficos.py` arma `docs/play/icono_512.png` (de `assets/brand/app_icon.png`) y `portada_1024x500.png` (el logo, el lema y la ilustración de Tiny del home sobre un degradé de la identidad). En `docs/play/` están además `ficha.md` (los textos de la ficha y qué contestar en cada declaración), `privacidad.md` (la política de privacidad, para publicar en una dirección web) y ocho capturas de 1080 x 1920 |

## Comandos

```powershell
# Godot de consola (instalado con winget)
$godot = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter "*_console.exe" | Select-Object -First 1).FullName

tools\run_limited.ps1 python tools\build_assets.py --sync                # copiar originales usados
tools\run_limited.ps1 python tools\build_assets.py                       # regenerar assets/
tools\run_limited.ps1 $godot --headless --path . --import                # importar
tools\run_limited.ps1 $godot --headless --path . --quit-after 200        # chequeo rápido de errores
tools\run_limited.ps1 python tools\ropa.py [id ...]                       # (descartada) los looks proyectados
tools\run_limited.ps1 python tools\build_assets.py --tiny [tiny_meshy4]   # solo los mapas de los modelos de Meshy
tools\run_limited.ps1 python tools\build_assets.py --carrera              # solo la Tiny con esqueleto de la Carrera
tools\run_limited.ps1 python tools\build_assets.py --ropa                 # solo la ropa del Maquillaje (assets/ropa/)
tools\run_limited.ps1 python tools\build_assets.py --lugares              # solo los modelos de los lugares de la Carrera (después, importar; con modelos nuevos, las dos cosas dos veces)
# la malla de sombra de cada conjunto de la Carrera (Blender, 20 s cada una; después, build_assets.py --carrera e importar):
#   blender -b -t 2 --factory-startup --python tools\tiny3d\sombra_silueta.py        (SOMBRA_LOOK=<id> hace solo ese)
# la oclusión de los modelos de los lugares (Blender, medio segundo por modelo; con modelos nuevos, antes de --lugares):
#   blender -b -t 4 --factory-startup --python tools\tiny3d\lugares_ao.py
tools\run_limited.ps1 python tools\build_assets.py --puzzle               # solo las ilustraciones del rompecabezas (después de --sync; después, importar)
tools\run_limited.ps1 python tools\build_assets.py --album                # solo las figuritas del álbum (después, importar); con RUN_LIMITED_NUCLEOS=3: con 6 marcó 81 % de CPU
tools\run_limited.ps1 python tools\tiny_android\build.py                # el plugin de Android propio (addons/tiny_android/bin/tiny_android.jar); después, exportar
tools\run_limited.ps1 python tools\ui_kit.py [--hoja hoja.jpg]            # las piezas de la interfaz (assets/ui/); con --hoja, además una hoja para mirarlas; después, importar
python tools\play_preset.py                                             # el preset "Play" al día con el de prueba (antes de exportar para Play)
python tools\play_graficos.py                                           # el ícono de 512 y el gráfico de portada de la ficha de Play (docs/play/)
python tools\play_control.py build\Tiny-<versión>-sin-firmar.aab        # los controles de un paquete de Play recién exportado
# cada conjunto para el Maquillaje (Blender): ROPA_MAQ=1 ROPA_ACCIONES=quieta ROPA_LOOK=<id> + tools\tiny3d\ropa_conjunto.py
#   (un conjunto con mangas modelado en pose T o A: "plancha": True en OUTFITS, que acomoda la tela de la axila y rellena
#   los surcos de las mangas: ver la build 0.28.5; con ROPA_MAQ_PRUEBA=1, solo la prenda, a maq_<id>_prueba.glb)
#   -> build_assets.py --ropa -> importar (las tarjetas salen de las miniaturas de la Carrera)
# el cuerpo "limado" para debajo de los vestidos (Blender, medio minuto; después de build_assets.py --tiny, que hace
#   zonas.png, y con art_source/ropa3d/maq_cuerpo_piel.png ya hecho): tools/tiny3d/maq_liso.py -> build_assets.py --ropa
#   (con MAQ_LISO_DIAG=<carpeta> escribe vistas de control y, por la línea del medio del pecho, la luz y el color)
# la Tiny de la Carrera con sus zapatillas (Blender, con -b -t 4 --factory-startup --python <script>):
#   ROPA_LOOK=zapatillas + tools\tiny3d\ropa_calzado.py (el calzado), y por cada conjunto ("skin"):
#   (una prenda con mangas o piernas: antes, ROPA_POSE=A + tools\tiny3d\ropa_vistas.py para la Tiny en pose A;
#   si las mangas son anchas, ROPA_POSE=T: ver "Skins", LUCY_TEEN)
#   ROPA_SKIN=1 ROPA_ACCIONES=correr,valla,espera,festejo,quieta,desliza ROPA_LOOK=<id> + tools\tiny3d\ropa_conjunto.py
#   (desde la 0.21.0 con "desliza": un conjunto sin esa animación, al agacharse, solo se achica; desde la 0.28.0,
#   además con "patina" al final de ROPA_ACCIONES: sin ella, con los rollers puestos corre en vez de patinar)
#   -> build_assets.py --carrera -> importar -> build_assets.py --carrera -> importar (la primera vez de un .glb,
#   dos veces: recién ahí se le puede cambiar el .import) -> la miniatura, con el juego:
#   $godot --path . --scene=carrera --skin=<id> --mini=assets\models\tiny_carrera\skins\<id>_mini.png -> importar
tools\run_limited.ps1 python tools\rasgos.py 4                          # la cara corregida de Meshy 4 (después: meshy_cara.py y el resto de la cadena, ver Estado)
tools\run_limited.ps1 $godot --path . --scene=puzzle --level=3 --autoplay=14 --shot=C:\ruta\captura.png --wait=7.5
```

### Android

- SDK en `C:\Android\Sdk` (build-tools 35/36, platform android-36, adb), Java 21 (`JAVA_HOME`).
- Plantillas de exportación de Godot 4.7.2 (solo Android) en `%APPDATA%\Godot\export_templates\4.7.2.stable\`.
  Desde el 30/11/2026 también `android_source.zip` (214 MB: la plantilla de código para compilar con Gradle;
  sacada del paquete oficial `Godot_v4.7.2-stable_export_templates.tpz` de github.com/godotengine/godot-builds
  pidiendo solo ese tramo, con el scratchpad `pgs/sacar_plantilla.py`). Godot la instala en `android/build/`
  (la primera vez, con `--install-android-build-template` junto a `--export-debug`). `android/` pesa 1,5 GB
  (casi todo, lo que deja Gradle al compilar en `android/build/build`: se puede borrar y se rehace).
- Firma de prueba: `%APPDATA%\Godot\keystores\debug.keystore` (la genera Godot). Para Play Store hará falta
  una clave de release propia, guardada fuera del proyecto y con copia de seguridad.
- Preset `Android` en `export_presets.cfg`: paquete `ar.com.sebigus.tiny`, arm64 + armv7, **con Gradle desde la
  0.17.0** (`gradle_build/use_gradle_build=true`, con `compress_native_libraries=true`: sin eso el APK de prueba
  pesa 275 MB; hasta la 0.16.0 iba sin Gradle),
  sin permisos, fondo de arranque rosa (`screen/background_color`; Android 12+ muestra antes el logo del
  ícono sobre ese color). Renderer Mobile (Vulkan) con respaldo OpenGL ES 3 para celulares viejos.
  **El nombre de paquete no se puede cambiar después de publicar.**

```powershell
tools\run_limited.ps1 $godot --path . --export-debug Android build\tiny-debug.apk   # SIN --headless (ver abajo)
C:\Android\Sdk\platform-tools\adb.exe install -r build\tiny-debug.apk   # con el celular por USB
```

- **Exportar con Gradle (desde la 0.17.0).** Antes de la orden de exportar hay que poner dos variables:
  `$env:JAVA_TOOL_OPTIONS = "-Djdk.net.unixdomain.tmpdir=C:/tinygame/build/jtmp -XX:ActiveProcessorCount=3"` (la
  carpeta tiene que existir;
  sin esto, desde la consola de Claude, Gradle no arranca: "Unable to establish loopback connection", porque
  Java no puede crear sus canales internos en la carpeta temporal de siempre) y
  `$env:GRADLE_OPTS = "-Dorg.gradle.daemon=false -Dorg.gradle.workers.max=2 -Dorg.gradle.parallel=false"` (sin
  proceso de Gradle que quede abierto: si queda, la orden no vuelve nunca; y con pocos trabajadores: la primera
  compilación, con todos, marcó 100 % de CPU). Scratchpad `pgs/build_gradle.sh` (lo hace todo; con `instalar`,
  además reinstala la plantilla). La primera compilación baja Gradle 8.11.1 y las bibliotecas (a `~/.gradle`);
  las siguientes tardan 1 minuto 20 segundos. Java corre con los mismos 6 núcleos que Godot (hereda el límite).
  Si un proceso `java` de Gradle queda abierto: `android\build\gradlew.bat --stop` (con la primera variable).
  El `-XX:ActiveProcessorCount=3` de la primera variable hace que Java use como si hubiera 3 procesadores: sin
  él, el 01/12/2026 una compilación marcó 76 % de CPU (java, powershell, audiodg); con él, la siguiente marcó
  54 % y tardó lo mismo (1 minuto 19 segundos).
  **Desde el 02/12/2026 se exporta con menos núcleos:** `JAVA_NUCLEOS=2 RUN_LIMITED_NUCLEOS=3 bash pgs/build_gradle.sh`
  (el script pone `-XX:ActiveProcessorCount=${JAVA_NUCLEOS:-3}`). Con los 6 núcleos de siempre y Java en 3, la 0.21.0
  marcó 97 % (Godot, java, explorer); así, cuatro exportaciones marcaron 49, 52, 54 y 38 % y tardan 1 minuto y medio.
- **Después de exportar, mirar que Godot no haya cambiado texturas por su cuenta** (02/12/2026). Las texturas que
  Godot saca de un .glb nacen con `detect_3d/compress_to=1`: la primera vez que las usa en 3D (al exportar, horneando
  los shaders) les cambia el `.import` a comprimidas para la placa (`compress/mode=2`, ETC2: se ven peor y pesan más),
  y la exportación siguiente sale con eso (17 texturas de Tiny y de los conjuntos: 13 MB más de APK; la que estaba
  instalada había salido bien). `build_assets.lossy_3d_textures` y `plain_3d_textures` ahora apagan esa detección.
  Control: `grep -rl "compress/mode=2" --include=*.import assets | grep -v .wav` no tiene que dar nada, y el APK no
  tiene que traer archivos `.etc2.ctex`. Si aparece alguna: `build_assets.py --carrera` (o `--ropa`, `--lugares`),
  importar y exportar de nuevo.
- **`build/` lleva un `.gdignore`, y nada de imágenes sueltas dentro del proyecto sin uno** (21/12/2026). Godot
  importa cualquier imagen o sonido que encuentre en una carpeta del proyecto y lo mete en el APK: ese día armé una
  página de presentación en `build/propuesta-web/` y sus capturas fueron a parar al APK (6 MB de más, y habrían
  viajado en la app). `build/` está fuera de git, así que el `.gdignore` hay que volver a crearlo si se borra la
  carpeta (`: > build/.gdignore`). Control después de exportar: comparar el tamaño con el APK anterior y, si
  cambió sin motivo, listar qué archivos crecieron (los dos son .zip).
- **Un plugin de Android se prueba en el celular** (01/12/2026: el bajado compilaba, estaba en el APK y no
  cargaba). En el registro del arranque tiene que decir `GodotPluginRegistry: Completed initialization for Godot
  plugin <nombre>`; si dice `Unable to load Godot plugin`, para el juego no existe (`Engine.has_singleton` da
  falso) y todo sigue como si nada, sin error a la vista. Las versiones de prueba escriben además
  `ranking: plugin en el APK: true · tablas con id: 0 · hay servicio: false`. Se ve con
  `adb logcat -d | grep -E "GodotPluginRegistry|ranking:"`.
- **Exportar sin `--headless`:** el preset tiene `shader_baker/enabled=true` (los shaders van ya compilados en el
  APK) y eso solo corre con el renderer de verdad; con `--headless` se saltea sin avisar. Abre una ventana un momento
  y vuelve a guardar `project.godot` (reordena las claves).
- `project.godot`: `rendering_device/pipeline_cache/save_chunk_size_mb=0.1`. Lo que el celular arma la primera vez
  que dibuja cada cosa (1 a 2 s en el Maquillaje) se guardaba recién al cerrar bien el juego, y en Android casi
  nunca se cierra bien: con esto queda guardado enseguida.
- **Probar en el celular sin tocarlo** (motorola edge 60, 1220×2712; tiene que estar desbloqueado):
  `adb shell am start -n ar.com.sebigus.tiny/com.godot.game.GodotAppLauncher`, `adb shell input tap 360 2325`
  (la miniatura del Maquillaje), `adb exec-out screencap -p > captura.png`, `adb logcat -d -s godot:V` (las
  versiones de prueba escriben `[tiempos] ...`: cuánto tarda cada paso al entrar y cada cuadro de más de 80 ms).
  Las opciones de prueba no llegan por `am start`: en las versiones de prueba el juego también las lee de
  `user://prueba.txt` (separadas por espacios). Se escribe con
  `adb shell "run-as ar.com.sebigus.tiny sh -c \"echo '--scene=makeup --sin=tapa' > files/prueba.txt\""` y hay que
  borrarlo al terminar (`rm -f files/prueba.txt`): si queda, el juego de Ezequiel arranca con esas opciones. **Se escribe recién
  con el celular libre** (el juego o la pantalla de inicio adelante): el 01/12/2026 lo escribí, el celular se
  había bloqueado, el juego no se abrió y el archivo quedó ahí unos minutos (borrado antes de que él abriera el
  juego). `opciones` de `v9/cel.sh` ya lo controla. Para
  medir variantes hay ayudas en el scratchpad (`cel.sh`: `variante`, `mide`, con tope de espera por si se desenchufa).
  `--turn`, `--zoom`, `--blink`, `--talk`, `--look`, `--tab`, `--grupo` y `--bandeja` solo valen en modo captura
  (`--shot`; sin él se ignoran sin avisar). En el celular: sumar `--shot=user://c.png --wait=11`; el juego espera
  esos segundos, guarda su captura y se cierra solo, y mientras espera se le saca la pantalla con adb. Al terminar
  hay que borrar también `files/c.png`. Scratchpad `pulir/cel_toques.sh` (toques por pasos, sin cerrar el juego entre uno y otro: entra, toca, pasa el
  dedo, foto y cierra; en ese celular, con la bandeja abierta: girar en 598 y 1115, alejar y acercar en 770 y 942,
  todos en y 2186; los grupos en y 2373: boca 136, ojos 324, piel 514, pelo 707, adornos 898, goma 1088; los ocho
  colores en y 2563, de x 120 a 1101), `pulir/cel_097.sh` (todo junto: entrada desde el menú, capturas giradas, tiza y lupas; solo arranca
  el juego si adelante está el juego o la pantalla de inicio), `boca_juego/cel_giros.sh` (capturas giradas) y `cel_boton.sh`
  (entrada desde el menú, giro con el botón apretado con `input swipe x y x y <ms>`, y medidas).
  Opciones de rendimiento: `--escala=<0.5-1>` (resolución de la vista 3D) y `--sin=msaa`. Para medir "la primera vez después de instalar" sin perder los
  ajustes: `adb shell "run-as ar.com.sebigus.tiny sh -c 'rm -rf files/shader_cache files/vulkan'"`.
- **Publicar en Google Play (desde el 17/12/2026).** Play pide un AAB de release firmado con la clave de subida.
  Pasos: (1) subir `version/code` y `version/name` en el preset "Android" (cada subida a Play necesita un código
  mayor que la anterior); (2) `python tools\play_preset.py`; (3) exportar con `--export-release Play
  build/tiny-play.aab`, sin `--headless` y con las mismas variables de Gradle de siempre (scratchpad
  `pgs/build_play.sh`; la primera vez, 3 minutos), y renombrarlo a `build\Tiny-<versión>-sin-firmar.aab`; (4) **firma
  Ezequiel**, en su terminal: `powershell -ExecutionPolicy Bypass -File tools\firmar_play.ps1` (la primera vez crea
  la clave en `%USERPROFILE%\tiny-claves\tiny-subida.jks`, alias `tiny`; `keytool` y `jarsigner` le piden la
  contraseña ahí mismo) y queda `build\Tiny-<versión>.aab`, que es lo que se sube. **La contraseña de la clave la
  sabe solo él: no se le pide, no va a ninguna variable de entorno ni archivo, y yo no firmo el paquete de verdad.**
  La clave vive fuera del proyecto y él guarda una copia (sin la clave y la contraseña no se pueden subir versiones
  nuevas; con la firma de apps de Play se puede pedir que la cambien, pero es un trámite). Se firma con SHA-256
  (`-sigalg SHA256withRSA -digestalg SHA-256`: Java 21 usaría SHA-384 por su cuenta).
  Controles después de exportar (los hace todos `python tools\play_control.py <paquete>`, desde el 23/12/2026; los
  números de la primera vez, en la build 0.26.3): que no traiga `META-INF` (sin firmar), que el
  manifiesto no diga `debuggable` ni `PlayGamesInitProvider` ni el permiso del identificador de publicidad, que
  los permisos sean los esperados (ninguno hasta la 0.26.3; desde la 0.29.1, los de los anuncios y el aviso), que las `.so` de arm64 estén
  alineadas a 0x4000 (16 KB: Play lo exige a lo que apunta a Android 15 o más) y cuánto baja cada celular (todo
  menos las bibliotecas de la otra arquitectura). Godot arma el AAB con los recursos en un paquete aparte que se
  instala junto con la app (`assetPackInstallTime`) y el módulo base con el código. Límites leídos ese día
  (support.google.com/googleplay/android-developer/answer/9859372): un paquete de recursos, hasta 1,5 GB; con más de
  200 MB de descarga Play avisa antes de bajar con datos móviles. **La versión de release no lee `prueba.txt` ni
  escribe `[tiempos]`, y con ella `run-as` no funciona** (no es depurable: no se pueden copiar ni comparar sus
  archivos). Para probarla en su celular sin que pierda sus récords tiene que ir firmada con la misma clave de prueba
  que la que tiene instalada (con otra firma Android obliga a desinstalar, y eso borra sus datos): sin hacer.
  **La ficha:** `docs/play/` (ver la tabla). Las capturas se sacan en la PC a 1080 x 1920 con `--resolution 540x960
  --grande` (scratchpad `play/cap.sh <nombre> <espera> <opciones>`; las opciones de cada una son las del README, ver
  `tools/readme_imagenes.py`): Play acepta de 2 a 8 capturas de teléfono (PNG o JPEG, lados de 320 a 3.840 px, el
  lado largo hasta 2,3 veces el corto) y, para que un juego pueda salir recomendado, pide al menos tres de 9:16 de
  1080 x 1920 o más. Ícono: PNG de 32 bits de 512 x 512, hasta 1024 KB. Gráfico de funciones: 1024 x 500, sin
  transparencia. Textos: nombre 30 caracteres, descripción breve 80 (sin emojis, símbolos ni llamados a jugar),
  completa 4.000.
- **"Pasame el apk"** (lo pidió el 01, el 02 y el 04/12/2026): por el chat no se puede (admite hasta 30 MiB y el
  APK pesa 185 MB). Con el celular enchufado: instalarlo (`adb install -r`) y además dejarle el archivo en su carpeta
  Descargas (`adb push build\Tiny-<versión>.apk /sdcard/Download/`; desde Bash, con `MSYS_NO_PATHCONV=1`), y decirle
  las dos cosas y la ruta en la PC (`build\Tiny-<versión>.apk`). Ahí quedaron `Tiny-0.21.1.apk`, `Tiny-0.23.2.apk`, `Tiny-0.23.3.apk`,
  `Tiny-0.24.0.apk`, `Tiny-0.24.1.apk`, `Tiny-0.25.1.apk`, `Tiny-0.26.1.apk` y `Tiny-0.26.2.apk` (no borrarle los viejos: son suyos).
- **Medir la entrada al Maquillaje sin tocar el celular** (04/12/2026): `--scene=makeup --via=corazon` en
  `prueba.txt` entra desde el menú con el corazón, como con el dedo, y el registro trae los `[tiempos] corazón: ...`
  y `maquillaje: vestida (<conjunto>)`. Scratchpad `cel0232/e.sh <etiqueta>` (entrada) y `cel0232/f.sh <etiqueta>
  "<opciones>"` (una captura que guarda el juego, de cualquier pantalla); las dos borran `prueba.txt` al salir.
- El celular manda el Atrás dos veces seguidas: `Game` ignora el segundo (antes, desde un juego, cerraba la app).
- **Es el celular personal de Ezequiel y lo usa mientras se prueba** (el 18/11, en medio de una medición, pasó a
  WhatsApp y una captura sacó su lista de chats: se borró). Antes de cada `input tap` o `swipe` y de cada
  `screencap`, comprobar que el juego está en primer plano (`adb shell "dumpsys window | grep mCurrentFocus"` tiene
  que decir `ar.com.sebigus.tiny`) y, después de capturar, otra vez (si cambió, borrar la captura). Con otra
  aplicación adelante no se toca ni se trae el juego con `am start`: se le pregunta cuándo queda libre. Las ayudas
  `tap` y `foto` del scratchpad `v9/cel.sh` ya lo controlan.
- **Mejor que `screencap`: las capturas que guarda el juego mismo** (`--shot=user://c.png`, con `--frames` y
  `--every` varias: `files/c_000.png`...). Solo traen la imagen del juego (nunca otra aplicación ni un aviso) y se
  bajan con `adb exec-out run-as ar.com.sebigus.tiny cat files/c.png > captura.png` cuando el juego se cerró
  solo. Guardar cada una traba el juego (245 ms en la Carrera, 1,2 s en el Maquillaje): con `--frames` quedan
  espaciadas así en tiempo real, y la Carrera, que topea cada cuadro en 0,05 s, avanza eso por captura (un salto
  de 0,87 s sale en unos 17 cuadros seguidos: sirve para ver un gesto mandado con `input swipe` mientras captura).
  Scratchpad `carrera/cel_carrera.sh` (`parte`, `desliza`, `atras`, `cerrado`, `baja <prefijo>`, `ms`, `limpia`).
  La Carrera en ese celular: la miniatura de la bandera en 868, 2325; los niveles en x 610 (Fácil y 1041, Difícil
  y 1570); en el cartel del final, y 2484: repetir 369, el nivel que sigue 610, la casita 857. Una orden `rm` con
  una variable en la ruta la frena el control de seguridad de la consola: va con `${W:?}` y `${nombre:?}`.

- **Medir un cambio contra la versión anterior, en el mismo momento** (25/11/2026). Los promedios de ms por cuadro
  entre 16,7 y 33,3 dicen qué parte de los cuadros pierde una pasada de la pantalla (20 = uno de cada cinco, 26 =
  más de la mitad, 33 = todos): el costo de verdad anda cerca de los 17 ms y un milisegundo de más cambia mucho el
  número; el celular caliente, también. Para saber si un cambio costó: instalar la build anterior guardada
  (`adb install -r -d build\tiny-debug-<versión>.apk`: con `-d` deja bajar de versión y conserva los datos),
  medir, reinstalar la nueva y medir de nuevo. **Toda build que toca un shader del Maquillaje se mide así antes
  de darla por buena.** Con corridas del mismo largo: con la cara de cerca los ms suben solos un milisegundo a
  los 30 s, en cualquier build (ver la build 0.26.1). Scratchpad `cel0120/medir.sh sinropa|conropa <etiqueta> [opciones] [x de la tarjeta]`
  (toques de verdad) y `cel0120/cel.sh` (`piloto <conjunto> <nivel>`, `foto_carrera`, `foto_maq`, `cierra`).
  El Maquillaje en ese celular: las solapas Maquillaje y Ropa en x 136 y 364 (y 2186 con la bandeja de
  maquillaje, y 2088 con la de ropa); las tarjetas de la ropa en y 2523: la de siempre 147, deportiva 360,
  ADVENTURE 573, LUCY_TEEN 786, galaxia 1000; la sexta (color) aparece deslizando la fila (queda en 1070).
  El registro de Android se pisa en menos de un minuto (otras aplicaciones escriben mucho): para no perder líneas,
  `timeout 40 adb logcat -s godot:V > archivo` mientras corre la prueba. En la Carrera, `--autoplay=5` va sin
  `--level` (con nivel, la carrera larga sola y los toques de la prueba caen en cualquier lado).
- **`files/carrera.cfg`, `files/records.cfg` y, desde la 0.22.0, `files/maquillaje.cfg` (el mejor puntaje de cada
  desafío del Maquillaje) no se borran: son los récords de Ezequiel** (`carrera.cfg`: el
  mejor puntaje y las estrellas de cada nivel, el del modo libre y el conjunto elegido; `records.cfg`, desde la
  0.15.0: los mejores tiempos del Memotest y del Rompecabezas). Tampoco `files/ranking.cfg`, cuando exista (la
  respuesta de la pantalla de edad), ni `files/premium.cfg` (desde la 0.28.8: si "compró" el pase en la tienda de
  prueba), ni `files/recompensas.cfg` (desde la 0.29.0: su racha, sus sobres y sus figuritas). Las pruebas con piloto o en modo captura no lo escriben, así que no hay nada
  que limpiar. Si hay que probar la Carrera con toques de verdad: antes, copiarlo
  (`run-as ... cp files/carrera.cfg files/carrera.cfg.antes`, si existe); después, devolverlo (o borrarlo solo
  si antes no existía). Lo mismo vale para `files/ajustes.cfg`. El 25/11/2026 lo borré a ciegas después de que
  él jugara (las notas viejas de más abajo que dicen "borrar después `files/carrera.cfg`" quedaron mal).
  Antes de instalar o probar, una copia de los tres a la PC (`adb exec-out run-as ar.com.sebigus.tiny cat
  files/<archivo>`) y al terminar se comparan (`cmp`). `files/profileInstalled` aparece con las builds de
  Gradle (lo escribe una biblioteca de Android): no es de las pruebas, no se toca.
- **Si adb no ve el celular**, mirar cómo lo ve Windows: `Get-PnpDevice -PresentOnly | ? InstanceId -match
  'VID_22B8'`. `PID_2E76` con "ADB Interface" es lo que hace falta; `PID_2E82` (solo "motorola edge 60") es
  transferencia de archivos con la depuración por USB apagada; `PID_2E24` ("Remote NDIS") es compartir Internet
  por USB; nada = cable o puerto. El 25/11 la depuración por USB estaba apagada (la prendió Ezequiel en Opciones
  para desarrolladores).

Opciones de prueba (las lee `Game`, con o sin `--` delante; PowerShell se come el `--` separador):
`--scene=<menu|memotest|puzzle|makeup|carrera>`, `--level=<0-3>`, `--autoplay=<pares o piezas>`, `--peek`, `--shot=<png>`,
`--wait=<segundos>`. Maquillaje: `--autoplay=1` (maquilla solo), `2` (toques de verdad: labios, sticker, giro y
zoom), `3` (dos colores en los labios) `4` (como 1 y todo el pelo con tiza) o `6` (la tiza verde pasada por encima de los dos ojos: no tiene que quedar nada verde en la línea de pestañas; con `--sin=margen`, como antes del arreglo) o `7` (los labios enteros de violeta: para mirar la boca pintada al hablar, con `--talk`), `--turn=<grados>`, `--zoom=<0-2>`,
`--blink=<0-1>`, `--talk=<0-1>`, `--accesorio=vincha,lentes`; `--via=corazon` entra desde el menú con la
transición. Menú: `--ajustes` abre el panel de volumen. `--grande` (con `--resolution 540x960` y `--shot`) saca la captura a 1080 x 1920 aunque la ventana sea más chica (las pantallas de la PC miden 1080 de alto): la pantalla entera se dibuja al tamaño de diseño (`content_scale_mode` "viewport") y las vistas 3D, a esa resolución (`Game.px_reales`). `--frames=<N> --every=<s>` guarda N capturas seguidas
(para armar un GIF, como `docs/home_animado.gif`). Con `--rendering-driver opengl3` se ve el renderer de respaldo.
Las ventanas de prueba aparecen en la pantalla de Ezequiel (las mira y a veces las toca).
Maquillaje, desafíos (0.22.0): `--desafio=<0-3>` empieza ese desafío sin pasar por el cartel (`-1` = Libre, con la bandeja abierta: sirve para medir en el celular, donde sin `--shot` aparece el cartel), `--modos` muestra el cartel de Libre o Desafíos, `--autoplay=8` resuelve solo el desafío en curso, objetivo por objetivo, y lo termina (escribe `desafío: nivel 1 · cumplidos 4 de 4 · ... · estrellas 3`); en modo captura el pedido de cada dificultad es siempre el mismo. **Las coordenadas de la bandeja anotadas más arriba para el celular (solapas, grupos, colores, girar) son de la bandeja vieja: ya no valen.** Maquillaje, bandeja y ropa: `--look=<id>` (deportiva, adventure, lucy, galaxia, color: los conjuntos modelados de `assets/ropa/`; con `--sin=relieve`, sin el mapa de relieve de la tela; con `--sin=mascara`, el cuerpo entero debajo de la ropa), `--tab=<maquillaje|ropa>`, `--grupo=<boca|ojos|piel|pelo|adornos|goma|ropa|accesorios>`, `--bandeja=plegada` (en las capturas la bandeja sale desplegada), `--sin=mechones` (sin los mechones finos del pelo), `--sin=tapa` (sin el rectángulo que evita pintar lo que tapa la bandeja), `--sin=bandeja` (la bandeja casi transparente: se ve qué hay detrás), `--autoplay=5` (la ropa como con los dedos: abre la solapa, se pone un look, otro, y vuelve al primero). Para ver la proporción del celular de Ezequiel en la PC: `--resolution 477x1061` (20:9; una ventana más alta que la pantalla se recorta).
Maquillaje, la demostración y el área de pintado (0.26.0): `--demo` (con `--shot`) muestra ya la demostración del producto que está en la mano (en las capturas no sale sola: así las de siempre se siguen comparando entre sí); `--demo=<segundos>` la deja clavada en ese instante de su ciclo (una captura repetible: `--tiny=lucy --guia=<0-5> --demo=1.0`); con `--frames` y `--every`, sin valor, sale la secuencia para un GIF (los cuadros quedan a unos 0,17 s en la PC). `--autoplay=10` (con `--zoom=2`, sin la guía, `--wait=80`) mide cuánto perdona el área de cada zona de la cara, de cada ojo y cada mejilla por separado, con tres gestos y qué parte pinta cada uno: una pasada recta de lado a lado a cada altura, las pasadas de la demostración con el dedo corrido tantos px para arriba o abajo, y frotar de lado a lado (tres pasadas rectas); al final, el mapa de toques alrededor de la boca; `--autoplay=11` (con `--tiny=<conjunto>`, sin `--shot`, con `--quit-after 1500`) prueba la demostración en la guía de verdad con toques simulados (sale sola, se va al tocar, vuelve a los 3 s, sale en el objetivo que sigue); `--autoplay=12` (con `--guia=0 --demo=<s>`) pinta el labio de arriba y la demostración tiene que ir por el de abajo; `--autoplay=13` deja el dedo apoyado en los labios (se ve el cursor que sigue al dedo); `--autoplay=14` (con `--tiny=<conjunto>`, sin `--shot`: para grabar video) juega la guía pintando de a poco, como con el dedo: el cursor recorre cada zona con las pasadas de la demostración y el pelo se tiñe por mechones, de la raíz a las puntas, en dos colores y desparejo (`PILOTO_MECHONES`, `_piloto_trazo`, `_piloto_pasadas`, `_piloto_mechon`, `_piloto_corona`); escribe `guía pintada: <producto> · avance N %`.
Maquillaje guiado y lo demás de la 0.23.0: `--tiny=<conjunto>` entra derecho a la guía con esa Tiny (deportiva, adventure, lucy, galaxia, color), `--guia=<0-5>` la arranca en ese objetivo (desde la 0.24.0: 0 labial, 1 pelo, 2 sombra, 3 delineador, 4 máscara, 5 rubor), `--sin=liso` deja el cuerpo sin limar debajo de los vestidos (como hasta la 0.23.3: para comparar), `--elegir` muestra el cartel de las Tiny, `--autoplay=9` juega la guía sola (con `--elegir`, antes elige la segunda Tiny con un toque de verdad y toca un producto bloqueado; escribe `guía: objetivo 3 de 6 cumplido (delineador)`), (`--sin=pistas` ya no existe: los aros se sacaron en la 0.23.1). Sin ninguna de esas, una captura de `--scene=makeup` sale sin guía, con todo libre y con la ropa de siempre (como antes); con `--elegir`, como al entrar de verdad: vestida con la primera de las tres. La entrada de verdad en la PC, sin captura: `--scene=makeup --via=corazon --quit-after 900` (escribe `[tiempos] maquillaje: vestida (<conjunto>)`). Rompecabezas: `--cual` muestra el menú de qué rompecabezas armar (con `--level`, para ese nivel). **`--verbose` no llega a Godot por `run_limited.ps1`** (PowerShell se lo queda): para ver qué queda sin liberar al cerrar ("resources still in use at exit"), un `.cmd` que llame a Godot con `--verbose %*` y pasarle ese `.cmd` a `run_limited.ps1` (scratchpad `maq/gv.cmd`). Con `--scene=...` la pantalla de inicio ya no pide el menú en otro hilo (quedaba sin retirar) y, antes de cerrar una captura, `Game` retira lo que se pidió por adelantado.
Modelo y grabaciones: `--modelo=<3|4>` (qué Tiny; sin la opción va `Game.TINY_MODEL`), `--pelo=<detalle>,<relieve>,<desenfoque>` (prueba los ajustes del pelo del shader), `--sin=piernas` (Meshy 3 sin la pieza de las piernas), `--vivo` (con `--shot`: Tiny se mueve, parpadea y saluda medio segundo después de la primera captura; con `--frames` y `--every` sale un GIF como `docs/tiny3d_meshy4_parpadea_habla.gif`). `--autoplay=5` ahora abre la solapa Ropa (cuerpo entero), se pone looks solo si hay, y vuelve. `--lupa=<x>,<y>,<ancho>` (con `--shot`) encuadra ese punto de la vista de frente (px de la ficha) con ese ancho a la vista: un detalle mucho más grande que con el zoom (con 150 px de ancho, 6,4 px de pantalla por px de la ficha; el celular de cerca da 2,5). Con `--autoplay` no sirve: los trazos automáticos van por la pantalla y no caen donde deben (el labial de `--autoplay=3` y `7` sí cae bien con lupa: probado el 19/11).
Trabas chicas: `--largo=<ms>` (desde cuántos ms se avisa de un cuadro largo; sin la opción, 80: con `--largo=22` se ve cada cuadro que pierde una pasada de la pantalla). Final del Memotest y del Rompecabezas: `--sin=pasos` (arma a la Tiny del festejo de un saque en el hilo del juego, como antes de la 0.17.2: para comparar), `--festejo=<otra|sigue>` (toca solo ese botón un rato después de aparecer, una vez), `--skin=<id>` (con qué conjunto festeja Tiny en el Memotest) y `--record=<segundos>` (hace de cuenta que ese es el récord de los niveles sin récord: para ver las insignias y el marcador). Carrera: `--level=4` es el modo libre (con `--autoplay=1` el piloto no pierde nunca: corre hasta que se corta la captura). Rompecabezas: `--imagen=<parte del nombre>` (arma esa ilustración: `--imagen=tiny_sirena`) y `--rota=<n>` (escribe qué ilustraciones saldrían en las próximas n partidas). Menú, récords y ranking: `--records` abre "mis récords" (`--records=trofeo` toca el trofeo con un toque de verdad; `--records=mundo` toca el botón del mundo), `--ranking=simulado` (hace de cuenta que hay servicio y escribe qué manda: `ranking: manda memotest_0 = 1470`), `--edad=<grande|chico>` (la pantalla de edad ya contestada) o `--edad=<cifras>[ok]` (las teclea sola y, con `ok`, acepta) y `--pregunta=mes_anio` (la otra variante de la pantalla de edad). Las opciones de prueba nuevas hay que sumarlas a la lista de `Game._ready` (`game.gd`): las que no están ahí se ignoran sin avisar.
Carrera, lugares: `--lugar=<parque|playa|dulces|bosque|mar|nieve|pop>` (cualquier nivel en ese lugar), `--elige=<nivel>[,<segundos>]` (elige ese nivel desde el cartel a los tantos segundos, como con el dedo: 4 es el modo libre; es el camino de verdad, con los lugares armándose en el otro hilo), `--solo=<tipo de fila>` (todas las filas de ese tipo: `--solo=movil` para ver los obstáculos que vienen de frente, `--solo=pasa` para lo que cruza de costado y hay que agacharse; con `--avanza`, no caer justo sobre la primera fila, que está a los 30 m: con `--avanza=12` el primer cruce cae a los 4,5 s) y `--sin=sombras` (el sol sin sombras: para medir cuánto cuestan). Para medir qué pesa en un lugar (se combinan con comas: `--sin=haces,cielo`): `--sin=haces` (sin los haces de luz), `--sin=chispas` (sin chispas ni resplandores), `--sin=cielo` (sin lo que se dibuja en el cielo), `--sin=aire` (sin lo que flota), `--sin=mitad` (la mitad del decorado) y `--cuenta` (escribe cada 3 s cuántos dibujos y triángulos se ven y cuántos van a las sombras, y los triángulos de cada pieza al armar un lugar; desde el 16/12/2026, también la memoria de texturas y de mallas que usa la placa: eso no está en el APK 0.25.1). Carrera: `--scene=carrera --level=<0-3>`, `--autoplay=1` (piloto prudente: esquiva y salta por el camino seguro, sin buscar moneditas: tiene que llegar sin chocar), `2` (no hace nada: se queda sin vidas), `3` (desliza y toca de verdad, con eventos del ratón, y escribe qué pasó con cada gesto) `4` (codicioso: va a la monedita más cercana sin mirar los obstáculos; también al corazón de la vida) o `5` (toca de verdad cada tarjeta del selector de conjuntos y larga en Fácil), `--skin=<id>` (arranca con ese conjunto: deportiva, adventure, lucy, galaxia, color, bailarina; la deportiva, desde la 0.23.2, solo se ve con esta opción: el juego no la ofrece), `--mini=<png>` (guarda la miniatura de ese conjunto y cierra), `--sin=relieve` y `--sin=sombra` (la ropa sin su mapa de relieve o sin su sombra propia: para comparar), `--gira=<grados>` (con `--mini`: Tiny girada esos grados, para mirar un conjunto de todos lados), `--avanza=<metros>` (arranca ya corrida esa distancia: `--avanza=214` en el nivel 0 muestra la llegada), `--vista3d=<px>` (con `--shot`: guarda aparte la vista 3D sola con ese ancho, `<captura>_3d.png`; con 1220 se ve a Tiny como en el celular) y `--via=corazon`. En modo captura la carrera es siempre la misma y se escriben sus filas (`carrera: filas ["30:.A.", ...]`: metros y, por carril, A alto, v valla, punto libre); al terminar, las moneditas, los choques y las estrellas. Carrera, modelos (0.25.0): `--piezas=<lugar>,<carpeta>` guarda una imagen de cada pieza de ese lugar, la armada a mano a la izquierda y el modelo a la derecha, y cierra (las láminas "antes y ahora" por mapa: scratchpad `meshy/lamina_cmp.py`); `--sin=modelos` corre con las piezas armadas a mano. `--autoplay=3` (los gestos) va con `--level`. Con `--sin=hilo`, al entrar Tiny se arma en el hilo del juego, como hasta la 0.24.0 (para comparar). Después de sumar un script con `class_name` hay que correr `--import` antes de probar. Carrera, rollers (0.28.0): `--rollers` pone los rollers a los 14 m, en el carril del medio (el piloto los junta siempre), y `--rollers=<segundos>` además cambia cuánto duran; con `--mini=<png>` (y `--skin`, `--gira`), la miniatura sale con los patines puestos y la cámara en los pies: para mirar el calce en cada conjunto. El piloto codicioso (`--autoplay=4`) va primero a los rollers. Menú, las previews (0.28.7): `--sin=previews` deja las tarjetas del home sin video, como hasta la 0.28.6. Premium (0.28.8): `--premium=<cosas separadas por comas>`: `simulado` (hay tienda de mentira), `si` (ya comprado), `muestra` (hace de cuenta que `Premium.DE_MUESTRA` es premium, tres conjuntos y cinco rompecabezas: para ver los candados), `abre` (el menú abre el cartel del pase), `compra` (toca solo el botón y confirma la compra simulada), `cancela` (la compra simulada se cancela) y `no` (sin tienda); con `--premium`, las pruebas no leen ni escriben lo guardado. `--grandes=ok` (o `mal`) contesta sola la pantalla para grandes. La compra entera: `--scene=menu --premium=simulado,muestra,abre,compra --grandes=ok`; seguir gratis: `--scene=carrera --level=0 --autoplay=2 --premium=si --seguir`. Recompensas (0.29.0): `--album=<cosas separadas por comas>` (con la opción, o en modo captura, no se lee ni se escribe lo guardado: se arranca de cero): `racha<N>`, `tengo<N>` (las primeras N figuritas), `sobres<N>`, `dorado<N>`, `total<N>`, `hecha` (la carrera del día ya corrida), `falta<N>` (la última vez fue hace N días: con 1 la racha sigue, con 2 usa el día de descanso, con 3 empieza otra), `abre` (el menú abre el álbum), `toca` (toca de verdad el sobre del inicio), `sobre` (abre solo un sobre), `pagina<N>` y `cuenta` (escribe en el registro la cuenta de los días de siete historias: `recompensas: cuenta · ...`, con D donde sale un sobre dorado, z donde se usa el día de descanso y = donde no es un día nuevo). La carrera del día: `--scene=carrera --level=hoy --autoplay=1` (escribe `carrera: del día (<lugar>) · ...` y `recompensas: carrera del día hecha`). El GIF del sobre: `propuesta/grabar.sh album 290 --scene=menu --album=toca,sobre,falta1,racha6,tengo30`. Avisos (0.29.1): `--avisos=simulado[,si][,niega][,prende]` (ver la tabla); la campana: `--scene=menu --ajustes --avisos=simulado,prende --grandes=ok` (escribe `avisos: prendidos · el primero, mañana a las 17:30`). Carrera, la sombra de Tiny (0.28.6): `--sin=liviana` vuelve a las cápsulas (como hasta la 0.28.5) y `--sin=silueta`, a la sombra de sus mallas enteras; con `--sombras=2048,1` la PC dibuja las sombras como el celular de hoy (mapa de 2048, filtro "muy bajo"). Carrera, la luz de los modelos (0.28.1): `--luz=<clave>=<valor>,...` cambia para la prueba, en todos los lugares, los valores de la luz de los modelos (`viveza` y los uniformes `modelo_tinte`, `modelo_hueco`, `modelo_sombra`, `modelo_sol`, `modelo_brillo`, `modelo_borde`: `--luz=viveza=0.8,modelo_hueco=0.6`); con `--piezas`, para ajustarlos contra los diseños.
**Grabar video del juego** (21/12/2026, para una página de presentación con el juego andando). Godot se graba a sí mismo cuadro por cuadro, sin depender de lo rápido que vaya la PC: `$godot --path . --fixed-fps 30 --write-movie <carpeta>\f.png --quit-after <cuadros> <opciones de prueba>` (escribe `f00000000.png`... y un `f.wav`; tarda de 4 a 12 veces el tiempo real). **La medida del video es la de `window/size/window_*_override` de `project.godot` (432 x 768), no la de `--resolution`:** para 540 x 960 se cambian esas dos líneas mientras se graba y se devuelven con `git checkout -- project.godot`. Va sin `--shot` (no es modo captura). Lo grabado ese día: Memotest `--scene=memotest --level=1 --autoplay=8 --skin=lucy` (resuelve y festeja: 15 s), Rompecabezas `--scene=puzzle --level=3 --autoplay=30 --imagen=tiny_sirena` (24 piezas: 19 s; el nivel 1 se arma en menos de 3 s), Maquillaje `--scene=makeup --tiny=lucy --autoplay=9` (la guía entera: 17 s; **los primeros 45 cuadros muestran la carga y, un instante, la ropa blanca: se descartan**), Carrera `--scene=carrera --level=2 --autoplay=1 --skin=color` (los primeros 30 cuadros son la carga; a los 12 s junta los rollers). En la PC no hay ffmpeg: el MP4 (H.264) lo arma Blender con su editor de video. `tools/video/armar_mp4.py` (Blender; `VID_DIR`, `VID_DESDE`, `VID_HASTA`, `VID_OUT`) y **después, siempre, `python tools/video/inicio_rapido.py <video.mp4> ...`**: Blender deja el índice del MP4 (la caja `moov`) al final del archivo y no tiene la opción de ponerlo adelante; así, el navegador pide el principio, corta y va a buscar el final, y en un iPhone los videos de la página no arrancaban (Ezequiel, ese día: "No anda la página"; en el registro del servidor, todos los pedidos de video cortados). El script lo pasa al principio y corrige las posiciones. Cuando se cambia un video ya publicado, cambiarle también la dirección en la página (`?v=2`): los teléfonos guardan la copia vieja. Scratchpad `propuesta/grabar.sh <nombre> <cuadros> <opciones>` y `propuesta/hoja.py <nombre>` (una hoja con un cuadro cada 15, numerados, para elegir el tramo). La vista previa de archivos locales del navegador de Claude no reproduce video: para probarlo, un servidor local (`.claude/launch.json`). La página de presentación no está en el repo (lleva condiciones comerciales): se arma en `build/propuesta-web/`.
**Los videos de esa página, rehechos el 22/12/2026.** Pedidos de Ezequiel: "a la propuesta cambiale la modelo porque está usando la que tiene la ropa mal, y repasá la parte que mostras el teñido del pelo, que hace una franja horizontal en vez de pintar no uniforme" y "En el preview del juego de carreara quiero que sea 2 segundos corriendo en un mapa, y pase a otro mapa y a los 2 segundos, a otro mapa y así hasta pegar toda la vuelta". (1) **La modelo con la ropa mal era LUCY_TEEN en el Maquillaje** (interpretación mía, mirando los cuadros: ahí, quieta y con los brazos colgando, las mangas del buzo salen con tajos y las rayas cortadas junto a la axila; en la Carrera y en el festejo del Memotest ese conjunto se ve bien). El video del Maquillaje va ahora con el vestido galaxia (comparados los tres que quedan, es el más prolijo ahí): `--scene=makeup --tiny=galaxia --autoplay=14`, 1.050 cuadros; se usan del 50 al 1.010 (32 s; antes del 45 se ve la carga y, un instante, la ropa blanca). **Las mangas de LUCY_TEEN en el Maquillaje se arreglaron después, en el juego** (build 0.28.5), y las capturas que la usan ahí (`docs/play/captura_3_maquillaje_guia.jpg` y `maq_guia` del README) se rehicieron con ella; el video de la página sigue con galaxia. (2) **El teñido:** el piloto 9 pinta cada zona de un saque, fila por fila desde arriba, y corta cuando el objetivo se cumple (el pelo, al 45 %): quedaba una banda celeste de borde recto. El piloto nuevo (`--autoplay=14`) pinta de a poco con el cursor y tiñe por mechones: celeste con mechas rosas, con rubio entre medio. (3) **La Carrera, 2 s por mapa:** una grabación por lugar (`grabar.sh c_<lugar> 210 --scene=carrera --level=1 --lugar=<lugar> --autoplay=1 --skin=color --avanza=14`; fuera del modo captura la carrera va al azar: mirar la hoja y elegir el tramo; en dos salieron los rollers al final, que se dejaron afuera) y scratchpad `propuesta/mapas.py <salida> <carpeta>:<desde> ...`, que toma 60 cuadros de cada una con un fundido de 7 entre mapa y mapa y del último al primero (el video se repite sin salto): parque, playa, dulces, bosque, mar, nieve y show, 14 s. Con calidad `VID_CALIDAD=MEDIUM` pesa 5,2 MB (con la de siempre, 7,6: siete escenas distintas). Al subirlos, `?v=3` en los dos videos y también en las imágenes que cambian (pósters y la captura de la guía). Probado con un servidor local (los cinco videos cargan y avanzan) y en la dirección publicada (200, y 206 al pedir un tramo).

## Estado

- [ ] **Lo que sigue (lista de Ezequiel del 22/12/2026, dictada mientras se arreglaban las mangas de LUCY_TEEN):**
      "Cuando termines, tenemos varias cosas para hacer: * Mejorar silueta de sombra de Tiny * Sistema de puntajes como
      te dije la otra vez, general contra todo el mundo, y contra amigos * Mejorar menus (sobre todo el principal) que
      tengan previews de los juegos * Diseñemos un sistema de recompensas por jugar una carrera diaria, por conectarse
      1 día, 1 semana seguida, 1 mes seguido, etc. Notificaciones para que el usuario entre todos los días a cumplir el
      objetivo * Pensar y diseñar muchísimas más ropas y diseños de rompecabezas que sean "premium" * En el futuro
      cercano, vamos a diseñar muchos más mini juegos". **Hecho: la sombra de Tiny (build 0.28.6) y las previews en video
      del menú principal (build 0.28.7), las dos sin ver en el celular.** **Premium: decidido el 22/12/2026, una compra única
      (ver Reglas), y hecha la base en el juego con la tienda simulada (build 0.28.8).** Lo que queda de la lista:
      - **Puntajes contra todos y contra amigos:** hechos del lado del juego (`Ranking`, las tablas de Play Games);
        esperan que él configure Play Games y cree las 13 tablas (`docs/play/tablas.md`).
      - **Recompensas: el álbum de figuritas, hecho en su primera versión (build 0.29.0;** a mi propuesta, Ezequiel:
        "Sí, el álbum"). **Las notificaciones, hechas en la 0.29.1 y sin probar en el celular.**
        **Falta de lo propuesto:** (1) probar los avisos en el celular (ver esa build); (2) que las
        figuritas sirvan de stickers en el Maquillaje; (3) los premios grandes de las rachas que no son sobres (un
        accesorio, un recolor de conjunto, un conjunto de racha: hoy cada hito da un sobre dorado); (4) las páginas
        con los íconos de Diseño de las muñecas (unos 700 en 41 temas: **hay que pedirle la carpeta**; desde esta
        sesión la red da "Permission denied" y en la PC solo están los 22 del memotest).
      - **Más ropa y rompecabezas premium:** de los 16 looks de Diseño hay 5 modelados; faltan 11 (CASUAL, CASUAL_B,
        CASUAL_C, COCINERA, DOCTORA_B, FASHION, FASHION_B, HADA, LIFESTYLE, ROCK y SIRENA), a unos 53 a 97 créditos
        de Meshy cada uno con su calzado (hay 102 hasta el 21/01/2027: alcanza para uno), más los que diseñe yo. Los
        rompecabezas nuevos necesitan ilustraciones nuevas: de Diseño, generadas (créditos del generador de medios,
        con su OK) o, gratis, escenas del juego en 3D (Tiny con cada conjunto en cada lugar de la Carrera). Sin
        empezar.
      - **Más minijuegos:** "en el futuro cercano". Sin empezar.
      **Lo que dicen las políticas, leído el 22/12/2026** (páginas de ayuda de Google Play y de Android):
      - Familias (answer/9893335): no hay ninguna regla sobre una compra única ni tope de precio. Prohíbe "shocking
        or emotionally manipulative tactics to encourage ads viewing or in-app purchases", no distinguir las monedas
        del juego de la plata de verdad, y lo pensado para toques sin querer de los chicos; Google puede rechazar
        "overly aggressive commercial tactics"; pide avisarles a quienes ya juegan si se empieza a usar compras. No
        exige pantalla para grandes antes de comprar. **No dice nada de notificaciones, recordatorios ni rachas.**
      - Pagos (answer/9858738): lo digital que se destraba adentro de la app va por la facturación de Play;
        "Developers must clearly and accurately inform users about the terms and pricing of their app"; el precio
        que muestra el juego tiene que ser el de la tienda.
      - Biblioteca de facturación: la última es la 9.2.1 (08/12/2026), `com.android.billingclient:billing:9.2.1`; la
        7 ya no se acepta (venció el 31/08/2026, con prórroga al 01/11/2026) y la 8 vale hasta el 31/08/2027. La
        compra hay que confirmarla ("acknowledge") antes de los tres días o Play la devuelve sola; lo ya comprado
        se recupera con `queryPurchasesAsync`.
      - Argentina (answer/9306917): admite registro de desarrolladores y de comercios; moneda del desarrollador,
        USD. **En qué moneda le cobra Play a quien compra desde la Argentina y entre qué precios, sin verificar** (la
        tabla está en play.google.com/supported-locations, que no se pudo leer).
      - Notificaciones (developer.android.com): desde Android 13 hace falta el permiso `POST_NOTIFICATIONS`, apagado
        de entrada; conviene pedirlo en contexto, cuando alguien toca algo que lo explica. Una alarma inexacta diaria
        (`setInexactRepeating`) no pide ningún permiso especial; las alarmas se pierden al reiniciar el celular (se
        reponen con `RECEIVE_BOOT_COMPLETED`).
      **App Store** (Ezequiel, 22/12/2026: "Y quieo publicar en appstore tambien, necesito algo especial?"). Leído
      ese día (docs.godotengine.org, developer.apple.com):
      - Una Mac: "You must export for iOS from a computer running macOS with Xcode installed" (esta PC es Windows; la
        página no dice nada de exportar desde Windows). Las plantillas de exportación de iOS de Godot.
      - La cuenta: Apple Developer Program, "99 USD per membership year". Como organización: entidad legal, número
        D-U-N-S, sitio web público y un mail del dominio de la empresa; como persona, el vendedor que figura es su
        nombre. (El D-U-N-S es el mismo que pide Google para la cuenta de organización.)
      - **La categoría Niños es optativa y choca con los anuncios:** "Apps in the Kids Category should not include
        third-party analytics or third-party advertising" (hay una excepción acotada: anuncios revisados por una
        persona, sin datos); las compras y los enlaces, solo detrás de una pantalla para grandes; nada de datos a
        terceros. Fuera de esa categoría no se puede decir "para chicos" en la ficha ("For Kids" queda reservado).
        A decidir con él: o Niños sin AdMob, o categoría general con anuncios.
      - La compra: por la compra dentro de la app de Apple (StoreKit), con una forma de restaurarla; Apple pone sus
        precios y su comisión. Las tablas: Game Center en vez de Play Games. Los avisos: con permiso del usuario.
      - Del lado del juego: los tres plugins de Android (anuncios, Play Games, compras) no sirven en iOS; hay que
        hacer o conseguir los de iOS (compras, Game Center y, si van, anuncios) y probar en un iPhone.
      Sin empezar: la regla sigue siendo Android primero, iOS cuando Android esté aprobado.
- [ ] **Home nuevo (04/11/2026), falta probarlo en el celular:** el diseño `PAGINA INICIO.jpg` de Diseño
      separado en capas (`tools/home_layers.py`, sin IA: fondo estimado + transparencia por diferencia) y todo
      animado (`docs/home_animado.gif`). La Carrera dice "¡Muy pronto!" y tiembla. Se ve igual que el diseño en
      pantallas altas; en 16:9 todo se achica un poco (85%) y la plataforma se estira a lo ancho.
      0.7.1 (pedido de Ezequiel tras probar 0.7.0): sin brillos tipo reflejo (solo brillitos chiquitos y
      sutiles), movimientos más chicos y lentos; el estilo del home en todas las pantallas (`UI.style_button`
      = panel con forma de miniatura, `IconButton` = círculo brilloso, fondo `BrandBackground.new("home")`,
      tarjetas blanco-lila, títulos violetas con borde blanco); cuarto del maquillaje menos desenfocado; la
      transición del corazón carga lo pesado en otro hilo y abre recién cuando el maquillaje ya dibujó
      (señal `listo`), así no se traba.
- [x] Memotest con caras de las muñecas (banners oficiales), 4 niveles, estrellas, confeti
- [ ] **Tiny nueva: Meshy 4 (13/11/2026, en curso).** Ezequiel hizo en la página de Meshy un modelo nuevo ("es la
      Tiny más linda, pero no tiene todo el laburo que le hiciste a la Meshy 3, como lo de los mechones") y pidió
      "riggearlo, hacerlo correr, parpadear y hablar". Es `art_source/tiny3d/meshy4/tiny_meshy4.glb` (copia de su
      descarga): una sola malla cerrada de 628 mil triángulos, texturas 2K de color, relieve y brillo, de pie con los
      brazos al costado (las manos, separadas del cuerpo), sin esqueleto. Lámina contra Meshy 3:
      `docs/tiny3d_meshy4_vs_meshy3.jpg`. Hecho, todo gratis y en la PC (lo del juego ya corre en el celular: build
      0.9.6, 18/11/2026):
      - **En el juego** (`assets/models/tiny_meshy4/`; es el modelo por defecto, `Game.TINY_MODEL = "4"`, y el APK ya
        no lleva la carpeta de Meshy 3): cuerpo entero en una sola malla de 140 mil triángulos (las manos caen justo
        donde iría el corte del busto) + 1.100 mechones (27 mil triángulos). Alineada con la ficha por los ojos (1.562
        px por unidad de Meshy: para la misma cara queda un 6 % más alta que Meshy 3; los pies, en la fila 2967).
        **Parpadea y habla** con los mismos mapas que Meshy 3 (`MESHY4_FACE` en `build_assets.py`, medidos con el
        scratchpad `v10/medir4.py`, que mide la abertura del ojo y la boca sobre `frente.png`). Las líneas del ojo, el borde del párpado y las pestañas salen ahora de
        `tools/rasgos.py` (ver "Rasgos de la cara rehechos"). Su textura tiene las hebras del pelo más finas: con los valores de Meshy 3
        el pelo salía granulado, así que lleva sus ajustes (`"ajustes"` en `tiny_busto.json`: `pelo_detalle` 0,25,
        `pelo_relieve` 0,002, `pelo_lod` 3). Probado: maquillaje automático, tiza, toques de verdad (media pasada por
        los labios = 70 %), accesorios, giro completo, cuerpo entero. Láminas: `docs/tiny3d_meshy4_en_juego_v1.jpg`
        (primera pasada) y el GIF `docs/tiny3d_meshy4_parpadea_habla.gif`.
      - **Rasgos de la cara rehechos (13/11/2026)**, pedido de Ezequiel: "Corregir boca/labios, iris que no está
        redondo, y cejas, no están perfectas". `tools/rasgos.py` (PIL) arma la vista de frente corregida
        (`busto/rasgos.png`; la transparencia dice qué cambió) con la vista cruda del modelo (`frente_cruda.png`: la
        del modelo como vino; se rehace con `TINY_CRUDO=1` + `meshy_busto.py`) y la ficha: cejas con la forma de la
        ceja derecha de la ficha (la izquierda es su espejo) y casi su marrón (`cejas_tono` 0,15); labios de la
        ficha, simétricos, con la línea entera; ojos dibujados de nuevo: la abertura es una curva continua (Bézier
        ajustada a 13 puntos medidos; el ojo izquierdo es el espejo del derecho), blanco rosado con la sombra del
        párpado, iris = círculos con el perfil de color del iris de la ficha y dos reflejos, contorno por distancia
        a la curva (franja de pestañas marrón casi negra, gruesa hacia la cola, `lid_band`; línea de abajo fina y
        tenue) y pestañas largas dibujadas (`lash_strokes`: 7 mechones hasta el 19/11, después un abanico de 11, ver "El lagrimal y las pestañas"; las del modelo, un manchón gris en un solo
        ojo, se borran). Debajo del pelo (la cola del ojo izquierdo, media ceja) va el espejo del otro lado
        (`rasgos_bajo_pelo.png`): si no, al girarla asomaba el dibujo viejo.
        `tools/tiny3d/meshy_cara.py` (Blender) pasa esas imágenes a la textura de la malla original: cada texel
        toma el color de su px de frente; los de la orilla de cada isla siguen el plano de su cara (copiando al
        vecino, la línea de los labios quedaba con un saltito en una costura); las caras que son pelo no se tocan
        (rubias, o pardas que de frente son la capa de adelante). Sale `tiny_meshy4_cara.glb` + `marco.json` (dónde
        quedan los ojos y la escala del modelo como vino: todo lo demás se alinea con eso). De ahí salen el modelo
        del juego (`meshy_busto.py`: los vértices de los rasgos no se achican, grupo "cuidar"; achicados, el dibujo
        se rompía en las costuras), el liviano del visor y el del esqueleto (`meshy_achicar.py`).
        Un panel de agentes lo comparó con la ficha en tres rondas: iris, boca, cejas, parpadeo y giro aprobados;
        de los ojos, uno de dos críticos seguía viendo el contorno algo "de calcomanía" antes del último retoque
        (sombra más larga en el blanco, franja más pesada y marrón, mechones de pestañas), que no se volvió a pasar
        por el panel. Láminas: `docs/tiny3d_meshy4_rasgos.jpg` (ficha | antes | ahora) y
        `docs/tiny3d_meshy4_rasgos_giro_parpadeo.jpg`; GIF `docs/tiny3d_meshy4_parpadea_habla.gif`.
      - **Ojos en el juego:** `ojos_color.png` (RGBA, 3 veces más grande: Real-ESRGAN, `sharpen4()`, + los ojos
        dibujados de nuevo a ese tamaño, `rasgos.redraw_eyes`). En la transparencia va la abertura y la línea de
        abajo: ahí el shader muestra esos colores sin la luz de la piel (con ella el iris quedaba apagado, el
        blanco gris y la línea de abajo gruesa y casi negra). Uniforme `ojos_color`, solo si el modelo trae el archivo.
      - **Parpadeo:** las líneas del ojo para el juego son `rasgos.blink_lines` (las mismas curvas, 1 px más
        grandes). El párpado baja desde justo arriba de la franja de pestañas dibujada (`lid_top` en `MESHY4_FACE`:
        buscando lo oscuro, como en los otros modelos, el borde saltaba donde empiezan las pestañas largas) y toma
        el color de la piel de alrededor (`wing_cover` la rellena por debajo; de un solo color era un parche). Las
        pestañas largas se esfuman aparte al cerrar el ojo: van en la transparencia de `parpados.png` (A = 1 − 0,9 ×
        cuánto; `"ala": true` en `rostro.json` → `ala_on`) y el párpado termina en la punta del ojo, sin colita.
        En el shader: tope al suavizado de la línea (en las puntas se desparramaba en un tic vertical), la línea
        termina en el lagrimal, y el párpado, su línea y las pestañas llegan también a las caras casi de canto del
        relieve de las pestañas (`frente_ojo`: quedaba un hilito oscuro sin tapar).
      - **Luz y brillo:** en `ficha_light`, donde no hay con qué comparar la luz se oscurece solo debajo del pelo
        (antes también en cejas y ojos: las cejas salían apagadas y con un corte de tono, y el párpado, un parche);
        el brillo de los labios va solo en el de abajo (`labio_abajo`: sobre la línea entre los labios la lavaba).
      - **Gira sobre su propio eje** (`eje_giro` en `tiny_busto.json`, px detrás del plano de los ojos: 165 en
        Meshy 4, 140 en Meshy 3): antes giraba alrededor del plano de los ojos y la cara se iba de costado.
      - **Cadena para rehacerla** (unos 3 minutos; scratchpad `pulir/cadena.sh [mechones] [sinrasgos]`, antes
        `v10/cadena4.sh`): [`meshy_mechones.py`, solo si cambia la malla o su código] → `rasgos.py 4` →
        `meshy_cara.py` (además les hace el margen a las islas de piel de la textura, `skin_gutters`) → rellenar el
        fondo de la textura (`build_assets.meshy_albedo` sobre `tiny_meshy4_cara.glb`) → `meshy_busto.py` (además
        corre el relieve de la boca debajo del labial, `meshy_pesos.fit_mouth`, y rellena el fondo de la textura con
        la malla original, `fill_background`) → `build_assets.py --tiny tiny_meshy4` → importar en Godot. La textura
        va en PNG de punta a punta (en el juego, `tiny_busto_Image_0.png`). `rasgos.py` y `meshy_cara.py` usan la
        máscara de pelo del modelo como vino (`busto/pelo_cruda.png`; se rehace con el scratchpad `pulir/crudo.sh`:
        `TINY_CRUDO=1` + `meshy_busto.py`, que además escribe `assets/models/tiny_meshy4_crudo`: hay que borrarla).
        Para el visor: `meshy_achicar.py` + `visor_meshy.py`.
      - **Esqueleto, carrera y caminata (13 y 14/11/2026; OK de Ezequiel para los 5 créditos: "Sí, pedilo").**
        `meshy_rig.py 4` devolvió el esqueleto (24 huesos, los mismos nombres que Meshy 3), "correr" (20 cuadros a 30
        por segundo) y "caminar" (32), con la malla a 1,60 m y los pies en el piso. El esqueleto y las animaciones
        sirven; **los pesos de Meshy no**: como el modelo tiene los brazos pegados al cuerpo, les dio a los huesos de
        los brazos buena parte del torso y del short, que al correr se estiraban como una pollera
        (`docs/tiny3d_meshy4_pesos.jpg`). Se rehicieron gratis en Blender con `tools/tiny3d/meshy_pesos.py`
        (→ `tiny_meshy4_pesos.glb`, con "correr" y "caminar"):
        pesos automáticos de Blender sobre una copia del esqueleto con los huesos de su largo real (al importar el
        .glb los huesos quedan con la punta a metros, el del antebrazo "sigue" hasta más allá de los pies, y los pesos
        automáticos usan el hueso entero: el muslo quedaba pesado al antebrazo; el esqueleto original y sus
        animaciones no se tocan); cada brazo y cada pierna mueve solo la superficie que mira hacia afuera de sus
        huesos (`own_surface`); debajo de la axila el brazo se separa del costado del torso (`open_armpits`: el
        modelo no tiene ni la cara de adentro del brazo ni el costado) y los hombros llevan pesos propios (las dos
        cosas se rehicieron el 16/11: abajo, "Hombros y axilas"); fuera del hombro, lo que no es del brazo no lo
        sigue ni un poco (los pesos automáticos le daban al frente del top entre 5 y 17 % del brazo: la tela se
        arrugaba junto a la axila como un papel roto); y se cortan los puentes de la malla entre la mano y el short
        y entre los pies, y los restos de dedos que quedaban pegados al short (`cut_bridges`). Las tapas de la mano
        llevan un solo color (el UV de un vértice del borde).
        **Manchitas del short (14/11/2026):** donde los dedos tocaban el short, la textura de Meshy traía piel pintada
        sobre la tela (manchitas rosadas en el costado, y una tapa de 12 cm² que quedaba celeste). `clean_cloth` las
        busca en la textura, texel por texel, en las caras que no son del brazo a menos de 8 cm de donde cuelga la
        mano; las agrupa por cercanía en el espacio (en el atlas de Meshy no son vecinas) y a las chicas (hasta
        6 cm²) que quedan enteras en esa zona las repinta con la tela de alrededor; la piel del muslo, que sigue más
        allá de la zona, no se toca, ni nada que quede a su altura (`on_skin`: un pedacito de muslo entre dos tapas
        pasaría por mancha). Las tapas que quedaron sobre la tela toman el color de la tela que las rodea. Los
        texels de una zona, con el punto de la superficie que le toca a cada uno, los junta `zone_texels`.
        La textura repintada queda en `tiny_meshy4_pesos_textura.png` y adentro del .glb. Los bordes de cada tajo se
        ordenan antes de armar las tapas (venían de un conjunto y, de una corrida a otra, salían tapas distintas):
        ahora el paso da siempre lo mismo (solo cambia el último decimal de algunos pesos). Antes y después:
        scratchpad `v10/restos_ver.py` (primeros planos del short sin los brazos).
        **Hombros y axilas (16/11/2026)**, pedidos de Ezequiel mirando el visor: "En la animación de caminar y
        correr, los hombros y principio de brazos se ven raros", "es como si tuviera la caja torácica muy chica ...
        y que los brazos salgan en diagonal", "los trapecios bajan en diagonal, y en la ficha técnica es más recto",
        "sobre todo al caminar es como que se bajan más los hombros, porque cuando está quieto el modelo no se ve
        tan mal" y "en la animación del festejo, las axilas y su continuación se estiran y deforman". Tenía razón
        en todo. Qué era y qué se hizo, todo gratis y en `meshy_pesos.py` (el paso entero tarda 40 segundos):
        - **Las animaciones de Meshy traen los hombros caídos y los brazos abiertos.** En "caminar" las clavículas
          van giradas unos 19° hacia abajo todo el tiempo (el hombro, 3,2 cm más bajo que en reposo; corriendo 2,3;
          en la espera 2,4) y los brazos van a 20° del cuerpo (en reposo cuelgan a 4,8°; corriendo, a 38°).
          `fix_arms`: en cada cuadro, donde la clavícula baja el hombro su giro queda en el 15 % (`CLAV`); el brazo
          conserva la orientación que tenía (si no, se abriría más) y además se cierra hacia el cuerpo hasta `CLOSE`
          grados por acción (caminar y espera 14, correr 18, caer 12; nunca a menos de 8° del cuerpo, `ARM_REST`),
          dejando 1,5 cm de aire entre el antebrazo o la mano y el cuerpo. El salto, la valla y el festejo (que
          suben los hombros) quedan como vinieron.
        - **Los hombros en reposo ya son los de la ficha: no se suben.** Mi primera medida (la línea del cuello al
          hombro a 27° contra 14° de la ficha, la punta 3 cm más abajo) estaba hecha con el pelo puesto, y con ella
          le ofrecí a Ezequiel subirlos también quieta ("Sí, subilos"). Hecho el cambio y antes de publicarlo, lo
          medí de frente, SIN el pelo y con los ojos a la misma escala (scratchpad `ropa3d/frente_sin_pelo.py` y
          `reposo_cmp.py`): los hombros del modelo están a la misma altura que los de la ficha (2 distancias entre
          ojos debajo de los ojos; 1 mm de diferencia) y tienen el mismo ancho. Lo que hace ver los trapecios en
          diagonal es el pelo: en el modelo cae por delante de los hombros y los tapa en diagonal; en la ficha cae
          por detrás y deja ver la línea del hombro. Subidos 1,8 cm quedaban 1,5 cm más arriba que en la ficha, así
          que se deshizo. `raise_shoulders` quedó en el código, apagado (`SHOULDER_UP = 0`): cada clavícula gira
          hacia arriba alrededor de su cabeza, el brazo sube derecho, la malla se deforma con sus pesos, esa pose
          pasa a ser el reposo del esqueleto y el pelo apoyado en el hombro sube con la piel (ojo: el esqueleto de
          Meshy viene en otra escala, la altura en metros hay que pasarla a sus unidades). Lámina:
          `docs/tiny3d_meshy4_hombros_ficha.jpg` (ficha, modelo sin pelo, modelo con pelo y la prueba). Para que
          quieta se lea como la ficha habría que sacar el pelo de encima de los hombros (llevarlo hacia atrás): es
          un cambio del pelo del modelo que eligió Ezequiel; sin decidir.
        - **La axila.** El brazo nace soldado al torso hasta 11 cm debajo de la articulación. Pasos:
          `open_armpits` corta la unión de 6 cm para abajo (`ARMPIT`) y cierra el ojal con malla fina (`fill_patch`:
          puntos cada 6 mm, triangulados con el borde como restricción): la cara de adentro del brazo, el costado
          del torso y, arriba, una tira de cuadraditos que los sigue uniendo; `spread_weights` les da pesos a los
          vértices nuevos, cada tapa con los de su lado; `reshape_armpits` redondea la cara de adentro del brazo (un
          círculo por corte ajustado a la parte buena del brazo: radio de 3,5 a 3 cm, error 1 mm), alisa el costado
          como una membrana y apoya el brazo en él; `refine_shoulders` afina la malla de la zona (cada triángulo en
          16: 22 mil vértices más); `clean_inner_arm` y `clean_side` repintan la cara de adentro del brazo y el
          costado (Meshy los pintó uno con lo del otro: vetas blancas, la sombra de la unión); `shoulder_weights`
          pone los pesos del hombro con una fórmula de la posición.
        - **Los pesos del hombro:** el brazo se mueve entero, como un tubo (sigue al hueso del todo desde 2 cm
          debajo de la articulación, en toda la vuelta); lo que se estira es el torso junto a la axila (el pecho y
          la espalda lo siguen menos cuanto más lejos del eje del brazo, hasta 7,5 cm, y solo de la axila para
          arriba). La cara de adentro del brazo y el costado se abren como las hojas de un libro.
        Lo que costó una vuelta cada cosa:
        - Con las tapas de un solo polígono (como las de la mano) quedaban triángulos larguísimos: al levantar el
          brazo, paneles planos y una aleta blanca saliendo de la sisa.
        - Repartiendo el paso alrededor del brazo (la cara de adentro lo seguía más tarde, "como una membrana"), al
          caminar se marcaba un pliegue a lo largo del brazo y en el festejo colgaba una solapa. El brazo, entero.
        - El brazo redondeado quedaba metido en el torso y al levantarlo salía atravesando el costado (astillas):
          en reposo va apoyado sobre el costado, a 1 mm.
        - La malla del brazo es gruesa (480 vértices por hombro, aristas de 6 a 8 mm): con el brazo a 150°, cada
          arista junta 3 cm de diferencia y el paso se veía en escalones en zigzag. Por eso se afina la zona; como
          los pesos son una fórmula, se recalculan igual.
        - Al afinar, las caras del borde de la zona quedan con un vértice en medio de un lado: el triangulador armaba
          con ellas triángulos sin área (706) y sus normales salían para cualquier lado (la piel picada de puntitos
          oscuros). Se parten a mano, uniendo ese vértice con el de enfrente. Las normales que trae el archivo se
          borran al empezar (van por esquina y quedan mal donde cambia la malla).
        - Los pesos llenados "por filas" desde el borde dejan saltos donde se encuentran dos frentes (un vértice con
          la clavícula, el de al lado con la columna): hay que emparejarlos después (cada uno, la media de sus
          vecinos). Pasó con los vértices nuevos y con el reparto entre los huesos del torso.
        - `cut_bridges` toma por resto de la mano a todo vértice con una pizca de antebrazo que sigue poco al
          brazo, y le saca el brazo entero: en el hombro, lo que sigue al brazo va solo al hueso de arriba.
        - En numpy, `m[e[:, 1]] = x[e[:, 0]]` con índices repetidos se queda con el último valor: una zona
          "propagada por las aristas" así no llegaba a todos los vecinos (vértices clavados al torso). Va
          `m[e[x[e[:, 0]], 1]] = True`.
        - Para mirar un render de cerca, el recorte va sin agrandar y en PNG: agrandado 1,8 veces, un borde
          dentado me pareció un brazo traslúcido y perdí dos vueltas buscando un error que no existía.
        Herramientas: `ropa_gif.py` sirve para cualquier modelo (`ROPA_GLB`) y ahora tiene `ROPA_ARCILLA=1` (sin
        texturas: se ve la forma sola; con 2, en rojo lo que se ve del revés), `ROPA_SIGUE=1` (la cámara sube con
        la cadera en los saltos), `ROPA_CENTRO` y `ROPA_ELEVA`. Scratchpad `ropa3d/`: `vuelta.sh <n>` (pesos y
        primeros planos: 2 minutos), `diag_estira.py` (qué aristas se estiran en un cuadro, con sus pesos) y
        `diag_puntos.py` (triángulos sin área o dados vuelta). Lámina antes y ahora: `docs/tiny3d_meshy4_hombros.jpg`.
        Quedaba (lo rehízo la segunda vuelta, abajo): con el brazo a más de 120° (festejo, salto) la piel junto a
        la axila se estiraba en vetas y adentro de la axila se veían pliegues. Queda: al caminar, un plieguecito
        donde el brazo toca la sisa del top; la base del cuello se ve facetada cuando mira hacia arriba; quieta, los
        trapecios se ven en diagonal por el pelo que cae sobre los hombros (arriba, "ya son los de la ficha"). Los
        GIF del cuerpo solo (`docs/tiny3d_meshy4_salta.gif`, `_festeja.gif` y los del pelo) son de antes de estos
        arreglos; `_camina.gif` y `_corre.gif` se rehicieron el 16/11 (dos vistas) con la segunda vuelta. El modelo
        del juego (`tiny_busto.glb`, sin esqueleto) no cambia. Con los brazos más cerca del cuerpo, el pelo de
        "correr" no cierra el ciclo a la primera: el paso lo repite con la amortiguación por 1,3 y cierra (0,0 cm).
        CPU: una corrida llegó a 71 % (Blender más la app de Claude); el resto, entre 19 y 57 %.
        **Axilas y muñecas, segunda vuelta (16/11/2026)**, pedido de Ezequiel mirando el visor: "Las muñecas están
        raras y las axilas también, es como que la piel estuviera "quemada" o algo así, re hacé bien las axilas para
        que se vean normales". Tenía razón: en la espera se veía un bollo arrugado donde el brazo toca el pecho; con
        el brazo arriba, filos, picos, una mancha rosada de borde roto sobre el top y rayitas blancas; y la muñeca
        se quebraba en seco. Todo gratis, en `meshy_pesos.py` (el paso tarda 45 segundos; su encabezado lista el
        orden). Antes y ahora: `docs/tiny3d_meshy4_axilas.jpg`. Qué era cada cosa:
        - **Muñecas y codos:** un hueso de media rotación por articulación (`HALF`: "LeftHalfArm",
          "LeftHalfForeArm", "LeftHalfHand" y los derechos; `add_half_bones`), en el lugar del hueso que gira e hijo
          del mismo padre, que en cada cuadro gira la mitad (`half_keys`). La franja donde se dobla
          (`hinge_weights`) reparte la piel entre el hueso de arriba, el de media rotación y el de abajo: dobla
          redondo, sin el pellizco. El esqueleto pasa de 101 a 107 huesos. Lo que sigue en la cadena los conoce:
          `ropa_conjunto.open_arms` (al abrir los brazos de la bailarina le pone al del hombro la mitad del giro
          nuevo), `ropa_cuerpo.ARMS`, `ropa_piel.regions` y `meshy_pelo4.colliders` (el del hombro cuenta como
          torso). En el juego, cuando se arme, hay que animarlos igual (o usar las animaciones del .glb).
        - **En el hombro, el hueso de media rotación va solo arriba y afuera** (`SH_HALF`). En la axila la piel
          tiene que ir derecho del costado a la cara de abajo del brazo; con el de media rotación salía en arco,
          como una aleta debajo del brazo.
        - **Los pesos del hombro** (`shoulder_weights`): un plano por la articulación y el fondo de la axila
          (afuera, brazo; adentro, torso), sin meseta en el medio (`SH_PLANE`); debajo del fondo, las dos hojas del
          pliegue se abren parejo desde el fondo real (después de alisar, el fondo baja 2,5 cm en el medio: se mide
          al punto del fondo más cercano); y todo cae con la distancia al brazo (`SH_FAR`). Sin eso el frente del
          busto, 12 cm delante de la axila, seguía al brazo un 40 % y se cortaba en seco en el borde de la zona: un
          filo blanco vertical en el top.
        - **La forma en reposo** (`fair_armpits`, sobre la malla ya afinada): el borde del corte tenía un escalón
          de 4 a 5 mm, el fondo del pliegue era una lengüeta de dos hojas de 7 a 8 mm y los pliegues, una muesca en
          zigzag. Entre el brazo y el cuerpo no se ve, pero con el brazo arriba esa piel se estira tres veces: cada
          aspereza era un filo o un pico. Se alisa lo que está a menos de 1 cm de las tapas y de los pliegues (y de
          ahí hasta 2,2 cm, cada vez menos).
        - **Los colores, con una sola regla: lo que sigue al brazo es piel** (más de 0,25; `STRETCH`) y la tela del
          top queda donde el torso casi no se mueve. Por la espalda el blanco del top llegaba hasta el pliegue del
          brazo y con el brazo arriba se estiraba sobre la axila. En la textura lo pinta `clean_stretch`; las tapas
          llevan un color por triángulo, así que ahí la malla se corta por esa misma línea (`cut_armhole`): el borde
          del top queda neto. La tapa del costado nace toda de tela (`clean_side`) y la axila entera lleva un solo
          tono de piel (`PAGE_UV`, el de la tapa del brazo).
        - **Las rayitas blancas** no eran costuras: el atlas de Meshy tiene islitas de menos de un texel en los
          pliegues, pintadas de rosa casi blanco (y alguna con el color del pelo de al lado); como no ocupan ningún
          texel, ningún repintado las alcanzaba. `tidy_uv` las pasa a un solo color y después reciben el tono de la
          axila. De paso, `fill_atlas` rellena el fondo de las texturas (antes solo lo hacía la cadena del juego).
        - **El recorte a cuatro huesos por vértice**, suave (`soft_limit`, `SOFT` 0,04): con la malla fina, a cada
          vecino le caía un hueso chico distinto (zigzag de 1 mm). Quedan 349 vértices recortados (antes 8.300).
        Lo que costó una vuelta cada cosa:
        - Retoqué pesos a ojo 4 vueltas más antes de medir. Lo que destrabó fue cortar la malla en rebanadas, en
          reposo y en la pose (scratchpad `ropa3d/diag_corte.py` + `corte_plot.py` + `corte_zoom.py`, con la pose en
          el marco de la clavícula) y contar las aristas que se afilan (`diag_filos.py`): ahí se vio que el
          problema estaba en la forma de reposo y en el borde de la zona, no en la fórmula.
        - En el festejo la clavícula gira 45° además del brazo (60°): la axila se estira entre tres huesos.
        - Una franja de pesos con meseta en el medio deja una tira que no se estira y todo el estirón a los lados.
        - Hacerle al costado un hueco con la forma del brazo redondo (en vez de apoyar el brazo) dejaba escalones en
          los bordes del hueco: se volvió atrás.
        - Midiendo la franja que se repinta desde cualquier triángulo de un solo color (y no desde la tapa), la
          referencia de "piel" llegaba hasta el pelo que cuelga al lado: vetas color pelo en la axila. La piel de
          referencia es rojo menos verde mayor que 0,24 (el pelo da 0,15 a 0,2).
        - `meshy_pesos.py` corría entero al importarlo desde otro script (ahora `main()` va con su guarda).
        - Un umbral de "casi un punto en la textura" (menos de 3 px) marcaba 53 mil triángulos chicos con textura
          propia en todo el cuerpo: tiene que ser menos de medio texel de área, pálido y cerca del brazo.
        Queda: en la espera, cerca de la clavícula, el pecho se ve apenas facetado en los renders de Blender
        (astillas de la malla afinada junto al ribete de la sisa, que al torcerse el torso cambian de inclinación;
        los visores usan las normales del reposo y no lo muestran igual); el borde del top junto a la axila sube
        con un degradé blancuzco cuando el brazo está arriba; codos algo angulosos al doblar del todo.
        Al final: `tiny_meshy4_corre.glb` 15,2 MB; los conjuntos, 23,5 MB (galaxia) y 22,0 MB (bailarina).
        CPU de esta vuelta: entre 18 y 56 %, salvo tres corridas que marcaron 88, 74 y 90 % con Chrome y la app de
        Claude activos (Blender va limitado a 6 de 22 núcleos; el pico lo ponen los otros programas).
        **Tercera vuelta (16/11/2026): la base del cuello, el sombreado del visor y la boca.** Pedidos de Ezequiel:
        "Sí, corregilo" (el pliegue facetado de la base del cuello en el festejo) y, con una captura del visor:
        "En algunas partes se sigue viendo deforme, pero está mucho mejor. También la boca, es como que el relieve
        de los labios no coincide con la textura del labial". En la captura las axilas se veían blancuzcas.
        - **El visor no sombrea como Blender.** Blender vuelve a calcular las normales con la forma de cada cuadro;
          el visor (three.js) y Godot llevan la normal de reposo de cada vértice con la mezcla de sus huesos. Lo que
          se estira o se tuerce mucho se veía bien en mis renders y mal en el visor. `ropa_gif.py` tiene ahora
          `ROPA_NORMALES=visor`, que sombrea igual que el visor (una copia quieta de cada malla por cuadro, con las
          normales llevadas desde el reposo): **todos los controles y los GIF van con eso** (scratchpad
          `ropa3d/visor.sh <carpeta> [glb]` para el festejo). Reprodujo la captura de Ezequiel.
        - **Las axilas en el visor** (`meshy_pesos.py`): `fold_normals` pone el brazo a `FOLD_POSE` grados, calcula
          las normales de verdad de esa forma y las trae al reposo (por la inversa de la mezcla de huesos de cada
          vértice), solo en la piel escondida (la que tiene otra piel enfrente a menos de `FOLD_HIDE`): con el brazo
          arriba el hueco de la axila mira hacia abajo, y no hacia arriba como quedaba. `shade_fold` le da a la
          axila su propia sombra (el visor no proyecta sombras): un degradé del tono de la axila a ese tono por
          `FOLD_SHADE`, pintado en un lugar libre del atlas, más oscuro donde la piel sigue al brazo la mitad.
          `clean_stretch` además pasa a tela lo desteñido (ni tela ni piel) que no sigue al brazo cerca de la axila,
          y por detrás, junto a la tapa del costado, la piel corrida sobre el top.
        - **La base del cuello:** entre los dos hombros la malla quedaba gruesa (triángulos de hasta 3,7 cm: se
          afinaba la zona de cada hombro, no el medio) y las clavículas pesaban ahí 30 a 50 %, hasta del otro lado;
          en el festejo giran hasta 38 grados y esos triángulos se plegaban. `refine_collar` parte las aristas de
          más de 4,5 mm de la zona (`COLLAR`) y `collar_weights` deja cada clavícula sin peso hasta 2 cm del medio
          hacia su lado y llegando a lo que tenía a los 6 cm (`COLLAR_RAMP`); lo que pierde va a la columna y al
          cuello. En Blender el bretel se ve arrugado al subir el hombro; con el sombreado del visor, no.
        - **La boca** (`fit_mouth`, al principio del paso; `MP_SIN_BOCA=1` lo saltea): este modelo no trae mapa de
          relieve, el relieve de los labios es la malla. Y en el modelo de Meshy la boca modelada está más arriba y
          es más recta que la pintada (ya en la textura original): en el medio, el surco 3,3 mm más arriba que la
          línea del labial y el bulto del labio de abajo 2,2 mm. El lugar bueno es el del dibujo (el de la ficha).
          Mirando de frente, por columnas, se buscan en el dibujo el labio de arriba, la línea oscura y el labio de
          abajo, y en la forma los bultos y el surco; la malla se corre en alto para que caigan debajo del dibujo
          (de a poco hacia la nariz, el mentón y las comisuras) y el color de la zona se vuelve a tomar del mismo
          lugar de frente: de frente la cara se ve igual, con el relieve donde está el labial. Antes y ahora:
          `docs/tiny3d_meshy4_boca.jpg`. El modelo del juego (`tiny_busto.glb`, Maquillaje) tenía el mismo
          desfase: se corrigió después (abajo, "La boca en el modelo del juego").
        Lo que costó una vuelta cada cosa: la punta de la nariz también es rojiza (los labios son el tramo rojo
        seguido más largo de cada columna); el labio de arriba de la malla no es un bulto sino un escalón sobre el
        surco (el "bulto" de arriba era la piel entre la nariz y la boca); el labio de abajo es más claro que el de
        arriba (rojo menos verde sobre brillo 0,38 a 0,45; la piel 0,27 a 0,30); medir "piel" por rojo menos verde
        sin dividir por el brillo lavaba la piel en sombra; el atlas de Meshy casi no tiene lugar libre (el degradé
        de la axila entró con 8 px de margen).
        Queda: una sombra gris fina bajo el labio de abajo hacia la izquierda (la malla del labio es un poco más
        ancha que el dibujo); con el brazo cruzado por delante se ve bajo la axila un parche de piel sobre el
        costado del top; el borde del top junto a la axila sigue algo blancuzco de cerca.
        Láminas: `docs/tiny3d_meshy4_axilas_visor.jpg` (el festejo antes y ahora, con el sombreado del visor),
        `docs/tiny3d_meshy4_boca.jpg` y `docs/tiny3d_meshy4_axilas.jpg` (lo publicado al mediodía contra lo de
        ahora). Los GIF de caminar, correr y los dos conjuntos, y la lámina de la ropa, rehechos con ese sombreado.
        Al final: `tiny_meshy4_corre.glb` 16,1 MB; los conjuntos, 24,6 MB (galaxia, tres partes en el visor) y
        23,1 MB (bailarina). CPU de esta vuelta: entre 18 y 54 %. Sin créditos.
        **La boca en el modelo del juego (16/11/2026)**, OK de Ezequiel a mi pregunta de si pasaba el arreglo al
        Maquillaje: "Sí, pasalo". `meshy_busto.py` (perfil de Meshy 4, `"boca": True`; `MB_SIN_BOCA=1` lo saltea, y
        con `TINY_CRUDO=1` no corre) llama a `meshy_pesos.fit_mouth` sobre la malla de origen, antes de achicarla.
        `fit_mouth` mide en metros del modelo con esqueleto (1,60 m, `MOUTH_HEIGHT`) y el modelo como vino mide
        1,904 unidades de Meshy: se le pasa la escala (`scale`, 1,19). El surco bajó 3,4 mm (unos 6 px de la
        ficha), igual que en el modelo del visor; 1.014 vértices y 5.035 texels. De frente quedó igual (en la boca
        de `frente.png`, 0,3 niveles de diferencia en promedio), `rostro.json` no cambió, los mapas de ojos y
        párpados son idénticos y los de la boca y las zonas cambian apenas; la malla del juego tiene los mismos
        83.525 vértices y 140.000 triángulos. En el juego la luz de la cara va con normales suavizadas, así que de
        frente no se nota: se nota al girar (de perfil el labial caía debajo del bulto del labio de arriba, con piel
        en la punta; ahora cada labio pintado queda sobre su relieve).
        Lo que costó una vuelta: una rayita clara cruzando los labios cerca de la comisura. Los texels de la orilla
        de cada isla de la textura (los que toca un triángulo sin tener el centro adentro) se quedaban con el color
        de antes, y `build_assets.meshy_albedo` los cuenta como de la isla (no los rellena). En el modelo con
        esqueleto no pasa porque `fill_atlas` rellena al final todo lo que no usa ningún triángulo; acá `fit_mouth`
        lleva `bleed=6`: repinta también esa orilla (2.677 texels).
        Probado en la PC (scratchpad `boca_juego/`: `busto.sh` rehace el modelo, los mapas y la importación en un
        minuto y medio; `shots.sh <etiqueta>` saca las capturas; `cmp_frente.py`, `hoja.py`): de frente, girada 35°,
        60°, −60° y 90°, hablando, labial automático, toques de verdad (labios a 0,24 px; media pasada = 68 %) y
        20:9. Lámina: `docs/tiny3d_meshy4_boca_juego.jpg`. Va en la build 0.9.6 (17/11/2026, ver más abajo). CPU:
        entre 22 y 34 %. Sin créditos.
        **La cara de cerca y la tiza junto al pelo (18/11/2026)**, pedido de Ezequiel con una captura de su celular
        (dos zonas marcadas, junto a cada ojo): "Corregí o terminá de pulir lo que indicaste de la cara que se nota
        con el zoom cerca y revisá la captura que te paso, para que veas qué partes del pelo o no se pintan bien o se
        mete la ceja". Qué era cada cosa y qué se hizo (todo gratis; lámina `docs/tiny3d_meshy4_cara_pulida.jpg`):
        - **Rayitas claras en la piel** (de la punta del ojo a la nariz, en la frente, en la mandíbula; el puntito
          bajo la ceja). Caían justo sobre las costuras de la textura. Tres causas juntas: (1) en el atlas de Meshy
          las islas se tocan sin margen (pegada a la mejilla hay una isla blanca, otra de pelo, el ojo) y al dibujar
          cada punto se mezcla con los texels de al lado, que son de otra isla; (2) los texels de la orilla de cada
          isla ya vienen claros; (3) la textura se guardaba tres veces en JPEG (meshy_cara, meshy_busto y
          build_assets) y junto a cada borde quedaba una franja sucia de dos o tres texels. Arreglo:
          `meshy_cara.skin_gutters` (en las 112 islas que son sobre todo piel, de 521: repinta desde el interior los
          dos anillos de texels de la orilla y corre los UV hacia adentro 1,5 texels en el borde, cada vez menos
          hasta 10 texels: 133 mil caras, 25 que se daban vuelta quedan como estaban; va antes de proyectar los
          rasgos, que salen con los UV nuevos); `meshy_busto.fill_background` (el fondo de la textura rellenado con la
          malla original y cobertura exacta; `"orillas": True` en el perfil, `MB_SIN_ORILLAS=1` lo saltea); y la
          textura en PNG en toda la cadena (los dos exportan con `export_image_format="AUTO"`;
          `build_assets.meshy_albedo` conserva el formato que trae el .glb y cambia la extensión de lo que escribe).
        - **Parches de borde recto debajo de los ojos:** lo corregido por `rasgos.py` iba a la textura con el borde
          neto y por texels (la cara tiene menos de un texel por px de la ficha). Ahora el borde de lo que cambia se
          esfuma hacia afuera (5 px más y un degradé; sobre el pelo no).
        - **La ceja que "se mete" en el pelo y un parche de piel sobre el borde del pelo de la sien:** `rasgos.py` y
          `meshy_cara.py` usaban `pelo.png`, la máscara de pelo del modelo ya corregido. Lo que una vuelta de la
          cadena pintaba de piel, la siguiente ya no lo contaba como pelo: cada vuelta se comía un poco más del
          borde. Ahora usan `pelo_cruda.png`, la del modelo como vino (`rasgos.hair_view`). En el modelo como vino
          las cejas salen como pelo por color: van aparte (`"cejas_crudo"` en el perfil; sin eso quedaba un resto de
          la ceja vieja sobre la ceja izquierda).
        - **Una cuña sin teñir sobre el mechón que cruza la punta del ojo izquierdo:** la tiza y el delineador
          comparten capa y lo que cae en la zona del delineador no cuenta como tiza; la colita del delineador quedaba
          debajo del mechón. `build_assets.makeup_zones_2` saca del delineador lo que de frente es pelo.
        - **El copito blanco junto a la oreja** no era de la textura: eran tiras de los mechones finos plegadas en
          zigzag. En la punta de un mechón el camino de la tira iba y venía de un lado al otro. `meshy_mechones.py`
          corta cada tira donde el camino pega la vuelta (más de 90° de un paso al otro) o pasa a la cara de atrás:
          302 de las 1.100; quedan 11.421 caras (antes 13.727), todas mirando hacia afuera (antes 97,1 %). El resto
          sale idéntico (los números al azar se piden igual). Además el color de cada tira se toma solo de lo que es
          pelo (desenfoque con máscara). De frente y girada el pelo se ve igual que antes.
        Lo que costó una vuelta cada cosa: rellenar el fondo con cobertura exacta no cambió nada (los texels de al
        lado son de otra isla, no fondo); después del margen quedaban manchitas, y eran del JPEG (la imagen sin
        comprimir estaba limpia); la máscara cruda nueva dejó el resto de ceja; el primer umbral del corte de tiras
        (78°) cortaba 348, en cualquier onda marcada; `run_limited.ps1` no deja pasar `--` a Blender (los parámetros
        de un diagnóstico van por variables de entorno); un parche de más de 8 mil caracteres por la consola falla.
        Herramientas (scratchpad `pulir/`): `lupa.sh <carpeta> <nombre> <x,y,ancho>`, `cadena.sh`, `crudo.sh`,
        `pruebas.sh` (lupa final y las pruebas de siempre), `diag_costuras.py` (las costuras de la cara: dónde
        caen de frente y en el atlas, y cuánto más claros son sus texels) y `diag_mechon.py`.
        Probado en la PC: con lupa (mejilla, frente, sien, ojo izquierdo, oreja, mentón), de frente, girada 60° y
        −60°, de espaldas, tiza en todo el pelo, maquillaje automático, toques de verdad (labios a 0,53 px; media
        pasada = 57 %; sticker; giro de 112° en 1 s y 15° por toque), hablando, parpadeo, accesorios, 20:9, cuerpo
        entero y el renderer de respaldo. Va en la build 0.9.7. CPU: entre 20 y 54 % (una corrida marcó 73 % con
        Chrome y otro Python activos).
        Queda: un hilito oscuro que baja de la punta de afuera de las pestañas del ojo derecho; en la nariz, de muy
        cerca, se nota un rayado fino de la textura (antes lo tapaba el JPEG); un puntito anaranjado donde el mechón
        toca la punta del ojo izquierdo; con la tiza, el flequillo de pelitos de la raya queda sin teñir. El modelo
        con esqueleto (visor, Carrera) no se rehízo: `tiny_meshy4_cara.glb` ahora trae la textura en PNG y los UV de
        la piel corridos; la próxima vez que se corra esa cadena (`meshy_achicar.py`, pesos, pelo) hay que mirarla.
        **El lagrimal y las pestañas (19/11/2026)**, pedido de Ezequiel mirando la 0.9.7 en su celular: "el lagrimal
        (punta del ojo interno) está muy redondito, debería ser un poquito más en punta. Revisá la ficha. Las
        pestañas lo mismo, revisalas". Medido contra la ficha (scratchpad `ojos/cmp_ficha.py` y `medir.py`: los ojos
        de la ficha y los del modelo agrandados, en px respecto del centro del iris). Todo en `tools/rasgos.py`,
        gratis; lámina `docs/tiny3d_meshy4_lagrimal_pestanas.jpg` (ficha | antes | ahora, y el juego).
        - **Lagrimal:** cada línea de la abertura es una sola curva de Bézier ajustada a los puntos medidos y su
          punto de control no podía pasar de la punta: las dos llegaban verticales y la punta cerraba en redondo. En
          la ficha la punta está abajo (35 px hacia la nariz y 22 abajo del centro del iris; en el modelo, 32 y 14):
          la línea de arriba baja casi derecha, la de abajo llega casi acostada y se cruzan en un ángulo de unos 80°.
          Ahora `bezier_fit(pts, end_dir)` hace llegar cada curva con una dirección dada (`"lagrimal"` en `MODELOS`:
          74° la de arriba y 28° la de abajo, sobre la horizontal; llega derecha al menos 6 px) y la punta pasó de
          (448, 306) a (451, 313,5): son los últimos puntos de `"abertura"`. El parpadeo, los ojos nítidos y las
          zonas salen de las mismas líneas y siguen solos; con el ojo cerrado la línea termina más chata del lado de
          la nariz. Primero se probó a mitad de camino (punta en 450,5; 311, con 66° y 38°): quedaba un ojo de gato,
          con la punta a media altura; en la ficha la punta está casi a la altura del borde de abajo.
        - **Pestañas:** eran 7 mechones cortos (5 a 19 px), gruesos y parados (hasta 77°), separados: pinchos. En la
          ficha son un abanico largo (22 a 27 px) y tupido, todo peinado hacia afuera (de 20° en la punta del ojo a
          40°), que nace en el tercio de afuera del párpado: cerca del párpado es una sola masa oscura, recién al
          final se separa en puntas finas, y hacia el medio hay unas cortitas y tenues. `lash_strokes`: 11 pestañas
          (`LASH_N`; `LASH_SPAN`, 34 px de recorrido de la línea desde la punta de afuera; `LASH_ANG`, de 19° a 42°;
          `LASH_LEN`, de 21,5 a 26,5 px; `LASH_W`, 7 px en la base), repartidas parejo a lo largo de la línea (no
          por columnas: junto a la punta la línea sube casi derecha), apenas curvadas hacia arriba y con el ancho
          que se mantiene hasta el medio y de ahí se afina (un borde en puntas, como una pluma), más 6 cortitas y
          tenues. La primera prueba, 10 pestañas finas y sueltas, parecía un peine (lo mismo que el 13/11). En el
          juego, la zona de la máscara de pestañas las cubre enteras (`makeup_zones_2`, con `eyes_sharp`) y las
          tenues también se esfuman al cerrar el ojo (`"wing_s"` 0,8).
        - **El puntito gris junto al ojo izquierdo** era contorno gris del ojo del modelo como vino, pegado al
          mechón, que caía dentro de la máscara del pelo: `rasgos.not_contour` lo saca de la máscara cerca de los
          ojos. De frente quedó tapado por las pestañas; en la textura queda un resto más chico y oscuro (esas caras
          cuentan como pelo en `meshy_cara.py`).
        - **La tiza dejaba una rayita verde punteada sobre la línea de pestañas** cuando el dedo pasaba por encima
          del ojo (visto en el celular con la 0.9.7, probando la tiza con toques). La tiza y el delineador comparten
          capa: la tiza caía hasta el texel de al lado de la zona del delineador y, al dibujar, cada punto se mezcla
          con el texel vecino. `trazo.gdshader` tiene ahora `margen`: la tiza no cae a un texel del delineador, salvo
          sobre el pelo que se ve de frente (ahí tiene que teñir hasta el borde). Prueba: `--autoplay=6` (la tiza
          verde por encima de los dos ojos) y `--sin=margen` (como antes).
        Probado en la PC: con lupa los dos ojos, a medio cerrar y cerrados, de frente, girada 35°, 60° y −60°,
        maquillaje automático (máscara y sombra), hablando, 20:9, la tiza por encima de los ojos, toques de verdad
        (labios a 0,53 px; media pasada = 57 %; giro de 114° en 1 s y 15° por toque; una corrida marcó 0° de giro y
        repetida dio bien: la ventana de prueba está a la vista y el mouse de Ezequiel puede soltar el botón) y el
        renderer de respaldo. Va en la build 0.9.8. CPU: entre 13 y 69 % (el pico, armando los mapas con Chrome y
        otro Python activos). Sin créditos.
        Queda: a medio cerrar (un instante del parpadeo) el abanico se esfuma en el lugar y junto a la punta de
        afuera se ve un escaloncito del párpado; con el ojo cerrado no hay pestañas en la punta (solo el arco) y, de
        muy cerca, se nota un bordecito del párpado junto al lagrimal; el párpado de arriba del modelo tapa más el
        iris que en la ficha (ahí el iris casi llena el alto del ojo, que es más redondo): no se tocó; el hilito
        oscuro que baja de la punta de afuera del ojo derecho sigue. El modelo con esqueleto (visor, Carrera) sigue
        con los ojos de antes.
        **La boca al hablar y el iris (19/11/2026)**, pedidos de Ezequiel con la 0.9.8 en su celular: "Revisá la boca
        al hablar que pareciera que se rompe" y, a mi propuesta de bajar el iris, "Sí, bajalo". Mirada con lupa
        (`--lupa=490,412,220 --talk=<0-1>`), la boca abierta tenía cuatro fallas, todas de antes (nunca se había
        mirado tan de cerca). Lámina: `docs/tiny3d_meshy4_boca_habla.jpg` (antes | ahora, y el ojo con la ficha).
        - **Las comisuras en gancho: Godot pisaba el mapa al importarlo.** Con `process/fix_alpha_border` (viene
          puesto), donde el canal A de una imagen vale menos de 20 de 255 Godot reemplaza R, G y B por los del punto
          más cercano que tenga más, hasta 4 px. En `boca.png` A es el grosor del labio de arriba: junto a las
          comisuras vale poco, y ahí la línea y la abertura quedaban pisadas por las de 4 px más adentro: la boca
          abierta arrancaba de golpe, con una barrita de 4 px y un pico. `build_assets.data_imports` deja los
          `.import` de `boca.png`, `ojos.png`, `parpados.png`, `zonas.png` y `zonas2.png` sin ese retoque (si el
          `.import` no existe, lo escribe). **Regla: en un mapa donde A es un dato, o A no baja de 20 o se importa
          sin `fix_alpha_border`.** En `ojos.png` (A = alto del ojo; afuera de los ojos, 0) pasaba lo mismo: un borde
          de 4 px en escalón alrededor de cada ojo; con el arreglo se fueron el escaloncito del párpado a medio cerrar
          y las rayitas grises bajo la línea del ojo cerrado. (`zonas`, `zonas2` y `parpados` no bajan de 25: iguales.)
        - **El fondo gris con una mancha clara:** lo de adentro de la boca pasaba por la luz de la piel y recibía el
          brillo del labio de abajo, que caía adentro de la abertura. Ahora va después de la luz, con sus colores
          (`dentro_boca`; el brillo se apaga ahí): fondo bordó, más oscuro arriba; dientes, una banda de borde parejo
          que se afina hacia los costados; lengua, un montecito rosado abajo.
        - **Un arco claro y fino cruzando el labio de abajo, y una manchita rosada sobre los dientes:** la boca corrida
          y lo de adentro se mezclaban según `frente` (cuánto mira de frente la malla), y en el pliegue de abajo del
          labio y en el surco entre los labios la malla mira casi de canto: ahí asomaba la textura sin correr. Ahora
          usan `frente_ojo`, como el párpado. Y el brillo del labio va solo donde el relieve es labio de verdad
          (`relieve_labio`: los labios pintados se corren, el relieve no).
        - **Bordes en escaloncitos:** el mapa guardaba la distancia a la línea de los labios en 8 bits sobre 80 px
          (1/3 de px). Con `"mouth_fine"` (Meshy 4) R trae la altura de la línea en cada columna, con 1/16 de px
          (`"boca_base"` en `rostro.json` → uniforme `boca_base`; sin él el shader lee el mapa de antes, como en
          Meshy 3), la línea y los grosores van más parejos (3 pasadas), la boca se abre desde un 5 % adentro de
          cada comisura y arranca de a poco (termina en punta), y el recorte de la boca es más alto
          (`"boca_rect"`: 418, 372, 562, 476; con el de siempre el corrimiento de la piel de arriba del labio se
          cortaba en seco debajo de la nariz).
        - **El iris, 4 px más abajo** (`"iris"` en `rasgos.MODELOS`, `"eyes"` en `MESHY4_FACE`): en la ficha queda
          centrado en el alto del ojo y casi lo llena; en el modelo estaba 5 px arriba del medio (el párpado le tapaba
          5,5 px y abajo sobraban 5 de blanco). `"ojos_vistos"` de `meshy_busto.py` quedó al día (lo mide por lo azul).
        Cómo se encontró lo de Godot: pintando la abertura de verde y sacando por pantalla lo que el shader lee del
        mapa (valores iguales en 3 muestras seguidas, que el PNG no tiene). Antes costó tres vueltas buscándolo en la
        forma de la abertura. Probado en la PC: con lupa a 0,15, 0,3, 0,6 y 1 de apertura, hablando de frente, girada
        35° y −50°, con labial, parpadeo (medio y cerrado), la tiza por encima del ojo, toques de verdad (labios a
        0,53 px; media pasada = 57 %; giro de 114° en 1 s y 15° por toque), 20:9 y el renderer de respaldo. Cuatro
        capturas salieron con Tiny girada sin pedirlo (el botón de girar apretado: la ventana de prueba está a la
        vista de Ezequiel); repetidas, bien. Va en la build 0.9.9. Sin créditos.
        Queda: girada 50°, un borde algo oscuro en la punta del labio de abajo del lado de atrás; un pliegue suave
        en el labio de abajo con la boca abierta del todo (la luz del relieve, que no se corre); el modelo con
        esqueleto (visor, Carrera) sigue con el iris de antes. Meshy 3 sigue con sus mapas de siempre (cuando se
        rehagan con `build_assets.py` van a quedar sin el retoque de Godot: mirarlo); el calco no cambia.
        **El labio pintado al hablar (19/11/2026)**, pedido de Ezequiel con una captura de su celular (build 0.9.8,
        labial violeta, hablando): "Al hablar, se nota una marca o raya en el labio cuando está pintado, como si la
        pintura no estuviera en la capa superior". En su captura había tres cosas: la raya blanca con ganchos y la
        banda gris plateada de adentro de la boca (el brillo del labial caía adentro: las dos ya corregidas en la
        0.9.9, que no llegó a ver) y un arco claro cruzando el labio de abajo pintado, que seguía en la 0.9.9: con
        lupa, un arco anaranjado (el color del labio sin pintar) y otro, fino, sobre el labio de arriba. Causa: el
        labial se aplicaba según `frente`, y en el pliegue de abajo del labio y en el escalón del labio de arriba
        sobre el surco la malla mira casi de canto: ahí no caía pintura. Con la boca cerrada casi no se ve (el pliegue
        queda en el borde del labio); al hablar, el labio pintado baja y pasa por encima de ese pliegue, que no se
        mueve. Es lo mismo que a la mañana se corrigió para el labio sin pintar (`corre`), pero el labial había
        quedado con `frente`. Ahora el labial (`m`) y la luz de los labios usan `frente_ojo`. **Regla: lo que se
        corre con la boca (color, pintura, zonas, luz) va con `frente_ojo`; al tocar la boca que habla, probarla
        también pintada.** Prueba nueva: `--autoplay=7` (los labios enteros de violeta). Lámina:
        `docs/tiny3d_meshy4_labial_habla.jpg` (su captura | ahora, y antes | ahora con dos colores).
        Probado en la PC: con lupa, cerrada y a 0,3, 0,6 y 1 de apertura, con un color y con dos, girada 35°, −50° y
        60°, el maquillaje automático entero hablando, 20:9, toques de verdad (labios a 0,24 px; media pasada = 68 %;
        giro de 112° en 1 s y 15° por toque) y el renderer de respaldo. Va en la build 0.9.10. Sin créditos.
        Ojo al mirar capturas: los destellitos blancos que quedan en el centro de la vista después de que una zona se
        termina sola son el festejo en 2D (`Fx.burst`), no parte de Tiny; con la lupa centrada en la boca caen justo
        sobre el labio (correr el centro de la lupa: `--lupa=490,358,220`). Y entre dos capturas la boca puede salir
        corrida unos px de costado: es el vaivén de Tiny, que en modo captura queda donde lo agarró.
        Sin mirar: un sticker o brillitos pegados sobre la boca mientras habla.
        **Pelo con física (15/11/2026)**, pedido de Ezequiel: "Rehagamos bien el pelo y animemoslo bien, con muchos
        más mechones y buenas físicas". Lo que se creía el 14/11 (que el pelo era la superficie misma de la espalda)
        estaba mal: es una peluca con volumen (superficie de afuera y de adentro, 93 mil de las 148 mil caras, de
        1,05 a 1,60 m de alto), unida al cuerpo por una sola curva, la línea donde nace; debajo el cuerpo está entero
        (solo falta la tapa de la cabeza). `tools/tiny3d/meshy_pelo4.py` (Blender; entrada `tiny_meshy4_pesos.glb`)
        separa el pelo como objeto aparte ("pelo": por color, corrigiendo las islas), le cuelga de la cabeza 20
        cadenas (una cada 12°, de 66° a 294° alrededor de la cabeza; 76 huesos, hijos de `pelo_raiz`), lo pesa a la
        cabeza y a las cadenas (las dos cadenas vecinas por ángulo y, en cada una, los huesos por el largo; la línea
        de unión va fija a la cabeza) y simula cada acción: cada cadena es una cuerda de masas (240 pasos por
        segundo) con un resorte que le da forma respecto de la masa de arriba, un ancla floja al pelo rígido, el
        freno del aire (con el viento de avanzar: 3 m/s al correr, 1,2 al caminar), largos fijos, bandas con las
        cadenas vecinas y choques con el cuerpo (nube de puntos del torso y cápsulas de los brazos). Se hornea como
        giros de los huesos del pelo. Salen `tiny_meshy4_pelo.glb`/`.blend` y `tiny_meshy4_pelo_cadenas.json` (las
        cadenas y las cápsulas: sirven para armar la física en el juego). Lo que costó una vuelta cada cosa:
        - Los márgenes de choque son relativos al reposo: el pelo de Meshy ya se apoya en los hombros (y hasta se
          mete un poco), así que cada articulación puede quedar tan cerca del torso y de cada brazo como estaba en
          reposo. Con el medio espesor entero el pelo corría inflado y un brazo lo corría 9 cm (la melena entera se
          iba de costado, con el hombro al aire y un pliegue duro).
        - Un brazo no levanta el pelo que cuelga a su lado: lo corre de costado, hacia el medio de la espalda
          (`NO_LIFT`; lo que el empujón tenía de "hacia arriba" pasa a ser "hacia la espalda", de a poco: a lo sumo
          `LIFT_CAP` veces lo que se hundió en cada pasada; de un saque el pelo salía disparado y el ciclo no
          cerraba). Levantado, el costado de la melena quedaba montado sobre el brazo como una visera (y antes se
          probó que pasara por encima del brazo a propósito: un alero, y de perfil una lengua horizontal). La
          excepción son los mechones cortos de adelante (cadenas de 1 o 2 huesos), que descansan sobre el hombro:
          suben y bajan con el brazo (corridos de costado quedaban del lado del cuello y no volvían), pero solo
          mientras el brazo cuelga (`LIFT_RAMP`): con el brazo a la altura del hombro o más arriba no hay lugar
          entre el brazo y la cabeza y el mechón quedaba apretado contra el cuello. Decidir la excepción por la
          distancia de reposo no sirve: soltaba también el costado de la melena y volvía la visera.
        - En el aire el pelo cae con la cabeza (`FALL`: cuando la cabeza acelera hacia abajo, el pelo acelera lo
          mismo, hasta 1 g). Los resortes que le dan forma "sostienen" su peso: sin esto, en un salto lo daban vuelta
          hacia arriba como un paraguas. Al caer lo levanta el aire y al aterrizar se aplasta y vuelve.
        - Con poca amortiguación (0,40 y 0,25) la melena entra en un vaivén propio, a la mitad del ritmo de la
          carrera, y cada vuelta sale distinta (13 cm). Quedó en 0,50 y 0,40, con el ancla de la punta en 0,5 Hz
          (lejos de 0,8, la mitad del ritmo de la carrera) y, si un ciclo no cierra a menos de 0,5 cm, el paso lo
          repite solo con 30 % más (con los valores de hoy ninguna acción lo necesita).
        - En cada pasada, primero los largos, después las vecinas y al final los choques.
        - Si una acción es un ciclo lo dice su nombre (`CYCLES`: correr, caminar, espera; `ONCE`: salto, festejo,
          caer), no las poses. Una acción de una sola vez arranca con el pelo asentado un segundo en su primera pose
          (con el aire que le llega si ya venía moviéndose: "caer" empieza en plena caída, con el pelo levantado) y,
          si termina como empieza, sus últimos cuadros vuelven al pelo del comienzo: se puede repetir en ronda.
          Para pasar de una acción a otra el juego tiene que fundirlas. Ese fundido del final se hace de a pasitos
          desde el cuadro anterior, con los choques en cada uno (sin choques, un mechón quedaba 2 cm dentro del
          hombro; corrigiendo cada cuadro por separado, aparecía de un lado del brazo en un cuadro y del otro en
          el siguiente).
        - Un choque no mueve una masa más que el tope de velocidad en un solo paso (un mechón apretado entre el
          brazo levantado y la cabeza salía disparado 11 cm). Después de ese tope no se repasan los largos (les
          sacaba el choque a las demás cadenas): se reponen en el paso siguiente.
        Corrida del 15/11 (cuánto se apartan las puntas del pelo rígido, promedio y máximo): caminar 2,7 y 7,1 cm;
        correr 5,5 y 15,3; espera 4,9 y 13,6; salto 8,1 y 26,6; festejo 4,3 y 12,8; caer 5,5 y 16,9. El paso mide
        además lo horneado contra los márgenes de choque ("horneado: ..."): correr, caminar y espera, nada metido;
        festejo, 12 cuadros-articulación a más de 1 cm dentro del margen de un brazo (1,8 cm); salto, 35 en el
        torso y 48 en un brazo (hasta 6 cm), cuando los brazos pasan por arriba de la cabeza. Para probar:
        `MP_SOLO=<acción>`, `MP_DIAG=1`, los pares raíz,punta `MP_SHAPE`, `MP_ANCHOR`, `MP_ZETA`, `MP_DRAG`, los
        pares mínimo,máximo `MP_BAND0` y `MP_BAND1`, y `MP_FALL`, `MP_NO_LIFT`, `MP_ARM_R`; scratchpad
        `v10/pelo4/fis.sh` (simula una acción y arma una lámina de 10 cuadros en dos vistas: 36 segundos).
        `meshy_pelo.py` y `meshy_mechones.py` quedan para Meshy 3 y para los mechones quietos del juego.
        **Mechones (15/11/2026):** `tools/tiny3d/meshy_mechones4.py` (importa `meshy_pelo4`; entrada
        `tiny_meshy4_pelo.blend`) → `tiny_meshy4_corre.glb` (11,9 MB: cuerpo, pelo, 3.150 mechones en 64 mil
        triángulos, 101 huesos y 7 acciones). Cuatro tipos de tarjeta: A, 1.500 hebras finas pegadas al pelo
        (transparentes); B, 950 mechones anchos que se despegan hacia la punta y saltan de una capa del pelo a la de
        abajo (solo si no los obliga a doblar más de 90°: si no, quedaban en L); C, 500 puntas del contorno; D, 200
        pelitos en la coronilla. B y C van recortadas (macizas donde el atlas pasa de 0,4: no dependen del orden),
        con la sección curva, los bordes un poco más oscuros y las normales abiertas (se leen redondas). Un tono
        por tarjeta, en mechas alrededor de la cabeza (los oscuros, acotados); nacen del color del pelo de abajo.
        Cada tarjeta sigue las hebras pintadas en la textura y su camino corta en el borde de un rulo, donde el pelo
        vuelve a subir (antes algunas trepaban a contrapelo) o donde da la vuelta hacia adentro. Las caras de afuera
        de la peluca se eligen con dos rayos (por la normal y hacia afuera del eje de la cabeza). Los pesos salen de
        `meshy_pelo4.chain_weights` en la línea central de cada tarjeta, corridos hacia la punta en las que se
        despegan. Atlas: `hebras_mechones4.png`. Ojo: `tiny_meshy4_mechones.glb` son los mechones quietos que usa
        el juego (`meshy_mechones.py`, sin `MM_SRC`): por eso el que corre tiene otro nombre.
        **Saltos y demás animaciones de Meshy (15/11/2026)**, pedido de Ezequiel ("Hagamos que salte también"; OK
        de los créditos: "Sí a lo que solicitaste con Meshy y sus costes"). `python tools/tiny3d/meshy_anim.py 4
        caer=13 salto=466 festejo=44 espera=0` le pidió a Meshy cuatro animaciones para el esqueleto del 13/11
        (3 créditos cada una; quedan 1.143) → `tiny_meshy4_anim_<nombre>.glb` (los pedidos, en `anim4.json`);
        `meshy_pesos.py` suma cada una como acción con ese nombre y la cadena le simula el pelo. Qué es cada una:
        "salto" (Regular Jump, 57 cuadros): salto en el lugar, sube 44 cm y termina como empieza; "festejo" (Happy
        Jump Female, 296 cuadros, 10 segundos): dos saltos con los brazos arriba y un baile, también cerrado;
        "espera" (Idle, 121 cuadros, en ronda): no es una pose quieta, mira para los costados girando el cuerpo;
        "caer" (Jump Run, 62 cuadros): NO es un salto entero, es la caída de un salto que sigue en carrera (la
        versión en el lugar, la 643, ya no está en la biblioteca: se pidió la 13, que tampoco avanza). El salto en
        carrera se pidió después (abajo, "Salto en carrera"). Con `--lista [texto]` el paso muestra, gratis, la biblioteca
        (copia en `animaciones_meshy.json`; la lista vigente está en https://docs.meshy.ai/en/api/animation-library:
        los números que faltan ahí ya no se pueden pedir).
        **Salto en carrera (15/11/2026)**, OK de Ezequiel: "Sí, pedilo" (3 créditos; quedan 1.140). Antes de pedir se
        miraron cuadro por cuadro los adelantos de la biblioteca (el `preview_url` de cada acción es un GIF de 240 px;
        en el navegador, `ImageDecoder` lo abre cuadro por cuadro): 463 "Run and Jump" es una voltereta, 471 y 472
        ("Jump Over Obstacle" y "... 1") son pasadas apoyando una mano en el obstáculo, 402 "Run and Leap" es un
        salto de ballet con los brazos abiertos (2,6 s) y **467 "Jump Over Obstacle 2"** es el salto de carrera:
        rodillas arriba, cae corriendo. `meshy_anim.py 4 valla=467` → `tiny_meshy4_anim_valla.glb`: 27 cuadros
        (0,87 s), la cadera sube 36 cm, en lo más alto los dos pies quedan a más de 54 cm del piso, termina casi
        como empieza y avanzaba 2,78 m. `meshy_pesos.py` la deja en el lugar (`in_place`: le saca el avance a
        velocidad pareja, 3,21 m/s; en el aire la cadera queda hasta 14 cm atrás y vuelve) y anota los m/s y hacia
        dónde avanzaba en `tiny_meshy4_pesos_avance.json` (es el aire del pelo; las acciones que figuran ahí son de
        una sola vez). Con "correr" y "valla" arma además la ronda **"corre_salta"** (`sequence`, constante `SEQ`):
        casi tres vueltas de carrera (56 cuadros) y el salto, 82 cuadros (2,73 s), como va a verse en la Carrera.
        El salto entra en el cuadro 18 de la carrera, con el pie de pique apoyado, y sus primeros 5 cuadros se
        funden con la carrera, que sigue de largo; los últimos 7 se funden con el final de la carrera. (Entrando en
        el cuadro 0, el envión caía con ese pie ya a 6-9 cm del piso: lo midió un revisor con la piel puesta; con 6
        cuadros de salida, la pierna que recoge aceleraba más que al correr.) El pelo de la ronda se simula de
        corrido, como un ciclo: cierra a 0,00 cm; puntas a 5,8 y 16,2 cm del pelo rígido; horneado, 1
        cuadro-articulación dentro del margen del torso (1,7 cm) y 3 dentro del de un brazo (1,5 cm). "valla" sola
        queda para el juego: el pelo arranca asentado con el aire de la carrera y no vuelve al del comienzo (7,9 y
        20,4 cm; 7 dentro del margen de un brazo, 2,5 cm).
        Para la Carrera (medido sin Blender, con los lectores de .glb que dejaron los revisores): con el pie
        apoyado, "correr" va a 4,9 m/s (3,1 m por vuelta de 19 cuadros) y "valla" a 2,9 al despegar y 3,5-3,8 al
        caer (el aire del pelo de "correr" quedó en 3,0, elegido a ojo). Con el mundo a la velocidad de la carrera
        el salto cubre unos 4,2 m y el pie que cae patina unos 9 cm; la carrera apoya 2 a 3 cm más arriba que el
        salto (el piso va a la altura de la carrera). El salto empalma bien solo desde los cuadros 18 o 0 de la
        carrera (pica con el pie derecho): en el juego hay que esperar ese cuadro (hasta 0,63 s) o sumar el salto
        espejado para picar con el otro pie (gratis, en Blender; sin hacer).
        De paso se corrigió un error viejo: al importar, el tiempo por 30 llega en precisión simple (31,999998) y el
        exportador corta con `int()`: se perdía la última clave de "caminar" (la que cierra el ciclo: el visor se
        comía un cuadro por vuelta) y de "salto". Ahora las claves van a cuadros enteros (`whole_frames`): "caminar"
        32 claves, "salto" 57 (su pelo cierra a 0,3 cm).
        Revisión (un flujo de 5 revisores que se quedó sin cupo a mitad): terminaron el de código, el de datos y el
        de empalmes; el de pelo y el del visor no llegaron a informar y casi ningún hallazgo pasó por su
        verificador. Lo que se aplicó se volvió a medir a mano (scratchpad `v10/valla/rev/mio/grid.py` y
        `control.py`, con el Python de Blender suelto). Las animaciones que ya estaban quedaron idénticas a las de
        la versión 31 del visor, salvo la clave recuperada de "caminar" y de "salto".
        Pendiente de este salto (de la revisión, sin tocar): Tiny mira al piso todo el salto (la cabeza, hasta 59°
        hacia abajo), y por eso en el aire la melena sale horizontal desde la cabeza (de atrás se ve como una bola
        a la altura de la cabeza, con la espalda al aire); probado con más y con menos caída (`MP_FALL` 0,3 a 1,5)
        y con menos freno del aire: no cambia. Idea sin probar, para que decida Ezequiel: llevar el cuello y la
        cabeza un 70 % hacia la pose de la carrera (se le vería la cara y el pelo quedaría sobre la espalda). El
        codo derecho se dobla 10-15° al revés en tres cuadros de la bajada y el pie derecho atraviesa la canilla
        izquierda en un cuadro (vienen de Meshy; casi no se ven). Al caer, el brazo estirado hacia atrás atraviesa
        la melena dos o tres cuadros. La entrepierna del short y las tapas de las axilas se ven más acá que
        corriendo. El mayor tirón del pelo de un cuadro al otro es de 6 cm (corriendo, 4).
        GIF (scratchpad `v10/valla/gif.sh`, 64 muestras, unos 14 minutos): `docs/tiny3d_meshy4_corre_salta.gif`
        (cuerpo entero, 3 vistas) y `_pelo_corre_salta.gif` (de la cintura para arriba, 3 vistas). Para probar la
        física sin pisar el modelo: scratchpad `v10/valla/exp/exp.sh` (una copia del paso del pelo que escribe en
        otra carpeta).
        Cadena (unos 7 minutos con las 8 acciones; scratchpad `v10/corre4.sh [visor] [sinpesos]`, que corta si un paso no exporta): `meshy_pesos.py` →
        `meshy_pelo4.py` → `meshy_mechones4.py` → `visor_meshy.py`, todos con `TINY_MODELO=4`. GIF (scratchpad
        `v10/pelo4/gifs.sh`, unos 6 minutos; de a un Blender por vez: dos a la vez se pisan los cuadros): `docs/tiny3d_meshy4_corre.gif` y `_camina.gif` (cuerpo entero, 4
        vistas), `_pelo_corre.gif` y `_pelo_camina.gif` (el pelo de cerca, 3 vistas), `_salta.gif` y
        `_festeja.gif`; lámina antes y ahora: `docs/tiny3d_meshy4_pelo_fisica.jpg` (scratchpad
        `v10/pelo4/lamina.py`).
        Falta: llevarlo al juego (la Carrera 3D; el modelo del juego es otra malla achicada, `tiny_busto.glb`, sin
        esqueleto: habría que pasarle los pesos; en el Maquillaje el pelo sigue quieto);
        en el salto en el lugar, con las piernas encogidas y la cabeza gacha, el pelo queda como un bulto a la altura
        de la cabeza (sube y baja entero, como una tapa: la forma de reposo del pelo gira con la cabeza y el pecho, y
        con la cabeza gacha la melena sale hacia atrás; idea sin probar: que, con los pies en el piso, la parte que
        cuelga no acompañe esa inclinación), los brazos levantados lo atraviesan y un mechón del costado
        pega un tirón de 10 cm en un cuadro (el 32); al correr, cuando un brazo va atrás, el hombro de ese lado
        queda al aire (el pelo cuelga por detrás) y la melena todavía se mueve bastante en bloque (idea sin probar:
        hornear dos zancadas, 38 cuadros, con menos amortiguación); un mechón tieso en el costado derecho y tres
        nuditos donde termina la capa de arriba (son de la malla de Meshy); debajo del pelo, donde se levanta, se ve
        el revés liso (sin mechones); donde se separaron las manos quedan tapas chatas de un solo color; la cara de
        adentro de los antebrazos y los codos tiene vetas y parches (ahí el brazo estaba pegado al cuerpo; la del
        brazo de arriba y la axila se rehicieron el 16/11); entre las piernas, donde se separaron los muslos, el
        dobladillo del short tiene un pico y atrás queda una muesca en el pliegue del glúteo; la cintura y el
        dobladillo del short son irregulares (textura de Meshy).
      - **Visor:** abre con ella ("Meshy 4 · la nueva": con la cara corregida y el pelo con física). Botones
        "Correr", "Caminar", "Correr y saltar" (la ronda "corre_salta"), "Saltar", "Festejar", "Caer y correr" (la
        caída va una vez y sigue corriendo) y "Esperar"; en los saltos la cámara se aleja. El modelo va en dos archivos de texto
        (`tiny_meshy4_glb.txt` y `tiny_meshy4_glb_2.txt`: cada archivo publicado no puede pasar de 16 MB) que la
        página junta; al publicar hay que mandar los dos. Versión 32 del artefacto (15/11/2026: el botón nuevo y dos
        arreglos para casos raros que encontró el simulacro: al cambiar de modelo la cámara vuelve al frente aunque
        el visor todavía no esté definido, y un archivo cuya carga se cortó se vuelve a pedir con otra dirección).
        Versión 33 (15/11/2026): dos modelos más, "Con vestido galaxia" y "De bailarina": Tiny quieta con la prenda
        3D puesta (`tiny_meshy4_galaxia_glb.txt`, 14 MB, y `tiny_meshy4_bailarina_glb.txt`, 15 MB).
        Versiones 38 y 39 (16/11/2026): la tercera vuelta (cuello, axilas con el sombreado del visor, boca).
        Versiones 36 y 37 (16/11/2026): los tres modelos con las axilas y las muñecas rehechas (107 huesos el
        cuerpo). El del vestido galaxia pasó a tres partes (`..._glb_3.txt`, 10,5 MB cada una): la página junta
        las que haya en `sources`. Se comprobó que las partes rearman cada .glb byte por byte; los botones no se
        probaron con clics (la sesión no estaba abierta en ninguna ventana).
        Versiones 34 y 35 (16/11/2026; una sola novedad en dos publicaciones, porque los seis archivos de modelos
        pasan de los 64 MB que admite cada una): los tres modelos rehechos sobre el cuerpo con los hombros y las
        axilas nuevos; los dos conjuntos ahora se mueven (los mismos botones: la falda y el tutú con su física, las
        botas con taco) y van en dos archivos cada uno (`..._glb.txt` y `..._glb_2.txt`, 14 a 15 MB cada parte).
        Para probarlo en la PC el
        panel del navegador tiene que estar a la vista (oculto, la página no avanza). Mañas de model-viewer 3.5:
        cuando cambia `animationName` vuelve a arrancar la animación en bucle, así que "una sola vez" hay que
        pedirlo de nuevo después de `updateComplete` (función `once`); el aviso "loop" llega de cualquier
        animación (no sirve para saber cuál terminó: usar "finished"); y poner `currentTime` en 0 al pasar de una
        animación a otra borra el fundido entre las dos (por eso, mientras dura el fundido de la caída a la
        carrera, 350 ms, los clics esperan); el aviso "load" llega también de una carga que se cortó (se mira
        `e.detail.url`; `shown` guarda qué archivo está de verdad en pantalla). Un revisor dejó un simulacro del
        script de la página contra un model-viewer de mentira, con clics al azar: scratchpad
        `v10/revision4/fuzz.js` y `casos.js` (Node); el del 15/11, con el botón nuevo (12.000 secuencias sin estados
        incoherentes), en `v10/valla/rev/visor`.
      Para pulir (las rayitas claras de las costuras se arreglaron el 18/11: arriba, "La cara de cerca"): el brillo del
      labio de abajo es una franja suave (en la ficha, un punto definido); con el ojo cerrado no quedan pestañas en
      la punta (solo el arco); la luz de la ficha debajo de la fila 1384 es la de su borde (manos y piernas);
      en el celular va a 20 ms por cuadro en zoom normal y de 22 a 27 de cerca (ver la build 0.9.6).
- [ ] **Ropa modelada en 3D y giro completo (pedido de Ezequiel del 13/11/2026, en curso).** Vio en su celular la ropa
      proyectada (builds 0.9.0 a 0.9.3, abajo) y la descartó: "Frenemos por completo, no sirve esto. Hay que modelar la
      ropa" y "el modelo se tiene que poder girar por completo (con el botón apretado)". La proyección de frente
      (`tools/ropa.py`, `ropa` en el shader) no se sigue; sirve de referencia para alinear las imágenes de Diseño.
      Sus respuestas: la ropa se modela aparte y se le pone encima ("no quiero que rehagas el modelo") y al vestirla
      Tiny se ve de cuerpo entero. Hecho: **giro completo** manteniendo apretado el botón de girar (`tray.turn_dir()`
      en `_process`; `TURN_SPEED` 120°/s con arranque suave; un toque corto gira 15°), sin tope; solo se pinta lo que
      mira de frente (`_hit_front`, `FRONT_MIN`); corona, vincha y orejas son carteles que giran con ella y los lentes
      se desvanecen de costado. **Cuerpo entero:** en la solapa Ropa, de lejos, la cámara encuadra de la cabeza a los
      pies (`_cut_size` con `pie`). La **ropa proyectada se sacó**: `assets/ropa/looks.json` vacío, y la bandeja arma
      sus grupos según haya looks (`groups` en `makeup_tray.gd`): hoy la solapa Ropa abre en los accesorios. El giro
      se probó en el celular el 18/11/2026 (build 0.9.6: botón apretado, toque corto y vuelta entera). Falta: llevar
      al juego las prendas modeladas (abajo).
      **Prendas modeladas (15/11/2026)**, pedido de Ezequiel: "Quiero que modeles todas las ropas que te pasé antes. O
      al menos 2 y hacelas bien bien, y mostrame como queda" (OK de los créditos: "ok", con tope de 150 para las dos
      primeras). Hechas el vestido galaxia (look FASHION_GALAXY) y la bailarina (malla con tutú): 53 créditos cada
      una. Cada prenda sale de un look de Diseño (`art_source/ropa/<LOOK>.png`: una ilustración de Tiny entera, en
      otra pose y a veces con otro pelo) por estos pasos, todos sobre `art_source/ropa3d/`:
      1. `tools/tiny3d/ropa_vistas.py` (Blender): la Tiny de verdad de frente, en reposo, sobre blanco
         (`tiny_frente.png`) y `cuerpo.json` (cómo pasar de px a metros).
      2. `python tools/tiny3d/meshy_ropa.py <look> vestir` (Image to Image, 9 créditos): con esa vista y el look de
         Diseño, dibuja a ESTA Tiny (su pose y sus proporciones) con la prenda puesta → `<look>/vestida.png`. Sale
         casi calcada sobre la referencia (misma escala y lugar).
      3. `... <look> prenda` (9): la prenda sola, como en un maniquí invisible → `prenda.png`.
      4. `... <look> modelo` (Image to 3D, 35) → `prenda.glb` y cuatro vistas de muestra. Meshy devuelve una cáscara
         cerrada, con derecho y revés y con el escote y las sisas abiertos de verdad (el vestido, 277 mil caras; la
         bailarina, 1,9 millones). Los pedidos y lo gastado quedan en `<look>/tareas.json`; el script no pasa del
         tope (`BUDGET`) y borra el pedido si Meshy cobra más de lo previsto. Los textos de cada pedido, en `LOOKS`.
      5. `python tools/tiny3d/ropa_caja.py <look>`: dónde va la prenda sobre el cuerpo, medido en `vestida.png` (la
         alinea con la referencia por la cabeza y separa la prenda por color) → `caja.json` y `caja.png` (control).
      6. `tools/tiny3d/ropa_piel.py` (Blender): las texturas del cuerpo que va debajo, por variantes:
         `textura_piel.png` (el top pasa a piel: cada texel toma el color de la piel de verdad más cercana en el
         cuerpo, y también todo lo que queda pegado a su borde), `textura_galaxia.png` (además el short pasa a una
         calza lila, del color del vestido: con la falda en movimiento el short se ve) y `textura_bailarina.png`
         (medias en el short y en las piernas enteras, y zapatillas). Las zonas van por el hueso que más pesa en
         cada triángulo (brazos, piernas, lo demás) además del color: por color solo, las manos salían pintadas de
         media y las costuras pintadas del short (ni blancas ni color piel) quedaban sin pintar: una línea en los
         muslos.
      7. `ROPA_LOOK=<look>` + `tools/tiny3d/ropa_ajuste.py` (Blender, 1 a 2 minutos): endereza la prenda (el giro
         que mejor la espeja), la escala y la ubica con la caja, la centra sobre el torso, suelda las costuras del UV
         y la aliviana a 60 mil caras; busca la cintura (donde la prenda es más angosta) y de ahí para arriba PEGA la
         tela al cuerpo (el derecho a 6 mm de la piel y el revés a 2, más el relieve propio de la tela: costuras,
         pliegues); de la cintura para abajo la falda queda como vino, sin meterse en el cuerpo; le pasa los pesos
         del esqueleto → `prenda_ajustada.glb`, `ajuste.json` (la altura de la cintura) y ocho vistas (`python
         tools/tiny3d/ropa_lamina.py <look>` arma la lámina). Con `"color"` en `LOOKS` deja la tela de un solo
         color con el sombreado suavizado (la bailarina: el rosa del look, 246-165-187).
      8. Calzado: `ROPA_LOOK=botas_galaxia` + `tools/tiny3d/ropa_calzado.py` (Blender). De Meshy se pide UNA sola
         bota (`meshy_ropa.py botas_galaxia prenda` la saca del recorte del look de Diseño, `original_botas.jpg`;
         después `modelo`). El script la escala al largo del pie de Tiny (1,04), la pone en cada pierna con la boca
         centrada (la otra es su espejo, con el cierre del lado de adentro en las dos), ensancha la caña hacia
         arriba si la pierna no entra, le suma el brillo a la textura (`glitter`: chispas y tornasol; Meshy lo
         dejaba liso y metalizado) y guarda en `calzado.json` dónde cortar el cuerpo (el pie y el tobillo quedan
         dentro de la bota: se sacan), cuánto más alta queda Tiny (3,7 cm: con las botas el piso va a z = -0,037 m)
         y dónde dobla la punta.
      9. `ROPA_LOOK=<look>` + `tools/tiny3d/ropa_conjunto.py` (Blender, 4 a 7 minutos): arma el conjunto
         (`OUTFITS`: prendas, calzado, textura del cuerpo) sobre Tiny con sus 9 animaciones y lo exporta:
         `<look>/tiny_<look>_corre.glb` (unos 22 MB) y su base64 para el visor en dos partes. Además: saca del
         cuerpo lo que queda dentro del calzado, le suma a cada bota un hueso para la punta ("bota_punta_L/R", que
         copia el giro de los dedos), abre los brazos para que no atraviesen el tutú y simula la falda (abajo).
         Primero exporta y después, si se le piden, renderiza vistas (un render que se cae no pierde la simulación).
      10. Control: `tools/tiny3d/ropa_gif.py` (Blender: los cuadros de una acción del conjunto exportado) +
          `python tools/tiny3d/ropa_lamina.py gif|hoja ...`, y `tools/tiny3d/ropa_control.py` (en cada cuadro, cuánta
          tela queda metida en el cuerpo y por dónde).
      Lo común está en `tools/tiny3d/ropa_cuerpo.py` (cargar a Tiny con la textura del look, la piel más cercana,
      soldar, alivianar, despegar, vistas). Ahí también se le saca al cuerpo el relieve del top (y del short, con
      las medias): no están solo pintados, la tela está modelada 1,2 mm por encima de la piel y con el top pasado a
      piel se veía como una línea en el pecho y en los muslos. `smooth_steps` mide el escalón en cada punto del
      borde (ajusta una superficie suave más un salto entre los vértices de tela y los de piel), lo lleva hacia
      adentro de la tela y baja cada vértice eso, solo a lo largo de su normal; las normales de la franja se rehacen
      (las guardadas vienen del modelo de 628 mil triángulos y traen el relieve). Alisar el borde no alcanzaba, y
      moviendo los vértices también de costado la textura se corría (el dobladillo pintado quedaba en zigzag).
      **Física de la ropa (15 y 16/11/2026)**, pedido de Ezequiel: "revisá que las tiritas del tutú quedan rígidas
      separadas del cuerpo, ¿es porque no tiene físicas? Hagamos las físicas para la ropa donde corresponda". Las
      tiritas no eran por la física: el ajuste solo sacaba la tela que se metía en el cuerpo y nunca acercaba la que
      quedaba lejos (ahora se pega: paso 7). La física va en la falda del vestido y en el tutú
      (`tools/tiny3d/ropa_fisica.py`, con el método del pelo): 24 cadenas de huesos alrededor de la cintura (6
      huesos por cadena el vestido, 4 el tutú; hijas de "falda_raiz", rígida con la cadera), cada vértice con las
      dos cadenas vecinas, y el balanceo simulado y horneado en cada animación: masas con inercia, un resorte que le
      da forma a cada tramo y un ancla floja a su lugar rígido, el freno del aire (con el viento de avanzar), largos
      fijos, bandas con las vecinas y choques con el cuerpo (nube de puntos con normal de la cadera, la cola, los
      muslos y las rodillas; cápsulas de canillas, brazos y manos). Los parámetros de cada look están en
      `OUTFITS[...]["falda"]` y las cadenas quedan en `<look>/falda_cadenas.json` (sirven para armar la física en el
      juego). Lo que costó una vuelta cada cosa:
      - Las cadenas bajan por la cara de ADENTRO de la tela (el radio que deja afuera casi toda la tela de su
        sector) y se frenan a un margen chico de la piel. Por el medio de la tela, los pliegues (que entran 2 a 6
        cm) se metían en el muslo; con un margen de ese tamaño la falda corría inflada, con el ruedo para arriba.
        Con las cadenas sobre crestas y valles (sectores angostos) las medidas salían ruidosas.
      - Los muslos no van como cápsulas: su hueso corre por la cara de adentro y la cápsula salía de 10 cm de radio
        para un muslo de 7 (inflaba la falda). Van en la nube de puntos, con la superficie de verdad.
      - Puntos de choque: las masas, el medio de cada tramo, el medio entre vecinas y el centro de cada paño (si
        no, un muslo o una rodilla pasaban entre dos cadenas). Se corrigen por tandas, las masas al final.
      - El margen contra la cadera y las piernas es relativo a la pose de referencia ("suelta": 0,4 cm más lejos que
        en ella). Con un piso fijo, el centro de un paño (que queda por dentro de la superficie curva) empujaba de
        más y la falda quedaba inflada sobre la cola. `ropa_control.py` sirvió para verlo: no era el cuerpo
        atravesando la tela.
      - Arranque: la falda rígida de la primera pose puede quedar atravesada por un muslo (la caída en cuclillas) y
        desde ahí los choques la sacan para cualquier lado. Se empieza con las piernas y los brazos en la pose de
        referencia y en medio segundo van hasta la primera pose.
      - Pesos: sigue al cuerpo solo lo que va pegado a la piel y por dentro de la falda (la bombacha de una malla).
        Solo por la distancia a la piel, la falda que apoya en la cola seguía a los huesos del cuerpo y de espaldas
        se veía un escalón.
      - Ningún tramo apunta hacia arriba más que "sube" (unos 12 grados sobre la horizontal), salvo que lo levante un
        muslo: en el festejo la falda se daba vuelta entera, quedaba plegada contra el torso y no volvía a bajar.
      - Para que una cadena no se quiebre en seco, cada articulación vuelve a la curva de reposo entre sus vecinas
        ("doblez") y la tela se mueve pareja alrededor ("pareja").
      - La cintura de la prenda se busca donde es más angosta. Por la distancia a la piel, la falda (que cuelga a
        1 cm de la cadera) quedaba pegada hasta medio muslo, con los pliegues aplastados.
      - Con el freno del aire alto (1 a 2,6 por segundo) la falda quedaba revuelta: va en 0,5 a 1,4.
      - Con más de 4 huesos por cadena, dos articulaciones podían salir en el mismo lugar (franjas que se pisaban):
        tramo de largo cero y el horneado fallaba.
      **Brazos de la bailarina:** Tiny cuelga los brazos pegados al cuerpo y las manos quedaban metidas en el tul.
      `open_arms` (en `ropa_conjunto.py`) abre cada brazo desde el hombro, en cada cuadro de cada animación, lo justo
      para que el antebrazo y la mano pasen por afuera del tutú (su forma de reposo, rígida con la cadera) con 2 cm
      de aire: 18 grados quieta, hasta 15 caminando, 12 en la espera, 5 corriendo, nada donde ya pasan; suavizado entre cuadros. El
      giro va después del de la animación (se compone con el de cada clave). En el juego habrá que hacer lo mismo
      (o usar las animaciones del .glb de la bailarina).
      **Botas:** el primer intento (chatas, para que calzaran en el pie apoyado) lo rechazó Ezequiel ("no son ni
      parecidas las botas, tienen taco las originales"): quedó la regla "La ropa, fiel al look de Diseño".
      Lo que costó una vuelta en el ajuste: sacar el revés de la tela dejaba tajos en los pliegues (no se saca
      nada); la malla de la bailarina vino con el escote de adelante atrás (`"girar": 180` en `LOOKS` de
      `ropa_ajuste.py`: se ve en las vistas de muestra de Meshy); debajo del tutú las medias tienen el tono de la
      prenda y la caja se iba hasta los muslos (el borde de abajo se busca por filas llenas); la piel pegada al top
      es más clara y, tomada de referencia, dejaba el top repintado de otro tono; al importar un .glb con esqueleto
      Blender suma una esferita auxiliar (se saca); la retextura de Meshy (`meshy_ropa.py <look> textura`, 10
      créditos) le cambió los colores al tutú (salmón y blanco): no se usa, la tela se deja de un solo color con
      `"color"`; un bretel que volaba en arco, al apoyarse, quedaba fruncido (se afloja de costado al pegarlo).
      Si la PC se suspende en medio de un render de Blender se pierde el video y Blender se cae.
      Todo se rehízo el 16/11 sobre el cuerpo con los hombros y las axilas nuevos (scratchpad `ropa3d/ropa_todo.sh`:
      texturas, calce, botas, los dos conjuntos y los cuadros; 23 minutos, un Blender por vez), y otra vez ese día
      con la segunda vuelta de axilas y muñecas (25 minutos): las láminas y los GIF de abajo son de esa última.
      Láminas: `docs/tiny3d_meshy4_ropa.jpg` (el look de Diseño y cinco vistas de cada conjunto; la de
      `docs/tiny3d_meshy4_ropa_cerca.jpg` es de la primera versión, sin botas ni física); GIF: `docs/tiny3d_meshy4_galaxia_corre_salta.gif` y
      `docs/tiny3d_meshy4_bailarina_corre_salta.gif`. En el visor: "Con vestido galaxia" y "De bailarina", ahora con
      los botones de movimiento.
      (El 24/11/2026 llegaron al juego: ver "Skins", en la Carrera, y "Ropa modelada en el Maquillaje".) Lo que se
      anotó entonces como falta: llevarlas al juego (la solapa Ropa del Maquillaje: pasar la prenda al espacio del busto, darle su
      material y armar las tarjetas; para la Carrera, el conjunto con sus huesos de falda); los demás looks (los de
      una pieza, FASHION, FASHION_B, FASHION_COLOR, CASUAL_C, HADA, costarían 53 créditos cada uno; los de varias
      prendas, unos 44 por prenda más 9 del dibujo; un calzado, 44); las zapatillas de la bailarina van pintadas, no
      modeladas; el tutú es opaco (el tul del dibujo es traslúcido); unos pocos vértices de cada prenda (8 y 2)
      quedan 3 a 5 mm dentro del cuerpo (no se ve); el
      relieve de la banda de abajo del top todavía se nota un poco en el cuerpo (queda tapado por las dos prendas).
      Esta parte no pasó por revisores (el flujo de revisión se cortó dos veces sin dar resultados): se controló con
      las hojas de cuadros, con `ropa_control.py` y con los números de cada paso. En el visor se comprobó que los
      tres modelos bajan, se arman y traen sus 9 animaciones; los botones no se pudieron probar con clics (la sesión
      no estaba abierta en ninguna ventana y con el panel oculto la página no avanza).
- [ ] **Ropa modelada en el Maquillaje (24/11/2026, build 0.12.0; probada en el celular el 25/11, build 0.12.1).**
      Pedido de Ezequiel:
      "Cuando termines esto, hay que poner el tema de las ropas en el juego de maquillaje". En la solapa Ropa hay
      una tarjeta por conjunto (la de siempre y cinco: deportiva, ADVENTURE, LUCY_TEEN, galaxia y color: los mismos
      modelos 3D de la Carrera) y Tiny se ve de cuerpo entero con la ropa puesta, girando 360°. Lámina:
      `docs/maquillaje_ropa3d.jpg`. La bailarina no va todavía: sus medias y sus zapatillas son pintura sobre la
      textura del cuerpo de la Carrera, no prendas.
      - **Cómo está hecho.** En el Maquillaje Tiny es una malla quieta, sin esqueleto, en px de la ficha
        (`tiny_busto.glb`). `tools/tiny3d/ropa_conjunto.py` con `ROPA_MAQ=1` (`export_makeup`) arma el conjunto
        sobre el modelo con esqueleto en la pose quieta (la pollera se asienta con su física y los brazos donde
        están: no se abren) y lo exporta quieto y ya en el espacio del modelo del juego:
        `art_source/ropa3d/<id>/maq_<id>.glb` (color + relieve de la tela), `maq_<id>_mascara.png` (2048 px, en el
        UV del modelo del juego) y `maq_<id>.json`. `build_assets.py --ropa` (`MAQ_LOOKS`) lo lleva a
        `assets/ropa/` (`<id>.glb`, `<id>_mascara.png`, `mini_<id>.png`, `looks.json`, `cuerpo_piel.png`). En el
        juego, `makeup.gd` `_set_look`: las prendas van de hijas de `tiny_root` (giran y se mueven con ella), con
        `scripts/makeup/tiny_prenda.gdshader`; al cuerpo se le sacan de la malla los triángulos que la máscara
        esconde (`_recortar`, desde la 0.12.1: ver "En el celular"; el pelo nunca se saca) y, debajo de un
        vestido (`sin_remera`), lleva la textura
        `cuerpo_piel.png`. La bandeja no cambió (lee `looks.json` y las miniaturas, como con la ropa proyectada).
      - **De un modelo al otro:** la escala sale de que los dos miden lo mismo de los pies a la punta del pelo
        (1.858,8 px por metro) y el corrimiento, de las piernas y la cadera por cercanía (ahí no hay pelo en
        ninguno: quedan a 0,0 mm de mediana; en el pecho, 3,5 mm). Dejando libres la escala o el giro el ajuste se
        iba (1° de inclinación con las piernas solas; 6 % de más con el cuerpo entero).
      - **Por qué se ve mejor que en la Carrera** (pregunta de Ezequiel: "¿Por qué en Blender se ve espectacular
        y con mucho detalle, pero en el juego no?"). No era un límite del juego: a la Carrera le mando solo el
        color de la tela, con una luz de una sola rampa y sin sombras. En el Maquillaje el material de la ropa
        lleva el mapa de relieve de Meshy (los puntos del tejido), una rampa de sombra más honda y la **sombra
        propia horneada en el color de los vértices** (`bake_shade`: 28 rayos por vértice contra las prendas y
        el cuerpo, a 10 cm: los pliegues, debajo del buzo abolsado, entre la manga y el cuerpo). Llevado a la
        Carrera el 25/11/2026 (build 0.12.2: ver "Skins", "Relieve y sombra propia").
      - **Triángulos:** `drop_hidden` saca las caras de la prenda que no se ven desde ningún lado (el revés de la
        tela, una remera debajo de un chaleco: 26 rayos por cara; lo que se ve por una abertura se queda, con
        tres caras de margen) y el calzado se aliviana a 30 mil. Quedan 60 a 105 mil triángulos por conjunto
        (LUCY_TEEN: de 170 a 79 mil). De paso se fueron las motitas oscuras del vestido tornasolado.
      - **La máscara, en el Maquillaje:** se esconde solo la piel que no se ve desde ningún lado (18 rayos por
        vértice, desde 1,2 cm adentro de la piel: la piel del modelo del juego no es exactamente la del modelo
        con esqueleto y la tela puede quedar apenas adentro). La regla de la Carrera ("tiene tela a menos de
        6 cm por donde mira") se llevaba también la piel que queda dentro del cuello alto del chaleco.
      - **Debajo de los vestidos** la remera de siempre pasa a piel en la textura (`skin_under` →
        `art_source/ropa3d/maq_cuerpo_piel.png`: lo de `ropa_piel.py` sobre el modelo del juego; con
        `ROPA_MAQ_PIEL=1` se rehace). En su transparencia va dónde estaba la remera, con el borde esfumado
        (A = 1 − 0,9 × cuánto, nunca menos de 0,1: ver `fix_alpha_border`), y ahí el shader cambia el material a
        piel y la luz (la de la ficha en ese lugar es la de la remera blanca). Un relleno de un solo color en el
        shader se notaba de cerca: una musculosa color durazno.
      - **Peso y memoria:** Godot saca las texturas de cada .glb y por defecto las guarda sin pérdida (4 a 8 MB
        cada una): con la ropa del Maquillaje el APK llegó a 237 MB. `build_assets.lossy_3d_textures` las pasa a
        con pérdida (WebP 0,9), también las de las skins de la Carrera: el APK quedó en 157 MB, menos que la
        0.11.3. Solo cambia los `.import` que ya existen: con un .glb nuevo hay que importar, correr
        `build_assets.py --ropa` (o `--carrera`) e importar otra vez; y si a un .glb se le saca una textura, hay
        que borrar a mano el .jpg viejo que Godot dejó al lado (si no, va al APK igual). El mapa de metal y
        aspereza no se exporta (el material no lo usa). En el juego cada conjunto se carga al tocar su tarjeta,
        en otro hilo (aparece cuando termina: `_look_wait`), y en memoria queda uno solo (`_wear` suelta los
        demás): cada uno trae cuatro texturas de 2048 px, que en el celular van sin comprimir (unos 80 MB).
        Sin probar: texturas comprimidas para la placa (ETC2/ASTC: el proyecto ya las importa), que bajarían
        esa memoria a la cuarta parte.
      - **En el celular (25/11/2026; Ezequiel: "Primero el celular"). Lo que se ve, bien** (los cinco conjuntos,
        de cuerpo entero, de cerca y pintando los labios con el dedo con ropa puesta: igual que en la PC). **La
        fluidez de la 0.12.0, mal, y era mío:** en la solapa Maquillaje, SIN ropa, 21,1 a 22,2 ms por cuadro en
        zoom normal y 29,1 a 29,3 de cerca; la 0.11.3, instalada y medida en el mismo momento, 19,6 a 20,3 y 25,0.
        Con LUCY_TEEN puesta, 24,0 y 31 a 33. La causa: el `discard` que le había puesto al shader del cuerpo
        para no dibujar la piel escondida. Aunque no se ejecute (sin ropa), con un `discard` en el shader ese
        celular (Mali-G615) pierde el descarte temprano de lo que queda tapado. Medido con una build de prueba:
        con ropa y sin el recorte (`--sin=mascara`), 20,0 y 26,0: la ropa en sí no cuesta nada.
        **Arreglo (build 0.12.1): el recorte va en la malla, no en el shader.** Al tocar una tarjeta, mientras
        se cargan las prendas, otro hilo (`_pedir_corte`, `WorkerThreadPool`) arma los índices de la malla del
        cuerpo sin los triángulos que la máscara esconde (`_recortar`: negro en el centro del triángulo y a
        mitad de camino hacia cada vértice; nunca si un vértice es pelo) y `_wear` pone esa malla
        (`ArrayMesh` con los mismos vértices). Quedan 117 a 135 mil triángulos de los 140 mil. La máscara se
        importa como imagen de datos (`importer="image"`, `build_assets.image_import`: se lee en el hilo y no
        ocupa la placa de video). `tiny_meshy.gdshader` volvió a quedar sin `discard`. Además, la prenda que
        queda entera detrás de lo que tapa la bandeja no se dibuja (`_prenda_piezas`, en `_apply_camera`: con
        el vestido "color", de cerca, sus triángulos se procesaban igual y daba 33 ms).
        Medido con la 0.12.1 (zoom normal y de cerca, solapa Maquillaje): sin ropa 20,1 a 20,7 y 26,4 a 26,7;
        LUCY_TEEN 19,9 a 20,0 y 26,0 a 26,2; galaxia 20,7 a 21,6 y 27,3 a 27,5; color 19,3 a 20,0 y 25,9 a
        27,9. En la solapa Ropa (cuerpo entero), 16,7 a 17,8 con cualquiera. Al ponerse un conjunto, un cuadro
        largo: 243 a 317 ms el primero de la sesión, de 0 a 153 ms los siguientes. Entrada desde el menú con el
        corazón: 0,5 s cerrado, el cuadro más largo 151 ms, 34 ms al abrirse. Memoria de video: 614 MB en el
        Maquillaje sin ropa; al tercer o cuarto conjunto sube de un salto a 880 MB (un bloque de 256 MB que
        pide el motor) y no baja al volver a la ropa de siempre (total del juego: de 870 MB a 1,2 GB).
        **Regla: en un shader que cubre mucha pantalla, nada de `discard`; lo que no se tiene que ver se saca de
        la malla.** El shader del cuerpo de la Carrera (`tiny_carrera.gdshader`) sigue con su `discard`: ahí
        Tiny es chica y va a 16,7 ms; si hiciera falta margen, es lo primero para cambiar.
      Lo que costó una vuelta cada cosa: la máscara agujereaba el pelo que cae sobre los hombros; sacando el
      revés de la tela "por la piel más cercana", junto a una mano o debajo del pelo se iba el derecho (manchas
      oscuras dentadas); al importar un .glb con color en los vértices, Blender mete un nodo entre la imagen y el
      color base (`base_image` no la encuentra: la textura se carga del archivo); el piloto de la ropa miraba el
      parámetro de la ropa proyectada (ahora cuenta las piezas puestas).
      Probado en la PC (20:9, 9:16 y el renderer de respaldo): cada conjunto de frente, girado y de espaldas,
      con lupa en el cuello, el escote y las manos; `--autoplay=5` (se pone los cinco y vuelve a la ropa de
      siempre); toques de verdad con ropa puesta (labios a 0,24 px; media pasada = 68 %; giro de 114° en 1 s y
      15° por toque); maquillaje automático con ropa; la entrada con el corazón.
      Queda: la trabadita al ponerse un conjunto (0,25 a 0,3 s la primera vez); la memoria de video (arriba); de
      cerca, en el celular, debajo de los vestidos se nota en el pecho el contorno de la remera vieja; las
      manos apoyan sobre la pollera y quedan en parte tapadas (el cuerpo no puede abrir los brazos); el borde
      del escote de la remera de ADVENTURE, de muy cerca, queda algo dentado; de la remera vieja, debajo del
      vestido sin breteles, se adivina apenas el contorno; los stickers pegados en el cuerpo quedan debajo de la
      ropa; las tarjetas muestran a Tiny entera, chica.
- [ ] **Carrera (23/11/2026, en curso): primera versión jugable; en el celular va a 60 cuadros por segundo
      (24/11).** Pedido de Ezequiel:
      "Empecemos el juego de Tiny corriendo. Quiero que sea el típico juego donde el personaje está de espaldas a la
      cámara y tiene que correr hacia adelante tipo por vías de tren o algo así y tiene que ir esquivando obstáculos
      cambiando de carril rápido y juntando moneditas". Va en la build 0.10.0 (abajo). Entra desde la miniatura de la
      bandera del menú, con el corazón (`Game.heart_to`, que mientras tanto carga a Tiny: `Game.HEAVY["carrera"]`).
      **Decisiones que tomé sin preguntar (se pueden cambiar):**
      - El lugar es propio de Tiny y no las vías de tren del juego conocido del género (no se copia un juego que ya
        existe): un paseo rosa de tres carriles por un parque de juguete (cordón a rayas turquesa y blanco, pasto
        menta, árboles de colores, pinos, casitas, globos, guirnaldas de banderines, lomas al fondo, cielo lila a
        rosa con nubes).
      - Sin reloj. Al principio tampoco había castigos (siempre llegaba y las estrellas salían de las moneditas);
        desde la 0.10.2 hay tres vidas y puntaje: ver "Vidas, puntaje y moneditas", abajo. Cada choque: el
        obstáculo sale volando, ella se aclara un instante, corre más despacio un momento y sigue.
      - La carrera tiene llegada (un arco de globos y una franja a cuadros), no es infinita: 240, 300, 360 y 430 m
        (unos 40 a 48 s) en Fácil, Medio, Difícil y Experta, a 6, 7, 8 y 9 m/s (hacia el final, 12 % más).
      - Controles: deslizar el dedo a un costado cambia de carril y hacia arriba salta (sin levantar el dedo se
        puede seguir deslizando); un toque también sirve (tercio izquierdo, tercio derecho o el medio para saltar);
        en la PC, flechas o A, D, W y espacio. Al largar se ven tres flechitas que se van al usarlas dos veces.
      - Obstáculos: regalos y torres de cubos (altos: hay que cambiar de carril) y vallas a rayas (bajas: se
        saltan). Las moneditas (de oro con un corazón) al principio marcaban el camino (en diagonal al carril libre
        antes de cada fila); desde la 0.10.2 van casi al azar (abajo).
      **Cómo está hecho** (`scripts/carrera/`, escena `scenes/carrera/carrera.tscn`):
      - `carrera.gd`: la pantalla (cielo dibujado detrás de una vista 3D transparente, cámara, controles, contador
        de moneditas, barrita de avance, cartel de niveles y cartel del final, piloto automático de prueba).
        Estados: ELEGIR, LARGADA, CORRIENDO, LLEGANDO, FIN. La cámara lleva `keep_aspect = KEEP_WIDTH` con 38°: el
        ancho que se ve es siempre el mismo (3,3 m a la altura de Tiny) en cualquier pantalla; en 20:9 Tiny ocupa
        un 22 % del alto. En el festejo se acerca y Tiny queda arriba del cartel.
      - `carrera_mundo.gd` (`CarreraMundo`): Tiny no avanza, se mueve el mundo (cada cosa está a "s" metros de la
        largada, en z = -s, y el nodo entero se corre). Piso en 13 tramos de 8 m que se reciclan; decorado al azar
        por delante (hasta 92 m) que se saca al quedar 10 m atrás; el recorrido entero se genera al empezar
        (`_generar`: filas "uno", "dos", "valla", "valla3" y "mixto" según el nivel; el carril "guía" pasa a lo sumo
        al de al lado entre fila y fila, así siempre hay camino) y dice qué choca Tiny (`chocar`) y qué junta
        (`juntar`). Con la misma semilla sale la misma carrera (en modo captura es fija).
      - `formas.gd` (`Formas`): las mallas se arman en el juego con formas simples pegadas (cajas redondeadas,
        esferas, cilindros, siluetas con espesor: corazón, estrella, banderín), con el color en los vértices: todo
        el mundo usa un solo material y no hay texturas ni archivos de modelos.
      - `mundo.gdshader` + `mundo.gdshaderinc`: sin las luces del motor (una luz de juguete por la normal, sombras
        violáceas), niebla hacia el color del horizonte y **el camino que dobla sin doblar**: cada punto se corre
        según lo lejos que está (se hunde y se va de costado, `curva`), así lo lejano aparece detrás de la loma.
        `sombra.gdshader`: sombras redondas en el piso (no hay sombras de verdad).
      - `carrera_tiny.gd` (`CarreraTiny`): el modelo con esqueleto (`assets/models/tiny_carrera/`, que arma
        `build_assets.py --carrera`). Desde la 0.10.1 es la Tiny con las zapatillas de correr puestas
        (`art_source/ropa3d/carrera/tiny_carrera_corre.glb`: 362 mil triángulos, 80 mil de ellos las zapatillas,
        107 huesos, 20 MB; ver "Zapatillas", abajo); si ese archivo falta va `tiny_meshy4_corre.glb`, descalza
        (287 mil, 16 MB). Importado sin niveles de detalle, sin mallas de sombra y sin tangentes.
        `tiny_carrera.json` dice cuánto la levanta la suela ("alza": el modelo va 2 cm más arriba). Animaciones: "espera" antes de
        largar, "correr" (su velocidad sigue a la de la carrera: 4,9 m/s = 1), "valla" para saltar (se funde desde
        cualquier cuadro en 0,07 s, sin esperar el cuadro de pique, y además el cuerpo entero sube 28 cm: sola sube
        poco para un juego) y "festejo" de frente a la cámara. Shaders `tiny_carrera*.gdshader`: las rampas de la
        ficha de `tiny_brillo.gdshaderinc` con la luz sacada de la forma (acá no hay vista de frente).
      - Sonidos nuevos (gratis, `tools/make_audio.py moneda salto choque`: con nombres escribe solo esos, los demás
        tienen azar y no se tocan). Voz: se usan las frases que ya había (los niveles, "¡Bien!", "¿Jugamos otra
        vez?"); frases propias de la Carrera costarían créditos del generador de medios (sin pedir).
      **Probado en la PC** (scratchpad `carrera/c.sh <nombre> <espera> [opciones]`, `hoja.py` y `gif.py`): el piloto
      automático terminó Fácil con 107 de 107 moneditas y Experta con 183 de 183, sin chocar (los recorridos tienen
      camino); salto sobre una valla y sobre tres, choque contra un regalo, llegada con festejo y estrellas, cartel
      de niveles, entrada desde el menú con el corazón (pantalla lista en 92 ms), 20:9 y 9:16, el renderer de
      respaldo y los gestos con eventos de verdad (`--autoplay=3`: deslizar a la derecha, dos veces a la izquierda y
      hacia arriba, toque al costado y en el medio: todos bien). GIF: `docs/carrera_v1.gif`. Con Tiny a tamaño de celular (`--vista3d=1220`) se ve bien de espaldas.
      Lo que costó una vuelta: al sumar scripts con `class_name` fuera del editor hay que correr `--import` (si no,
      "Identifier not declared"); en un shader, una función común no puede escribir un `varying` (lo anota
      `vertex()`); la señal `listo` se emite unos cuadros después (el corazón se engancha cuando la pantalla ya
      entró: emitida enseguida, esperaba 10 s).
      **Probado en el celular (24/11/2026, build 0.10.0;** Ezequiel: "Ya está enchufado"; scratchpad
      `carrera/cel_carrera.sh`; sin errores en el registro). Lámina: `docs/carrera_celular_0100.jpg`.
      - Fluidez (ms por cuadro; la pantalla va a 60 por segundo): Fácil jugado con toques de verdad, dos carreras
        enteras, 16,7 a 17,3 y ningún cuadro largo; Experta con el piloto automático, 16,7 casi toda la carrera y
        17,2 a 19,2 en el tramo final (el más rápido; mientras tanto se le sacaron tres capturas), 192 de 192
        moneditas sin chocar. El modelo completo (287 mil triángulos con esqueleto) alcanza: no hace falta
        achicarlo.
      - Entrada desde la miniatura de la bandera: la primera vez después de instalar, unos 3,5 s con el corazón
        (dos cuadros largos, de 761 y 399 ms, con el telón cerrado); la segunda, 1,1 s. El Atrás de Android vuelve
        al menú.
      - Gestos de verdad (`adb shell input swipe` y `tap`): deslizar a la derecha, dos veces a la izquierda y un
        toque en el tercio derecho cambian de carril (se ve en las capturas); deslizar hacia arriba y el toque en
        el medio saltan (se ve en los cuadros que guarda el juego mismo). Del cartel del final: repetir, el nivel
        que sigue y la casita, bien.
      - Se ve igual que en la PC.
      Sin probar ahí: el sonido (los tres efectos nuevos todavía no los escuchó nadie).
      Cambiado después (va en la 0.10.1): en el último nivel el cartel del final ya no muestra "el nivel que
      sigue" (repetía Experta). A la vista: en el cartel de niveles asoma un pie por debajo de la tarjeta.
      **Vidas, puntaje y moneditas (24/11/2026, build 0.10.2).** Pedido de Ezequiel después de jugar la 0.10.1
      ("Buenísimo quedó"): "habría que mejorar el sistema de puntaje y vidas. Se puede chocar contra objetos 3
      veces nomás y se puede encontrar vidas 1 vez por nivel. Hay demasiadas moneditas y casi que indicando el
      camino correcto, lo ideal es que estén casi aleatorias. En las dificultades más altas, que haya monedas en
      posiciones tramposas o difíciles, que si las agarrás haya mucha chance de que choques o que choques sí o sí".
      - **Vidas:** tres corazones arriba al medio (`Vidas` en `carrera.gd`). Cada choque gasta uno; con el tercero
        la carrera termina ahí (estado `SIN_VIDAS`): Tiny frena, se da vuelta hacia la cámara y se queda en
        "espera" (`CarreraTiny.descansar`), y el cartel sale con las estrellas vacías, repetir y la casita.
        En el camino hay un corazón grande por carrera (`CarreraMundo._vida`, entre el 35 y el 70 % del recorrido,
        en un lugar despejado): devuelve una vida o, si ya estaban las tres, da 50 puntos.
      - **Puntaje** (lo armé yo, se puede cambiar): 10 por monedita y, al llegar, 200 más 100 por cada vida que
        quedó. Estrellas: sin llegar, ninguna; una por llegar; la segunda con el 55 % del puntaje "ideal" (todas
        las moneditas que no son trampa, sin chocar) y la tercera con el 80 %. Una carrera limpia con un tercio de
        las moneditas da dos. El mejor puntaje y las estrellas de cada nivel quedan en `user://carrera.cfg` (las
        pruebas con piloto o en modo captura no lo escriben): en el cartel del final, la coronita con el récord
        (salta si se supera); en el cartel de niveles, las estrellas ganadas arriba de cada botón.
      - **Moneditas** (`CarreraMundo._sembrar`; los números de cada nivel, en `LEVELS`, "monedas"): menos de la
        mitad que antes (37, 55, 73 y 90 en las carreras de prueba; eran 107 a 183) y sin marcar el camino:
        grupitos de 1 a 4 en cualquier carril (a veces en diagonal), siempre donde se pueden juntar sin apuro, y
        un arco de tres sobre parte de las vallas. Por cada obstáculo alto, según el nivel: **difíciles** (una
        fila que termina al filo del obstáculo: hay que salir del carril apenas se agarra la última; o un par
        apenas se lo pasa; 10, 16 y 20 % en Medio, Difícil y Experta) y **tramposas** (una flotando arriba de un
        regalo: para agarrarla hay que saltar contra él, se choca sí o sí; o pegada adelante del obstáculo: quedan
        9 centésimas para salir; 7 y 12 % en Difícil y Experta). En Fácil no hay ninguna de las dos.
      - Sonido nuevo, gratis: `vida` (`make_audio.py vida`). Sin vidas suena `miss`, que ya estaba.
      Lo que costó una vuelta: sorteando carril y lugar de nuevo en cada intento, los grupos caían casi siempre
      en el carril libre de la fila siguiente (otra vez marcaban el camino: el piloto prudente juntaba el 53 %
      sin buscarlas); ahora el carril se sortea una vez y se le busca lugar (junta un tercio). Qué obstáculo es
      cada uno se decide al armar el recorrido y no al ponerlo (las tramposas necesitan saber si es un regalo).
      Probado en la PC: el piloto prudente llega sin chocar en los cuatro niveles (27 a 30 moneditas, dos
      estrellas); sin tocar nada se queda sin vidas a los 75 m; el codicioso (`--autoplay=4`) pierde las tres
      vidas en Experta y en Fácil junta 30 de 37, choca una vez y recupera la vida con el corazón; los dos
      carteles en 20:9 y 9:16; las estrellas guardadas en el cartel de niveles.
      Sin probar: que las difíciles se puedan juntar con el dedo (sale de las cuentas, no de una prueba).
      **Skins (24/11/2026, build 0.11.0).** Pedido de Ezequiel: "Lo otro es los SKINS para la tiny corredora,
      diferentes ropas, looks, recolores de las ropas, etc"; a mi pregunta de por dónde arrancar: "Conjuntos
      nuevos". Hay cuatro, que se eligen en el cartel de niveles (una tarjeta por conjunto con Tiny vestida así;
      el elegido queda guardado en `user://carrera.cfg`): **deportiva** (como vino, con las zapatillas),
      **galaxia** (el vestido y las botas que ya estaban), **color** (nuevo: el vestido tornasolado del look
      FASHION_COLOR, con las botas del galaxia aclaradas) y **bailarina** (la malla con tutú que ya estaba).
      - **Cómo está hecho:** un solo cuerpo y un solo pelo (`tiny_carrera.glb` vuelve a ser `tiny_meshy4_corre.glb`
        entero, con sus pies). Cada conjunto es una escena aparte (`assets/models/tiny_carrera/skins/<id>.glb`, 5
        a 9 MB: las prendas y el calzado, el esqueleto de Tiny más los huesos de la falda, y las animaciones que
        usa la Carrera con la física ya horneada). Al ponérselo (`CarreraTiny.vestir`), el cuerpo y el pelo pasan
        a colgar del esqueleto del conjunto (se atan por el nombre de cada hueso: el .glb se importa con
        `skins/use_named_skins`) y manda su reproductor de animaciones: la falda se mueve con su física y los
        brazos se abren lo que el tutú necesita. La textura del cuerpo cambia con el conjunto (`cuerpo_<nombre>.jpg`:
        debajo de un vestido el top pasa a piel) y lo que queda dentro del calzado no se dibuja (`<id>_mascara.png`,
        en el UV del cuerpo: `mascara` en `tiny_carrera.gdshader`; reemplaza a cortar y afinar la malla, que solo
        servía con un cuerpo por conjunto). Shaders: `tiny_carrera_prenda` (ropa, de dos lados) y
        `tiny_carrera_calzado`. `skins.json` (lo escribe `build_assets.py --carrera`, lista `CARRERA_SKINS`) dice
        el orden, la textura, si hay máscara y el alza de cada uno. Las miniaturas las saca el juego mismo
        (`--mini`), así se ven como en la carrera.
      - **En Blender:** `ropa_conjunto.py` con `ROPA_SKIN=1` exporta solo lo que se pone, con su esqueleto y las
        animaciones de `ROPA_ACCIONES` → `art_source/ropa3d/<id>/skin_<id>.glb`, `_mascara.png` y `.json`
        (scratchpad `skins/skin.sh <id>`: de 1 a 4 minutos).
      - **El vestido nuevo ("color"):** `meshy_ropa.py color vestir|prenda|modelo|remalla`. Lo que costó una
        vuelta cada cosa: (1) con el texto de siempre para la prenda sola, que habla de sisas, Meshy lo dibujó con
        breteles: los strapless llevan su propio texto; (2) el modelo vino con 4,7 millones de caras (el tul) y,
        alivianado en Blender, quedó arrugado como papel de aluminio: se le pide a Meshy la malla rehecha (paso
        `remalla`, 5 créditos, 70 mil triángulos, con la textura vuelta a hornear) y `ropa_ajuste.py` usa
        `remallada.glb` si está; (3) el borde del escote cae justo en la axila de Tiny y el volado asomaba como
        una aleta entre el brazo y el pecho: se baja a los costados (`"axila"` en `LOOKS` de `ropa_ajuste.py`).
      - **ADVENTURE (el quinto, build 0.11.1; Ezequiel: "Sí, ADVENTURE"):** remera amarilla de mangas largas,
        chaleco menta abierto, riñonera lila cruzada y jogger cargo lila, todo en una sola pieza, con las
        zapatillas (que son de ese look). Es el primero **con mangas y piernas**, y el camino sirve para los demás:
        (1) `ROPA_POSE=A` + `ropa_vistas.py` saca la Tiny de referencia en pose A (`ropa_cuerpo.pose_a`: brazos a
        42° y piernas a 7°; `tiny_frente_A.png`, `cuerpo_A.json`); (2) `meshy_ropa.py adventure vestir|prenda|
        modelo` con `"base": "tiny_frente_A.png"`: Meshy dibuja y modela la ropa con las mangas separadas del
        cuerpo (salió igual al dibujo a la primera; 462 mil caras, se aliviana bien en Blender a 90 mil: sin
        `remalla`); (3) `ropa_caja.py adventure` (ahora acepta varios tonos, `"desde"` y `"pose"`); (4)
        `ropa_ajuste.py` con `"pose": "A"` y `"suelta"`: pone el esqueleto en la misma pose, ubica la prenda sobre
        el cuerpo posado (su ancho dio 1,003 del medido en la imagen), NO la pega (es ropa holgada), saca hacia
        afuera lo que se mete en el cuerpo, le da los pesos de la piel más cercana contando brazos y piernas y la
        vuelve al reposo con esos pesos (`ropa_cuerpo.to_rest`); (5) en la skin, `"cubre"`: el cuerpo que tiene
        tela encima no se dibuja (`body_mask` con `cover`: un rayo desde cada punto de la piel hacia afuera que
        toca la prenda a menos de 6 cm), así un codo o una rodilla no atraviesan la tela. Lo que costó una vuelta:
        Meshy cerró cada botamanga con un taquito (como el pie de un maniquí): se recorta el 5 % de abajo
        (`"recorta_abajo"`). Los anteojos y la cola de caballo del dibujo no van (son del pelo).
      - **Mangas, pantalón y manos de ADVENTURE (build 0.11.2)**, pedido de Ezequiel mirando las capturas de la
        0.11.1: "Veo en las capturas que el brazo se sale de adentro de las mangas". Tenía razón, y mirándola
        girada aparecieron dos cosas más. Todo gratis, en la cadena (lámina
        `docs/carrera_skin_adventure_mangas.jpg`):
        - **Las mangas:** Meshy modela la ropa a partir de una imagen de frente: el ancho y el alto salen bien,
          la profundidad la inventa. Las mangas quedaron 5 cm delante de los brazos y las piernas del pantalón
          6 cm delante de las de Tiny (medio brazo afuera del tubo). `ropa_ajuste.align_limbs`: a lo largo de
          cada brazo y cada pierna, por tramos, compara el centro de la tela que lo rodea con el centro de su
          piel y corre la tela esa diferencia; hacia el hombro o la cadera el corrimiento se va a cero.
        - **Una tela colgando entre las piernas** (del tiro a la rodilla, al separar las piernas): el pantalón
          es holgado, la cara de adentro de cada pierna cruza la línea del medio y, por cercanía, tomaba los
          pesos de la OTRA pierna de Tiny (un parche de 96 vértices en el muslo izquierdo). Repartir por
          posición (cada lado del medio, sin la pierna del otro lado) no alcanzó, por lo mismo.
          `ropa_ajuste.leg_tubes`: busca el tiro (la altura más alta por debajo de la cual la malla queda
          partida en dos tubos que llegan debajo de la rodilla: 0,725 m) y cada tubo toma los pesos solo de la
          pierna de su lado; hasta 10 cm arriba del tiro cada vértice es de la pierna que tiene más cerca
          caminando por la malla, y junto a la línea donde se encuentran las dos los pesos se emparejan (el
          tiro queda repartido entre las dos piernas, como en un pantalón de verdad). `align_limbs` usa los
          mismos tubos. Control que imprime el paso: vértices de cada pierna que siguen más de 0,3 a la otra
          (quedaron 2 y 0).
        - **Las palmas con agujeritos:** la máscara `"cubre"` se calcula en reposo, con las manos colgando
          pegadas al pantalón, y escondía la piel de la palma (que mira al muslo, a menos de 6 cm de la
          tela). En `body_mask`, las manos, el cuello y la cabeza no se esconden nunca.
        Lo que costó una vuelta: creí que la tela entre las piernas era de la forma (las dos piernas modeladas
        unidas). Cortando la malla soldada por alturas se vio que son dos tubos desde 10 cm debajo de la
        cadera, y contando por tubo los vértices que siguen a la otra pierna apareció el parche (scratchpad
        `skins/diag_piernas2.py` y `diag_piernas3.py`; al importar un .glb con esqueleto hay que tomar la malla
        más grande: la primera es la esferita auxiliar). Para mirar un conjunto de todos lados en el juego:
        `--gira=<grados>` con `--mini` (scratchpad `skins/g3/`, cada 60°). **Un conjunto nuevo se mira así,
        girado y con las manos y las bocas de la prenda de cerca, antes de mostrarlo.** Probado en la PC:
        girada cada 60°, corriendo, saltando, festejando (a tamaño de celular) y el selector (`--autoplay=5`).
      - **LUCY_TEEN (el sexto, build 0.11.3; Ezequiel: "Seguí con LUCY_TEEN"):** buzo tejido a rayas pastel de
        mangas globo, metido en una pollera lila acampanada (una sola pieza de Meshy, `lucy`), y zapatillas bajas
        lilas (`zapatillas_lila`, el mismo calce que las de correr). Es el primero con **mangas anchas y pollera
        con física a la vez**. Lámina `docs/carrera_skin_lucy.jpg`. Lo que hubo que aprender:
        - **Las prendas holgadas con mangas se piden en pose T, no en pose A.** El primer modelo (pose A, como el
          ADVENTURE; sus archivos quedaron en `art_source/ropa3d/lucy/pose_A/` y sus pedidos en `tareas.json`
          con el prefijo `A_`) vino con cada manga unida al torso hasta casi la cintura, como un ala de
          murciélago: quieta y corriendo se veía bien, pero con los brazos arriba (el festejo) la tela se abría
          en dos abanicos. Ningún reparto de pesos lo arregla (se probaron: pesos emparejados alrededor del
          hombro, el hueso de media rotación `HalfArm`, que además sacaba una aleta del costado, y el revés
          siguiendo al derecho). `ROPA_POSE=T` + `ropa_vistas.py` saca la Tiny de referencia con los brazos a
          80° (`tiny_frente_T.png`, cuadrada, `cuerpo_T.json`); en `meshy_ropa.py`, `"base"`,
          `"formato_vestir": "1:1"` y el texto que pide cada manga como un tubo separado del cuerpo. En
          `ropa_caja.py`, con pose T la cabeza se mide en el 10 % de arriba de la figura (con el 20 % entraban
          los brazos) y un tono puede llevar un brillo mínimo (la raya amarilla tiene el tono del pelo).
        - **Los brazos se posan como vienen las mangas** (`"mangas": "medir"`, `sleeve_angle`): Meshy no
          respeta del todo la pose del dibujo. Se mide el eje de cada manga (cuánto abre y cuánto va hacia
          adelante) y `pose_a(arm, arms, fwd)` pone los brazos igual; después todo vuelve al reposo con los
          pesos. Llevar las mangas hasta los brazos (`align_limbs` solo) las corría 8 cm y rasgaba la axila.
          `set_shoulders` corre en profundidad todo el hombro de la prenda junto con la manga (los hombros del
          buzo venían 1 a 3 cm más adelante que los de Tiny) y `align_limbs` lleva `smooth`.
        - **La pollera** (`"falda": True` en `ropa_ajuste.py`): `skirt_waist` busca la cintura (lo más angosto
          de lo que no es manga), `drape` apoya la pollera sobre el cuerpo (la espalda venía chata, 4 cm adentro
          de la cola: por sectores alrededor de su eje, la tela cuelga de lo más salido que tiene arriba y sale
          entera, con sus pliegues) y de la cintura para abajo cuelga de la cadera (`hang`). En
          `ropa_conjunto.py`: `"sin_mangas"` (las cadenas y los pesos de la falda se arman solo con lo que no
          sigue a los brazos: las mangas cuelgan a la altura de la pollera), `"cubre_desde_cintura"` (el
          cuerpo no se dibuja debajo del buzo, pero sí debajo de la pollera: se ve cuando vuela; lleva la
          textura `galaxia`, con el short lila) y `"brazos"` (se abren unos grados para no meter las manos en
          la pollera, como con el tutú).
        - **Adentro o afuera del cuerpo, con rayos** (`nearest_sure`): `ropa_cuerpo.nearest` decide el signo
          por la normal de la cara más cercana, y junto a un pliegue de la piel (la axila y el costado del pecho
          con el brazo levantado) se equivoca: tela que estaba 3 cm AFUERA figuraba adentro, con la dirección de
          salida al revés, y al despegarla se la empujaba contra el cuerpo (650 vértices corridos hasta 8 cm: un
          agujero en el buzo y la axila rota). Ahora, a lo que figura adentro se le tiran 8 rayos horizontales:
          si alguno no toca el cuerpo, está afuera. **Costó cinco vueltas** buscándolo en los pesos, en las capas
          y en la forma: lo destrabó imprimir DÓNDE estaban los vértices que más se movían (todos del mismo
          lado, y casi ninguno adentro del cuerpo antes de empezar).
        - **Despegar la tela de a paquetes** (`push_stack`, con `"capas"`: el revés a 2 mm de la piel y el
          derecho a 8): manda el derecho, que es lo que se ve; lo que tiene que salir un vértice lo salen los
          que tiene cerca en el espacio y, por la malla, bajando de a poco (una loma, no un bultito donde empuja
          el busto); la dirección se empareja entre vecinos (sobre las hendiduras del cuerpo la tela se partía);
          el revés se mueve igual que el derecho de al lado; tope de 3 cm por pasada y no se acepta un
          movimiento que meta el vértice en el cuerpo (en la axila la tela queda encajada entre el brazo y el
          torso). `unfold` (deshacer dobleces emparejando el corrimiento) dejaba más de los que sacaba: no se
          usa. El paso imprime cuántos triángulos quedaron dados vuelta (de 990 a 134).
        - Meshy: con "la pollera es una campana abierta" la dibujó larga hasta la rodilla (el texto ahora dice
          que es corta y con el ruedo parejo); y un pedido de modelo se cortó por tiempo de espera al crearlo
          y **Meshy lo hizo y lo cobró igual**: `meshy_ropa.py` ahora, si se corta, busca en la lista de pedidos
          uno recién creado antes de dar el error.
        Control nuevo: `ROPA_BRAZOS_ARRIBA=1` en `ropa_ajuste.py` renderiza la prenda con los brazos arriba y a
        media altura (`vista_arriba_*.png`, `vista_medio_*.png`). **Toda prenda con mangas se mira así y en el
        festejo antes de darla por buena.** Probado en la PC: girada cada 60°, corriendo, saltando, ocho cuadros
        del festejo, a tamaño de celular, y el selector con seis conjuntos (`--autoplay=5`). Queda: una arruguita
        en la sisa derecha; unas marcas claras en el talón de las zapatillas lilas (de alivianar la malla).
      - **Relieve y sombra propia (25/11/2026, build 0.12.2;** Ezequiel: "Sí, a la Carrera"). La ropa de la
        Carrera llevaba solo el color con una luz pareja (la tela en sombra, apenas 22 % más oscura) y se veía
        chata. Ahora, como en el Maquillaje: (1) el mapa de relieve de Meshy en las prendas (el calzado, que se ve
        chico, va solo con el color); (2) la sombra propia horneada en el color de los vértices de prendas y
        calzado (`ropa_conjunto.shade_skin`, que llama a `bake_shade` con Tiny en pose A: en reposo los brazos
        cuelgan pegados al cuerpo y la sombra del brazo quedaría pintada en el costado del buzo aunque el brazo se
        mueva); (3) en `tiny_carrera_prenda.gdshader`, una rampa de sombra más honda (`ROPA_SOMBRA`) y más
        angosta. El calzado (`tiny_carrera_calzado.gdshader`) suma solo la sombra propia. La exportación
        conserva el enlace del relieve y lleva `export_vertex_color="ACTIVE"`; las skins se importan con
        tangentes (`light_glb_import(..., tangents=True)`: las pide el mapa de relieve; el cuerpo sigue sin).
        Para comparar: `--sin=relieve` y `--sin=sombra`. Las miniaturas del selector y las tarjetas del
        Maquillaje se rehicieron. Lámina antes y ahora: `docs/carrera_ropa_relieve.jpg`.
        Lo que costó una vuelta: con la sombra propia las motitas del vestido tornasolado y de la malla de la
        bailarina salían más oscuras. Son la capa de adentro de la tela (Meshy da una cáscara cerrada, con
        derecho y revés) que atraviesa la de afuera en algún punto: se ve del revés, y su sombra propia es casi
        negra porque mira al cuerpo. En el shader, lo que se ve del revés no usa la sombra propia y va casi
        sin oscurecer (antes, por 0,8): quedan del color de alrededor. En las prendas de muchas capas (el tul)
        la sombra "típica" que informa el paso da 0,05 a 0,09: es que más de la mitad de los vértices son
        capas de adentro, no un error. `build_assets.fresh_glb`: si un .glb de ropa cambió, borra las texturas
        que Godot había sacado del anterior (al sumar el relieve, la del calzado cambió de nombre y la vieja
        quedaba al lado y se iba al APK); después: importar, `build_assets.py --carrera`, importar.
        Probado en la PC: los seis de frente y de espaldas, corriendo y festejando a tamaño de celular, el
        selector con toques de verdad, Experta entera con el piloto (vestido color: llegó sin chocar), el
        renderer de respaldo y 9:16. **En el celular (25/11, contra la 0.12.1 en el mismo momento):** la
        carrera, igual (Experta con el piloto, LUCY_TEEN y color: 16,7 a 17,2 ms por cuadro las dos builds; en
        el festejo, 17 a 19). Lo que empeoró fue el cambio de conjunto en el selector: de 215 a 323 ms por
        cambio pasó a 282 a 445 (una textura más para cargar). **Arreglado: el conjunto se carga en otro
        hilo** (`CarreraTiny.pedir`: pide la escena, la textura del cuerpo y la máscara, y `avanzar()` se lo
        pone cuando terminan; `start_level` llama a `terminar_pedido()` por si se toca un nivel antes). Con
        eso, ningún cuadro de más de 80 ms al cambiar de conjunto (dos pasadas por los seis). Queda: la sombra
        de la ropa sobre el cuerpo (el ruedo sobre las piernas, la manga sobre el brazo,
        el cuello) no está en ninguno de los dos juegos: se podría hornear por conjunto en una textura en el
        UV del cuerpo (en la Carrera, en otro canal de la máscara).
      - **La sombra de la ropa sobre el cuerpo (25/11/2026, build 0.12.3;** Ezequiel: "Sí, hacela"), en los dos
        juegos: el ruedo de la pollera sobre los muslos, la manga sobre la mano, el cuello del chaleco, el
        calzado sobre el tobillo. La calcula `ropa_conjunto.cloth_shadow` por vértice del cuerpo: 24 rayos
        alrededor de la normal, corridos hacia arriba (la luz viene de arriba); cuenta los que tocan una prenda a
        menos de 12 cm, más cuanto más cerca (solo la ropa: la sombra del cuerpo sobre sí mismo ya la trae cada
        juego). Va en el **canal verde de la máscara** del conjunto (rojo: lo que no se dibuja), en el UV del
        cuerpo (`body_mask(..., shade=)`); por eso ahora todas las skins llevan máscara.
        Carrera: `body_shade` la calcula con Tiny en pose A (en reposo las manos cuelgan pegadas a la pollera y
        quedarían oscuras aunque el brazo se mueva) y `tiny_carrera.gdshader` la saca de la misma lectura de la
        máscara que ya hacía (`sombra_ropa`; con `--sin=sombra`, nada). Maquillaje: `_recortar` la lee una vez
        por vértice (en el hilo que arma la malla recortada) y va en UV2 de esa malla; `tiny_meshy.gdshader` la
        pasa como `varying` (`sombra_ropa_fuerza`): dibujar no cuesta una lectura de textura más.
        Lo que costó una vuelta cada cosa: (1) con el borde de la sombra neto, por vértice quedaba dibujada en
        dientes con la forma de los triángulos del muslo: se desenfoca en el espacio (los 64 puntos más
        cercanos, 1,6 cm; emparejar entre vecinos de la malla no alcanzaba, y con todos los que hay a 3 sigma el
        modelo con esqueleto, afinado en hombros y axilas, tardaba diez minutos por conjunto); (2) en el atlas de
        Meshy las islas se tocan sin margen y un vértice del borde leía la sombra de la isla de al lado
        (rayitas): en el juego se lee un poco adentro de cada triángulo del vértice y se promedia; (3) creí que
        la sombra oscurecía todo el pecho del vestido sin breteles: era el parche de piel donde estaba la remera
        (venía de la 0.12.0, con `sin_tela_luz` 0,84): con 1,08 queda a nivel de la piel de al lado.
        Para rehacer solo las máscaras de las skins, sin la física ni exportar: `ROPA_SOLO_MASCARA=1` (45 s por
        conjunto). Lámina: `docs/ropa_sombra_cuerpo.jpg`. Probado en la PC: los cinco conjuntos del Maquillaje
        (con lupa en muslos, pecho y cuello; se pone cada uno y vuelve; toques de verdad: labios a 0,24 px, giro
        de 114° en 1 s), los seis de la Carrera (selector con toques, Experta entera con el piloto) y el
        renderer de respaldo en los dos. **Sin medir en el celular** (desenchufado al terminar).
        Queda: es una sombra fija (en la Carrera no sigue a la pollera cuando vuela) y suave; el short de
        siempre tiene el ruedo en picos blancos que asoman debajo de una pollera corta (textura de Meshy).
      - **El selector** con más de tres conjuntos es una fila que se desliza de costado (tarjetas de 204 px; la que
        asoma cortada avisa que hay más); deslizar no cuenta como tocar una tarjeta.
      Probado en la PC: los cuatro corriendo, saltando, festejando y sin vidas; cambiar de conjunto tocando las
      tarjetas (`--autoplay=5`: de uno a otro y de vuelta, sin errores); Experta entera con el vestido nuevo. Compilada sin errores (141,9 MB; CPU al compilar: 26 %), sin instalar: el celular no estaba enchufado. Falta medir ahí la fluidez con cada conjunto (el más pesado es el vestido nuevo: unos 415 mil triángulos entre todo) y cuánto tarda el cambio de conjunto al tocar una tarjeta.
      Queda: con el vestido strapless, de cerca, se adivina en los hombros la marca de los breteles del top (la
      textura repintada es apenas más rosada; el cuerpo conserva además su relieve de 1 mm); unas motitas oscuras
      en la falda tornasolada (de la malla rehecha); el APK creció unos 23 MB.
      **Lo que sigue en skins:** (a) los otros looks con mangas largas (ROCK, CASUAL, CASUAL_B, LIFESTYLE,
      DOCTORA_B, COCINERA), por el camino de LUCY_TEEN (en pose T; unos 53 créditos cada uno más el calzado si
      es nuevo, 44); con los cinco de ADVENTURE probados en la PC, falta ver ese conjunto en el
      celular y deslizar la fila del selector con el dedo; (b) calzado con taco a la vista (sandalias y stilettos de FASHION, FASHION_B
      y CASUAL_C): el pie se ve y habría que posarlo en punta; por ahora solo botas y zapatillas, que lo
      esconden; (c) recolores (el shader ya recibe el color de la textura: un tinte por conjunto es barato).
      **Zapatillas (24/11/2026).** El modelo de Tiny viene descalzo y en el celular se notaba. Ofrecí pintarle
      zapatillas ("Sí, pintalas") y empecé por ahí: darle al pie forma de zapatilla y pintarla encima. A mitad de
      camino Ezequiel avisó: **"Mirá que las zapas las quiero perfectas en 3D, no pintadas solamente"**. Ese
      intento se borró (no queda nada en el proyecto) y se hicieron modeladas, como las botas del vestido galaxia:
      - Cuáles: las de correr del look ADVENTURE de Diseño (lila y gris con franjas turquesa, rosa en el talón,
        amarillo en el tirador y la lengüeta, cordones turquesa, entresuela blanca y suela lila con tacos). Los
        otros looks con zapatillas: blancas lisas (CASUAL, CASUAL_B, LIFESTYLE) y lilas (LUCY_TEEN).
      - `python tools/tiny3d/meshy_ropa.py zapatillas prenda` (9 créditos: UNA zapatilla sola, sacada del recorte
        `art_source/ropa3d/zapatillas/original_zapatillas.jpg`; salió igual al dibujo a la primera) y `... modelo`
        (35: 538 mil caras, con cordones, lengüeta, cuello acolchado y tacos de verdad).
      - `ROPA_LOOK=zapatillas` + `tools/tiny3d/ropa_calzado.py` (ahora sabe de zapatillas bajas, `"bajo"` en su
        `LOOKS`): la apoya de plano y la pone en su marco (por el eje más largo; lo alto, el cuello, va atrás), la
        aliviana a 40 mil caras por pie con textura de 2048, la escala a 1,13 del largo del pie (23,4 cm para un
        pie de 20,7), la centra en el pie con el talón un poco detrás del de Tiny y la suela 2 cm por debajo de
        la planta; la otra es su espejo. Va rígida con el pie, la parte de adelante dobla con los dedos de Tiny
        (hueso ToeBase: sin hueso aparte) y el borde del cuello acompaña un poco a la pierna.
      - Del cuerpo se saca lo que queda adentro (`hide_below` con `fronts`: lo de abajo del corte, que va 1 cm
        debajo del borde del cuello medido en la zapatilla, y todo lo que está delante del tobillo) y la pierna
        escondida se afina hasta un 30 % hacia el corte (`ropa_cuerpo.taper_legs`).
      - `ROPA_LOOK=carrera` + `tools/tiny3d/ropa_conjunto.py` (conjunto nuevo: sin prendas, con ese calzado, sin
        copia para el visor y con el calzado exportado solo con su textura de color) →
        `art_source/ropa3d/carrera/tiny_carrera_corre.glb`, con las 9 animaciones. En el juego: shader
        `tiny_carrera_calzado.gdshader` (la luz de la ropa, colores un 22 % más vivos: de lejos se lavaban).
      Lo que costó una vuelta cada cosa:
      - Despegando la zapatilla del pie entero (como la caña de las botas) el contrafuerte quedaba roto: el pie
        va adentro y no se usa para nada. Solo el cuello y la lengüeta se despegan del tobillo que se ve.
      - Contra una malla abierta (la pierna ya cortada) no se sabe qué queda adentro: los vértices salían
        disparados 15 cm. La cuenta va contra la pierna entera, que es cerrada.
      - El talón de Tiny es más ancho que la zapatilla y asomaba piel por el costado. No se ensancha la
        zapatilla (la regla: se adapta el calce, no el diseño): se corta más arriba y se afina lo escondido.
      - Con los pies juntos las dos suelas se montaban 4 mm: cada una va 3 mm hacia afuera.
      Probado en la PC: de frente, de espaldas, corriendo, saltando (de atrás se ve la suela con sus tacos),
      festejando, Experta entera con el piloto (183 de 183), 20:9, la entrada con el corazón y el renderer de
      respaldo. Lámina `docs/carrera_zapatillas.jpg` (dibujo, modelo y juego) y GIF `docs/carrera_v2.gif`.
      En el celular (build 0.10.1) va igual de fluida que descalza, aunque son 75 mil triángulos más.
      **Falta:** que Ezequiel juegue, escuche los sonidos y diga qué cambiar (velocidades, largo, obstáculos, el
      lugar). Ideas sin hacer: obstáculos y
      decorado modelados (en Blender, gratis, o con Meshy: con costo y su OK), Tiny con la cara nueva (el modelo
      con esqueleto sigue con los ojos de antes), ropa (los conjuntos con falda ya tienen su física), el salto
      espejado, frases de voz propias, récord de moneditas guardado, más variedad de tramos.
- [ ] **Paquete de Play 0.29.1 (23/12/2026, `build/Tiny-0.29.1-sin-firmar.aab`, 233,0 MB, código 75): el paquete de
      release para la prueba interna.** Ezequiel preguntó "Que falta para publicar en Playstore?" y, a mi pregunta de
      si preparaba el paquete para la prueba interna: "Sí, preparalo". Es la 0.29.1 tal cual (ningún cambio en el
      juego), exportada con el preset "Play" y sin firmar: lo firma él con `tools\firmar_play.ps1`, que toma el
      último `Tiny-*-sin-firmar.aab` de `build\`. Los pasos para él quedaron en `docs/play/ficha.md`, "Prueba interna".
      - **Controlado** (`tools/play_control.py`, nuevo): sin firma; versión 0.29.1, código 75; apunta a Android 16
        (API 36) y pide como mínimo Android 10 (API 29); no depurable; permisos: internet, estado de la red,
        `WAKE_LOCK` y `FOREGROUND_SERVICE` (los cuatro de la biblioteca de anuncios), `POST_NOTIFICATIONS` y
        `RECEIVE_BOOT_COMPLETED` (el aviso) y uno interno de AndroidX; sin el permiso del identificador de
        publicidad; sin `PlayGamesInitProvider`; los tres plugins registrados y el receptor del aviso sin exportar;
        las bibliotecas de arm64 alineadas a 16 KB; ninguna textura comprimida para la placa. Exportar tardó 2
        minutos; CPU: 57 %.
      - **Tamaño:** recursos 176,0 MB (140,4 en la 0.26.3: los modelos del Parque y del Mar, el álbum, los videos
        del inicio, los rollers) y Java 5,7 MB (2,1: la biblioteca de anuncios). **Lo que baja cada celular: unos
        207 MB (arm64) y 208 (armv7), con los tamaños comprimidos del paquete; eran 167. Pasa los 200 MB desde los
        que Play avisa antes de bajar con datos móviles.** El número de verdad lo da Play Console al subirlo (hace
        su propia cuenta).
      - **Lo que trae esa versión:** el id de la app de anuncios es el de muestra de Google y los anuncios, los de
        prueba (para la prueba interna está bien; **con eso no se publica**); no hay tienda (la corona y los
        candados no aparecen); el aviso diario, que nunca corrió en un celular.
      - **No se instala encima de la versión de prueba:** la de Play va con otra firma, así que en su celular hay
        que desinstalar antes la de prueba, y eso borra sus récords, su conjunto elegido y sus figuritas. Antes se
        le puede sacar una copia con adb (mientras esté la de prueba), pero solo se puede devolver a otra versión
        de prueba: la de release no deja entrar con `run-as`. Avisado.
      - **La va a probar en su celular** (Ezequiel, 23/12/2026, a mi pregunta de si en el suyo, aunque se borren
        sus récords, o en otro: "En el mío"). Antes de que desinstale la de prueba hay que copiarle sus archivos
        (`files/*.cfg`) a `build/respaldo-celular/<fecha>/` (fuera del repo, y no en el scratchpad, que se puede
        vaciar). Ese día ni adb ni Windows veían el celular: **la copia está pendiente; se le avisó que lo enchufe
        antes de desinstalar.**
      - **Ojo para después: con la versión de Play instalada, las versiones de prueba ya no entran en su celular**
        (`adb install` falla: la misma app con otra firma), y la de release no lee `prueba.txt`, no deja usar
        `run-as` y no escribe `[tiempos]`: ahí no se puede medir nada ni sacar capturas del juego. Le propuse que la
        versión de prueba pasara a otro nombre de paquete, para que las dos convivieran en su celular, y contestó:
        **"No hace falta"** (23/12/2026). La versión de prueba sigue siendo `ar.com.sebigus.tiny`; no volver a
        proponérselo. Entonces, mientras tenga la de Play: en su celular se prueba lo que él baja de Play (cada
        subida, con un código de versión mayor, firmada por él) y se mira con él, sin medir; para medir con una
        versión de prueba haría falta que desinstale la de Play (pierde los datos de esa instalación) y solo si él
        lo pide. Antes de cualquier `adb install`, mirar qué versión tiene (`adb shell dumpsys package
        ar.com.sebigus.tiny | grep -E "versionName|flags="`: sin `DEBUGGABLE` es la de Play) y no intentar pisarla.
      - **Leído en la ayuda de Play Console** (22 y 23/12/2026; answer/9845334, 9842756 y 14151465): "You can start
        an internal test before completing app setup"; hasta 100 testers por app; cada tester necesita una cuenta
        de Google y entra por un enlace; en una app nueva Google genera la clave de firma de la app y el paquete se
        sube firmado con la clave de subida. La prueba cerrada con 12 testers durante 14 días seguidos vale para
        las cuentas personales creadas después del 13/11/2023; de las de organización la página no habla.
      - **28/12/2026: Ezequiel confirma que se monetiza con anuncios.** Hecho ese día: la política de privacidad y los
        textos de `docs/play/ficha.md` ya describen la 0.29.1 (anuncios, álbum, aviso), y en Play Console quedaron
        guardadas las declaraciones de anuncios (sí), ID de publicidad (no), salud (ninguna) y seguridad de los datos
        (según la guía de AdMob). Falta: rehacer Público objetivo (tiene una certificación legal que marca él), el
        correo de contacto y la cuenta de AdMob.
      - **Lo que falta para producción** (contestado ese día). De él: saber si la cuenta es personal o de
        organización, la cuenta de AdMob (id de la app e id del anuncio), el correo de contacto, y cargar la ficha
        y las declaraciones. De mi lado: la política de privacidad nueva (la publicada dice que no se conecta a
        internet y que no tiene publicidad ni permisos: desde la 0.27.4 no es cierto), los textos de la ficha, las
        capturas (el inicio cambió), la seguridad de los datos según la guía de AdMob, y probar lo nuevo en el
        celular. La compra y las tablas no hacen falta para la primera versión. Recomendación mía, sin contestar:
        la primera versión pública, con anuncios y sin compra.
      **Sin probar: la versión de release sigue sin correr en ningún celular** (no estaba enchufado).
- [ ] **Build 0.29.1 (22/12/2026, `build/tiny-debug.apk` = `build/tiny-debug-0.29.1.apk`, 255,0 MB, código 75; sin
      instalar: el celular seguía desenchufado): la 0.29.0 con el aviso de cada día.** De su pedido de recompensas:
      "Notificaciones para que el usuario entre todos los días a cumplir el objetivo".
      - **Qué hay** (ver la tabla, `scripts/avisos.gd`): en los ajustes del inicio, una fila nueva con una campana,
        un sobre y "Aviso de cada día". Apagada de entrada. Tocarla abre la pantalla para grandes; bien contestada,
        Android pide su permiso de avisos y, si lo dan, queda prendida. Desde ahí, a las 17:30 de cada día en que no
        se abrió el juego sale un aviso: "Tiny · ¡Tu sobre de figuritas de hoy te espera!"; tocarlo abre el juego.
        Tocar la campana prendida los apaga, sin preguntar nada.
      - **Decisiones mías, que se pueden cambiar:** la hora (17:30); el texto; que no salga si ese día ya se jugó;
        que se calle después de tres días seguidos sin que nadie abra el juego; que la prenda una persona grande; un
        aviso común de Android (con sonido), no silencioso. La política de Familias de Google no dice nada de
        avisos; lo que manda acá es la regla del juego de no apurar.
      - **Lo que cambia para publicar:** el APK suma dos permisos (mostrar avisos y enterarse de que el celular se
        reinició) y un componente que el sistema despierta con la alarma y al reiniciar (el receptor, que no hace
        nada si los avisos están apagados). No recopila ni manda nada: la política de privacidad no cambia por esto.
        Hay que decirlo en la ficha (`docs/play/ficha.md`). En iOS los avisos locales se hacen de otra manera (otro
        plugin).
      - Controlado en el APK: los dos permisos nuevos (`POST_NOTIFICATIONS` y `RECEIVE_BOOT_COMPLETED`), la marca del plugin, el receptor sin exportar con su filtro de reinicio, sus dos clases y el ícono (`res/drawable-xxhdpi-v4/ic_stat_tiny.png`); pesa 32 KB más.
      Probado en la PC, con el simulacro: la fila aparece solo si hay con qué avisar; la campana apagada, la
      pantalla para grandes, prendida, y apagada si Android niega el permiso; el menú sin la fila; el plugin compila
      (`tools/tiny_android/build.py`) sin bajar nada. CPU: entre 20 y 39 %; la exportación, 36 %. Sin créditos.
      **Nunca corrió en un celular: nada de esto está probado de verdad.** A probar ahí, con él avisado de qué va a
      ver (un cartel de Android pidiendo permiso, y un aviso de Tiny en su celular): que el plugin cargue
      (`GodotPluginRegistry: Completed initialization for Godot plugin TinyAvisos`), el pedido de permiso, que la
      alarma quede puesta (`adb shell dumpsys alarm | grep sebigus`; el plugin escribe `TinyAvisos: próximo aviso:
      <fecha>` en el registro), que el aviso salga y abra el juego (para no esperar a las 17:30: cambiar `HORA` y
      `MINUTO` en una build de prueba), que se vea bien el ícono, y que sobreviva a un reinicio. Android puede
      demorar una alarma inexacta (hasta una hora, o más con el ahorro de batería): es esperable.
- [x] **Build 0.29.0 (22/12/2026, guardada en `build/tiny-debug-0.29.0.apk`, 255,0 MB, código 74; nunca se
      instaló: la incluye la 0.29.1): la 0.28.8 con el álbum de figuritas.** Ezequiel, a mi propuesta de
      recompensas: "Sí, el álbum" (ver Reglas). Lámina: `docs/album_recompensas.jpg`; GIF: `docs/album_sobre.gif`.
      - **Qué se ve.** En el inicio, a la izquierda de Tiny, flota un sobre de figuritas (con el número si hay más
        de uno; sin sobres, el libro del álbum). Tocarlo abre el álbum y, si hay un sobre, se abre solo: se sacude,
        se rompe y salen las figuritas de a una; después el álbum va a la página de la primera, con las nuevas
        latiendo. Arriba del álbum: los días seguidos (el número y un sol por día de la semana en curso), el sobre
        dorado con el día en que llega, y cuántas figuritas se tienen. En la Carrera, al lado de "Libre", la ficha
        "Hoy": la carrera del día, que al terminarla (se llegue o no) da otro sobre, una vez por día; es el mismo
        recorrido para todos ese día y cada día cae en un lugar distinto de los siete.
      - **Las figuritas: 135 en 7 páginas, sin gastar nada** (ver la tabla, `build_assets.py --album`): los looks de
        Tiny (16), "Mis favoritos" (los 22 íconos del memotest), el parque (20), la playa (13), el reino de dulces
        (22), la Navidad (15) y el fondo del mar (27). Las de los lugares son las imágenes de diseño de los modelos
        de la Carrera con el fondo recortado. Con un sobre por día y otro por la carrera (3 figuritas cada uno) el
        álbum se llena en unos 20 días; con los íconos de Diseño (cuando pase la carpeta) pasa a durar meses.
      - **Decisiones mías, que se pueden cambiar:** tres figuritas por sobre y seis el dorado; nunca repetidas;
        sobre dorado a los 3, 7, 14 y 30 días seguidos y después cada 30, y a los 10, 25, 50, 100, 200 y 365 días
        jugados en total; un día de descanso cada 7; la racha cortada vuelve a 1 y sus hitos se pueden ganar otra
        vez; la carrera del día con las medidas de Medio (300 m, 7 m/s), sin récords ni tablas; el sobre del día
        sale con solo abrir el juego (no hace falta jugar nada); la fecha es la del celular (quien la cambie se lleva
        sobres de más: no hay nada que comprar con ellos); el sobre va a la izquierda de Tiny, debajo del corazón.
      - **Lo que costó una vuelta:** (1) las imágenes de diseño no tienen el fondo de un solo color (un degradé de
        arriba a abajo de 25 niveles): midiendo un solo color quedaba un recuadro tenue alrededor de algunas; se mide
        fila por fila en los costados del marco. (2) Dos cosas tenían la imagen repetida (`imagen_2.png`: la torre
        del parque, que la primera vez vino con un paisaje, y la medusa): se toma la última. (3) La prueba de la
        cuenta de días no se puede correr como script suelto (`-s`): ahí no existe `Game` y `Recompensas` no compila;
        quedó como opción de prueba (`--album=cuenta`). (4) Si se cerraba un sobre con un toque y se abría otro
        enseguida, la animación del primero cerraba el segundo: las animaciones en curso se cortan al cerrar.
      Probado en la PC (20:9 y el álbum en 9:16): la cuenta de los días con siete historias (seguidos, un día
      faltado, dos faltados en la misma semana, otro descanso a los 7 días, dos días faltados, el mismo día y la
      fecha para atrás, dos meses); el sobre del inicio con un toque de verdad (abre el álbum y el sobre); el sobre
      común y el dorado; las siete páginas; la carrera del día entera con el piloto (en Nieve: llegó, dejó el
      sobre y no tocó los récords); una carrera común, el menú con la corona y el sobre juntos, y el chequeo sin
      ventana. Sin errores. CPU: entre 12 y 52 %, salvo armar las figuritas, **81 %** (Python con 6 núcleos y la app
      de Claude dos veces entre lo más activo); la exportación, 42 %. Sin créditos. El APK pesa 1,8 MB más.
      **Sin instalar ni probar en el celular.** A mirar ahí: que el sobre del inicio no moleste ni tape a Tiny en su
      pantalla, la apertura con el dedo, y que al volver al juego al día siguiente aparezca el sobre (en la PC se
      probó con días simulados, no esperando un día de verdad). `files/recompensas.cfg` es suyo: no se borra.
      **Falta:** las figuritas como stickers del Maquillaje, los premios de racha que no son
      sobres y las páginas con los íconos de Diseño (ver "Lo que sigue"). Sin voz ni sonido propios (usa los que
      había). Las capturas del README y de la ficha que muestran el inicio no tienen todavía el sobre.
- [x] **Build 0.28.8 (22/12/2026, guardada en `build/tiny-debug-0.28.8.apk`, 253,2 MB, código 73; nunca se
      instaló: la incluye la 0.29.0): la 0.28.7 con la base de Premium.** Decisión de Ezequiel de ese día
      (ver Reglas): una compra única destraba todo lo premium, y el premium da un "seguir" gratis por carrera. Lámina:
      `docs/premium_base.jpg`.
      - **Qué hay:** `Premium` con la tienda simulada, el cartel del pase, la pantalla para grandes, los candados en
        los tres selectores, la corona en el inicio y el seguir gratis en la Carrera (ver la tabla,
        `scripts/premium.gd`). Piezas nuevas de `ui_kit.py`: `candado` (de oro, con el asa lila y un corazón de
        cerradura) e `icono_corona`.
      - **Qué no hay:** la tienda de verdad (falta su OK para bajar la biblioteca de facturación, el producto en Play
        Console y el perfil de pagos) y **qué es premium** (`Premium.CONTENIDO` vacío: en esta build no hay ningún
        candado). En la ficha de Play habrá que declarar las compras (`docs/play/ficha.md`, "Lo que cambia").
      - **En su celular, con esta build:** aparece la corona amarilla al lado de la casita; abre el pase con
        "$ 5.000", la pantalla para grandes y una hoja "Compra de prueba" que no cobra nada. Si "compra", queda
        `files/premium.cfg` (con `simulada=true`) y la Carrera le deja seguir gratis. **Ese archivo tampoco se borra**
        (es suyo, como los récords); para volver a ver la tienda hay que pedirle permiso para borrarlo.
      - **Decisiones mías, que se pueden cambiar:** la pantalla para grandes (una multiplicación como 14 x 4; mal
        contestada se cierra sola); la corona en el inicio; el candado arriba a la derecha de cada tarjeta, sin
        apagarla; en el Maquillaje, a lo sumo una Tiny con candado de las tres y nunca la primera; en el menú de
        rompecabezas, las de candado al final; un solo "seguir" por carrera también con premium; el texto del cartel
        (es para la persona grande que compra).
      Probado en la PC (20:9): la compra simulada entera desde el menú (cartel, pantalla para grandes bien y mal
      contestada, hoja de la tienda, "¡Ya es tuyo!" con confeti); los candados en la Carrera (los toques de verdad
      sobre una tarjeta con candado abren el pase y no cambian el conjunto), en el Rompecabezas y en el Maquillaje;
      seguir gratis con un toque de verdad (pierde a los 77 m y sigue con 3 vidas, sin anuncio); el menú sin tienda
      (sin corona, como antes) y el chequeo sin ventana (solo el aviso intermitente de siempre al cerrar). Sin
      errores. CPU: entre 13 y 41 %; la exportación, 47 %. Sin créditos.
      **Sin instalar ni probar en el celular.** Sin probar: nada con el dedo; cancelar la compra simulada con su botón
      (sí con la opción de prueba, que usa el mismo camino).
- [x] **Build 0.28.7 (22/12/2026, guardada en `build/tiny-debug-0.28.7.apk`, 253,2 MB, código 72; nunca se
      instaló: la incluye la 0.28.8): la 0.28.6 con las previews en video en el menú principal.** De la
      lista de Ezequiel del 22/12: "Mejorar menus (sobre todo el principal) que tengan previews de los juegos"; a mi
      pregunta de si videos cortos o capturas fijas: "Videos cortos". GIF: `docs/menu_previews.gif`.
      - **Qué se ve:** cada una de las cuatro tarjetas del home muestra adentro, debajo de su vidrio, un video corto
        del juego andando, que se repite: el Memotest (16 cartas que se dan vuelta y forman pares: 8,4 s), el
        Rompecabezas (las piezas de la sirena que caen en su lugar: 7,2 s), el Maquillaje (la cara de Tiny con el
        vestido galaxia mientras el cursor le pinta los ojos: 8,8 s) y la Carrera (2 segundos en cada uno de los siete
        mapas: 14 s). El ícono de Diseño de cada juego pasó a ser una insignia arriba a la izquierda de la tarjeta
        (al 42 % de su tamaño, con su movimiento de siempre). Sin sonido. Lo demás del home no cambió.
      - **Decisiones mías, que se pueden cambiar:** los cuatro videos andan a la vez; la insignia va arriba a la
        izquierda porque es donde menos tapa (probada primero abajo a la derecha: tapaba la cara y a Tiny corriendo);
        el Maquillaje se muestra con galaxia (nunca la ropa blanca: el recorte es la cara); 30 cuadros por segundo.
      - **Cómo está hecho:** `assets/home/previews/<juego>.ogv` (Ogg Theora, el único video que reproduce Godot; 380
        x 304, sin sonido; 485, 468, 506 y 1.589 KB: 3,0 MB entre los cuatro). En `main_menu.gd`: `_preview` (un
        `VideoStreamPlayer` hijo de la tarjeta, con `loop` y `autoplay`), `VIDEO` (dónde va dentro de la tarjeta),
        `INSIGNIA` y `_videos`; `scripts/menu/preview.gdshader` le da las puntas redondas, un borde claro y el brillo
        de arriba. Sin el archivo de un juego, su tarjeta queda como antes. Prueba: `--sin=previews`.
      - **Cómo se arman, sin bajar nada** (en la PC no hay ffmpeg): (1) se graba el juego cuadro por cuadro (ver
        "Grabar video del juego"; sirvieron las grabaciones de la página de presentación: `rompecabezas`,
        `maq_galaxia` y el montaje `carrera_mapas`; para el Memotest se grabó una nueva con 16 cartas, `grabar.sh
        memo3 420 --scene=memotest --level=3 --autoplay=8 --skin=lucy`, a 432 x 768, sin tocar `project.godot`);
        (2) `python tools/video/preview_cuadros.py <carpeta> <desde> <hasta> <y0> <salida> [fundido]` recorta una
        franja apaisada de lado a lado, la achica a 380 x 304 y funde el final con el principio (8 cuadros) para que
        el video se repita sin salto; (3) `tools/video/armar_ogv.py` (Blender, que trae Theora: `VID_DIR`,
        `VID_OUT`, `VID_KBPS`) arma el .ogv. Los cuatro, con sus tramos y recortes: scratchpad `previews/armar.sh
        [juego ...]` (memotest: memo3, cuadros 40 a 300, y0 232, 450 kbps; puzzle: rompecabezas, 76 a 300, y0 60;
        makeup: maq_galaxia, 430 a 700, y0 170; runner: carrera_mapas, 0 a 419, y0 345, sin fundido, 900 kbps).
        **Godot también graba .ogv** (`--write-movie algo.ogv`, a la medida de la ventana): no hizo falta.
      - Capturas rehechas: `docs/readme/inicio.jpg`, la portada del README y `docs/play/captura_8_inicio.jpg`.
      Probado en la PC: 20:9 y 9:16 (a 1080 x 1920), el menú grabado 16 s cuadro por cuadro (los cuatro videos
      andan y el empalme no salta), con los ajustes abiertos encima, sin previews (`--sin=previews`: como antes), la
      entrada a un juego con el corazón y el chequeo sin ventana. Sin errores (al cerrar una grabación del menú a
      los pocos segundos sale un "Parse Error" de `makeup.tscn`: es la carga por adelantado del Maquillaje cortada
      al salir; el Maquillaje carga bien). CPU: entre 16 y 41 %; la exportación, 40 %. Sin créditos. El APK pesa
      3,0 MB más.
      **Sin instalar ni medir en el celular.** A medir ahí, contra la 0.28.6 (o con `--sin=previews` en la misma
      build): los ms por cuadro del menú (iba a 16,8: son cuatro videos decodificándose a la vez en el procesador),
      si al repetirse cada video hay un tironcito, y cómo se ven agrandados (en su celular cada video se dibuja a
      unos 415 x 330 px). Si costara: 15 cuadros por segundo, o que ande de a un video por vez. **Queda:** el menú
      de niveles de cada juego no tiene previews (él dijo "sobre todo el principal"); los videos hay que rehacerlos
      si cambia lo que muestran (un lugar de la Carrera con modelos nuevos, la bandeja del Maquillaje).
- [x] **Build 0.28.6 (22/12/2026, guardada en `build/tiny-debug-0.28.6.apk`, 250,1 MB, código 71; nunca se
      instaló: la incluye la 0.28.7): la 0.28.5 con la sombra de Tiny rehecha en la Carrera.** Primer punto
      de la lista de Ezequiel del 22/12: "Mejorar silueta de sombra de Tiny". Lámina (capturas del juego con las
      sombras como las dibuja el celular: cápsulas, ahora y, de referencia, sus mallas enteras):
      `docs/carrera_sombra_silueta.jpg`.
      - **Qué era:** desde la 0.27.3, en los lugares con sol la sombra la hacía un muñeco de 12 cápsulas y 5 bolas
        atadas a los huesos (para no dibujar otra vez sus 450 mil triángulos). Se notaba: sin pollera, sin el vuelo
        del vestido ni el tutú, la melena como una bola.
      - **Qué es ahora:** una malla de sombra propia de cada conjunto, `assets/models/tiny_carrera/skins/<id>_sombra.glb`
        (200 a 875 KB): el cuerpo, el pelo, las prendas y el calzado, cada uno alivianado por separado y con sus
        pesos, colgada del esqueleto del conjunto por el nombre de cada hueso (como el cuerpo y el pelo): sigue la
        animación con la pollera y el pelo en movimiento. Solo se dibuja en la sombra. Triángulos: deportiva 4.958,
        galaxia 5.365, ADVENTURE 6.758, LUCY_TEEN 7.229, bailarina 12.130, color 23.690 (el tul y el tutú, con capas
        que se tocan, no se dejan alivianar más). La arma `tools/tiny3d/sombra_silueta.py` (Blender, 20 segundos por
        conjunto, gratis) con lo que ya había: `skin_<id>.glb` y `tiny_meshy4_corre.glb`; no hubo que rehacer ningún
        conjunto. En el juego: `CarreraTiny._armar_silueta(esq, id)` y `rutas_conjunto` (se carga con el conjunto,
        en el mismo hilo); las cápsulas quedan para un conjunto que no traiga su malla.
      - **Medido en la PC** (`--cuenta`, la playa con el vestido "color", el más pesado): en las sombras, de 61
        dibujos y 241 mil triángulos a 46 dibujos y 263 mil (una malla en vez de 17 piezas: 15 dibujos menos y 22
        mil triángulos más; con LUCY_TEEN, 5 mil más). En el celular cada 100 mil triángulos de sombra costaban
        unos 0,4 a 0,75 ms: no debería notarse, pero **está sin medir ahí** (contra la 0.28.5, en Dulces y en el
        Parque con el vestido "color": `cel027/m.sh carrera`; con `--sin=liviana`, las cápsulas en la misma build).
      - **Lo que costó una vuelta:** (1) el .glb trae cada isla de la textura como un pedazo suelto: alivianado así,
        el cuerpo quedaba en 7 mil caras deshilachadas (en la vista de control, sin piernas); hay que soldar los
        vértices (0,3 mm) antes de alivianar. Soldando más grueso el calzado es peor (6 mil caras en vez de 2 mil);
        (2) al importar un .glb con animaciones Blender deja una puesta: la vista de control salía en una pose de
        carrera (el esqueleto va en reposo, `pose_position`); (3) el script compara al final, hueso por hueso, las
        matrices de enlace de lo que exporta con las del conjunto (dan 0,0011 de diferencia como mucho): si Blender
        cambiara los ejes de los huesos al importar, la sombra se deformaría mal sin avisar.
      Probado en la PC (20:9, con `--sombras=2048,1`): los seis conjuntos corriendo en la playa, saltando y con los
      rollers; los gestos, el selector con toques de verdad, el festejo del Memotest, la entrada con el corazón
      (`Tiny: 15 ms`), `--sin=hilo` y el chequeo sin ventana. Sin errores. CPU: entre 15 y 37 %; la exportación,
      41 %. Sin créditos. El APK pesa 1,4 MB más.
      **Sin instalar ni medir en el celular.** Queda: los rollers puestos no hacen sombra (ya era así con las
      cápsulas); la sombra tiene el borde algo escalonado de cerca (es el mapa de sombras de 2048 con el filtro
      "muy bajo" del celular, no la silueta: subirlo cuesta, ver la 0.27.3). Con un conjunto nuevo: armar su
      `skin_<id>.glb`, correr `sombra_silueta.py` y `build_assets.py --carrera`.
- [x] **Build 0.28.5 (22/12/2026, guardada en `build/tiny-debug-0.28.5.apk`, 248,7 MB, código 70; nunca se
      instaló: la incluye la 0.28.6): la 0.28.4 con las mangas del buzo de LUCY_TEEN arregladas en el
      Maquillaje.** Ezequiel, de la página de presentación: "cambiale la modelo porque está usando la que tiene la
      ropa mal"; a mi pregunta de si arreglaba las mangas de LUCY_TEEN en el Maquillaje del juego: "Sí, arreglalas".
      Lámina (capturas del juego, antes y ahora): `docs/maquillaje_lucy_mangas.jpg`.
      - **Qué tenía, mirado en el juego:** (1) un tajo oscuro en cada manga a la altura del codo, de frente: son
        frunces de la manga abullonada que, alivianada la malla, quedan como surcos de 5 a 10 mm de hondo y 2 o 3 de
        ancho, casi negros por la sombra propia de la tela; (2) en la axila, el encuentro de la manga con el torso
        en pliegues duros y dentados: la prenda se modeló en pose T y, con los brazos bajos, la manga (un tubo) queda
        metida en el torso del buzo (otro tubo) y se atraviesan casi de canto. En la Carrera no se nota (se ve de
        atrás, chica y en movimiento).
      - **Qué se hizo, gratis** (`tools/tiny3d/ropa_conjunto.py`, solo al exportar para el Maquillaje y solo en los
        conjuntos con `"plancha": True` en `OUTFITS`: hoy, `lucy`): `iron_armpits` (cerca de la axila, cada tela se
        queda de su lado de la superficie media entre la piel del brazo y la del torso: vale entera hasta 6 cm debajo
        de lo más alto del pliegue y se va a los 12, ningún punto se mueve más de 4 cm; además plancha las arrugas
        de alrededor de la axila), `fill_grooves` (en las mangas, los surcos de más de 1,5 mm respecto de la tela
        alisada suben hasta quedar a 1,5: el relieve del tejido queda) y `move_together` (el corrimiento de cada
        vértice, parejo con el de los que tiene al lado en el espacio y son de la misma tela: el derecho y el revés
        se mueven juntos). De la corrida: 12.835 vértices en la zona de la axila, de 53.111, 5.312 cruzados; movidos
        7.603 (el que más, 4,0 cm; mediana 0,47); surcos: 2.892 vértices (el que más, 2,2 cm; mediana 0,13). El
        conjunto pesa lo mismo: 80.319 triángulos, 3,6 MB. La skin de la Carrera no se tocó.
      - **Lo que costó once vueltas** (los intentos descartados están en el comentario de `iron_armpits`):
        - **Lo juzgué en arcilla y me engañó.** En los renders de Blender sin textura las dos caras de la tela son
          del mismo color y el sombreado de huecos exagera las arrugas; llevado al juego recién en la novena vuelta,
          lo que yo veía "limpio" tenía astillas grises que antes no estaban. **Un arreglo de ropa se mira en el
          juego, con su textura y su luz, desde la primera vuelta** (scratchpad `lucy/juego.sh <prefijo>`: exporta,
          `build_assets.py --ropa`, importa y saca cinco capturas; 9 minutos; `lucy/cmp.py <carpeta> <salida>` arma
          el antes y ahora).
        - **La tela de Meshy es una cáscara doble** (el derecho y el revés, a 1 mm). Cada retoque movía las dos
          caras por su cuenta (por la malla no son vecinas) y el revés asomaba a través del derecho: las astillas
          grises. Encima yo le había prohibido al recorte de lo escondido (`drop_hidden`) sacar caras en la zona.
          Es la misma lección del calce (`push_stack`): el revés se mueve igual que el derecho de al lado.
        - **Separar las dos telas del codo a la cintura empeora:** ahí la manga abullonada y el buzo abolsado se
          meten mucho uno en el otro (había que mover la tela hasta 10 cm) y lo aplastado quedaba a la vista. Como
          venía, ese encuentro se lee como una costura. La regla quedó solo cerca de la axila.
        - La "piel del brazo" con la que se mide es una malla abierta que empieza en un anillo a la altura de la
          axila (el hombro cuenta como torso): junto a ese borde no hay adentro ni afuera (con signo, la tela del
          pecho contaba como metida en el brazo: movió 30 mil vértices) y por arriba de la axila la regla tironeaba
          la manga.
        - Otra vez `newline="\\n"` escrito en un heredoc de Bash: dejó `ropa_conjunto.py` vacío antes de fallar
          (y "sintaxis ok", porque un archivo vacío compila). Recuperado con `git checkout`. Los parches van en un
          archivo escrito con Write y guardan con `write_bytes`.
      - Para probar el planchado sin rehacer la máscara: `ROPA_MAQ_PRUEBA=1` (con `ROPA_MAQ=1`) exporta solo la
        prenda a `maq_<id>_prueba.glb` (4 minutos; scratchpad `lucy/prueba.sh <carpeta>`, que además saca primeros
        planos en arcilla de las dos axilas con `lucy/cerca.sh`; con `LUCY_DZ` y `LUCY_DX`, de otra altura).
      - **Las capturas de la guía, rehechas** con LUCY_TEEN arreglada y el teñido por mechones
        (`--scene=makeup --tiny=lucy --autoplay=14`, espera 16: anda también en modo captura):
        `docs/play/captura_3_maquillaje_guia.jpg` y `docs/readme/maquillaje_guia.jpg`.
      - De paso, `build_assets.py --ropa` dejó al día los `.import` de las texturas de los otros cuatro conjuntos
        (`detect_3d/compress_to=0`: el arreglo del 02/12 no había pasado por `assets/ropa/`; una línea cada uno).
      Probado en la PC (20:9): las dos axilas con lupa (`--lupa=300,860,460` y `--lupa=690,860,460`), girada 35° y
      -35°, girada cada 60° y de cuerpo entero; los cinco conjuntos uno tras otro (`--autoplay=5`), la guía entera con
      LUCY_TEEN y el piloto (los seis objetivos) y el chequeo sin ventana. Sin errores. CPU: casi todo entre 16 y
      46 %; una exportación de prueba marcó 90 % (Blender limitado a 4 núcleos, con Chrome dos veces entre lo más
      activo): desde ahí, 3 núcleos y `-t 2`; la exportación, 58 %. Sin créditos.
      **Sin instalar ni medir en el celular** (lo pendiente de la 0.28.0 y la 0.28.1 sigue en pie; el conjunto tiene
      los mismos triángulos y ningún shader cambió). **Queda:** la cuña lila debajo de cada brazo (las rayas de la
      manga no calzan con las del torso: así vino pintada la prenda; arreglarlo es rehacer la textura); un dientecito
      en el encuentro, en la raya amarilla de un lado; el pliegue de la axila es más suave, no desapareció. Los otros
      conjuntos con mangas (ADVENTURE) no se miraron con este criterio.
- [x] **Build 0.28.4 (22/12/2026, guardada en `build/tiny-debug-0.28.4.apk`, 248,7 MB, código 69; nunca se
      instaló: la incluye la 0.28.5): la 0.28.3 con el braceo de patinadora y el compás más lento.**
      Ezequiel, al ver el GIF de la 0.28.3: "Mueve los brazos muy rápido como si estuviera corriendo, debería
      balancearlos de otra manera, buscá referencias en internet". Tenía razón. GIF: `docs/carrera_rollers.gif`.
      - **Qué era, medido** (scratchpad `patina/brazos.py`, con `PAT_GLB=<modelo>`: de cada brazo, cuánto va adelante
        el brazo de arriba, la flexión del codo y dónde queda la mano, cuadro por cuadro, con sus armónicos): el codo
        iba doblado de 40 a 125 grados todo el ciclo (78 y 99 de media); el brazo de arriba bombeaba de 0 a 120 grados
        hacia atrás y nunca pasaba adelante; el derecho se quedaba quieto medio ciclo y después pegaba un latigazo
        (segundo armónico fuerte); los dos, desparejos (a 109 grados de ciclo uno del otro, no a 180). Era el braceo
        de correr: yo había multiplicado por 2,4 el vaivén que vino de Meshy y le había sumado flexión de codo. Y el
        compás: con `PATINA_RITMO` 0,62 daba un empujón cada 0,37 a 0,44 s (136 a 162 por minuto; corriendo son unos
        170).
      - **Las referencias** (inlineplanet.com: las columnas de Bill Begg sobre el braceo y el sprint, y "Go Faster
        With Arm Swing", de Helen Havam): un péndulo largo y suelto desde el hombro, brazo y pierna contrarios (cada
        brazo termina su recorrido cuando la pierna contraria termina su empujón); atrás el brazo se estira, hasta unos
        45 grados detrás de la línea de la espalda (30 a 50; Havam: derecho y paralelo al piso); al volver la mano roza
        la cadera, el codo se dobla y la mano sube cruzando hasta el otro lado de la nariz, con el codo cerca del
        cuerpo; al esprintar el braceo es más amplio; los errores: girar los hombros y llevar las manos por encima de la
        cabeza. Ninguna da números de cadencia (lo de 0,5 a 0,7 s por empujón es dato mío, de memoria, sin fuente).
      - **Qué se hizo, sin créditos** (`braceo` en `POSTURA`, en `race_pose` de `tools/tiny3d/meshy_pesos.py`): los
        brazos ya no salen del movimiento de Meshy; se arman enteros en el espacio del mundo, los dos iguales y a medio
        ciclo uno del otro, al compás de las piernas (el primer armónico de qué pie va más atrás): el brazo de arriba
        va de 85 grados atrás a 58 adelante, como un péndulo; el codo, de 12 grados (estirado) atrás a 80 adelante, y
        empieza a doblarse recién al pasar por la cadera; adelante el brazo gira 40 grados hacia adentro (la mano llega
        a la línea del medio, a la altura del mentón, unos 20 cm delante de la cara); la muñeca va derecha. El tronco
        va inclinado unos 45 grados: 85 atrás son unos 40 detrás de la línea de la espalda.
      - **Decisiones mías, que se pueden cambiar:** el brazo de atrás va abierto 24 grados hacia el costado (y 18 al
        pasar junto a la cadera, para que la mano pase por afuera de una pollera): el juego se ve de atrás y de arriba,
        y un brazo estirado derecho hacia la cámara casi no se vería; en las referencias el braceo es más de adelante
        a atrás. Y el compás: `PATINA_RITMO` 0,40 con `PATINA_ENTRE` (0,72 a 0,92) en `carrera_tiny.gd`: un empujón
        cada 0,68 s en Fácil (9 m/s con los rollers) y cada 0,54 s en lo más rápido.
      - **La cadena**, como en la 0.28.3 (`v10/corre4.sh`, `patina/skins_todas.sh`, `build_assets.py --carrera`,
        recuperar las texturas, importar). Para ver variantes sin correrla: `patina/previa.sh <carpeta> '{"braceo":
        {...}}'` (el diccionario entero; con `PAT_BRAZOS=1` imprime las medidas de los brazos; la vista de atrás ya
        sale desde arriba, como la cámara del juego). **El pelo de "patina" no llegó a cerrar el ciclo** (con el brazo
        de atrás alto junto a la melena): queda el mejor intento, con la amortiguación por 2,2 y 3,2 cm de diferencia
        de una vuelta a la otra en la articulación que más (el sacudón normal de un cuadro al otro es de 3,2 cm:
        mirando el GIF no se nota). La bailarina abre un brazo hasta 12 grados por el tutú; LUCY_TEEN, nada.
      Probado en la PC (20:9): los seis conjuntos juntan los rollers a los 13 m y patinan (`patina: true`), mirados
      de cerca cinco cuadros de cada uno (los brazos no atraviesan polleras ni tutú); Experta entera con el piloto y
      galaxia (llegó sin chocar, 1.120 puntos, como antes); los gestos (`--autoplay=3`), la guía del Maquillaje con
      el piloto de siempre (los seis objetivos) y el chequeo sin ventana, sin errores. CPU: casi todo entre 14 y 57 %
      (la exportación, 57 %), pero **cuatro picos por encima del límite**: una vista previa de Blender, 82 % (con Chrome
      y Python); el conjunto galaxia, 110 % (lo más activo: Chrome, Blender limitado a 4 núcleos y el Explorador); y las
      dos codificaciones de video de la página, 105 y 109 %, con `realesrgan-ncnn-vulkan` arriba de todo (no lo lancé
      yo). Sin créditos. El APK pesa lo mismo que el anterior (2 KB menos).
      **Sin instalar ni medir en el celular** (lo pendiente de la 0.28.0 y la 0.28.1 sigue en pie). **Sin probar:**
      nada con el dedo. Queda: que él diga si el braceo y el compás le cierran (se le mandó el GIF con el antes y el
      ahora); de atrás la mano de adelante no se ve (la tapa el cuerpo); el video de la Carrera de la página de
      presentación no muestra los rollers.
- [x] **Build 0.28.3 (21/12/2026, guardada en `build/tiny-debug-0.28.3.apk`, 248,7 MB, código 68; nunca se
      instaló: la incluye la 0.28.4): la 0.28.2 con las piernas más cerradas al patinar.** Ezequiel, al
      ver el GIF de la 0.28.2: "Es como que las piernas no me convencen, se abren mucho para los costados, está bien
      asÍ? podemos hacer otra versión?". Tenía razón. GIF: `docs/carrera_rollers.gif`.
      - **Qué era, medido** (scratchpad `patina/previa.py`, `medir`): los pies llegaban a quedar a 61 cm uno del
        otro (38 de media; entre las dos articulaciones de la cadera de Tiny hay 8 cm), el izquierdo hasta 45 cm
        de la línea de la cadera y el derecho hasta 36 (desparejo). El movimiento de Meshy ya venía ancho (52 cm:
        se le habían pedido zancadas anchas de patinadora de velocidad) y yo lo había agrandado con `zancada` 1,35
        y `ancho` 1,05. De atrás, que es como se ve en el juego, lo de costado es lo que más se nota.
      - **Qué se hizo, sin créditos** (`abre` y `empuje` en `POSTURA`, en `race_pose` de
        `tools/tiny3d/meshy_pesos.py`): cada pie queda de costado entre 0,07 y 0,34 largos de pierna de la línea
        de la cadera (de 5 a 25 cm; los dos con el mismo recorrido, aunque el movimiento venga desparejo) y el
        35 % de lo que deja de abrirse pasa a ir hacia atrás: el empujón sale en diagonal hacia atrás. Los pies se
        separan 35 cm como mucho (26 de media y 14 como mínimo: los patines no se tocan). La rodilla más cerrada
        pasó de 92 a 75 grados. Lo demás (cadera baja, torso, brazos, ritmo) no cambió.
      - **Decisión mía:** se probaron tres aperturas en la vista previa (31, 35 y 38 cm de separación máxima) y
        quedó la del medio. Si la quiere más o menos cerrada es un número (`abre`).
      - **Para probar variantes:** `tiny_meshy4_pesos.glb` ya trae la postura aplicada; aplicarla otra vez en
        memoria la aplica dos veces (me pasó al medir: la rodilla "de antes" daba 92 en vez de 117). La vista
        previa usa ahora una copia del cuerpo con el ciclo sin postura: se guarda el .glb, se corre
        `meshy_pesos.py` con `MP_SIN_POSTURA=1`, se copia lo que sale al scratchpad
        (`patina/pesos_sin_postura.glb`) y se devuelve el de antes. `patina/previa.sh <carpeta>
        '{"abre": [0.07, 0.30]}'`; con `PAT_N=0` solo mide; con `PAT_SIN=1`, la de la 0.28.2.
      - **La cadena**, como en la 0.28.2: `v10/corre4.sh` (el pelo cerró el ciclo a la tercera pasada),
        `patina/skins_todas.sh` con `RUN_LIMITED_NUCLEOS=4` (los seis conjuntos, 30 minutos, 42 a 52 % de CPU),
        `build_assets.py --carrera` y, **antes de importar, recuperar las texturas que borra**
        (`git ls-files -d -z | xargs -0 git checkout --`): así alcanzó una sola importación y ningún `.import`
        cambió. El GIF: `propuesta/grabar.sh patina 330 --scene=carrera --level=0 --autoplay=1 --skin=lucy
        --rollers` y `patina/gif_cmp.py solo patina <salida>` (o `cmp <antes> <ahora> <salida>`: los dos lado a
        lado; la carrera no es la misma en las dos grabaciones, fuera del modo captura va al azar).
      Probado en la PC (20:9): los seis conjuntos juntan los rollers a los 13 m y patinan (`patina: true`); Experta
      entera con el piloto y galaxia (llegó sin chocar, 1.120 puntos, como antes); los gestos (`--autoplay=3`), el
      festejo del Memotest y el chequeo sin ventana, sin errores. CPU: entre 8 y 52 %; la exportación, 43 %. Sin
      créditos. El APK pesa lo mismo que el anterior (880 bytes más).
      **Sin instalar ni medir en el celular** (lo pendiente de la 0.28.0 y la 0.28.1 sigue en pie). **Sin
      probar:** nada con el dedo. Queda: con las piernas más juntas, de atrás se lee menos el patinaje y más una
      carrera con patines (a ver qué dice él); el ritmo sigue en 0,62 (`PATINA_RITMO`); el video de la Carrera de
      la página de presentación sigue cortado antes de los rollers.
- [x] **Build 0.28.2 (21/12/2026, guardada en `build/tiny-debug-0.28.2.apk`, 248,7 MB, código 67; nunca se
      instaló: la incluye la 0.28.3): la 0.28.1 con la animación de patinar rehecha.** Ezequiel, al ver
      el GIF de la 0.28.0: "No sé si me gusta como usa los rollers, es como una animación de alguien que está
      paseando en vez de corriendo una carrera en rollers". Tenía razón. GIF nuevo: `docs/carrera_rollers.gif`.
      - **Qué era:** el movimiento que devolvió Meshy avanzaba a 0,91 m/s (corriendo va a 4,9): rodillas casi sin
        doblar (117 grados la más cerrada), brazos colgando, y encima yo le había pedido "la cabeza alta". Antes me
        había preguntado si la animación era mía o de Meshy; le dije las dos salidas (otro movimiento de Meshy, 13
        créditos por intento, o retocarla a mano) y fui por la gratis.
      - **Qué se hizo, sin créditos** (`race_pose` y `POSTURA` en `tools/tiny3d/meshy_pesos.py`; corre después de
        cerrar el ciclo): cuadro por cuadro y en el espacio del mundo, la cadera baja 0,14 largos de pierna, se
        corre 0,05 hacia atrás y se inclina 8 grados; la columna se echa adelante 6 + 7 + 7 más (28 en total, sobre
        los 30 que ya traía); el cuello y la cabeza devuelven todo menos 10, así sigue mirando al frente; **las
        piernas se vuelven a calcular** (dos huesos, por el teorema del coseno, con la rodilla hacia donde
        apuntaba) para que cada pie quede donde estaba y con su misma orientación: el patín pisa igual y la rodilla
        se dobla más (de 117 a 92 grados); el recorrido de cada pie alrededor de su lugar medio se agranda por 1,35
        (el empujón más largo) y los pies van un 5 % más abiertos; los brazos cuelgan (devuelven en el hombro el
        80 % de la inclinación), su vaivén se multiplica por 2,4 y el codo se flexiona de 18 grados con el brazo
        atrás a 70 con el brazo adelante (bombea). Como cada cuadro sale solo de su pose, el ciclo sigue cerrado.
      - **Para ajustar la postura sin correr la cadena:** scratchpad `patina/previa.sh <carpeta> ['{"baja": 0.2}']` (desde la 0.28.3 parte de una copia sin postura: ver esa build)
        (aplica la postura en memoria al cuerpo ya armado, `tiny_meshy4_pesos.glb`, y saca una hoja de atrás, de
        costado y de tres cuartos: un minuto; con `PAT_SIN=1`, como está). Primero la probé con 48 grados de
        inclinación: quedaba como patinadora de velocidad, pero de atrás, que es como se ve en el juego, casi no
        se le veía la cabeza.
      - **La cadena** (como siempre): `v10/corre4.sh` (el pelo cerró el ciclo recién a la tercera pasada, con la
        amortiguación por 1,69), `patina/skins_todas.sh` (los seis conjuntos, 5 minutos cada uno),
        `build_assets.py --carrera`, importar, y otra vez las dos cosas.
      - **Lo que costó una vuelta:** (1) al rehacerse los .glb, Godot volvió a sacar sus texturas y cinco mapas de
        relieve quedaron con otros ajustes de importación (`compress/normal_map=0`, sin `roughness`): se
        devolvieron con `git checkout` a como iban y se reimportó. (2) **El APK salió con 6 MB de más: eran las
        imágenes de la página de presentación, que estaban en `build/` y Godot las había importado como si fueran
        del juego.** Ahora `build/` lleva un `.gdignore` (ver Android). Lo encontró comparar, archivo por
        archivo, el APK nuevo con el anterior.
      Probado en la PC (20:9): los seis conjuntos juntan los rollers a los 13 m y patinan con la animación nueva
      (`patina: true`); Experta entera con el piloto (llegó sin chocar; patinó de los 13 a los 120 m; 1.120 puntos,
      como antes); los gestos (`--autoplay=3`) y el chequeo sin ventana, sin errores. CPU: entre 15 y 63 %, salvo
      dos conjuntos en Blender, 72 y 73 % (con Chrome activo), y la simulación del pelo, 104 %, con
      `realesrgan-ncnn-vulkan` arriba de todo en el pico (no lo lancé yo); las exportaciones, 52 y 54 %. Sin
      créditos.
      **Sin instalar ni medir en el celular** (lo pendiente de la 0.28.0 y la 0.28.1 sigue en pie). **Sin
      probar:** nada con el dedo. Queda: con la cámara de atrás y arriba se notan más los empujones que el
      agachado; el ritmo de la animación no se tocó (`PATINA_RITMO` 0,62); el video de la Carrera de la página de
      presentación está cortado antes de los rollers (se grabó con la animación vieja).
- [ ] **Build 0.28.1 (21/12/2026, guardada en `build/tiny-debug-0.28.1.apk`, 248,7 MB, código 66; sin
      instalar: el celular se había desenchufado): la 0.28.0 con la luz nueva de los modelos de los lugares.** Pedido
      de Ezequiel de ese día, mientras se medía la 0.28.0: "Siento que todo tiene una iluminación básica, puede ser?
      Lo noto cuando comparo las imágenes boceto que armaste contra los modelos in game". Tenía razón. Láminas:
      `docs/carrera_luz_modelos.jpg` (el diseño, antes y ahora de doce modelos) y `docs/carrera_luz_juego.jpg` (el
      juego corriendo, antes y ahora, en cuatro lugares).
      - **Qué era.** El material de los modelos lleva apagados la luz ambiente y los reflejos del motor (los shaders
        de los lugares hacen su propia cuenta) y esa cuenta era un solo degradé entre dos colores fijos del lugar,
        el de sombra y el de sol, más un brillo de 0,14: sin sombra en los huecos, sin luz de cielo ni rebote del
        piso, sin borde de luz. Las texturas de Meshy vienen sin sombreado (`remove_lighting`), así que nada lo
        reponía. Y el color de sombra del lugar teñía todo: en el Mar el cofre crema se veía violeta y el ánfora,
        gris. En la 0.27.x había igualado la saturación y la claridad promedio con los diseños, y con eso no
        alcanzaba: medido ahora, al juego le faltaban las sombras (el 10 % más oscuro de cada pieza, 0,59 a 0,70
        donde el diseño tiene 0,51 a 0,62).
      - **Qué se hizo, todo gratis.** (1) **La oclusión de cada modelo horneada en sus vértices**
        (`tools/tiny3d/lugares_ao.py`, ver la tabla): 97 modelos (Dulces 22, Mar 27, Nieve 15, Parque 20, Playa
        13), medio segundo cada uno; va al color de los vértices del .glb del juego (4 bytes por vértice: no
        cuesta textura ni memoria que se note). (2) **`luz_modelo` nueva** (`lugar.gdshaderinc`): lo que no
        recibe sol toma luz de cielo por arriba y un rebote más tibio y más bajo por abajo; la sombra lleva el
        color del propio material (los canales fuertes quedan, los débiles bajan: sombras de color, no grises);
        en los huecos (`aire`) entra menos luz y la que entra viene rebotada del material: más oscuro y más
        saturado; la franja donde termina la luz, más cálida; un brillo ancho y otro fino, casi blancos; y un
        borde de luz del lado del cielo. El color del lugar tiñe a los modelos solo un 30 % (`modelo_tinte`).
        (3) **Valores por lugar**, medidos contra sus diseños (`DEFS`): la saturación de siempre pasó a 0,74
        (`VIVEZA_MODELO`); el Mar lleva 0,87 (su luz verdosa apaga los colores cálidos); el Parque y la Playa,
        huecos al 80 % y 15 % más de luz en la sombra; Dulces, huecos al 55 %, 26 % más de luz en la sombra y
        brillo por 1,8 (sus diseños son claros y brillosos, de golosina); Nieve, saturación 0,86, huecos al 75 %,
        28 % más de luz en la sombra, sol por 0,95 y brillo por 0,6 (los blancos se quemaban).
      - **Medido contra los diseños** (promedio de 13 a 21 piezas por lugar; saturación, claridad, claridad del
        10 % más oscuro y del 10 % más claro; diseño | antes | ahora). Mar: 0,40 0,78 0,51 0,95 | 0,34 0,78 0,59
        0,91 | 0,40 0,77 0,51 0,94. Parque: 0,37 0,83 0,62 0,96 | 0,40 0,85 0,70 0,98 | 0,38 0,82 0,61 0,96.
        Dulces: 0,41 0,82 0,61 0,96 | 0,44 0,83 0,62 0,97 | 0,42 0,81 0,57 0,96. Nieve: 0,46 0,70 0,37 0,93 | 0,41
        0,74 0,38 0,98 | 0,46 0,71 0,34 0,95. En Dulces y en Nieve lo más oscuro quedó 0,03 a 0,04 más hondo que
        en el diseño, a propósito: con las sombras tan claras como las del diseño, los huecos casi no se leían. La
        Playa no se midió pieza por pieza (`--piezas` compara con las piezas armadas a mano, y la Playa no
        tiene): lleva los valores del Parque, que tiene la misma luz de día, y se miró en el juego.
        Herramientas (scratchpad `luz/`): `medir.py <lugar> <carpetas de capturas> -- <piezas>` (la misma regla de
        recorte del fondo para el diseño y para el juego), `tres.sh <carpeta> ["lugares"]` (captura con `--piezas`
        y mide; con `LUZ="--luz=..."` prueba valores sin tocar el código), `hoja.py` y `lamina.py`.
      - **Dónde se nota:** sobre todo en el Mar (los colores volvieron a ser los del diseño y aparecieron los
        surcos y los huecos). En el Parque, Dulces, Nieve y la Playa el cambio es más fino: los pliegues, lo de
        abajo de cada cosa y el brillo. En el juego corriendo se ve en lo que pasa cerca.
      - **Lo que costó una vuelta cada cosa:** (1) la primera versión (el tinte del lugar al 55 %, sin tocar la
        saturación) arregló los brillos y casi nada más. Lo que destrabó fue medir cuatro números por pieza contra
        su diseño, no mirar. (2) Un solo juego de valores no sirve para todos los lugares: los diseños de Dulces y
        del Parque (sobre fondo blanco) son más claros que los del Mar (fondo gris) y la luz de cada lugar apaga o
        levanta colores distintos; bajar el tinte al 30 % acercó a los tres y el resto va por lugar. (3) El
        medidor recortaba el fondo solo en el diseño (lo blanco de una pieza se iba con el fondo blanco) y en el
        juego contaba todo: el diseño daba más saturado de lo que es. La misma regla en los dos. (4)
        `build_assets.py --lugares` borra las texturas que Godot sacó de cada .glb cuando el .glb cambia; acá la
        textura no cambiaba y volver a importarlas eran dos pasadas de 97 texturas de 2048 px. Se recuperaron con
        git (`git ls-files -d -z | xargs -0 git checkout --`) antes de importar y Godot reimportó solo los
        modelos. **Cuando cambia el .glb y no su textura: recuperar las texturas borradas antes de importar.**
        (5) Para comparar con el código anterior usé `git checkout --` sobre un archivo con cambios sin commitear
        y deshice un cambio mío (visto y repuesto enseguida). **Para volver atrás un rato: `git stash push --
        <archivos>` y `git stash pop`, con una copia de resguardo.**
      Probado en la PC (20:9): las piezas de Mar, Dulces, Parque y Nieve una por una (`--piezas`); el juego
      corriendo en los cinco lugares con modelos; el modo libre 70 s (parque, playa y Dulces: dos puestos); el Mar
      sin modelos (las piezas armadas a mano, como antes); el renderer de respaldo en Dulces y el chequeo sin
      ventana (solo el aviso intermitente de siempre al cerrar). Armar los modelos al elegir un nivel tarda lo
      mismo que con el código anterior (104 a 120 ms contra 112 a 123, medidos en el mismo rato). Sin errores.
      CPU: entre 14 y 60 %, salvo la importación de los modelos, 70 % (Godot con 3 núcleos y Chrome), y la captura
      larga del modo libre, 78 % (Chrome, dos veces entre lo más activo); la exportación, 65 %. Sin créditos.
      **Sin instalar ni medir en el celular.** El shader de los modelos hace más cuentas por pixel y Dulces y el
      Mar ya iban a 18,2 a 18,4 ms por cuadro: hay que medirla contra la 0.28.0 en el mismo momento (Parque,
      Dulces, Mar, Nieve y el modo libre). Si cuesta, lo primero para sacar es el brillo fino y el borde de luz, o
      pasar la luz de cielo y rebote al vértice; la oclusión no cuesta (ya viaja en el color de los vértices).
      **Lo que no cambió** (él dijo "todo"; esto fue solo lo que comparaba, los modelos): el piso (camino y
      terreno), Tiny, las piezas armadas a mano (el Bosque y el Show enteros, la baranda, la pelota) y lo que se
      junta. No hay resplandor de pantalla (glow) ni oclusión en tiempo real: en el celular cuestan, sin probar.
      Ideas sin hacer: una sombra de contacto suave debajo de cada cosa (los diseños la tienen), la misma luz para
      las piezas armadas a mano, y pedirle a Meshy los mapas de relieve y de brillo de cada modelo (créditos).
      **Falta rehacer las capturas del README** que muestran la Carrera con modelos, cuando la luz quede aprobada.
- [ ] **Build 0.28.0 (21/12/2026, guardada en `build/tiny-debug-0.28.0.apk`, 247,8 MB, código 65; en el
      celular de Ezequiel desde el 21/12/2026): la 0.27.4 más los rollers de la Carrera.** Pedidos de Ezequiel de ese día: "También agreguemos rollers como un objeto que nos
      podemos encontrar en el juego de carrera, y que duplique los puntos pero que tiny vaya mucho más rápido", "y con
      un efecto de velocidad, hay que animarla andando en rollers", "y hay que hacer el modelo de rollers" y, a mi
      pregunta de si Diseño tenía un dibujo para hacerlos iguales: "diseñá vos". Lámina: `docs/carrera_rollers.jpg`;
      GIF: `docs/carrera_rollers.gif`.
      - **En el juego** (lo que no es cita suya es decisión mía, y se puede cambiar): un par de rollers por carrera,
        flotando y girando con destellos, entre el 12 y el 30 % del recorrido y en un lugar despejado (en el modo
        libre, en el primer tramo y después en la mitad de los tramos). Al juntarlos Tiny se los pone con un saltito
        y patina: va 1,5 veces más rápido (`ROLLERS_VEL`, sin pasar de 13,5 m/s: `ROLLERS_VEL_MAX`) durante 8 s
        (`ROLLERS_DURA`) y **cada monedita cuenta por dos**, también en el contador (`ROLLERS_VALE`; el corazón que
        sobra, lo mismo). Arriba, debajo de la barrita, aparece un "x2" rosa con un aro turquesa que se va vaciando
        (`Multi`: sin números ni cuenta regresiva; al final late). **El efecto de velocidad:** la cámara se aleja
        apenas (25 cm) y abre el ángulo (3,5°), salen rayitas blancas y lilas del medio hacia los bordes de la
        pantalla (`Rapido`: un solo dibujo de 36 líneas, no tapa ni a Tiny ni el camino), los patines dejan una
        estela de brillitos rosas, turquesas y amarillos (`CarreraTiny._armar_estela`, 30 partículas con
        `estela.gdshader`), y lo que flota en el aire viene más rápido (ya seguía a la velocidad).
        Chocar cuesta una vida como siempre y los rollers siguen puestos; al ponérselos hay 0,9 s sin chocar; se los
        saca al llegar o al quedarse sin vidas; cuando se terminan solos suena "pop". Saltar y deslizarse andan igual.
        Sonido nuevo, gratis: `rollers` (`make_audio.py rollers`; no lo escuchó nadie).
      - **Los patines** (diseño mío, con la paleta de Tiny): botita blanca con puntera y talón rosa chicle, cordones
        lilas con moño, un corazón rosa, planchuela lila, cuatro ruedas turquesa con el centro amarillo y freno rosa.
        Meshy: la imagen (`meshy_escena.py comun/rollers imagen`, 9), el modelo con Image to 3D ultra y textura 4K
        (`meshy_ropa.py rollers modelo`, 35: 2,2 millones de triángulos) y la malla rehecha a 9 mil con la textura
        horneada otra vez (`rollers remalla`, 5). `tools/tiny3d/rollers_modelo.py` lo deja parado y orientado, y
        `build_assets.py --lugares` a su tamaño de verdad (25 cm de largo, 22 de alto): `assets/carrera/comun/
        rollers.glb`. **Su textura es de 4096 px y va así** (las texturas no se achican): en la PC, con `--cuenta`,
        el Parque pasó de 689 a 785 MB de texturas (unos 96 MB más, mientras la Carrera está abierta); **sin medir
        en el celular**, donde el modo libre ya llegaba a 2.040 MB. En el APK pesa 1,3 MB. Lo que se junta en el
        camino es el par, armado en el juego con dos copias del mismo modelo a 2,3 veces su tamaño. **Colores,
        medidos contra el diseño** (regla de los modelos): la textura que horneó Meshy vino más saturada (rosa 0,57,
        turquesa 0,78, lila 0,44; el diseño, 0,39, 0,53 y 0,33), y el shader del calzado además la subía un 22 %;
        ahora ese shader y el de lo que se junta tienen `viveza` (los patines puestos van con 0,72 y el par del
        camino con 0,78): puestos miden 0,42, 0,44 y 0,33.
      - **Puestos:** uno atado a cada pie (`BoneAttachment3D` al hueso del pie; centrado entre el tobillo y la base
        de los dedos, mirando hacia donde mira el pie, con su base 8,6 cm debajo de la planta: `ROLLERS_PLANTA`), y
        todo el modelo sube eso. Reemplaza al calzado del conjunto mientras dura (zapatillas o botas: se esconden; la
        máscara del cuerpo ya escondía el pie que iba adentro y la caña del patín tapa hasta donde llegaba). La
        bailarina, que no lleva calzado modelado, lo usa 16 % más grande (`ROLLERS_DESCALZA`): si no, le asomaban los
        dedos por la puntera. La Carrera los deja armados y escondidos al largar (`alistar_rollers`) y el mundo
        retiene el modelo: al juntarlos no hay nada que cargar ni que crear.
      - **La animación de patinar** (rehecha en la 0.28.2: parecía que paseaba)**.** Meshy "Text to Motion" (docs.meshy.ai/en/api/text-to-motion): `POST
        /openapi/v1/text-to-motion` con `prompt` (hasta 400 caracteres), `duration` (2 a 10 s) y `mode` (`prime`, 10
        créditos; `swift`, 3); se le aplica al esqueleto con `POST /openapi/v1/animations` y `{"rig_task_id",
        "motion_task_id"}` (3 más; el clip sale con el nombre `retarget_clip`, a 24 cuadros por segundo; Meshy guarda
        el movimiento 3 días). Con `python tools/tiny3d/meshy_anim.py 4 --movimiento <nombre> <segundos> "<texto>"`.
        Hizo falta un esqueleto nuevo (5; el del 02/12 había vencido; el nuevo, del 21/12, vence el 24/12). **Dos
        intentos (26 créditos):** el primero (6 s, "roller skating") salió arrastrando los pies, encorvada y lenta
        (0,35 m/s): quedó en `tiny_meshy4_patina_descartada.glb`; el segundo, pidiendo zancadas anchas de patinadora
        de velocidad, la cabeza alta y los brazos acompañando (5 s), es el que va. **No viene como ciclo ni en el
        lugar:** arranca de parada con un empujón de costado y hace una ese. En `meshy_pesos.py`: `CICLO` (el tramo
        que pasa a ser el ciclo: del segundo 3,7083 al 4,7083, un empujón con cada pierna; lo elige mirando el
        scratchpad `patina/ciclo.py`, que compara la pose y la velocidad de cada articulación entre todos los pares de
        cuadros: ese es el que mejor cierra de los que van derecho, 3,9 cm de diferencia media), `crop`,
        `straighten` (el cuerpo venía girado 14,3° todo el movimiento: se endereza girando la cadera alrededor de la
        vertical), `in_place` (como las demás), `center` (un tramo recortado arranca donde estaba) y `close_cycle`
        (los últimos 7 cuadros se acercan al primero). El pelo la simula como un ciclo con aire de 5 m/s
        (`meshy_pelo4.py`: `CYCLES`, `SPEED["patina"]`). En los conjuntos: `ROPA_ACCIONES=...,desliza,patina`
        (scratchpad `patina/skins_todas.sh [conjuntos]`: unos 5 minutos cada uno, 25 los seis). En el juego va a 0,62
        de la velocidad (`PATINA_RITMO`, entre 0,85 y 1,35: un empujón cada 0,4 a 0,6 s).
      - **Meshy, los rollers: 80 créditos** (9 + 35 + 5 el patín; 5 el esqueleto; 13 + 13 los dos movimientos).
        **Quedan 102 (69 del mes + 33 fijos) hasta el 21/01/2027.** Entró como calzado ("No importa el consumo de
        créditos", informando después). `BUDGET` de `meshy_escena.py`: 3.918.
      - **Lo que costó una vuelta cada cosa:** (1) alivianando en Blender el modelo como salió, la bota quedaba con
        rayitas oscuras, como porcelana rajada (al juntar triángulos, sus UV cruzan de una isla de la textura a otra):
        se arregló con la malla rehecha por Meshy. (2) Primero les dejé las botas a los conjuntos que las llevan
        (galaxia y color) y les sumé debajo solo la planchuela con las ruedas: quedaban como botas subidas a una
        tablita, con el borde del corte roto; todos usan el patín entero y no se nota ningún hueco en la pierna. (3)
        La estela eran estrellas amarillas de 17 cm que venían hacia la cámara y tapaban la pantalla, y alguna negra:
        un `Gradient` al que se le ponen los colores antes que los lugares se queda con sus dos puntos de fábrica,
        negro y blanco (**primero `offsets`, después `colors`**). Y después, un punto negro a los pies justo al
        ponérselos, que duraba cuatro cuadros: al prender una `CPUParticles3D`, las partículas que todavía no largó
        se dibujan un instante todas juntas en su origen, sin color (negras). Ni armarla antes ni dejarla emitiendo
        escondida lo sacó (escondida no avanza); lo sacó dibujarla con un shader propio que no dibuja una partícula
        negra (`estela.gdshader`). Lo encontró contar pixeles casi negros cuadro por cuadro, no mirar la hoja. (4) La textura del patín es un .png y
        `lossy_3d_textures` solo miraba los .jpg: habría ido sin pérdida al APK (12 MB) y Godot la habría pasado sola
        a comprimida para la placa; ahora también toma los `*_Image_*.png` de las carpetas de la Carrera. (5) **Un
        `Path.write_text(..., newline=...)` con el valor mal escrito deja el archivo vacío antes de fallar** (me pasó
        con `meshy_pesos.py`, 3.700 renglones: se recuperó con `git checkout` y se volvió a aplicar el parche). (6)
        Mirando solo cada 8 cuadros elegí primero un tramo en el que patinaba cruzada, a 49° de hacia donde miraba:
        hay que mirar el rumbo de la cadera además de por dónde avanza.
      Probado en la PC (20:9): el piloto junta los rollers a los 13 m y patina (`patina: true`) con los seis
      conjuntos; Fácil entera (llegó sin chocar; patinó de los 13 a los 86 m; 11 moneditas, 810 puntos) y Experta
      entera (llegó sin chocar; de los 13 a los 119 m, a 13,5 m/s; 1.120 puntos); sin hacer nada, pierde las tres
      vidas a los 80 m y se los saca ahí; el modo libre con el piloto codicioso (los rollers a los 47 m: van al azar);
      el calce de cerca en LUCY_TEEN, ADVENTURE, galaxia y bailarina (`--rollers --mini`); los gestos
      (`--autoplay=3`: todo como antes), el festejo del Memotest y el chequeo sin ventana. Sin errores. CPU: entre 9
      y 55 %; la exportación, 54 %; rehaciendo el conjunto "color" en Blender marcó 169 %, con otro programa arriba
      de todo en el pico (`realesrgan-ncnn-vulkan`, que no lancé yo; Blender iba limitado a 6 núcleos).
      **Instalada y medida en el celular el 21/12/2026** (Ezequiel: "Ya está enchufado"; scratchpad `cel028/m.sh`,
      copia de `cel027/m.sh`; 34 s con el piloto y LUCY_TEEN; sin errores en el registro). La 0.27.4, que era la que
      tenía, medida minutos antes (mediana de ms por cuadro; memoria total y, entre paréntesis, la de video;
      0.27.4 → 0.28.0): Parque 17,2 → 17,2 y 1.623 (1.171) → 2.000 MB (1.429); Dulces 18,8 → 18,4 y 1.888 (1.440) →
      1.896 MB (1.434); Mar 19,0 → 18,2 y 1.891 (1.443) → 2.157 MB (1.694). **La fluidez no cambió; la memoria sube
      un bloque de 256 MB en el Parque y en el Mar** (la textura del patín, de 4096 px, hace pedir otro bloque; en
      Dulces entró en el que ya había). El modo libre con la 0.27.4: 2.132 a 2.140 MB (video 1.683 a 1.688). En el
      Parque el piloto juntó los rollers a los 60 m (`patina: true`) y no hubo ningún cuadro de más de 60 ms al
      ponérselos. Entrando directo a un nivel con una opción de prueba, el segundo cuadro largo de la entrada pasó de
      0,5 a 0,63 s a 1,05 a 1,14 s (ahí se cargan el patín y su textura; desde el menú eso va detrás del telón: sin
      medir así).
      **El celular se desenchufó a mitad de la tanda** (Windows dejó de verlo). Quedó con la 0.28.0 y sin
      `prueba.txt` (la última prueba había terminado y limpiado; las siguientes no llegaron a arrancar). **Falta
      ahí:** la carrera con los rollers puestos casi todo el tiempo (`m.sh carrera <etiqueta> <nivel> 34
      "--rollers=25"`: Parque, Dulces y Nieve, que es donde va a 13,5 m/s), la memoria del modo libre con la 0.28.0
      (`m.sh libre <etiqueta> 104`) y **comparar sus archivos** (`cel028/m.sh fin`; el resguardo de antes de empezar
      está en el scratchpad `cel028/antes/`). Ese día él había jugado a las 13:14: su récord del modo libre quedó en
      11.880 puntos y 35 puestos (le queda fácil: dato para cuando se ajuste la dificultad). **Sin probar:** nada con
      el dedo (si 1,5 veces más rápido se puede manejar en Difícil y Experta, si 8 s es poco o mucho, si se entiende
      el "x2") y el sonido.
      Queda: el patín es rígido con el pie (no dobla en la punta); en la espera o el festejo no los lleva (se los
      saca al llegar); el par del camino no hace sombra; los patines no tienen todavía miniatura ni lugar en "mis
      récords". Ideas sin hacer: que las ruedas giren, un sonido de rodar mientras duran, más rollers en las
      carreras largas.
- [ ] **Build 0.27.4 (21/12/2026, guardada en `build/tiny-debug-0.27.4.apk`, 245,6 MB, código 64; en el celular de
      Ezequiel desde ese día): la 0.27.3 con los anuncios de verdad.** OK de Ezequiel: "Ok para el SDK".
      - **Qué trae:** el plugin de Android `TinyAnuncios` (ver la tabla, `scripts/anuncios.gd`) con el SDK de
        anuncios de Google (`com.google.android.gms:play-services-ads:25.6.0`, lo bajó Gradle; para compilar el
        plugin, `tools/tiny_android/build.py` usa `play-services-ads-api-25.6.0`, que es donde están las clases).
        Antes de iniciar la biblioteca le pone a todos los pedidos trato de chicos y contenido G
        (`setAgeRestrictedTreatment(CHILD)`, `setMaxAdContentRating(G)`); carga un anuncio recompensado y vuelve a
        cargar otro cada vez que se cierra uno. `addons/tiny_android/export_plugin.gd` suma la biblioteca, el id de
        la app en el manifiesto (`com.google.android.gms.ads.APPLICATION_ID`: el de muestra de Google mientras la
        opción `tiny_android/admob_app_id` esté vacía), `DELAY_APP_MEASUREMENT_INIT` y saca los permisos del
        identificador de publicidad (`AD_ID` y los `ACCESS_ADSERVICES_*`).
      - **El APK ya no es "sin permisos":** la biblioteca de anuncios suma INTERNET, ACCESS_NETWORK_STATE, WAKE_LOCK
        y FOREGROUND_SERVICE, y un componente que arranca solo (`MobileAdsInitProvider`). Hay que decirlo en la
        ficha y en la política de privacidad antes de publicar (ver `docs/play/ficha.md`, "Lo que cambia").
        Pesa 10 MB más que la 0.27.3. Sin mirar todavía: si `DELAY_APP_MEASUREMENT_INIT` hace lo que dice.
      - **Probado en su celular** (Ezequiel: "Desbloqueado"; scratchpad `cel027/anuncio.sh <etiqueta>`, que corre
        Fácil con el piloto que no hace nada y `--seguir`; después `anuncio.sh fin`; avisado antes de qué iba a ver).
        Del registro: `Completed initialization for Godot plugin TinyAnuncios`; `anuncios: plugin iniciado · anuncio
        de prueba`; `TinyAnuncios: biblioteca de anuncios iniciada (trato de chicos, contenido G)`; a los 4,5 s de
        abrir, `anuncios: hay uno listo`; sin vidas a los 92 m, el botón se tocó solo, salió el anuncio de prueba
        de Google ("Anuncio de prueba", "Recompensa en 5 s") y a los 21 s `carrera: volvió del anuncio · lo miró
        entero` y `carrera: sigue a los 92 m con 3 vidas` (yo no lo cerré: se cerró solo o lo cerró él); dos
        segundos después ya había otro anuncio listo; perdió de nuevo a los 161 m y el botón no se ofreció. Sin
        errores. La biblioteca avisa que no hay Firebase (no hace falta) y deja en `files/` un archivo suyo,
        `phenotype_storage_info`: no es de las pruebas, no se toca.
      - **La 0.27.3 medida ahí, antes de instalar esta** (`cel027/m.sh`, 30 s con el piloto y LUCY_TEEN; ms por
        cuadro y memoria total; sin errores): Parque 17,0 (16,7 a 18,8; 1.528 MB); Playa 16,9 (1.269 MB); Dulces
        18,3 (17,7 a 20,4; 1.793 MB); Nieve 18,3 (1.531 MB); Mar 18,7 (18,2 a 19,2; 1.787 MB). **El Parque volvió a
        los 60 cuadros por segundo con sus modelos** (la 0.27.0 daba 25,0 y la 0.27.2, 20,4) y Dulces va mejor que
        con la 0.26.2 (20,7). El modo libre, 104 s (parque, playa, Dulces, bosque, mar, nieve; pasó cuatro
        puestos): la memoria llega a 2.030 a 2.042 MB (video 1.663) y se queda ahí, como con la 0.25.1 (2.025); los
        modelos de cada lugar llegaron antes que su puesto.
      - Sus archivos (`ajustes.cfg`, `carrera.cfg`, `records.cfg`): iguales byte por byte al terminar
        (`cel027/m.sh fin`). CPU: la exportación marcó 75 % (java, con Chrome y la app de Claude activos).
      **Sin probar:** el deslizamiento de un carril por vez con el dedo; el anuncio tocando el botón con el dedo.
      **Con esta build instalada, cuando él pierde en la Carrera le aparece el botón y un anuncio de prueba de
      Google.**
- [ ] **Build 0.27.3 (21/12/2026, `build/tiny-debug.apk` = `build/tiny-debug-0.27.3.apk`, código 63; estuvo en el
      celular de Ezequiel ese día y se midió ahí: ver la 0.27.4).** Todo lo del 21/12 (ver las dos entradas de abajo):
      el botón de mirar un anuncio para seguir (escondido: todavía no hay SDK), los sonidos de fondo (solo la playa,
      provisorio), el Parque y el Mar con modelos, el material nuevo de los modelos, y además, de esa tarde:
      - **El deslizamiento, un carril por vez** (Ezequiel: "Otra cosa que tenemos que modificar urgente, es la
        sensibilidad con la que se desliza Tiny [...] Hoy un swipe la hace mover 2 carriles al mismo tiempo casi, es
        muy sensible, debería ser o un carril a la vez o ser muuy largo el swipe para que se mueva 2 carriles").
        Cada 55 px de diseño contaban otro paso (`DESLIZ`): un gesto normal eran varios. Ahora el primer movimiento
        de un gesto sale a los 55 px y, sin levantar el dedo, el siguiente pide 400 más (`DESLIZ_OTRO`, unos 2,6 cm
        en su celular; `_pasos`). Probado en la PC con `--autoplay=3`: un deslizamiento de 300 px, un carril; uno de
        830, dos. **Sin probar con el dedo.**
      - **Las sombras y el peso, medido en su celular** (`cel027/m.sh carrera <etiqueta> <nivel> [segundos]
        ["opciones"]`; 28 a 34 s con el piloto y LUCY_TEEN; ms por cuadro; el control, "todo como antes" con la misma
        build, dio 16,7 al final: el celular no se calentó).

        | | 0.26.2 | 0.27.0 | 0.27.1 | 0.27.2 |
        |---|---|---|---|---|
        | Parque (Fácil) | 16,8 | 25,0 | 20,5 | 20,4 |
        | Dulces (Difícil) | 20,7 | 23,1 | 20,8 | 18,9 |
        | Mar | (a mano) | 23,7 | 20,7 | 19,6 |

        La 0.27.0 era lo del mediodía tal cual (modelos, mapa de sombras de 4096 con filtro suave bajo, Tiny haciendo
        sombra con sus mallas). **Qué frenaba, con las variantes del Parque en la 0.27.0:** como antes (sombras viejas,
        sin modelos) 17,0; sin modelos y con las sombras nuevas 19,0 (mapa de 2048 con filtro suave 17,5; de 4096 con
        filtro duro 17,8); **con modelos y sin sombras 17,8**; con la mitad del decorado 21,3. O sea: los modelos a la
        vista casi no costaban; costaba dibujar todo otra vez para las sombras (986 mil triángulos, 450 mil de ellos
        Tiny) y el mapa grande. En la 0.27.2 (Parque): sombras duras 18,5; filtro "muy bajo" 19,4 y 21,5 (dos pasadas:
        cerca del límite la medición baila un par de ms); sin sombras 18,5; "muy bajo" con la mitad del decorado 16,8;
        "muy bajo" con el detalle recortado a 6 px 18,6. **El filtro suave se paga por pixel**: con modelos, 2 ms el
        "bajo" y 1 ms el "muy bajo". Memoria: Parque con modelos 1.537 a 1.595 MB (video 1.165); Dulces 1.790; Mar
        1.788 a 1.808 (video 1.415 a 1.426), como Dulces. **El modo libre con el Mar, sin medir.**
      - **Lo que se hizo por eso** (0.27.1 a 0.27.3): (1) **la silueta de la sombra de Tiny** (`CarreraTiny.SILUETA`,
        `_armar_silueta`): con sol, sus mallas ya no hacen sombra; la hacen 12 cápsulas y 5 bolas atadas a sus huesos
        (`BoneAttachment3D`, solo sombra: unos 2 mil triángulos en vez de 450 mil). Con el filtro suave se ve igual o
        más limpia (`--sin=silueta` para comparar). (2) El decorado a más de 8 m del camino a la izquierda o 5 a la
        derecha no hace sombra. (3) En el celular, mapa de 2048 (lo de fábrica) con filtro suave "muy bajo"
        (`soft_shadow_filter_quality.mobile=1` en `project.godot`; se ve casi como el "bajo": un tramado fino en el
        borde); el mapa cubre 28 m. (4) **Niveles de detalle**: los modelos de los lugares y Tiny con sus conjuntos
        se importan con ellos (`light_glb_import(..., lods=True)`); la vista de la Carrera usa
        `mesh_lod_threshold` = `LOD_PX` (4 px; `--lod=<px>`), Tiny sus mallas con 1 px (`CarreraTiny.LOD`,
        `lod_bias`; `--tinylod=<px>`, 0 = malla entera; los mechones finos nunca), y las piezas de receta heredan los
        niveles del modelo (`_lods_de`, con `RenderingServer.mesh_get_surface`). Comparada a tamaño de celular, Tiny
        se ve igual. (5) El Parque con modelos lleva el 60 % del decorado (`DENSIDAD_MODELOS`). En la PC, a 477 px:
        629 mil triángulos a la vista y 128 mil en las sombras (eran 1.465 y 986). Medida después (ver la 0.27.4): el
        Parque quedó en 17,0 ms.
      - APK: 235 MB (la 0.26.2, 209). Compilaciones: CPU entre 38 y 64 %. Sus archivos (`ajustes.cfg`,
        `carrera.cfg`, `records.cfg`), resguardados antes de empezar en el scratchpad `cel027/antes/`; **falta
        compararlos al terminar** (`cel027/m.sh fin`).
- [ ] **Pedidos del 21/12/2026, mientras se trabajaba en los anuncios** (Ezequiel): "ya recargué los créditos de
      Meshy, completemos todos los modelos que falten y mejoremos las sombras que se ven feas o flojas, sobretodo la
      de tiny"; "También agreguemos rollers como un objeto que nos podemos encontrar en el juego de carrera, y que
      duplique los puntos pero que tiny vaya mucho más rápido", "y con un efecto de velocidad, hay que animarla
      andando en rollers", "y hay que hacer el modelo de rollers".
      - **Meshy, ese día:** saldo 2.033 (2.000 del mes, que se renuevan el **21/01/2027**, y 33 fijos). Lo que
        faltaba: Parque 20 (780), Bosque 13 (507), Show 13 (507) y Mar 27 (1.053) = 2.847, más los rollers: **no
        alcanza para todo.** Pedido el **Parque entero: 789** (180 las 20 imágenes, 9 la de la torre repetida, que
        vino con un paisaje de fondo, y 600 los 20 modelos); salió todo a la primera salvo esa imagen. **Quedan 1.244
        (1.211 del mes + 33 fijos).** `BUDGET` de `meshy_escena.py`: 2.817, completo. Lámina de las imágenes:
        `docs/carrera_parque_disenos.jpg`. Los modelos están en `art_source/carrera/parque/<cosa>/modelo.glb`
        (**solo en esta PC**). **Ya están en el juego 18 de los 20** (en la PC; sin compilar ni medir en el
        celular): `LUGARES_COSAS["parque"]` con las medidas de las piezas armadas a mano (`medidas_piezas.json`
        ahora las trae), `assets/carrera/parque/`, y en `CarreraLugar.RECETAS["parque"]` las variantes: regalos,
        árboles y casitas en rosa (como vino), turquesa (matiz 0,57) y lila (0,83), y los dos globos aerostáticos
        del mismo modelo, a la deriva (`DERIVAN`). La torre vino angosta y con la estrella de costado: va estirada
        1,15 y girada -35°. Las mariposas siguen armadas a mano. **Los banderines y el arco de la llegada no se
        usan todavía:** los arma `CarreraMundo` para todos los lugares (el arco del modelo es más angosto que el
        camino: habría que estirarlo). Comparación pieza por pieza: `docs/carrera_parque_modelos_antes_ahora.jpg`.
        **Ojo, pesa:** con los modelos el Parque dibuja 1.465 mil triángulos a la vista y 986 mil en las sombras
        (armado a mano, 770 y 560; Dulces, 1.300 y 920, que en su celular va a 20,5 ms por cuadro) y 689 MB de
        texturas en la PC (255 de base). Es Fácil, el primer nivel: **antes de darle una build hay que medirlo en
        el celular** y, casi seguro, bajarle triángulos: niveles de detalle en los modelos (hoy se importan sin, y
        las piezas de receta se arman en el juego), que lo de lejos no haga sombra, o menos decorado. En las
        variantes, el matiz corre todos los colores (el árbol turquesa queda con el tronco azul).
        Lo que sigue, a decidir con él porque no alcanza:
        rollers (unos 100), Bosque y Show (1.014) y dejar el Mar para la renovación; las descripciones de Bosque,
        Show y Mar todavía no están escritas en `COSAS`.
      - **El orden que fijó Ezequiel ese día** (a mi pregunta de si pedía rollers, Bosque y Show y dejaba el Mar
        para enero): "El Mar quiero que sea el primero y el más completo, después bosque y rollers y después show".
        **Mar pedido entero: 1.062** (243 las 27 imágenes, 9 la de la medusa repetida, que vino con corales y
        piedritas debajo y en el juego flota, y 810 los 27 modelos). `COSAS["mar"]` y `MUNDOS["mar"]` (fondo gris
        claro: hay piedra crema y nácar, que sobre blanco pierden el borde); modelo nuevo `pececito` (los
        cardúmenes y el cardumen largo que cruza salen de copias suyas). Lámina: `docs/carrera_mar_disenos.jpg`.
        `BUDGET`: 3.879. **Al terminar quedan 182 (149 del mes + 33 fijos):** alcanza para los rollers (unos 101),
        no para el Bosque (507), que queda para la renovación del 21/01/2027 o para otra recarga; después, el Show.
        **El Mar ya está en el juego con sus 27 modelos** (en la PC; sin compilar ni medir en el celular): 36 de
        sus 37 piezas (queda armado a mano el rayo de luz). `LUGARES_COSAS["mar"]`; en `CarreraLugar`, `MODOS`
        (reemplaza a las listas `NADAN` y `DERIVAN`: qué pieza nada, flota, va a la deriva o se mece) y
        `RECETAS["mar"]` (variantes con el matiz corrido, `coral_alto` = el coral a 1,5, y los cardúmenes y el
        cardumen largo que cruza, hechos con 8 y 14 copias del pececito); `lugar_nada.gdshader` ahora acepta
        `matiz`. Lo que hubo que corregir al verlos: las criaturas vinieron todas mirando de frente (`"gira": 90`
        para que naden de costado); la estrella vino parada (opción nueva de `build_assets`, `"vuelca"`: grados
        alrededor del eje x, antes de girar); la ballena, regordeta, con el largo de la vieja medía 5 m de alto
        (va a 3,2 de alto); el coral de tubos, la caracola y la columna rota mostraban la espalda (`"gira": 180`).
        Láminas: `docs/carrera_mar_diseno_y_juego.jpg` (cada diseño al lado de su modelo en el juego) y
        `docs/carrera_mar_antes_ahora.jpg`. Scratchpad `meshy/lamina_diseno.py <lugar> <título> <salida>
        <pieza>[=<modelo>] ...`. **Pesa:** 1.338 mil triángulos a la vista y 760 mil en las sombras, y 906 MB de
        texturas en la PC (255 de base: son 27 texturas de 2048 px). En el modo libre el Mar convive un rato con
        el lugar de al lado: **hay que medir la memoria en el celular antes de darle una build.**
      - **Para que los modelos se parezcan a sus diseños (ver Reglas), ese mismo día, en todos los lugares:**
        (1) el material: `luz_modelo` en `lugar.gdshaderinc` (un degradé ancho de la sombra a la luz, apenas menos
        luz y un brillo suave; la usan `lugar_cosa` y `lugar_nada` cuando hay textura) y la saturación de los
        modelos en 0,8 (`VIVEZA_MODELO`; variantes 0,7; eran 1,1 y 0,82; la Playa tenía 1,12). Medido en el Parque
        contra las imágenes de diseño (saturación y claridad promedio de lo que no es fondo): antes 0,32 a 0,52 y
        0,86 a 0,96; ahora 0,26 a 0,39 y 0,82 a 0,91; el diseño, 0,22 a 0,36 y 0,80 a 0,91. (2) El decorado con
        modelos ya no se gira al azar: el frente (lo que se ve en la imagen de diseño) mira hacia quien corre,
        unos 22° hacia el camino y con 28° de azar para cada lado (`decorar`, solo donde `tiene_modelos()` y la
        zona no fija el giro); girado al azar, la mitad se veía de atrás, que Meshy pinta más pobre. Miradas
        después la Playa, Dulces y Nieve: bien.
      - **Sombras de la Carrera (hecho en la PC; sin compilar ni medir en el celular).** Qué era: en el celular Godot
        usa otros ajustes de sombra que en la PC (`directional_shadow/size.mobile` 2048 y
        `soft_shadow_filter_quality.mobile` 0, filtro duro; en la PC, 4096 y filtro suave): por eso en mis capturas
        se veían bien y en su celular la de Tiny era una mancha pálida, de borde escalonado, larga y lejos de sus
        pies (se ve en `docs/carrera_dulces_celular_0251.jpg`). **Para ver en la PC lo que ve el celular:
        `--sombras=2048,0`** (tamaño del mapa y filtro); con `,antes` al final, además, todo como hasta la 0.26.3
        (sirve para comparar en el celular con la misma build). Qué se cambió: (1) `project.godot`: en el celular,
        filtro suave (primero con mapa de 4096 y filtro "bajo", como en la PC; costaba: ver la build 0.27.3, quedó
        en 2048 y "muy bajo"); (2) el sol más alto (`SOL_PLAYA` (-0.5, 0.84, 0.22);
        era (-0.62, 0.7, 0.36)): la sombra de Tiny mide algo menos de un metro y sale pegada a ella; el mapa cubre
        32 m (eran 38), con menos desenfoque y menos corrimiento (`shadow_blur` 0,9, `shadow_normal_bias` 0,9,
        `shadow_bias` 0,05); (3) la sombra que cae sobre el piso es más honda que el lado en sombra de las cosas
        (`luz_piso` y `sombra_piso` en `lugar.gdshaderinc`; el camino y el terreno la usan; cada lugar puede poner
        la suya en `DEFS`: el Bosque y el Mar, más suave); (4) Tiny conserva debajo de los pies la sombra redonda,
        achicada, como sombra de apoyo (`CarreraTiny._apoyo`); (5) lo que va por el aire (zonas del decorado con
        `y` de más de 2 m: lo que nada por arriba en el Mar, los globos, el trineo) ya no hace sombra: en el Mar
        caía sobre el camino un octógono oscuro de tres carriles que tapaba a la de Tiny. Lámina antes y ahora
        (Dulces, Playa y Parque, el mismo instante): `docs/carrera_sombras_antes_ahora.jpg`. Mirados también Nieve,
        Mar, Show y Bosque. Scratchpad `sombras/s.sh <nombre> <nivel> <espera> [opciones]` (capturas de 1080 x
        1920). **Falta medirlo en el celular** contra la 0.26.2 (o con `--sombras=2048,0,antes` en la misma build):
        el mapa de 4096 y el filtro suave cuestan, y Dulces y Nieve ya iban a 20 ms por cuadro. Si no da: filtro
        suave muy bajo (1) o mapa de 2048 con menos alcance. Sin hacer: una malla liviana solo para la sombra de
        Tiny (hoy su sombra son unos 450 mil triángulos por cuadro).
      - **Rollers: hechos ese mismo día** (él, a mi pregunta de si Diseño tenía un dibujo: "diseñá vos"): ver la
        build 0.28.0. Lo que se había mirado antes de empezar: Diseño no tiene rollers en los 16 looks de
        `art_source/ropa/` ni en `TINY_APP`; la biblioteca de animaciones de Meshy no tiene ninguna de patinar
        (solo "Slide Light" y "Slide Right").
      - **Ojo, Meshy:** las páginas de la API que usan los scripts (`/openapi/v1/...`) figuran como "Legacy" y
        dicen "API v1 stops working on March 15, 2027": antes de esa fecha hay que pasar `meshy_*.py` a la v2
        (docs.meshy.ai/en/api/v2/...).
- [ ] **Monetizar la app (21/12/2026): gratis, con anuncios que se eligen mirar, y tablas con todos y con amigos
      (decidido ese día: ver Reglas). Hecha la parte del juego del primer anuncio, con un anuncio simulado; falta la
      red de anuncios de verdad.** Ezequiel: "Quiero que moneticemos la app". Chocaba con la
      regla de diseño ("sin publicidad ni compras") y con lo ya preparado para Play (`docs/play/ficha.md` dice gratis,
      sin anuncios ni compras; `privacidad.md`, que no recopila nada). Leído ese día en la ayuda de Play
      Console (support.google.com/googleplay/android-developer):
      - **Precio** (answer/6334373): "Once your app has been offered for free, the app can't be changed to paid"; de
        paga a gratis sí. Es lo único que hay que decidir antes de publicar. Compras y anuncios se pueden sumar en
        una versión posterior (lo de las compras no lo dice la página: es lo habitual).
      - **Cobrar:** hace falta un perfil de pagos (lo carga Sebigus: datos fiscales y bancarios). Argentina admite
        registro de comercios, moneda USD (answer/9306917). Comisión fuera de EE.UU., Europa, Reino Unido, Australia
        y Japón (answer/112622): 15 % del primer millón de dólares por año para quien está inscripto en ese nivel,
        30 % después; la página no da la tarifa de quien no se inscribe. El esquema nuevo (10 % más 5 % de cobro)
        llega al resto del mundo el 30/09/2027 (answer/16954621).
      - **Anuncios a chicos** (Familias, answer/9893335): solo con SDK de anuncios autocertificados para Familias,
        sin anuncios por intereses ni remarketing, con pantalla de edad neutral si el público es mixto (ya existe:
        `Edad`); nada a pantalla completa sin cierre claro, nada al abrir la app, los recompensados que interrumpen
        se cierran a los 5 s, no más de un banner o video por pantalla, y no se transmite el identificador de
        publicidad de chicos ni de quien no dijo su edad.
      - **Compras dentro de la app:** la política de Familias no las prohíbe ni exige pantalla para grandes. Prohíbe
        "shocking or emotionally manipulative tactics to encourage ads viewing or in-app purchases", no distinguir
        las monedas del juego de la plata de verdad, y avisa que puede rechazar "overly aggressive commercial
        tactics"; recomienda avisarles a quienes ya juegan si se empieza a usar anuncios o compras.
      - **Mostrar las muñecas** (promoción propia): cuenta como contenido comercial; tiene que distinguirse del
        contenido del juego.
      - **Un código en la caja de la muñeca que desbloquea su look:** las páginas de pagos (answer/9858738 y
        10281818) no tratan el caso. Dicen: lo digital que se cobra dentro de la app va por la facturación de Play;
        esa facturación no se usa para bienes físicos; la app no puede llevar a otro medio de pago para contenido
        digital. **Antes de imprimir códigos en un envase, preguntarle a soporte de políticas de Play.** Para iOS
        (de memoria, sin leer ese día): Apple no deja desbloquear con códigos propios salvo que sea con un producto
        físico y exista además la compra dentro de la app; en la categoría Niños, compras y enlaces van detrás de
        una pantalla para grandes y casi no se admiten anuncios de terceros. Verificarlo cuando toque iOS.
      Lo que le propuse: gratis y sin anuncios, una parte abierta y el resto con una compra única (sin monedas ni
      compras repetidas) detrás de una pantalla para grandes; los códigos de las muñecas, después y con la
      respuesta de Google. Alternativas que le nombré: anuncios, app paga. **Eligió anuncios** (ver Reglas).
      - **Más leído ese día, para los anuncios y las tablas.** AdMob está en la lista de redes autocertificadas para
        Familias (answer/9283445: `com.google.android.gms play-services-ads`, "19.0.0 or later"); hay que poner en
        cada pedido el tratamiento de edad `CHILD` y `max_ad_content_rating` en `G` (support.google.com/admob/
        answer/6223431) y usar la red certificada "when serving ads to children or users of unknown age": tratando a
        todos como chicos no hace falta preguntar la edad para los anuncios (lectura mía). Familias, punto 5: una app
        para chicos y grandes no puede usar APIs no aprobadas para chicos "unless they are used behind a neutral age
        screen or implemented in a way that does not result in the collection of data from children" (por eso Play
        Games va detrás de `Edad`); punto 7, funciones sociales: hace falta "a method for adults to manage social
        features for child users" y una acción de un adulto antes de que un chico intercambie datos personales.
        Play Games (developer.android.com/games/pgs/leaderboards): cada tabla tiene la vista "public" (quienes
        comparten su actividad) y la "social" (sus amigos); hasta 70 tablas; el orden queda fijo al publicarla; las
        de tiempo, en milésimas; protección contra trampas activada en las nuevas. Las páginas no dicen si la
        pantalla de tablas de Google muestra las dos vistas ni nada sobre cuentas de chicos: se ve al probar.
      - **Hecho (sin compilar ni instalar: en el celular no cambia nada, porque ahí todavía no hay anuncios):**
        `Anuncios` con su simulacro y, en la Carrera, "mirar un anuncio y seguir" (ver la tabla, `scripts/
        anuncios.gd`). Al quedarse sin vidas, el cartel suma un botón redondo rosa (la pantalla con el triángulo de
        reproducir y un corazón en la esquina; ícono nuevo `video` en `ui_kit.py`); si se mira el anuncio entero,
        Tiny gira otra vez de espaldas y retoma donde quedó, con sus moneditas y sus puntos, las tres vidas y 1,6 s
        sin chocar; una vez por carrera; si se cierra antes, no retoma y el botón sigue ahí. Lámina:
        `docs/carrera_seguir_con_anuncio.jpg`. Probado en la PC (20:9, Fácil con el piloto que no hace nada): el
        camino entero con un toque de verdad en el botón (pierde a los 77 m, sigue con 3 vidas, pierde de nuevo a
        los 189 m y ya no se ofrece), cerrando el anuncio antes, sin anuncio para mostrar, sin la opción (el cartel
        de siempre) y el modo libre. Sin errores; CPU entre 28 y 55 %. De paso: las flechitas de ayuda dejaban un
        fantasma tenue al esconderse (`Pista` no dibujaba el cuadro en que llegaban a cero); corregido.
      - **Las tablas:** el juego ya las tenía (`Ranking`, el botón del mundo). Falta lo de Play Console, que es de
        Ezequiel: guía en `docs/play/tablas.md` (las 13 tablas con su nombre, formato y orden).
      - **El plugin de verdad, hecho y probado en su celular con el anuncio de prueba de Google** (OK de Ezequiel
        ese día: "Ok para el SDK"): ver la build 0.27.4.
      - **Falta.** De Ezequiel: crear la cuenta de AdMob (da el id de la app y el de cada anuncio) y configurar Play
        Games. De mi lado, con eso: poner sus ids (`tiny_android/admob_app_id` en el preset y `Anuncios.UNIDAD`),
        la política de privacidad nueva y los cambios de la ficha (ver `docs/play/ficha.md`, "Lo que cambia"). Preguntado: en qué otros lugares quiere anuncios, y qué hacer
        con las tablas para los menores de 13 (no entran en Play Games).
- [ ] **Build 0.26.3 (17/12/2026, código 59): el primer paquete de release para Google Play,
      `build/Tiny-0.26.3-sin-firmar.aab` (193,5 MB), y el material de la ficha.** No hay APK de prueba de esta
      versión: en el celular sigue la 0.26.2. En el juego no cambia nada a la vista: solo se sumó la opción de
      prueba `--grande` (y `Game.px_reales`, que usan las tres vistas 3D), para sacar capturas de 1080 x 1920.
      - **El paquete:** exportado con el preset "Play" (`tools/play_preset.py`), sin firmar. Adentro: los recursos
        en un paquete que se instala con la app (140,4 MB), el código de cada arquitectura (24,5 MB arm64 y
        25,9 MB armv7, comprimidos) y 2,1 MB de Java. Lo que baja cada celular: unos 167 MB (arm64) o 169 MB
        (armv7); es mi cuenta con los tamaños comprimidos del paquete: Play la hace con gzip y puede dar distinto.
        Controlado: sin firma, versión 0.26.3, no depurable, sin permisos, sin el arranque automático de Play Games,
        y las bibliotecas de arm64 alineadas a 16 KB. CPU al exportar: 41 %; la compilación de release tardó 3
        minutos (la primera).
      - **La firma:** probada con una clave descartable y una copia del paquete en el scratchpad (19 segundos, "jar
        verified", certificado y firma con SHA-256), con el mismo script que va a correr él; la clave y la copia se
        borraron. Lo que costó una vuelta: probando el script con la contraseña por una tubería, `keytool` se
        quedaba con todas las líneas y a `jarsigner` no le llegaba nada (en una terminal de verdad cada uno la pide
        por separado).
      - **La ficha** (`docs/play/`): nombre "Tiny" (alternativa de 25 caracteres, "Tiny: Un mundo para jugar"),
        descripción breve de 75 caracteres y completa de 1.288, sin imperativos (ni voseo ni "tú": la ficha es para
        toda Latinoamérica); ícono de 512; gráfico de portada de 1024 x 500; ocho capturas de 1080 x 1920 en el
        orden sugerido (maquillaje terminado, Carrera en Dulces, la guía, Carrera en Nieve, Memotest, Rompecabezas,
        elegir Tiny, inicio); la política de privacidad (no recopila nada; le falta el correo de contacto y dónde
        se publica) y qué contestar en cada declaración de Play Console.
      Probado en la PC: las ocho capturas grandes y, sin `--grande`, el Maquillaje, una Carrera y el festejo del
      Memotest (se ven igual que antes). Sin errores. CPU: entre 14 y 42 %. Sin créditos.
      **Sin probar: la versión de release nunca corrió en un celular** (el suyo se desenchufó mientras exportaba).
      Diferencias conocidas con la de prueba: no lee opciones de prueba ni escribe tiempos, y el único `assert` del
      juego (las celdas del Maquillaje) no se evalúa. Lo natural es que la primera subida vaya a la prueba interna
      de Play y se instale desde ahí.
      **La política de privacidad se publica desde el repo** (Ezequiel, 17/12/2026, a mi pregunta de si en la web
      de Sebigus o en GitHub: "En el repo de GitHub"): la dirección para Play Console es
      https://github.com/ezetarsi/sebigus-tiny/blob/main/docs/play/privacidad.md
      (comprobado: abre sin iniciar sesión). **`docs/play/privacidad.md` no se mueve ni se renombra.** No se prendió
      GitHub Pages ni se tocó ninguna configuración del repo: es la página del archivo. Todavía no nombra un correo
      (dice que es el que figura en la ficha de Play): cuando él diga cuál, se agrega.
      **Falta, de Ezequiel:** firmar (`tools\firmar_play.ps1`), subir el paquete, decir qué correo de contacto va
      en la política y completar las declaraciones.
- [ ] **Build 0.26.2 (17/12/2026, `build/tiny-debug.apk` = `build/Tiny-0.26.2.apk`, 208,9 MB, código 58; en el celular de Ezequiel desde el 17/12/2026, instalada con WhatsApp adelante, sin tocar la pantalla ni abrir el juego; también en su carpeta Descargas):
      la 0.26.1 con el ícono del pelo nuevo.** Pedido de Ezequiel: "Mejorá el icono del pelo". Antes y ahora:
      `docs/maquillaje_icono_pelo.jpg`.
      - **Qué era:** un mechón ondulado suelto con dos mechas de color. Sin una cabeza al lado no se leía como pelo:
        parecía una cinta.
      - **Qué es ahora** (`maquillajes()` en `tools/ui_kit.py`, con dos ayudas nuevas, `curva` y `mecha`): una
        cabecita con el pelo largo y rubio, como el de Tiny, flequillo abierto, carita (dos ojos, sonrisa, cachetes)
        y tres mechas de color (rosa, turquesa y violeta). Es la misma pieza en la bandeja, apagada en grises, en
        el medallón del avance y en el cursor de la demostración.
      - **Probados y descartados:** una melena sin cara (parecía una herradura) y una colita con moño (parecía un
        pulpito). Lo que lo hace pelo es la carita: **un ícono de una parte del cuerpo se entiende con algo del
        cuerpo alrededor.**
      Probado en la PC (20:9): la guía con los labios (el pelo apagado) y con el pelo (en la bandeja, el medallón y
      la demostración). Solo cambiaron dos imágenes (`maq_pelo.png` y `maq_pelo_gris.png`); ningún script ni shader
      del juego. Rehechas las imágenes del README que muestran la bandeja. CPU: entre 16 y 34 %; la exportación,
      64 %. Sin créditos. **Sin mirar en el celular** (Ezequiel estaba con WhatsApp).
- [x] **Build 0.26.1 (17/12/2026, guardada en `build/Tiny-0.26.1.apk`, 208,8 MB, código 57; estuvo en el celular
      de Ezequiel el 17/12/2026, hasta la 0.26.2): la 0.26.0 con la sombra, el delineador, la máscara y el rubor un poco más
      fáciles de pintar.** A mi pregunta de si agrandaba también esas cuatro zonas, Ezequiel: "Sí, pero levemente,
      que sea fácil".
      - **La vara** (mía, se puede cambiar): imitando las pasadas de la demostración (dos por ojo o por mejilla) con
        el dedo corrido hasta 24 px de diseño (1,5 mm en su celular) para arriba o para abajo, cada ojo y cada
        mejilla se completan. Se mide con `--autoplay=10`, que ahora prueba tres gestos en cada ojo y cada mejilla
        por separado (ver las opciones de prueba).
      - **Antes** (imitando la demostración sobre la mitad izquierda de la imagen, con el dedo justo, a 12 y a 24 px):
        sombra 85, 76 a 78 y 63 a 66 % (se terminaba con 75); delineador 75, 50 a 63 y 13 % (con 75); máscara 82, 64
        a 71 y 47 a 56 % (con 75); rubor 90, 83 a 87 y 75 a 80 % (con 70: ya perdonaba).
      - **Qué se cambió** (`TOOLS` y `ZONES` en `makeup.gd`): el pincel de la sombra, de 26 a 32; el del delineador,
        de 14 a 18; el de la máscara, de 18 a 24; el del rubor, de 40 a 44. Un imán corto, como el de los labios, en
        las tres de los ojos (sombra 8; delineador y máscara 10; los labios tienen 11). Y se terminan solas con un
        poco menos: sombra y máscara 66 %, delineador 62 %, rubor 68 % (eran 75, 75, 75 y 70). El trazo se sigue
        viendo solo adentro de su zona: el pincel más grande no engrosa nada, cubre más rápido.
      - **Ahora** (lo mismo; lado izquierdo de la imagen | derecho): sombra 88, 83 a 85 y 68 a 73 % | 96, 88 a 92 y
        75 a 79 %; delineador 81, 81 a 88 y 75 a 81 % | 56, 56 y 44 a 78 %; máscara 87, 80 y 67 a 73 % | 84, 77 a 84
        y 67 a 74 %; rubor 94, 88 a 90 y 82 a 84 % | 93, 89 a 91 y 82 %. Frotando de lado a lado (tres pasadas
        rectas), todas pasan del 73 % hasta con 36 px de error, salvo el delineador corrido 36 px hacia abajo (56 a
        63 %).
      - **El delineador del ojo derecho** son 9 celdas sueltas (el mechón tapa el resto): imitando la demostración
        ahí se pinta la mitad. Alcanza porque la zona se cuenta entera (25 celdas, 16 del otro ojo).
      - **Lo que no sirvió:** subir el imán de la sombra y de la máscara no cambió nada (son zonas anchas: con el
        dedo corrido el toque sigue cayendo adentro y lo que falta queda del otro lado). Ahí ayudan el pincel y el
        umbral; el imán sirve en las zonas finas (labios, delineador).
      Probado en la PC (20:9): la guía entera con el piloto (los seis objetivos, zoom 2, 1 en el pelo y otra vez
      2), los toques de siempre sin guía (labios a 0,25 px; media pasada = 70 %; sticker; giro de 114° en 1 s y 15°
      por toque), el maquillaje automático de cerca (se ve como siempre), la demostración en el flujo de verdad
      (`--autoplay=11`) y clavada en sombra, delineador, máscara y rubor (el rastro, apenas más ancho). Sin errores
      de script. (El chequeo sin ventana deja a veces, al cerrar, "1 resources still in use" o `Parameter "t" is
      null`: es intermitente, tres corridas seguidas dieron limpio, el aviso y limpio, y sale también con el código
      anterior.) CPU: entre 12 y 52 %; la exportación, 46 %. Sin créditos. Ningún shader cambió.
      **Instalada y medida en el celular el 17/12/2026** (Ezequiel: "Ya está enchufado"; el celular libre, en la
      pantalla de inicio; sin mandarle ningún toque; sin errores en el registro; sus tres archivos, iguales byte por
      byte; el APK quedó también en su carpeta Descargas). Contra la 0.25.1, que era la que tenía, medida minutos
      antes con las mismas pruebas (scratchpad `cel026/m.sh <etiqueta> "<opciones>" [segundos]`, copia de
      `cel023/m.sh`; ms por cuadro, 0.25.1 → 0.26.1):
      - La guía en vivo con LUCY_TEEN, los labios de cerca (`--tiny=lucy`, 26 s; en la 0.26.1, con la demostración
        a la vista): 24,2 a 24,3 → 24,2 a 24,3 en los primeros tramos (los tres últimos de la 0.26.1, 25,2 a 25,6:
        ver abajo). De cerca con LUCY_TEEN en modo captura (`--look=lucy --zoom=2 --shot=user://c.png --wait=26`):
        23,3 → 23,4. El piloto de la guía (`--tiny=color --autoplay=9`, 42 s): los seis objetivos en las dos;
        pintando de cerca, 26,2 a 26,3 → 26,2 a 26,4; después, 19,6 a 20,4 → 19,4 a 20,7.
      - **La demostración no cuesta nada que se vea:** en la 0.26.1, la guía en modo captura sin ella y con ella
        (`--tiny=lucy --shot=user://c.png --wait=48`, y lo mismo con `--demo`): 23,3 y 23,4.
      - **Con la cara de cerca, los ms por cuadro suben solos con el correr de los segundos, en las dos builds.**
        En modo captura: 23,3 el primer medio minuto y 24,4 a 24,8 después (lo mismo, y desde el mismo tramo, en la
        0.25.1 y en la 0.26.1). En vivo, 50 s: la 0.25.1, 23,5, después 24,2 a 24,7 y al final 25,4 a 26,8; la
        0.26.1, 23,7 a 24,5 y al final 25,1 a 26,4. No se sabe si es el celular (calor) o algo del Maquillaje a
        los 30 s. La primera corrida corta de la 0.26.1 terminó en 25,2 a 25,6 y pareció una pérdida de un
        milisegundo: para saberlo hubo que volver a poner la 0.25.1 (`adb install -r -d`), repetir la corrida
        larga y reinstalar la 0.26.1. **Las dos builds se miden con corridas del mismo largo y se comparan los
        tramos de la misma antigüedad.**
      - Las capturas que guarda el juego en el celular con la demostración clavada (labios, delineador y pelo) se
        ven como en la PC: `docs/maquillaje_demo_celular_0261.jpg`.
      **Sin probar:** con el dedo (nadie tocó la pantalla): si los ojos quedaron fáciles sin que parezca que se
      pintan solos, si la demostración se entiende y si molesta que vuelva a los 3 s.
- [x] **Build 0.26.0 (16/12/2026, guardada en `build/Tiny-0.26.0.apk`, 208,8 MB, código 56; nunca se instaló: la
      incluye la 0.26.1): la 0.25.1 con los labios más fáciles de pintar y la demostración de la guía
      del Maquillaje.** Pedido de Ezequiel de ese día: "Que sea un poco más fácil el área de colorear (el hitbox) los
      labios, y nunca subiste el cambio que te pedí que era señalar el área en donde se tenía que colorear con el
      maquillaje activo. Cada vez que se empieza con un maquillaje nuevo, tiene que señalarse de alguna manera como se
      tiene que maquillar esa zona / parte. La demostración puede mover el "cursor" con el icono del maquillaje y
      frotarse solo sobre la zona que corresponda. hasta que el jugador empiece a hacerlo por su cuenta, si pasan 3
      segundos sin actividad, que otra vez muestre lo que tiene que hacer o donde". GIF: `docs/maquillaje_demo_labios.gif`;
      hoja con los seis productos: `docs/maquillaje_demo_seis.jpg`.
      - **Los labios, medidos antes de tocar nada** (`--autoplay=10`: una pasada de lado a lado a cada altura, con la
        cara de cerca, que es como arranca la guía). Los labios son 40 celdas en 5 filas (de cerca, en su celular,
        14 x 5,5 mm) y había que cubrir el 80 %. Con el pincel de 22, una pasada pintaba como mucho el 75 %, y solo si
        iba justo por el medio; a 12 px de diseño (menos de un milímetro en el celular) ya caía al 43 a 58 %: hacían
        falta dos o tres pasadas bien puestas, con el dedo tapando todo. No había toques muertos (todo el labio
        responde).
      - **Qué se cambió** (`makeup.gd`): (1) el pincel del labial, de 22 a 30; (2) los labios se terminan solos con
        el 72 % (era 80); (3) un imán (`"iman"` en `TOOLS`, `_hacia_zona`): un toque que cae afuera del labio pero
        pegado a él (hasta 1,3 celdas: 23 px de diseño, 1,4 mm en el celular) pinta como si hubiera caído en el
        borde; (4) las celdas se miden por su centro (se medían por su esquina: lo pintado contaba media celda corrido
        hacia arriba y a la izquierda; vale para todas las zonas). Ahora una pasada por el medio (a 12 px o menos)
        completa los labios (78 a 95 %), a 24 a 48 px pinta el 43 a 65 % (con dos pasadas alcanza) y a 60 a 72 px, ya
        afuera del labio, el 20 a 43 %. Con toques de verdad: media pasada, 70 % (era 68); dos pasadas, completos.
      - **Las otras zonas, sin tocar** (medidas con lo mismo, una pasada recta sobre un ojo o una mejilla): sombra, a
        lo sumo 59 % (se termina con 75); delineador, 44 % (es una línea curva de una o dos celdas de grosor y el
        pincel de cerca mide 32 px: hay que seguirla); máscara, 44 %; rubor, 61 % (se termina con 70). Necesitan
        varias pasadas. Preguntado a Ezequiel si también se agrandan; contestó el 17/12/2026: "Sí, pero levemente,
        que sea fácil" (build 0.26.1).
      - **La demostración:** ver la tabla, `scripts/makeup/makeup_demo.gd`. Decisiones mías, que se pueden cambiar:
        sale un segundo después de empezar cada objetivo y se repite con un segundo de pausa hasta que alguien toca;
        cualquier toque cuenta como actividad (también los botones); no pinta, solo deja un rastro del color que se
        va en un segundo; con algo pintado pasa por lo que falta; solo en la guía (después, con todo libre, no
        aparece); si Tiny quedó girada, vuelve sola de frente antes de mostrarla; el cursor que sigue al dedo pasó a
        ser esa misma burbuja con el producto dibujado a color (era el dibujito viejo de contorno oscuro). Sin voz ni
        sonido propio.
      - **Lo que costó una vuelta:** después de la segunda pasada la punta se quedaba clavada. Buscaba "el último
        tramo" comparando diccionarios, y en GDScript dos diccionarios con lo mismo adentro son iguales: la pasada 2 y
        la 4 pasan por los mismos puntos y la 2 pasaba por última. Se vio en la hoja de cuadros, no en los números.
        **Los tramos se recorren por su número.**
      Probado en la PC (20:9; la demostración también en 9:16 con el renderer de respaldo): los seis objetivos con la
      demostración clavada (cada una señala su zona; el pelo, un pedazo de cada lado del cuello); la secuencia de los
      labios cuadro por cuadro (cuatro pasadas, ida y vuelta); el flujo de verdad con toques simulados
      (`--autoplay=11`: sale sola al segundo, se va al tocar, a los 2,6 s sigue sin verse y a los 3,5 s volvió; con dos
      pasadas del dedo los labios quedan completos, pasa al pelo, la cámara se aleja y la demostración sale ahí); el
      labio de arriba pintado y la demostración por el de abajo; los toques de siempre sin guía (labios a 0,25 px;
      media pasada = 70 %; sticker; giro de 112° en 1 s y 15° por toque); la guía entera con el piloto (los seis
      objetivos, zoom 2, 1 en el pelo y otra vez 2) y la entrada de verdad con el corazón (`vestida` 34 ms; con el
      cartel abierto la demostración no sale). Sin errores. (Los avisos al cerrar, "1 resources still in use" en el
      chequeo sin ventana y "1 ObjectDB instance leaked" en la captura del menú, ya estaban: comprobado con el código
      anterior.) CPU: entre 12 y 50 %; la exportación, 47 %. Sin créditos. Ningún shader cambió.
      **Sin instalar ni medir en el celular.** A mirar ahí, contra la 0.25.1 (`build/Tiny-0.25.1.apk`): la fluidez
      del Maquillaje con la demostración a la vista (es un dibujo 2D chico; no debería notarse) y, sobre todo, con el
      dedo: si los labios quedaron bien de fáciles, si la demostración se entiende y si molesta que vuelva a los 3 s.
- [ ] **Build 0.25.1 (15/12/2026, guardada en `build/Tiny-0.25.1.apk`, 208,8 MB, código 55; estuvo en el celular
      de Ezequiel del 16 al 17/12/2026, hasta la 0.26.1): la 0.25.0 con la playa cargando sus modelos solo cuando
      hace falta.** Pedido de Ezequiel: "Y continuá con los modelos" (con 33 créditos no se podía pedir ninguno más:
      se hizo lo que no cuesta).
      - **La playa, a pedido** (lo que faltaba de la 0.25.0): sus 12 modelos ya no se cargan al abrir la Carrera.
        Al elegir Medio (o el modo libre, que pasa por ella a los 168 m) se piden en otro hilo, con el corazón del
        cartel latiendo, y la playa se arma cuando están; al pasar a otro lugar se suelta entera. Con eso, en la
        Carrera hay a la vez los modelos de un solo lugar (dos en el modo libre, mientras se pasa de uno a otro), y
        en el cartel de niveles, ninguno. De paso, el modo libre ya no carga la playa de un saque al largar (en la
        PC era un cuadro de 0,82 s).
      - **Las variantes de color, menos saturadas** (`viveza` 0,82 cuando el matiz está corrido): el osito verde
        salía fluorescente.
      - **El pedido del Parque quedó listo** en `meshy_escena.py` (20 descripciones, 780 créditos: ver Reglas,
        Meshy). No se pidió nada.
      Probado en la PC: elegir Medio desde el cartel (la playa armada en 33 ms con los modelos ya cargados), el modo
      libre dos veces (parque, playa y Dulces: 16,7 ms por cuadro; al pasar el primer puesto, un cuadro de 0,11 s;
      una de las pasadas tuvo ahí cuadros de 0,15 a 0,5 s con la PC cargada, que no se repitieron), Dulces y la
      entrada con el corazón. Sin errores. CPU: entre 47 y 58 %; la exportación, 48 %. Sin créditos.
      **Instalada y medida en el celular el 16/12/2026** (Ezequiel: "Ya está enchufado" y, cuando dejó WhatsApp,
      "Ya está libre"; sin mandarle ningún toque; sin errores en el registro; sus tres archivos, iguales byte por
      byte; el APK quedó también en su carpeta Descargas). Contra la 0.24.1, que era la que tenía, medida en el mismo
      rato. Scratchpad `cel025/m.sh carrera <etiqueta> <nivel>`: elige el nivel desde el cartel a los 5 s, como con
      el dedo (`--elige`), corre 30 s con el piloto y LUCY_TEEN, y toma la memoria con `dumpsys meminfo` (el total y,
      entre paréntesis, la de video: "Graphics"); `m.sh libre <etiqueta>` hace lo mismo en el modo libre, con la
      memoria cada 8 s. Medianas de ms por cuadro, 0.24.1 → 0.25.1:
      - **Cartel de niveles:** 1.240 a 1.283 MB (876 a 888) → 1.002 a 1.051 MB (633 a 642): 240 MB menos, porque
        la playa ya no se carga al abrir la Carrera.
      - **Parque (Fácil):** 1.240 MB y 16,8 ms → 1.002 MB y 16,7 ms. El sol y las sombras nuevas no cuestan nada
        que se vea.
      - **Playa (Medio):** 1.254 MB (897) y 18,1 ms → 1.254 MB (892) y 18,2 ms: igual. Se carga en 0,7 s.
      - **Dulces (Difícil):** 1.254 MB (887) y 17,8 ms → **1.781 y 1.825 MB (1.411 a 1.420) y 20,5 y 20,6 ms** (dos
        pasadas): 530 a 570 MB más y casi 3 ms más por cuadro (de unos 56 a unos 49 cuadros por segundo). El corazón
        del cartel dura 1,2 a 2,1 s (lo más largo, la primera vez después de instalar).
      - **Nieve (Experta):** 1.294 MB (891) y 19,4 ms → **1.526 MB (1.161) y 20,1 ms.** El corazón, 0,8 s; ya no
        está el cuadro de 1,7 s que tenía la 0.24.1 al elegir Experta (armaba la nieve en el hilo del juego).
      - **Modo libre** (104 s: parque, playa, Dulces, bosque, mar): 1.510 MB al largar (parque y playa), **2.025 MB
        con la playa y Dulces cargados a la vez** (video 1.665) y 1.505 después de dejar Dulces; 18,1 ms en el
        parque. Los modelos de cada lugar llegan antes que su puesto.
      - **La memoria de video va en bloques de 256 MB** (638, 892, 1.145, 1.416, 1.664): la placa los pide y los
        devuelve enteros, y un bloque no se devuelve mientras tenga algo adentro. Por eso en el celular el número no
        baja al dejar la playa y no vuelve a los 1.000 del cartel. Las texturas sí se liberan: en la PC, con
        `--cuenta`, son 255 MB de base, 544 con la playa (+289), 616 con Nieve (+361) y 809 con Dulces (+554); en
        el modo libre, 1.098 con la playa y Dulces, 809 al dejar la playa y 255 al dejar Dulces.
      - **Qué frena en Dulces:** con `--sin=modelos`, 16,8 ms (y 1.003 MB); con los modelos y `--sin=sombras`,
        17,0 ms. Los modelos no frenan por sus texturas sino por sus triángulos, sobre todo en las sombras. En la
        PC (`--cuenta`, miles de triángulos por cuadro, lo que se ve + lo que va a las sombras): parque 770 + 560;
        Dulces armado a mano 730 + 540; playa 1.000 + 720; Nieve 1.200 + 790; Dulces 1.300 + 920. En ese celular,
        hasta 1,3 millones va a 16,7 ms y cada 100 mil de más cuestan unos 0,4 ms. De eso, Tiny son unos 450 mil
        a la vista y otros tantos en su sombra.
      - **Lo que confundió a Ezequiel:** mientras corría Dulces con `--sin=modelos` miró el celular, vio las piezas
        viejas y avisó: "Estás probando una versión en mi celu que no es la actualizada", "Al menos no en el de
        dulces". Le mandé la captura de Dulces con los modelos sacada de su celular
        (`docs/carrera_dulces_celular_0251.jpg`). **Antes de correr en su celular algo que se ve distinto del juego
        (sin modelos, sin sombras, la versión anterior para comparar), avisarle qué va a ver.**
      **Sin medir:** la entrada desde el menú con el corazón (pasó a WhatsApp: no se tocó más el celular; con la
      0.24.1, ese rato, el cuadro más largo fue de 179 ms) y jugar con el dedo.
      **Salidas, sin hacer.** Para la fluidez de Dulces y Nieve: niveles de detalle en los modelos (se importan
      sin: `meshes/generate_lods=false`; las piezas de `RECETAS` se arman en el juego y no los tendrían), que lo
      lejano no haga sombra (`"sombra": false` en la zona, como en el show) y una sombra más liviana para Tiny.
      Para la memoria, sin achicar: texturas comprimidas para la placa (la cuarta parte; decide Ezequiel con la
      comparación a la vista).
- [x] **Build 0.25.0 (15/12/2026, guardada en `build/Tiny-0.25.0.apk`, 208,8 MB, código 54; nunca se instaló: la
      incluye la 0.25.1): Dulces y Nieve con modelos de Meshy, lo que cruza en la
      playa también, y el parque con sol y sombras de verdad.** Pedidos de Ezequiel de ese día: "Cómo estamos de
      créditos para hacer los modelos bien lindos de los diferentes mapas?", "Armá la lista entera por mapa de todos
      los objetos y/o particulas/cosas que pedirías", "El parque dejalo bien lindo. Y sí, pedí" y, mientras trabajaba:
      "Me podés hacer una comparación de modelos viejos vs nuevos después? (por mapa)". Láminas:
      `docs/carrera_dulces_disenos.jpg` y `carrera_nieve_disenos.jpg` (las imágenes de las que sale cada modelo),
      `docs/carrera_dulces_antes_ahora.jpg` y `carrera_nieve_antes_ahora.jpg` (cada pieza armada a mano al lado de su
      modelo, en el juego) y `docs/carrera_parque_antes_ahora.jpg`. La lista por mapa: `docs/carrera_modelos_por_mapa.md`.
      - **Los modelos (1.482 créditos: ver Reglas, Meshy).** Dulces, 22: cupcake, pila de donas, gomita, macarons,
        osito, barra de chocolate (se salta), chicle (rueda de frente), nubes de algodón con golosinas (cruza),
        chupetín, paleta corazón, algodón de azúcar, caramelo, helado, casita de galleta, torta, fuente de chocolate,
        arco de regaliz, dona, malvavisco, galleta, cerezas y frutilla. Nieve, 15: muñeco, regalo, trineo cargado,
        bastón de caramelo, guirnalda (se salta), bola de Navidad (rueda), trineo de Papá Noel con renos (cruza y
        pasa por el cielo), árbol de Navidad, reno, Papá Noel, pino nevado, farol, casita, iglú y témpano. Playa: las
        gaviotas con banderines y un cartel de sol (cruza). De 3 a 14 mil triángulos y una textura de 2048 px cada uno.
      - **Con las medidas de la pieza que reemplazan** (`medidas_piezas.json`): así el decorado y los choques quedan
        como estaban. Cuatro hubo que corregirlos al verlos: el trineo de Papá Noel vino mirando hacia la cámara
        (escalado por su ancho medía 14 m de largo: `"gira": 90`), el témpano vino alto (va por alto), la guirnalda
        tenía los postes a 0,8 m (va a 0,66, un poco estirada a lo ancho) y la bola de Navidad se mide por la bola,
        sin la tapita.
      - **Un modelo, varias piezas** (`CarreraLugar.RECETAS`, gratis): los ositos verde y amarillo y el caramelo
        turquesa son el mismo modelo con el matiz corrido (`matiz` en `lugar_cosa.gdshader`: gira el color alrededor
        del gris); las gomitas del borde, la pila de regalos y los bastones cruzados son copias movidas y giradas; la
        dona que flota es la dona acostada; el trineo que cruza el cielo es el que cruza de costado, con
        `lugar_nada.gdshader` (que ahora acepta textura). Las chispas y las luces de cada pieza armada a mano (`fx`)
        van también sobre su modelo: Meshy entrega modelos sin luz propia.
      - **Se cargan solo para el lugar en el que se va a correr.** Cada modelo trae una textura de 2048 px, que en
        la placa del celular ocupa unos 22 MB: los 23 de Dulces serían unos 500 MB y los 15 de Nieve unos 330 (cuenta
        mía, sin medir), y todos a la vez no entran. Al elegir un nivel se sacan los de los demás lugares y se piden
        en otro hilo los del suyo, con el cartel en pantalla y un corazón que late; cuando están se ponen (en la PC,
        23 a 33 ms) y recién ahí larga. En el modo libre se piden al pasar cada puesto los del lugar que sigue (se
        cargan mientras se corre la vuelta: probado, llegan antes) y se sacan los del que quedó atrás. Mientras no
        están, el lugar se ve con sus piezas armadas a mano, que tienen el mismo tamaño. En esta build la playa seguía como
        estaba, con sus 12 modelos cargados siempre (pasó a este sistema en la 0.25.1).
      - **El parque** (sin créditos: sus 12 modelos son lo primero a pedir cuando haya). Era el único lugar con
        formas de un color, luz pintada y sombras redondas. Ahora es un lugar con luz como los demás: el sol con
        sombras de verdad (Tiny, los árboles, los obstáculos), pasto con florcitas a los dos lados, el paseo en
        baldosones rosas (`estilo` 6), el cordón a rayas con flores, pétalos que caen (`"aire": "petalos"`), y cuatro
        franjas de cosas por lado: canteros, bancos, faroles prendidos, molinetes, árboles en flor, fuente con
        brillitos, racimos de globos, calesita con lucecitas, glorieta, casitas, y globos aerostáticos que van a la
        deriva por el cielo (`"deriva"`: el modo 2 de `lugar_nada`, sin latir) y mariposas sobre las flores de los
        costados. Todo armado a mano con `Formas` (`CarreraPiezas`, "el parque"), provisorio.
      - **La comparación por mapa** que pidió: la prueba `--piezas` (ver las opciones de prueba) pone cada pieza
        armada a mano al lado de la que tiene puesta ahora, con la luz del lugar y a la misma escala.
      - **Lo que costó una vuelta cada cosa:** (1) en `_armar_receta`, `(g[0] as PackedVector3Array).append(...)`
        le sumaba a una copia y las piezas de receta salían vacías (9 errores "array_len == 0"): los datos se sacan
        de la lista a variables, se les suma y se vuelven a guardar; (2) `CarreraPlaya` ya tenía una constante
        `MODELOS` y la de la clase madre chocaba (quedó `CARPETA`); (3) edité `lote.sh` mientras un lote lo estaba
        corriendo: bash lee el script de a poco y la última línea de ese lote quedó desfasada (no pasó nada: era el
        resumen); (4) **la conexión de la PC se cortó dos veces en medio de los pedidos**: cuatro modelos quedaron
        creados y anotados y se retomaron sin cobrar de nuevo; los otros once no llegaron a crearse; después las
        descargas del modelo "como salió" (47 MB cada uno) tardaban más de diez minutos (`MESHY_SIN_ORIGINAL=1`); (5)
        las mariposas del parque cruzaban por arriba del camino y al pasar junto a la cámara tapaban media pantalla:
        van a los costados; (6) la primera comparación salió negra (el sol se apagaba solo en cada cuadro: en
        `_mini_modo` queda como se lo puso) y recortada (la cámara mide su ángulo a lo ancho).
      Probado en la PC (20:9): Dulces y Nieve con modelos (16,7 ms por cuadro), lo que cruza de costado en Dulces y
      en la playa, el parque nuevo (Fácil entera con el piloto: llegó sin chocar), elegir Difícil desde el cartel
      (los 23 modelos puestos en 33 ms), el modo libre 75 s (parque, playa y Dulces: los modelos llegaron antes del
      puesto), los tres lugares sin modelos (bosque, mar, show), el selector con toques de verdad, los gestos, la
      entrada con el corazón (`vista y mundo` 67 ms; el parque se arma en su propio cuadro: 207 ms con la PC
      limitada) y el festejo del Memotest. Sin errores. CPU: entre 24 y 59 %, salvo una importación que marcó 111 %
      (lo más activo en el pico: svchost, WhatsApp y la app de Claude; Godot iba limitado a 3 núcleos). El APK creció
      23 MB.
      **Sin instalar ni medir en el celular.** A medir ahí, contra la 0.24.1 (`build/Tiny-0.24.1.apk`): la memoria
      de video con Dulces y con Nieve puestos (el riesgo de esta build: si no da, antes de tocar nada se le muestra
      el número a Ezequiel; salidas sin achicar: texturas comprimidas para la placa, o cargar también la playa solo
      cuando hace falta), cuánto dura el corazón del cartel al elegir Difícil y Experta, la fluidez en los tres
      lugares que cambiaron (el parque ahora lleva sol y sombras) y la entrada (el parque se arma en un cuadro
      propio). Sin probar: jugar con el dedo.
      Queda: el parque sigue con piezas armadas a mano (sus modelos, 468 créditos, cuando haya); al parque le
      faltaría algo propio en el cielo; las luces de los modelos van donde iban las de la pieza armada a mano (en el
      árbol de Navidad no caen justo sobre sus bolas); la gomita vino con los cristales de azúcar algo ásperos
      (en el juego no se nota); el osito verde quedó muy fluorescente.
- [ ] **Build 0.24.1 (11/12/2026, guardada en `build/Tiny-0.24.1.apk`, 185,4 MB, código 53; estuvo en el
      celular de Ezequiel del 11 al 16/12/2026, hasta la 0.25.1): la 0.24.0 con la entrada a la Carrera sin el corazón quieto.** OK de Ezequiel a
      mi pregunta de si seguía con eso: "Sí, seguí". En el juego no cambia nada más a la vista.
      - **Qué era.** Medido en el celular con la 0.24.0: al entrar desde el menú, toda la pantalla se armaba de un
        saque en el hilo del juego (`carrera: armada: 927 ms`) y el corazón se quedaba quieto 1,02 s. En la PC, con
        marcas de tiempo: armar las mallas del parque 482 ms, cargar y ponerle el conjunto elegido 476, crear a Tiny
        102, el aire y el sol 47, los carteles 44.
      - **Las formas del motor.** La mitad era `Formas`: cada esfera, caja, cilindro o rosca de una pieza armada a
        mano le pedía sus datos al motor (`PrimitiveMesh.get_mesh_arrays()`), que sube la malla a la placa de video y
        la vuelve a leer; el parque son unas 150 y los otros lugares, cientos (por eso el hilo que los arma hacía ir el
        cartel de niveles a 22 a 33 ms por cuadro durante segundos, y armar un lugar en el hilo del juego tardaba 0,5
        a 0,9 s en la PC). Ahora cada forma base se pide una sola vez por tipo y se guarda (`Formas._bases`, con su
        candado: lo usan dos hilos): la esfera de radio 1 por cantidad de gajos, la caja de lado 1 con y sin
        divisiones, el cilindro de alto 1 por proporción entre sus radios, la rosca por proporción del grosor; el
        radio, el alto y las medidas van en la escala con la que `_sumar` la ubica (las normales ya salían de la
        inversa traspuesta: da lo mismo). `pintada()`, con una forma propia, sigue pidiendo (son cinco en todo el
        juego). **Comprobado forma por forma** (scratchpad `carr_ent/cmp_formas.gd`, con la copia de antes
        `formas_vieja.gd`: 400 formas al azar, con conos, cajas sin redondear, giros y escalas): mismos índices y
        colores, los vértices a lo sumo a 0,000001 m y las normales a 0,005. En la PC: el parque, de 482 a 123 a
        136 ms; cada lugar, de 0,5 a 0,9 s a 0,19 a 0,27 s.
      - **El conjunto elegido** se pide en otro hilo desde que el telón empieza a cerrarse (`Game._de_paso`,
        `CarreraTiny.rutas_de_entrada`): `heart_to` lo espera junto con lo pesado y lo deja en `Game.de_paso`, que la
        Carrera vacía apenas Tiny lo tiene puesto (no va a `preloaded`, que queda en memoria para siempre: cada
        conjunto son cuatro texturas de 2048 px).
      - **Tiny en otro hilo** (`carrera.gd`, `_armar_tiny`, `_armar_fuera`): se la crea, se la arma y se la viste
        fuera del árbol, como en el festejo, y recién armada se la cuelga de la vista. `CarreraTiny` lee `skins.json`
        al crearse (`_init`): el selector pregunta qué conjuntos hay antes de que esté armada.
      - **El resto, en pasos de un cuadro** (`_ready`): la vista y el mundo; el aire, el sol y el marcador
        (`_build_aire`); los carteles; y recién con Tiny en la vista, el recorrido y el cartel de niveles. `_process`
        queda apagado hasta entonces.
      - **Después de entrar:** la playa y el hilo de los demás lugares esperan a que el telón termine de abrirse
        (`Game.en_transicion()`; como ahora todo carga antes, la playa caía justo ahí: un cuadro de 0,1 a 0,16 s con
        el telón moviéndose) y van de a una cosa por vez: primero la playa, sola; en la vuelta siguiente, el hilo.
      - **Salir a medio armar** no pasa en el juego (se entra con todo cargado y hasta que el telón se abre el Atrás
        no hace nada), pero sí en las pruebas que cierran enseguida: `_exit_tree` espera, con tope de 4 s y
        atendiendo la placa, a que termine la carga o el hilo, y libera a Tiny. Sin eso, `--scene=carrera
        --quit-after 2` quedaba colgado y a los 12 cuadros dejaba 49 recursos sin liberar.
      **Medido en el celular** (11/12/2026, `cel024/ec.sh <etiqueta> 14`: entra a la Carrera desde el menú con el
      corazón, sin tocar la pantalla; la 0.24.0 media hora antes, la 0.24.1 ocho pasadas; sin errores):
      - El cuadro más largo con el corazón latiendo: 0.24.0, 1.021 ms; **0.24.1, 174 a 195 ms** (240 la primera vez
        después de instalar). Los pasos: `vista y mundo` 122 a 133 ms, `aire, sol y marcador` 27 a 43, `carteles`
        102 a 115 (con el dibujo del cuadro anterior adentro), `Tiny` 0 (ya estaba armada cuando se la fue a esperar).
      - Del latido en que empieza a armarse a la pantalla lista: 0.24.0, 1,25 s; 0.24.1, 0,53 a 0,56 s. Entra en la
        pausa del corazón entre un latido y el otro (0,52 s).
      - Con el cartel de niveles ya en pantalla: 0.24.0, 33,7, 22,4 y 19,5 ms por cuadro en los primeros tramos de
        3 s (el hilo de los lugares); 0.24.1, 22 a 24 en el primero y después 16,7.
      - Sus tres archivos, iguales byte por byte. El APK quedó también en su carpeta Descargas.
      **Sin medir en el celular:** el último ajuste (la playa sola antes de largar el hilo; con la playa y el hilo en
      el mismo cuadro, ahí, la playa tardaba 226 a 250 ms y el cuadro 291; sola había dado 89 a 109 ms; en la PC, 70)
      y una carrera entera con esta build: Ezequiel pasó a WhatsApp cuando terminaba de instalarla y no se tocó más
      el celular. Tampoco se sacó ahí ninguna captura de los lugares armados con las formas guardadas (en la PC, los
      siete se ven igual que antes).
      Probado en la PC (20:9): la entrada con el corazón, el selector (con ADVENTURE, galaxia y bailarina), las cinco
      tarjetas con toques de verdad (`--autoplay=5`), Fácil entera con el piloto (llegó sin chocar, 16,7 ms por
      cuadro), una captura de cada uno de los otros seis lugares, el festejo del Memotest, la miniatura de un
      conjunto (`--mini`), `--sin=hilo`, y cerrar a los 2, 4, 7, 12 y 20 cuadros. Sin errores. CPU: entre 16 y 64 %,
      salvo una captura que marcó 81 % (lo más activo en el pico: Chrome, dos veces, y Godot); las cuatro
      exportaciones, 56, 40, 39 y 40 %. Sin créditos.
      Queda: el primer cuadro (la escena y el mundo, unos 180 ms) y el del primer dibujo (unos 175 ms) siguen siendo
      largos, pero caen con el corazón quieto; para bajarlos más habría que armar las mallas del parque en otro hilo
      (ya son cuentas puras, salvo la primera vez de cada forma base) y colgar las cosas de la vista de a una por
      cuadro. Sin hacer. A la vista: al cerrar una prueba de la Carrera siguen quedando de 3 a 34 "ObjectDB instances
      leaked" (ya pasaba).
- [ ] **Build 0.24.0 (09/12/2026, guardada en `build/Tiny-0.24.0.apk`, 185,4 MB, código 52; estuvo en el celular
      de Ezequiel el 11/12/2026, hasta la 0.24.1): el pecho sin el contorno de la musculosa debajo de los
      vestidos, y la guía del Maquillaje con el orden nuevo y el % de cada objetivo.** Pedido de Ezequiel de ese día:
      "arrancá por el parche del pecho que prácticamente no se vea, limá ese relieve y dejalo a la misma altura que el
      resto del cuerpo. Después pongamos algun % de completado en los objetivos de maquillaje. Pongamos que los labios
      sean el primero y el pelo el segundo, después el resto." Lámina: `docs/maquillaje_pecho_y_avance.jpg`.
      - **El pecho.** Debajo de los vestidos (galaxia, color; el buzo de LUCY_TEEN lo tapa) se veía la forma de la
        musculosa: el escote, los breteles y, junto a la axila, un borde roto con rayitas. Eran dos cosas, y ninguna
        el color (la piel repintada de `cuerpo_piel.png` es idéntica a la de arriba: 251, 176, 164):
        (1) **el relieve:** en la malla del juego la remera está modelada 1,16 mm por encima de la piel (2,16 px), como
        en el modelo de la Carrera; (2) **la luz:** en el borde de la remera el mapa de la ficha (`zonas.png`, A)
        cambia de golpe de la luz de un material a la del otro, y encima el shader reemplazaba toda la zona por la luz
        "de la forma" (`sin_tela_luz`), más pálida que la piel de al lado.
        `tools/tiny3d/maq_liso.py` (Blender, medio minuto) calcula por vértice del modelo del juego: la posición y la
        normal sin el relieve (`ropa_cuerpo.smooth_steps`, que ahora acepta la textura por parámetro y devuelve el
        detalle; con el modelo llevado a metros; 5.718 vértices bajan, a lo sumo 1,6 mm) y la luz en una franja de
        1,2 cm a cada lado del borde de la remera (un puente entre la luz del mapa de un lado y la del otro,
        interpolación armónica sobre la malla; más allá se mezcla de a poco con la del mapa, hasta los 3 cm). Sale
        `maq_cuerpo_liso.json` (7.067 vértices, 405 KB) → `assets/ropa/cuerpo_liso.json`.
        En el juego (`makeup.gd`): el archivo trae de cada vértice su posición de siempre, la nueva, la normal, la luz
        y su peso; `_buscar_liso` los ubica en la malla por posición (**Godot reordena los vértices al importar el
        .glb** y los guarda redondeados: celdas de medio px con margen; corre en el hilo que ya arma el recorte, una
        sola vez por sesión) y `_wear` arma la malla recortada con esas posiciones y normales, y con la luz en un
        atributo nuevo (`CUSTOM0`: la luz ya multiplicada por su peso, y el peso). En `tiny_meshy.gdshader`:
        `luz_bajo` (varying) reemplaza a la luz del mapa según ese peso (`con_luz_bajo`); la fórmula vieja queda solo
        para una malla sin esos datos (`--sin=liso`).
      - **Lo que costó una vuelta cada cosa:** (1) primero reemplacé la luz de toda la remera por la de la piel de
        alrededor (armónica): en el medio del pecho, donde la luz de la ficha está al máximo, daba el promedio con los
        hombros y los costados, un 10 % menos que la piel de justo arriba, y el escote quedaba como un quiebre (medido
        en las capturas: 9 niveles de 200). Con todos los vecinos pesando igual el cambio se juntaba en el borde de la
        remera (la malla tiene muchos más vértices ahí que adentro); con pesos de cotangentes, los triángulos largos
        del costado dejaban vértices sin emparejar. (2) Lo que destrabó: probar la luz del mapa TAL CUAL con el
        relieve ya limado: en el medio es continua (la de la remera y la de la piel de arriba están las dos al
        máximo). Lo que molestaba era solo el borde: de ahí el puente angosto. (3) Junto a la axila el limado bajaba
        hasta 3,4 mm (medía el hueco entre el brazo y el torso) y el borde de luz dibujaba el surco como una rayita
        clara: tope de 1,6 mm (`TOPE`); queda un pliegue fino, como de axila. (4) Mi primera idea de pasar los datos
        por el orden de los vértices no servía: el .glb y Godot tienen los mismos 83.525 vértices en otro orden.
        (5) Un `\n` escrito desde un comando de la consola llega como salto de línea de verdad (y `\\` como una sola
        barra): los parches con barras van en un archivo escrito con Write, o sin barras.
      - **La guía:** el orden es labial, pelo, sombra, delineador, máscara y rubor (`GUIA`). La cámara arranca en la
        cara, se aleja sola al llegar al pelo y vuelve a la cara al salir de él (decisión mía: sin eso, la sombra se
        pintaría de lejos); entre los demás queda como la deje quien juega. **La bandeja quedó en ese mismo orden**
        (decisión mía: así lo que toca avanza de izquierda a derecha). **El %:** un medallón arriba al medio
        (`MakeupAvance`): el producto que toca, un aro que se llena y el número. 100 % = objetivo cumplido: lo pintado
        de la zona sobre la parte con la que se termina sola (labios 80 %, sombra, delineador y máscara 75 %, rubor
        70 %) o, para el pelo, sobre el 45 % (`GUIA_PARTE`). Baja si se borra con la goma o se empieza de nuevo.
      Probado en la PC (20:9, 9:16 y el renderer de respaldo): el pecho con los dos vestidos de frente, girada 40° y
      -55° y con lupa (de frente, el verde de la piel queda parejo a lo largo del pecho: 202 de arriba abajo, sin
      escalón); la guía entera con el piloto eligiendo la segunda tarjeta con un toque de verdad (los seis objetivos
      en el orden nuevo, zoom 2, 1 en el pelo y otra vez 2); los toques de siempre sin guía (labios a 0,25 px; media
      pasada = 68 %; giro de 114° en 1 s y 15° por toque); los cinco conjuntos uno tras otro (`--autoplay=5`: el
      cuerpo limado se ubica una vez, 7.067 de 7.067) y la entrada de verdad con el corazón (con un vestido:
      `prendas cargadas` 184 ms, `vestida` 46 ms, el cuadro más largo 127 ms). Sin errores. CPU: entre 17 y 47 %; la
      exportación, 44 %. Sin créditos.
      **Instalada y medida en el celular el 11/12/2026** (Ezequiel: "Ya está enchufado"; el celular libre, en la
      pantalla de inicio; sin mandarle ningún toque; sin errores en el registro), contra la 0.23.3, que era la que
      tenía, medida minutos antes con las mismas pruebas (`cel023/m.sh`; medianas de ms por cuadro, 0.23.3 → 0.24.0):
      de cerca con el vestido color (`"--look=color --zoom=2 --shot=user://c.png --wait=26"`) 25,4 → 25,0; de cerca
      con LUCY_TEEN 23,6 → 23,3; sin ropa, bandeja abierta, zoom normal (`--desafio=-1`) 21,6 → 21,4. **El varying
      y el atributo nuevos del shader del cuerpo no cuestan nada que se vea.**
      - La entrada desde el menú con el corazón y el vestido color (scratchpad `cel024/e.sh <etiqueta> 16
        "--tiny=color"`: como `cel0232/e.sh`, con opciones de más): del telón cerrado a la pantalla lista, 613 ms →
        663 y 715 ms (`prendas cargadas` 67 → 116 y 150 ms: ubicar los 7 mil vértices alarga el hilo 50 a 80 ms, con
        el corazón latiendo; `vestida` 81 → 83 y 84 ms). El cuadro más largo, 152 → 199 y 214 ms: es el cuadro en
        que se arma la vista de Tiny, que va de 150 a 220 ms de una pasada a otra (la 0.23.3 con ADVENTURE dio 190
        en ese mismo rato), no lo nuevo. `cuerpo limado: 7067 vértices del archivo, 7067 encontrados` ahí también.
      - La guía con el piloto (`--tiny=color --autoplay=9`): los seis objetivos en el orden nuevo (zoom 2, 1 en el
        pelo y otra vez 2), 25,3 a 25,4 pintando de cerca y 19 a 20 al terminar, con el medallón a la vista.
      - En las capturas que guarda el juego, el contorno de la musculosa ya no está (ni el escote, ni los breteles,
        ni el borde roto). Queda, de cerca, una franja apenas más oscura a cada lado del pecho, donde iban los
        breteles: suave y sin borde, se lee como sombra. Lámina: `docs/maquillaje_pecho_y_avance_celular.jpg`.
      - El APK quedó también en su carpeta Descargas. Sus tres archivos, iguales byte por byte (había jugado la
        Carrera el 08/12: Medio 950 puntos; conjunto elegido, LUCY_TEEN).
      **Sin probar:** la guía con el dedo (nadie tocó la pantalla: solo el piloto y el modo captura).
      Queda: girada, junto a la axila, un pliegue fino donde el brazo toca el pecho; la franja suave donde iban los
      breteles; el 45 % del pelo sigue siendo un número mío.
- [x] **Build 0.23.3 (04/12/2026, guardada en `build/Tiny-0.23.3.apk`, 185,1 MB, código 51; estuvo en el celular
      de Ezequiel del 04 al 11/12/2026, hasta la 0.24.0): la 0.23.2 con la entrada al Maquillaje sin el cuadro de 0,67 s
      y con la tarjeta elegida de la Carrera a la vista.** OK de Ezequiel a mi propuesta: "Sí, hacela".
      - **Entrada al Maquillaje:** las tres Tiny del cartel se sortean apenas empieza `_ready` (el cartel,
        `MakeupElegir`, se crea ahí y se cuelga después, en `_build_ui`) y lo que hace falta para vestirla con la
        primera se pide en otro hilo mientras se arma el resto de la pantalla: sus prendas y, si es un vestido, la
        textura del cuerpo con piel (`_pedir_look`), y el recorte del cuerpo (`_pedir_corte`, apenas está la malla).
        Antes de avisar `listo` se espera de a un cuadro a que terminen (`_cargando_looks`, con tope de 5 s) y recién
        ahí se la viste (`_set_look(primera, true)`): en el hilo del juego queda solo instanciar las prendas y armar
        la malla recortada. En la PC limitada: `maquillaje: prendas cargadas` 34 a 64 ms y `vestida` 34 a 35 ms (con
        la 0.23.1, 568 a 613 ms); el cuadro más largo con el corazón latiendo, 159 a 265 ms (era de 552 a 602).
      - **Carrera:** la fila de tarjetas se corre hasta la elegida (ver la 0.23.2, "Corregido después de compilar").
      Probado en la PC: la entrada de verdad con el corazón tres veces (lucy, lucy y galaxia), la guía entera con el
      piloto eligiendo la segunda tarjeta con un toque de verdad, los toques de siempre sin guía (labios a 0,25 px;
      media pasada = 68 %; giro de 114° en 1 s) y el selector de la Carrera con bailarina y con galaxia guardadas.
      Sin errores. Al cerrar la prueba de la entrada (`--quit-after`) quedan 2 "ObjectDB instances leaked" (dos
      `RefCounted` sin dueño; con la 0.23.1 quedaba 1): es el corte a mitad de camino, sin mirar más. En dos de
      las tres entradas de la PC hubo una tanda de cuadros de 140 a 195 ms después de abrirse el telón: ya pasaba con
      la 0.23.1 (en una de dos); en el celular, con la 0.23.2, no (un cuadro de 62 ms).
      **En el celular (04/12/2026):** instalada sin tocar la pantalla (estaba bloqueado y después Ezequiel pasó a
      WhatsApp) y copiada a Descargas (`/sdcard/Download/Tiny-0.23.3.apk`; ahí quedó también la 0.23.2, de un rato
      antes). Medida cuando avisó ("Ya está libre"), sin mandarle ningún toque y sin errores en el registro: la
      entrada al Maquillaje desde el menú con el corazón (`cel0232/e.sh`), la 0.23.3 dos veces, la 0.23.2 (puesta un
      momento con `adb install -r -d`) y otra vez la 0.23.3, que es la que quedó:
      - Del telón cerrado a la pantalla lista: 0.23.0 (medida una hora antes), 406 ms; 0.23.2, 1.081 y 1.250 ms;
        **0.23.3, 616, 629 y 642 ms.** Entrar vestida cuesta ahora unos 0,22 s (eran 0,7 a 0,85).
      - El cuadro más largo con el corazón latiendo: 0.23.0, 131 ms; 0.23.2, 669 y 819 ms; **0.23.3, 213 a 219 ms**
        (`prendas cargadas` 33 a 55 ms: casi no hay que esperarlas; `vestida` 82 a 88 ms).
      - Lo que queda: el cuadro en que se arma la vista de Tiny pasó de 132 a unos 215 ms. Ahí se leen de la placa
        los datos de la malla del cuerpo (`_datos_malla`, para el recorte), que antes se leían al vestirla. Para
        bajarlo habría que traer los recortes ya hechos desde `build_assets.py`. Sin hacer.
      - Con el cartel abierto, 21,0 a 21,4 ms por cuadro (20,0 a 20,6 la 0.23.2 en ese rato: igual).
      - Sus tres archivos, iguales byte por byte al terminar.
      **Sin probar ahí:** nada con el dedo (elegir otra Tiny, la guía, el selector de la Carrera con la fila corrida).
      CPU: capturas entre 24 y 47 %; la exportación, 60 % (java, powershell, la app de Claude). Sin créditos.
- [x] **Build 0.23.2 (04/12/2026, guardada en `build/Tiny-0.23.2.apk`, 185,1 MB, código 50; estuvo en el celular de
      Ezequiel unos minutos ese día; superada por la 0.23.3): la 0.23.1 sin la ropa blanca también en la Carrera.** Respuesta de Ezequiel a
      mi pregunta de si en la Carrera la dejaba o la sacaba: "Sacala en la carrera también y pasame el apk".
      - **Carrera:** el selector ya no ofrece la deportiva (`CarreraTiny.NUNCA`): quedan cinco tarjetas (ADVENTURE,
        LUCY_TEEN, galaxia, color y bailarina). Quien la tenía elegida, o entra por primera vez, arranca con ADVENTURE
        (el primero de la lista: `CarreraTiny.elegido`); lo guardado en `carrera.cfg` no se toca hasta que se elija
        otro. El festejo del Memotest usa la misma regla (`festejo.gd`). El conjunto sigue en `skins.json` y en el APK
        (0,75 MB): solo se llega con la opción de prueba `--skin=deportiva`. Ezequiel tenía elegida la bailarina: para
        él no cambió nada.
      - **El APK:** instalado por USB y copiado a la carpeta Descargas de su celular
        (`/sdcard/Download/Tiny-0.23.2.apk`); en la PC, `build\Tiny-0.23.2.apk`.
      Probado en la PC (20:9): el selector (cinco tarjetas, ADVENTURE elegida), las cinco tarjetas con toques de
      verdad (`--autoplay=5`), una carrera en Fácil con el piloto, `--skin=deportiva` (sigue andando como prueba), y
      con `skin="deportiva"` guardada en un `carrera.cfg` de prueba de la PC (borrado después): la Carrera y el
      festejo del Memotest pasan a ADVENTURE. Sin errores. (Al cerrar una captura de la Carrera o del Memotest quedan
      de 1 a 11 "ObjectDB instances leaked": ya pasaba con la 0.23.0, 11 y 5; sin mirar.)
      **En el celular (04/12/2026; apareció enchufado y libre, en la pantalla de inicio; sin mandarle ningún toque;
      sin errores en el registro).** La entrada al Maquillaje desde el menú con el corazón (`cel0232/e.sh`, una
      pasada por build), la 0.23.0 y enseguida la 0.23.2:
      - 0.23.0: con el corazón latiendo, 27 cuadros, 6 de más de 34 ms, el más largo 131 ms; al abrirse, 58 ms.
      - 0.23.2: `maquillaje: vestida (adventure): 699 ms`, de un saque: **un cuadro de 669 ms con el corazón quieto**
        (28 cuadros, 7 de más de 34 ms); al abrirse, 34 ms. **La entrada tarda 0,7 s más** (es lo de la 0.23.1:
        vestirla detrás del telón, en el hilo del juego). Se puede sacar cargando el conjunto en otro hilo mientras
        se arma el resto de la pantalla (como al elegir otra Tiny) y esperándolo antes de avisar `listo`: propuesto a
        Ezequiel ("Sí, hacela") y hecho en la 0.23.3.
      - Con el cartel de las Tiny abierto: 22,6 a 22,8 ms por cuadro la 0.23.0 (Tiny detrás con la ropa blanca) y
        19,7 la 0.23.2 (con ADVENTURE puesto: debajo de la ropa el cuerpo va recortado).
      - La Carrera (captura que guarda el juego, `cel0232/f.sh carrera "--scene=carrera --wait=7"`): el selector con
        las cinco tarjetas y la suya (bailarina) elegida, como en la PC.
      - Sus archivos (`carrera.cfg`, `records.cfg`, `ajustes.cfg`), iguales byte por byte. Había jugado esa mañana
        (Medio 940 y Experta 1.150 puntos, tres estrellas; Difícil 360, sin llegar).
      **Corregido después de compilar (no está en este APK; va en la 0.23.3):** en el selector de la Carrera,
      si el conjunto elegido era de los últimos, su tarjeta quedaba cortada a la derecha (o afuera): la fila no se
      corría hasta ella, porque `_mostrar_carta` se llamaba con el cartel todavía escondido, sin medidas. Ahora se
      llama al abrir el cartel, espera dos cuadros y corre la fila por cuenta. Es de antes (se vio en la captura del
      celular: él tiene elegida la última). Probado en la PC con bailarina y con galaxia guardadas.
      **Sin probar ahí:** elegir otra Tiny con el dedo (la trabadita de ponerse el conjunto), la guía con el dedo y
      jugar la Carrera con esta build.
      CPU: capturas entre 16 y 36 %, salvo dos que marcaron 68 y 77 % (lo más activo en el pico: la app de Claude,
      explorer y msedgewebview2); la exportación, 54 %. Sin créditos.
- [x] **Build 0.23.1 (02/12/2026, guardada en `build/Tiny-0.23.1.apk`, 185,1 MB, código 49; nunca se instaló: la
      incluye la 0.23.2, que es la que se midió en el celular): la 0.23.0 sin la ropa blanca y sin los aros sobre
      Tiny.** Pedido de Ezequiel al ver la 0.23.0 en su celular: "Nunca ofrecer el skin base de tiny (ropa blanca) y
      no marcar con un circulo en la cara o pelo lo que hay que pintar, ya el maquillaje y su logo es bastante (o
      tiene que ser) claro". Lámina: `docs/maquillaje_guiado_0231.jpg`.
      - **Los aros** (las "pistas" que yo había agregado sin que las pidiera) se sacaron del todo: código borrado.
      - **El cartel** ya no ofrece la deportiva (`NUNCA` en `makeup_elegir.gd`): quedan cuatro conjuntos para rotar
        (ADVENTURE, LUCY_TEEN, galaxia y color), de a tres.
      - **Tiny entra ya vestida** con la primera de las tres (antes, detrás del cartel se la veía con la ropa
        blanca mientras se elegía): se la pone detrás del telón del corazón, antes de avisar que la pantalla está
        lista (en la PC limitada, 0,57 a 0,61 s más con el corazón quieto: `[tiempos] maquillaje: vestida (lucy)`).
        Al elegir otra, el conjunto se carga en otro hilo y aparece con su saltito y "¿Cómo me queda?" (en la
        0.23.0 se cargaba de un saque en el hilo del juego al tocar la tarjeta: una trabada), y la cámara espera
        0,9 s antes de ir a la cara, para que se vea la ropa. Decisión mía: si eligen la que ya tiene puesta, no
        cambia nada y arranca la guía.
      Probado en la PC (20:9): el cartel (ADVENTURE, LUCY_TEEN y galaxia; Tiny detrás con ADVENTURE), la guía entera
      con el piloto eligiendo la segunda tarjeta con un toque de verdad (los seis objetivos), los labios y el pelo
      sin aros, y la entrada de verdad desde el menú con el corazón (dos veces; sin errores ni nada sin liberar al
      cerrar). CPU: capturas entre 18 y 34 %, las dos exportaciones 48 y 42 %. Sin créditos.
      **Sin instalar ni medir en el celular.** A mirar ahí, contra la 0.23.0 (`build/Tiny-0.23.0.apk`): cuánto
      alarga la entrada vestirla detrás del telón, y si al elegir otra Tiny se nota la trabadita de ponerse el
      conjunto (0,25 a 0,3 s la primera vez, medido en la 0.12.1). Ningún shader cambió.
      **Preguntado a Ezequiel** si la regla de no ofrecer la ropa blanca vale también para la Carrera (ahí la
      deportiva era uno de los seis conjuntos y el que venía elegido). Contestó el 04/12/2026: "Sacala en la carrera
      también" (build 0.23.2).
- [x] **Build 0.23.0 (02/12/2026, guardada en `build/Tiny-0.23.0.apk`, 185,1 MB, código 48; estuvo en el celular de
      Ezequiel del 02 al 04/12/2026, hasta la 0.23.2): los cambios de la reunión con Santi.** Pedido de Ezequiel de ese día: "Algunos
      cambios post reunion con santi: 1. Música off por defecto, activable desde el menú si se quiere 2. Minijuego
      puzzle: Después de elegir la dificultad, que permita elegir en un menú interactivo que rompecabezas armar 3. La
      trancisión después de haber completado un puzzle hasta que aparecen los botones del menú, más rápida 4. Minijuego
      maquillaje, desactivamos la parte de vestir, pero cuando se ingresa al minijuego te hace elegir una de las tiny ya
      vestidas como variantes (hasta 3, que roten) y haya objetivos marcados de lo que hay que hacer. Básicamente que se
      vaya guiando al jugador, que del menu de maquillajes, se pueda tocar solamente el que tiene el objetivo. Ej: El
      objetivo es pintar los labios, entonces los demas maquillajes quedan bloqueados (color apagado) y con color el
      pintalabios, el color a usar: libre. Se habilita el siguiente maquillaje cuando saltan los brillitos de que se
      completó la tarea (o superficie pintada). Zoom en la cara cuando empieza, pero después libre. En el objetivo de
      teñir, zoom out automático. Mejores diseños de interfaz y logos más claros de maquillaje." Lámina (antes y
      ahora): `docs/maquillaje_guiado.jpg`.
      - **Música:** apagada de entrada (ver Sonido).
      - **Rompecabezas:** después de la dificultad, el cartel "¿Cuál armamos?" con las 11 ilustraciones y una carta
        con signo de pregunta (la que toque); el final muestra los botones al segundo (eran 3,4 s de brillitos). Ver
        la tabla, `scripts/puzzle/`.
      - **Maquillaje guiado.** Al entrar, "¿Con cuál jugamos?": tres Tiny ya vestidas, que rotan (hay cinco conjuntos:
        deportiva, ADVENTURE, LUCY_TEEN, galaxia y color). Al elegir, Tiny se pone ese conjunto y empieza la guía:
        seis objetivos en orden, labios, sombra, delineador, máscara, rubor y pelo (`GUIA` en `makeup.gd`). En la
        bandeja solo se puede tocar el producto que toca (con color y un aro rosa que late); los demás van en grises
        y, si se tocan, suena "boing" y rebota el que sí. El color es libre. Sobre Tiny, uno o dos aros rosas laten
        donde va el objetivo (boca, ojos, mejillas, pelo) y se apagan mientras se pinta. Cuando la zona se termina
        sola (los brillitos), un segundo después se tilda ese producto y se habilita el que sigue; el pelo, que
        recién se termina solo con el 97 %, cuenta con el 45 % teñido (`GUIA_PARTE`). La cámara arranca con la cara
        de cerca y la lupa queda libre; al llegar al pelo se aleja sola. Con los seis hechos Tiny festeja ("¡Quedé
        hermosa!") y queda todo libre, con los adornos abiertos y la goma. La ropa ya no se cambia adentro.
        **Decisiones mías, que se pueden cambiar:** la guía reemplaza al cartel de Libre o Desafíos de la 0.22.0
        (los desafíos con tiempo quedaron apagados, en el código); el botón de los cuatro cuadraditos vuelve a
        elegir Tiny; "repetir" borra y empieza la guía de nuevo; la goma y los adornos (brillitos, stickers,
        accesorios) recién se habilitan al terminar; el corazón de arriba ("lista") sigue andando en cualquier
        momento; las pistas sobre Tiny (no las pidió: se sacan con una línea, `_poner_pistas`); sin voz nueva
        (al abrir el cartel dice "¿Qué me ponemos ahora?", que ya estaba).
      - **Íconos del maquillaje:** dibujados a color sobre botones blancos (labial fucsia con tapa dorada, paleta de
        tres sombras, lápiz delineador, máscara con cepillito, polvera con brocha, mechón con mechas de color,
        estrella con corazón, destellos, figurita, goma) y cada producto de los ojos con su botón (antes, un grupo
        "ojos" con tres adentro). Ver la tabla, `makeup_tray.gd` y `tools/ui_kit.py`.
      - **Lo que costó una tarde: un aviso al cerrar las capturas** ("39 resources still in use at exit", texturas sin
        liberar). Eran tres cosas. (1) La de verdad: `MakeupElegir` tenía una `static var` (la bolsa de las Tiny); con
        ella, cuando el menú carga el Maquillaje por adelantado en otro hilo, al cerrar quedaban sin liberar seis
        scripts de la interfaz (`ui.gd`, `icon_button.gd`, `doodles.gd`, `accessory_art.gd`, `records.gd`,
        `ranking.gd`) y las texturas de `UI._piezas`. La bolsa pasó a `Game.recuerdos`. (Otras `static var`, como las
        de la Carrera, no lo hacen: no se sabe por qué esa sí. **Con un script nuevo que tenga `static var`, mirar
        el final del registro de una captura del menú.**) (2) De las pruebas: con `--scene=...` la pantalla de inicio
        pedía el menú y sus 32 imágenes en otro hilo y se reemplazaba sin retirarlos (los "33 ObjectDB instances
        leaked" de todas las capturas de siempre eran eso); ya no los pide. (3) `Game` retira lo pedido por
        adelantado antes de cerrar una captura. Perdí varias vueltas creyendo que era el botón redondo (el aviso
        aparecía o no según qué se abría): lo que lo destrabó fue el registro detallado (ver las opciones de prueba,
        `--verbose`) y probar el menú, donde salía siempre.
      Probado en la PC (20:9, 9:16 y el renderer de respaldo): la guía entera con el piloto (`--tiny=color
      --autoplay=9`: los seis objetivos en orden, zoom 2 hasta el rubor y 1 en el pelo, termina con los brillitos en
      la mano); el cartel con un toque de verdad en la segunda Tiny y un toque en un producto bloqueado (no cambia la
      herramienta); las pruebas de siempre sin guía (labios a 0,25 px; media pasada = 68 %; sticker; giro de 114° en
      1 s y 15° por toque; el maquillaje automático; los cinco conjuntos con `--autoplay=5`); un desafío apagado
      resuelto por el piloto (4 de 4, 840 puntos); la entrada con el corazón; el menú con la música apagada; el
      cartel de los rompecabezas, una partida armada sola y su final; una Carrera y un Memotest. Sin errores y, ahora,
      sin nada sin liberar al cerrar. CPU: capturas entre 23 y 39 %, importar 26 %, exportar 40 %. Sin créditos.
      **Instalada y medida en el celular el 02/12/2026** (Ezequiel: "Ya está enchufado"; el celular estaba libre, en
      la pantalla de inicio; scratchpad `cel023/m.sh <etiqueta> "<opciones>" [segundos]`, que no toca la pantalla,
      baja la captura que guarda el juego y al salir borra siempre `prueba.txt` y las capturas; sin errores en el
      registro). La 0.21.1, que era la que tenía, medida en el mismo rato (medianas de ms por cuadro):
      - Bandeja abierta, zoom normal, sin ropa (la 0.21.1 con `""`, la 0.23.0 con `--desafio=-1`): 19,6 la 0.21.1 y
        **20,8 la 0.23.0**. El milisegundo no es de dibujar la bandeja: es que la bandeja nueva es más baja y se ve
        más de Tiny. Comprobado en la 0.23.0 con tres alturas (modo captura, zoom normal): plegada (222 px) 20,5; con
        la repisa de colores (398 px) 20,1; con la de los adornos (526 px) 19,5.
      - De cerca con LUCY_TEEN, sin guía (`--look=lucy --zoom=2 --shot=user://c.png --wait=26`): 22,2 y 22,6.
      - La guía (solo la 0.23.0): labios con la cara de cerca y LUCY_TEEN, 22,7 (sin los aros, `--sin=pistas`, 22,6:
        no cuestan nada); el paso del pelo con el vestido color, 18,5; la guía en vivo, sin modo captura
        (`--tiny=lucy`), 23,4 a 24,0; el piloto (`--tiny=color --autoplay=9`) cumplió los seis objetivos ahí también
        (25,6 mientras pinta de cerca, 18,5 a 19,2 en el pelo). Con el cartel de las Tiny abierto, 22,6 (el velo que
        cubre toda la pantalla cuesta unos 2 ms; es una pantalla quieta).
      - Las capturas que guarda el juego en el celular (el cartel, los labios con su aro, el pelo) se ven como en la
        PC: `cel023/img/cel_cuatro.jpg` del scratchpad.
      - Sus archivos: `carrera.cfg` y `records.cfg`, iguales byte por byte. `ajustes.cfg` cambió solo, como estaba
        previsto: la música pasó de 3 a 0 y quedó `version=2` (los sonidos siguen en 3). Al prenderla desde el
        engranaje va al 4, no al 3 que él tenía: el nivel anterior no se guarda.
      Ningún shader cambió.
      **Sin probar:** la guía con el dedo (si el 45 % del pelo es poco o mucho, si el segundo de espera entre un
      objetivo y el otro se siente bien, si el delineador, que de cerca tiene el pincel fino, cansa), tocar el cartel
      de las Tiny y el de los rompecabezas con el dedo (en el celular solo corrieron el piloto y el modo captura: no
      se le mandó ningún toque) y el final del Rompecabezas ahí.
      **A la vista:** con la cara de cerca, debajo de los dos vestidos (galaxia y color) se nota en el pecho el parche
      donde estaba la remera (más pálido que la piel del cuello, con un borde recto junto al bretel): ya estaba (ver
      "Ropa modelada en el Maquillaje"), pero antes los vestidos se miraban de cuerpo entero. Arreglarlo es rehacer la
      luz de esa piel en `build_assets.py` (la de la ficha ahí es la de la remera blanca). Sin tocar.
      **Los desafíos con tiempo de la 0.22.0 ("Copiá el look") quedan apagados** (Ezequiel, 02/12/2026, a mi
      pregunta de si los dejaba apagados o los ofrecía como segundo modo después de la guía: "Dejalos apagados"):
      siguen en el código (`makeup_desafio.gd`, solo con `--desafio=<n>` y `--modos`) y no se ofrecen en el juego; no
      proponerlos de nuevo salvo que él los pida. Con eso tampoco siguen el torneo ni sus récords. Ideas sin hacer:
      una frase de Tiny por objetivo (hay voz para cada producto, pero se dice al terminar la zona), más conjuntos
      para rotar, y que "mis récords" muestre algo del Maquillaje.
- [x] **Build 0.22.0 (02/12/2026, guardada en `build/Tiny-0.22.0.apk`, 184,4 MB, código 47; nunca se instaló y la 0.23.0 le cambió la entrada y la bandeja: los desafíos quedaron apagados; sin instalar:
      el celular se desenchufó mientras compilaba): la 0.21.1 más los desafíos del Maquillaje y su bandeja
      rediseñada.** Pedidos de Ezequiel de ese día: "proponemos objetivos de juego para el juego de maquillaje. Que se
      pueda elegir "Libre" u "Objetivos con tiempo" como competencias o torneos de maquillaje donde hay objetivos de
      colores y cosas, etc" y, a mi propuesta ("Copiá el look" con tiempo y cuatro dificultades; después, el torneo):
      "Sí, arrancá, pero rediseñá bien el menu / interfaz de iconos, está incómodo y feo". Láminas:
      `docs/maquillaje_bandeja_nueva.jpg` (antes y ahora) y `docs/maquillaje_desafios.jpg`.
      - **La bandeja** (ver la tabla, `makeup_tray.gd`): una fila de siete botones grandes con ícono blanco, la
        repisa de gelatina con las pastillas de color, y girar y la lupa a los costados. Decisiones mías, que se
        pueden cambiar: la ropa pasó a ser un grupo más (ya no hay solapas); los accesorios se eligen con el busto
        a la vista, no de cuerpo entero; la lupa es un solo botón (va y viene entre el busto y la cara; con los
        vestidos, entre el cuerpo entero y el busto: el zoom "de lejos" del maquillaje ya no se alcanza); el botón
        de cada producto lleva una gotita del color elegido; las mejillas son coral (hacía falta un séptimo color)
        y su ícono es una carita (una brocha se confundía con la lupa). De alto: 222 px de diseño cerrada (antes
        208), 398 con una repisa de colores y 526 con la de los ojos (antes hasta 714).
      - **Al entrar** sale el cartel "¿Cómo jugamos?": una ficha ancha, Libre, y cuatro de Desafíos (Fácil, Medio,
        Difícil, Experta), cada una con tantas pastillas como objetivos y, si hay, su mejor puntaje. Se vuelve a
        él con el botón de los cuatro cuadraditos de la barra de arriba. Al elegir, Tiny arranca sin nada puesto.
      - **Copiá el look** (`makeup_desafio.gd`): arriba, el pedido (una fichita por objetivo) y la barrita de
        tiempo. Objetivos: una zona de un color (la fichita es una pastilla de ese color con el ícono del
        producto), un accesorio, un sticker o un conjunto de ropa. Fácil: 2 objetivos y 75 s; Medio: 4 y 95 s;
        Difícil: 6 y 120 s; Experta: 6 y 120 s, y el pedido se esconde a los 8 s (signos de pregunta; el tiempo
        corre recién ahí; al final se muestra). Cada fichita se tilda sola cuando su objetivo está cumplido y se
        destilda si se deshace. Una zona cuenta cuando el 60 % queda del color pedido (mejillas 55 %, pelo 40 %),
        y los colores casi iguales de la paleta también valen (`PARECIDO`). Termina al acabarse el tiempo o con el
        corazón de arriba: 100 puntos por objetivo y, con todos cumplidos, 5 por cada segundo que sobró; una
        estrella con algo cumplido, dos con todo, tres con todo y el 30 % del tiempo de sobra. El resultado es
        una ficha apoyada arriba de la bandeja (estrellas, puntos, récord, y repetir, el que sigue y elegir):
        Tiny se sigue viendo, y festeja. Sin voz nueva (costaría créditos).
      - **Cómo sabe el juego de qué color quedó una zona:** ya contaba cuánto se pintó de cada una, pero no con
        qué color (cada trazo guarda el suyo en la textura). Ahora `_mark` anota en cada celda el último color
        que le pasó por encima (`cell_color`) y lleva la cuenta por color (`color_n`); la goma y el relleno de
        cuando una zona se termina sola también. Preguntar es una división, no un recorrido.
      Probado en la PC (20:9, 9:16 y el renderer de respaldo): los seis estados de la bandeja; toques de verdad
      (labios a 0,25 px; media pasada = 68 %; sticker; giro de 112° en 1 s y 15° por toque; la lupa); la ropa
      (`--autoplay=5`: los cinco conjuntos y vuelve); el maquillaje automático; el cartel; los cuatro desafíos, con
      el piloto resolviendo Medio (4 de 4, 840 puntos, tres estrellas) y Experta (6 de 6 con ropa, 1.190). Sin
      errores. CPU: entre 22 y 44 % (la exportación, 44 %).
      **Sin instalar ni medir en el celular** (Windows dejó de verlo: cable o puerto). La anterior, por si hay que
      comparar, es `build/Tiny-0.21.1.apk`: para medir, `maq/mm.sh <etiqueta> "<opciones>"` del scratchpad (la
      0.21.1 con `""`; la 0.22.0 con `"--desafio=-1"`, Libre, y `"--desafio=2"`). Ningún shader cambió.
      **Sin probar:** jugar un desafío con el dedo (si los tiempos alcanzan, si se entiende el pedido, si los
      colores parecidos confunden) y el camino de verdad desde el menú (cartel, elegir, jugar): en la PC se probó
      con las opciones de prueba, no tocando el cartel.
      **Falta, de lo propuesto:** el torneo (tres rondas con tema, copa de bronce, plata u oro); que "mis
      récords" del home muestre los del Maquillaje; las tablas con otros jugadores (habría que sumar cuatro a las
      13 de `Ranking.TABLAS`). Ideas para después: tema con paleta en vez de colores exactos, relevos, desafío del
      día, premios que se desbloquean. A la vista: el dibujo del producto que sigue al dedo y los stickers y
      accesorios siguen con contorno oscuro (son lo que se le pone a Tiny).
- [x] **Build 0.21.1 (02/12/2026, guardada en `build/Tiny-0.21.1.apk`, 184,0 MB, código 46; estuvo en el celular de
      Ezequiel ese día, hasta la 0.23.0): la 0.21.0 con el show de noche aligerado y más neón en su piso.**
      Pedidos de Ezequiel de ese día: "Sí, aligeralo" (el show iba a 47 cuadros por segundo en su celular) y,
      mientras tanto: "Al piso de colores del escenario Show de noche, se le puede poner un poquito más de neon?".
      **Medida en el celular (medianas de ms por cuadro, 30 s de Medio con el piloto; entre paréntesis, la 0.21.0
      una hora antes): show 17,2 y 17,1 (21,4: de unos 47 a unos 58 cuadros por segundo); bosque 17,0 (17,8); mar
      16,9 (17,1). Sin errores.** GIF del piso: `docs/carrera_show_neon.gif`.
      - **Qué pesaba, medido en el celular** con una build de prueba (la 0.21.0 más las opciones `--sin=` nuevas;
        scratchpad `pop/m.sh <etiqueta> "<opciones>" [lugar]`: 30 s de Medio en el show con el piloto y LUCY_TEEN;
        medianas de ms por cuadro): como estaba, 21,4; sin los haces de luz, 18,3; sin chispas ni resplandores,
        18,6; sin lo que se dibuja en el cielo, 19,2; sin el confeti, 19,9; sin sombras, 19,9; sin haces ni cielo,
        17,9; sin haces, cielo ni sombras, 16,7. No se suman (cerca de 16,7 cada cosa que se saca ahorra cuadros
        perdidos, no milisegundos). En la PC, `--cuenta` mostró que el show y los dulces dibujan casi lo mismo
        (unos 195 y 175 dibujos, 790 y 765 mil triángulos: la mitad es Tiny): lo que pesaba no eran las cosas sino
        lo transparente que se suma encima y el cielo.
      - **Qué se hizo, sin sacar nada a la vista:**
        - Haces de luz (`lugar_haz`): se dibuja una sola cara del cono (`cull_front`: la de adentro, que se ve
          también con la cámara metida en el haz) y la fuerza subió (show 0,56, mar 0,33) para que se vean igual.
          Con las dos caras cada haz sumaba dos veces sobre los mismos pixeles. Vale también para los rayos del mar.
        - Chispas (`lugar_fx`): cada pixel calcula solo la forma de su clase y sin potencias; el cuadrado de los
          resplandores va al 80 % (`HALO`: lo de afuera casi no daba luz y se pagaba igual). Vale para todos los
          lugares (el bosque tiene muchos).
        - Cielo (`Cielo`, 2D): las 46 estrellas van en un solo dibujo (`draw_multiline_colors`, cada una una
          crucecita) y cada fuego artificial en dos (estelas de color y chispas blancas), en vez de un círculo por
          estrella y por chispa (158 dibujos por cuadro). Las estrellas son también las del bosque y la nieve.
        - Confeti: 56 papelitos en vez de 90.
        - Sombras: en el show, lo de lejos (público, torres, pantallas, escenario: las zonas con `"sombra": false`
          en `DEFS`) no hace sombra. En la PC las sombras pasaron de 108 a 60 dibujos.
      - **El piso del show** (`lugar_camino`, estilo 4). Primero le puse a cada baldosa un borde de tubo de neón
        y Ezequiel lo corrigió sin verlo: "Podemos hacer toda la baldosa y no solo los bordes? Pero el neon tiene
        que ser leve y solo estar el neon cuando se enciende la baldosa". Quedó así: cuando la ola prende una
        baldosa (`encendida`: la mitad alta de la ola), toda ella suma una luz más blanca, suave, que clarea un
        poco la juntura de alrededor; apagada, queda como antes.
      - De paso: Godot había pasado solo 17 texturas a comprimidas para la placa (ver Android, "Después de
        exportar"); corregido antes de compilar esta build.
      - **Error mío:** la ayuda de medición nueva no borraba `files/prueba.txt` al terminar y quedó unos 15
        minutos en el celular, con el celular en la pantalla de inicio y después bloqueado (si Ezequiel abría el
        juego, arrancaba solo en el show con el piloto). Lo borré al verlo y `pop/m.sh` ahora lo borra siempre.
        Sus tres archivos quedaron iguales.
      Probado en la PC: el show, el mar y el bosque con las mismas opciones de antes (se ven igual; los fuegos
      ahora son estelas), sin errores. CPU: entre 22 y 54 % (las exportaciones, con menos núcleos: ver Android).
      **Falta:** que Ezequiel vea el piso con neón y el show en su celular. Si hiciera falta más margen en el show,
      lo que queda por abaratar son las sombras de lo cercano y los resplandores grandes. Sigue pendiente lo de la 0.21.0: jugar la deslizada con el dedo, el modo libre en el celular y el
      milisegundo de la playa.
- [x] **Build 0.21.0 (02/12/2026, guardada en `build/Tiny-0.21.0.apk`, 184,0 MB, código 45; estuvo en el celular
      de Ezequiel ese día; superada por la 0.21.1): la 0.20.0 más agacharse (Tiny se desliza), lo que cruza de costado a
      la altura de la cabeza y el bosque sin los circulitos del sendero.** Pedidos de Ezequiel de ese día: "La de
      deslizarse corriendo nomas y al mapa de los hongos, sacarle los circulitos del piso" y, al preguntarle si
      compilaba: "Sí, compilala". Lámina `docs/carrera_agacharse.jpg` y GIF `docs/carrera_agacharse.gif`.
      - **Bosque:** los circulitos eran las piedras celestes que latían en el sendero (`lugar_camino`, estilo 3):
        se sacaron (y los uniformes `piedra` y `piedra_brilla`). Queda la tierra lila lisa con sus rayitas.
      - **La animación (Meshy, 8 créditos: ver Reglas).** `tiny_meshy4_anim_desliza.glb`: 53 cuadros (1,77 s). Qué
        trae: un envión con un brazo arriba (cuadros 0 a 12), cae (14 a 16), va por el piso de costado con los pies
        adelante (18 a 28), se levanta (30 a 36) y termina de pie, agachada (38 a 52). Dos cosas hubo que resolver en
        `meshy_pesos.py`:
        - **El esqueleto nuevo no es el del 13/11** aunque se pidió con el mismo archivo: las articulaciones vienen
          corridas hasta 8 mm y los ejes de algunos huesos girados (el pie derecho, 12°). Las claves de una acción
          son giros respecto del reposo de SU esqueleto: copiadas tal cual, cada giro se haría alrededor de un eje
          torcido. `retarget(sc, arm, src, act)`: cuadro por cuadro mira cuánto movió la acción cada hueso en el
          espacio del esqueleto (su pose por la inversa de su reposo), le pide ese mismo movimiento al hueso del
          esqueleto de siempre y vuelve a escribir las claves. Si los reposos son iguales no toca nada: las ocho
          animaciones que ya estaban quedaron idénticas, número por número, en el cuerpo y en dos conjuntos
          (scratchpad `desliza/cmp_glb.py <antes.glb> <ahora.glb>`).
        - **Clavada en el lugar** (`FLAT`, en `in_place`): la deslizada arranca con un envión y después frena;
          sacándole una velocidad pareja, como al salto, Tiny se adelantaba más de un metro y volvía. Se le saca,
          cuadro por cuadro, todo lo que la cadera avanza. El promedio (2,31 m/s) queda en el archivo de avance
          (es el aire del pelo).
        Cadena, todo gratis: `meshy_pesos.py` → `meshy_pelo4.py` → `meshy_mechones4.py` (scratchpad
        `v10/corre4.sh`, 7 minutos) → los seis conjuntos (scratchpad `desliza/skins_todas.sh [conjuntos]`, 15
        minutos) → `build_assets.py --carrera` → importar → otra vez las dos cosas.
      - **En el juego** (`CarreraTiny.deslizar()`, `_deslizarse`): de la animación se usa el medio. Entra en el
        segundo 0,37 (ya va cayendo: `DESLIZA_ENTRA`), con `play_section` y un fundido de 0,08 s; el tramo en que
        va por el piso (0,57 a 0,93 s de la animación, `DESLIZA_PISO`) se estira a 0,8 s (`DESLIZA_DURA`) bajando
        la velocidad del reproductor; al levantarse (hasta 1,2 s, `DESLIZA_SALE`) se funde con la carrera. En
        total, 1,1 s; `agachada` (pasa por debajo) dura unos 0,9. Decisiones mías: si se pide en el aire, el salto
        se apura (por 2,6) y se desliza apenas apoya (`carrera.gd` lo vuelve a pedir durante 0,5 s); desde la
        deslizada se puede saltar y cambiar de carril. Un conjunto sin la animación solo se achica.
      - **Controles** (`carrera.gd`): deslizar el dedo hacia abajo, o las teclas S y flecha abajo. Las flechitas del
        comienzo son cuatro. Las tres primeras veces que viene algo de costado aparece una flecha grande hacia
        abajo, recién cuando faltan 0,8 s (`Pista.abajo`, `CarreraMundo.pasa_cerca`): mostrada antes, quien se
        agacha al verla se levantaría justo debajo. Sonido nuevo, gratis: `desliza`.
      - **Lo que cruza de costado** (fila `"pasa"`; `CarreraMundo._poner_pasa`, `_pasan`, `LUGARES[...].pasan`):
        una pieza de 4,2 m de punta a punta que espera lejos y alto a un costado (`PASA_LEJOS` 11 m, `PASA_SUBE`),
        viene bajando cuando a Tiny le faltan 2,6 s (`PASA_SEG`), queda sobre los tres carriles a 1,42 m
        (`PASA_Y`: lo sólido, de 1 a 1,8 m) justo cuando ella llega y sigue hacia el otro lado. Como lo que viene
        de frente, se mueve según lo que avanza ella. No se esquiva ni se salta: hay que agacharse (choca en
        cualquier carril si no va `agachada`, a menos de 0,45 m). En el piso, donde va a cruzar, una franja de
        flechitas turquesa. Cuando Tiny ya pasó, la pieza sube enseguida: si no, quedaba entre ella y la cámara
        (que viene 4 m atrás) y la tapaba. La fila que sigue va un 30 % más lejos. Cuántas: 1 de 10 filas en
        Fácil, 2 de 15 en Medio, 2 de 17 en Difícil, 3 de 19 en Experta. No hay moneditas cerca del cruce.
        Las piezas (`CarreraPiezas`, a mano, sin créditos; miran hacia +x y el mundo las da vuelta si vienen del
        otro lado): parque, un pasacalle de banderines con dos racimos de globos (`pasacalle`); playa, dos
        gaviotas con una tira de banderines y un cartel de sol (`pasa_playa`); dulces, dos nubes de algodón de
        azúcar con una tira de golosinas; bosque, dos hadas de luz con una guirnalda de flores que brillan y
        sueltan esporas; mar, un cardumen largo; nieve, el trineo de Papá Noel con tres renos; show, un cartel de
        neón que llevan dos drones. Están quietas (no aletean ni galopan).
      - `tools/run_limited.ps1` acepta `RUN_LIMITED_NUCLEOS=<n>` (menos núcleos que los 6 de siempre).
      Probado en la PC: cada lugar con `--solo=pasa` (el piloto se agacha en todos los cruces); Fácil, Medio,
      Difícil y Experta enteras con el piloto (llegó sin chocar; en Experta, cinco cruces); sin hacer nada pierde
      las tres vidas en los tres primeros cruces; los gestos con eventos de verdad (`--autoplay=3`: deslizar
      hacia abajo → la animación "desliza" y después "correr"); el modo libre 75 s (dos puestos, 16,7 ms por
      cuadro); dos conjuntos con pollera de cerca (`--vista3d=1220`); 9:16 con el renderer de respaldo. Sin
      errores.
      **En el celular (02/12/2026, apareció enchufado y libre; scratchpad `cel021/p.sh`; la 0.18.0, que era la que
      tenía, medida en el mismo rato; todo con el piloto y LUCY_TEEN; sin errores en el registro; medianas de ms
      por cuadro y, entre paréntesis, mínimo y máximo de los promedios de 3 s):**
      - Playa (Medio): 0.18.0, 17,5 (16,7 a 19,4); 0.21.0, 18,4 y 18,7 (17,4 a 19,3). **Un milisegundo más: la
        playa pierde más cuadros que antes.** No se sabe por qué (las moneditas con brillo de la 0.19.0, lo que
        viene de frente, lo que cruza): para saberlo hay que instalar `build/Tiny-0.19.0.apk` y
        `build/Tiny-0.20.0.apk` y medirlas ahí. Parque (Fácil): 16,7 y 16,8 (el parque tiene margen: lo que se
        haya sumado no se ve).
      - Los lugares nuevos, por primera vez en el celular: dulces (Difícil) 17,2; nieve (Experta) 17,1; bosque
        17,8 (17,2 a 18,6); mar 17,1; **show de noche 21,1 (19,5 a 21,9): unos 47 cuadros por segundo, el único
        que se nota.** El show sin sombras, 19,9; a 0,75 de resolución, 19,1: no hay un solo culpable (ni las
        sombras ni los pixeles alcanzan para llegar a 16,7). Sin tocar.
      - Memoria total del juego: playa, de 1,26 GB (0.18.0) a 1,35 GB; parque, de 1,21 a 1,24; dulces 1,31; nieve
        1,33; show 1,28; **bosque y mar 1,56 GB** (la memoria de video salta de 0,9 a 1,17 GB: el bloque de
        256 MB que pide el motor).
      - Las dos primeras carreras después de instalar tienen un cuadro largo de más (1,2 a 1,8 s, al entrar: lo
        que el celular arma la primera vez); después no.
      - **El modo libre no se midió:** al arrancarlo Ezequiel pasó a WhatsApp. No se tocó más el celular: se
        cerró el juego de prueba y se borró `files/prueba.txt`; sus tres archivos quedaron iguales.
      CPU: rehaciendo los conjuntos en Blender con los 6 núcleos de siempre, 76, 88 y 71 % (con la app de Claude y
      Slack entre lo más activo); con `RUN_LIMITED_NUCLEOS=4` y `-t 3`, 56 y 48 %. Una prueba del juego marcó 71 %
      (la app de Claude, tres veces entre lo más activo). **La exportación marcó 97 % aun con 4 núcleos** (Godot,
      java, explorer). Importar con 3 núcleos: 60 y 35 %. El resto, entre 21 y 41 %.
      **Falta:** que Ezequiel juegue la deslizada con el dedo y escuche el sonido; el modo libre en el celular;
      decidir qué hacer con el show (47 cuadros por segundo) y con el milisegundo de la playa. A la vista: el pelo
      no choca con el piso (en la deslizada queda en parte debajo: no se ve, pero no está simulado); de espaldas
      la deslizada se lee como un bulto de pelo con las piernas adelante y un brazo que queda atrás. Sin hacer:
      cosas de costado que tapen un solo carril, moneditas para juntar deslizándose, que las piezas se muevan, y
      los modelos de Meshy de todo esto (con los 1.140 créditos del 14/12).
- [ ] **Build 0.20.0 (01/12/2026, guardada en `build/Tiny-0.20.0.apk`, 182,8 MB, código 44; nunca se instaló: la
      incluye la 0.21.0): la 0.19.0 más los cinco lugares nuevos de la Carrera y los obstáculos que vienen
      de frente.** Pedidos de Ezequiel de ese día: "Seguí con el resto de los mapas", "todos juntos"; al ver la base:
      "Nieve tiene que ser de Navidad a full, bien temeado de Navidad. El de los dulces, más dulces!! El bosque de
      hadas, le falta mucho, menos arbolitos comunes y más fantástico! mas colores azules, rosas, violetas, algo de
      verde ... hongos mágicos, de colores, con brillos y particulas de esporas saliendo.. mucho punchi! El del mar,
      peces nadando por arriba, más elementos en el suelo y costados del camino.. El show de noche le falta
      bastantee"; y después: "Viene quedando muy bien, introduzcamos obstáculos móviles, en principio de frente y a
      futuro de los costados (pero con altura) y el jugador trendá que agacharse (se desliza corriendo)". Láminas:
      `docs/carrera_cinco_lugares_v2.jpg` (los cinco, como quedaron; `carrera_cinco_lugares_base.jpg` es la primera
      versión, la que criticó), `docs/carrera_obstaculos_moviles.jpg` y el GIF `docs/carrera_obstaculo_movil.gif`.
      **Todo sin créditos: las cosas de los cinco lugares son piezas hechas a mano** (`CarreraPiezas`), no modelos de
      Meshy (quedaban 58 créditos hasta el 14/12). Lo que sí es definitivo: el camino, el terreno, el cielo, la luz con
      sombras, las chispas y lo que flota en el aire.
      - **Nieve = Navidad:** cielo de atardecer con estrellas y aurora; árboles de Navidad con bolas prendidas,
        guirnalda y estrella; bastones de caramelo gigantes, renos de nariz roja, Papá Noel con su bolsa, pilas de
        regalos, casitas con lucecitas en el alero, faroles con moño; una guirnalda de lucecitas de colores a lo largo
        de todo el camino; el trineo con renos cruzando el cielo (`lugar_nada`). Obstáculos: muñeco con gorro de Papá
        Noel, regalo, trineo cargado, bastones cruzados; la valla es una guirnalda entre dos postes.
      - **Dulces:** arcoíris en el cielo; el doble de cosas a los costados, en cinco franjas (gomitas, cerezas,
        galletas, paletas corazón, bastones, ositos de gomita de tres colores, frutillas, donas gigantes, macarons,
        fuente de chocolate, tortas de tres pisos con velitas, arco de regaliz, donas flotando en el río), con brillitos.
      - **Bosque de hadas:** cielo violeta a rosa con luna y estrellas; pasto menta y azul; sendero lila con piedras
        celestes que laten; hongos mágicos de cuatro colores (el sombrero es una cúpula, `_sombrero`; lunares y
        laminillas de luz, resplandor y esporas que suben), de chiquitos a gigantes (hacen de árboles); árboles en
        flor rosas, azules y violetas con farolitos colgando; cristales de luz, flores de luz, aros de hadas, la casita
        hongo con humo de brillitos; motas de luz de colores en el aire.
      - **Fondo del mar:** rayos de luz desde arriba (en el cielo y en 3D); cardúmenes, peces grandes, mantarraya,
        tortuga y ballena que van y vienen por arriba del camino y se dan vuelta en la punta (`lugar_nada`), medusas
        de luz que suben y bajan; en el piso, anémonas y abanicos que se hamacan, corales de tubo y de cerebro,
        caracolas, almejas con perla, columnas de ruinas, ánforas, pulpo, cofre abierto con el oro brillando,
        chimeneas de burbujas.
      - **Show de noche:** reflectores que barren el cielo y fuegos artificiales; focos y torres con haces de luz
        (`lugar_haz`), público en dos filas con lucecitas en alto que se mueven, pantallas con corazón y barras de
        música, carteles de neón (corazón, estrella, nota, rayo), bola de espejos, chisperos, globos, el escenario y
        arcos de luces de lado a lado con una bola de espejos; papelitos de colores en el aire.
      - **Obstáculos que vienen de frente** (`"movil"` en los `tipos` de cada nivel: 1 de 9 filas en Fácil, 3 de 16
        en Experta; `CarreraMundo._poner_movil`, `_moviles`): algo que rueda por su carril hacia Tiny (pelota de
        juguete en el parque, pelota de playa, bola de Navidad, chicle gigante, esfera mágica, bola de espejos; en el
        mar, un pez globo que nada), con tres flechitas en el piso que avisan por dónde viene. Hay que cambiar de
        carril (no se salta). **Decisión mía: se mueve según lo que avanza Tiny, no según el reloj** (0,7 m por cada
        metro de ella; 0,5 en Fácil: `MOVIL_K`, `movil_k`): se cruzan siempre en el mismo punto, corra ella a la
        velocidad que corra, así siempre hay el mismo tiempo para esquivarlo (unos 3 s desde que aparecen las
        flechitas) y el piloto de las pruebas lo trata como un obstáculo más. La fila que sigue va más lejos (en ese
        tramo de su carril no puede haber nada). Sin sonido propio todavía.
      - **Los lugares se arman en otro hilo** con el cartel de niveles en pantalla (`CarreraMundo.preparar_todos`,
        `recoger`; primero los de los niveles, `ORDEN_HILO`). **Lo que costó una tarde: nunca esperar trabado a ese
        hilo desde el hilo del juego.** Cada malla que crea le pide algo a la placa y espera a que el hilo del juego lo
        atienda (una vez por cuadro): con el juego esperándolo a él (`wait_for_task_completion`), se trababan los dos
        (una ventana de prueba que no cerraba nunca). Ahora: al salir se le avisa que corte y se lo espera atendiendo
        la placa (`esperar_todos`, con `RenderingServer.force_sync()` y tope de 4 s); al elegir un nivel se lo corta
        (`cortar`) y el lugar de esa carrera, si falta, se arma en el hilo del juego (0,5 a 0,9 s en la PC); en el modo
        libre no se lo corta: sigue armando mientras se corre. Esperarlo "bien" en pleno juego era peor (3,2 s).
      Probado en la PC: los cinco lugares en 20:9, 9:16 y con el renderer de respaldo; el modo libre con el piloto por
      los siete lugares y de vuelta al parque (8 puestos, 190 s, sin chocar; 16,7 ms por cuadro casi siempre, tramos de
      20 a 28 con la PC limitada); Fácil solo con obstáculos móviles, Medio y Experta enteras (llegó sin chocar, dos
      estrellas); los gestos y el selector con toques de verdad; elegir nivel apenas aparece el cartel. Sin errores.
      CPU: entre 11 y 45 %. Sin créditos. **Sin instalar ni medir en el celular**: la fluidez con tantas cosas más a los
      costados (unas 100 por delante, muchas con chispas que se suman), cuánto tarda en armarse cada lugar y si se nota
      al pasar de un lugar a otro (en la PC, un cuadro de 115 a 160 ms: lo primero que se dibuja).
      Corregido de paso: el APK había engordado 7 MB porque las texturas de la monedita y el corazón habían quedado
      comprimidas para la placa (de la prueba de ASTC); `build_assets.py --lugares` las volvió a como iban.
      **Falta:**
      - **Agacharse (deslizarse) y los obstáculos de costado con altura** (lo segundo que pidió): **hecho en la
        0.21.0**, con "Slide Right". Lo que se anotó entonces: hace falta la
        animación de Tiny deslizándose: en Meshy, esqueleto nuevo (el del 13/11 venció: 5 créditos) más la acción (3):
        8 créditos, con su OK. En la biblioteca hay dos, miradas cuadro por cuadro en sus adelantos el 01/12 (38 cuadros cada una,
        arrancan y terminan corriendo): "Slide Right" (517), la barrida clásica, bien baja, con los pies adelante; y
        "Slide Light" (516), más alta, de rodillas con un brazo abierto. Pidiendo las dos para elegir en el juego: 11. Después, sumarla a cada conjunto
        (`ROPA_ACCIONES` + `ropa_conjunto.py`, uno por uno) y el gesto (deslizar hacia abajo).
      - **Los modelos de Meshy de los cinco lugares** (39 créditos por cosa: 9 la imagen y 30 el modelo). Solo los
        obstáculos: nieve 5, dulces 6, bosque 5, mar 5, show 5 = 26 cosas, 1.014 créditos (entra en los 1.140 del mes
        que empieza el 14/12/2026). Con el decorado grande: nieve 13, dulces 16, bosque 11, mar 14, show 9 = unas 63
        cosas, 2.457 créditos (más de dos meses). Quedan 58. Sin pedir. Ojo: los modelos de Meshy vienen sin luz
        propia; las lucecitas, los resplandores y las esporas se les suman encima (una parte `fx` por pieza).
      - Sonido de lo que viene rodando; que la ficha de cada nivel muestre su lugar; a qué nivel va cada lugar (hoy el
        bosque, el mar y el show solo aparecen en el modo libre).
- [ ] **Build 0.19.0 (01/12/2026, guardada en `build/Tiny-0.19.0.apk`, 182,7 MB, código 43; nunca se instaló, la incluye la 0.20.0:
      el celular estaba desenchufado): la 0.18.0 más las moneditas y el corazón nuevos.** Pedido de Ezequiel:
      "Cuando terminemos las mediciones, quiero mejorar las moneditas y los corazones. Que tengan mejor modelo,
      partículas y animación. Más brillo. Hacelo con Meshy". Láminas: `docs/carrera_moneditas_brillo.jpg` (el
      brillo, todavía con el modelo viejo).
      - **Modelos de Meshy** (78 créditos, OK de Ezequiel con el costo a la vista: "OK, pedilos"; quedan 58
        hasta el 14/12): una moneda de oro gruesa con borde y un corazón rosa en relieve, y un corazón inflado
        rosa con borde blanco. Pedidos de frente exacto (`STYLE_FRENTE` en `meshy_escena.py`, lugar `comun`);
        las imágenes salieron bien a la primera. Como se esperaba, la moneda vino lisa por detrás.
      - **Espejo** (`build_assets.espejar`, `"espejo": True` en `LUGARES_COSAS["comun"]`): la pieza se arma
        con su cara de adelante más el espejo de esa cara hacia atrás (los triángulos que cruzan el plano se
        recortan ahí). **El plano va justo detrás de lo más hundido de la cara de adelante, no por el medio
        del espesor:** por el medio, el fondo de la moneda (entre el borde y el corazón) se perdía y quedaba
        un aro con el corazón flotando. `"centro": True`: el origen en el medio (giran sobre sí mismas).
        Quedan en `assets/carrera/comun/` (moneda 0,46 m y 5,8 mil triángulos; corazón 0,88 x 0,78 m y 3,8
        mil) y `CarreraMundo._modelo_en` los pone en la malla de siempre (si faltan, van los de formas).
        Se cargan por adelantado con la Carrera (`Game.HEAVY`).
      - **Brillo** (`moneda.gdshader`, en lugar de `mundo.gdshader` con `brillo`): reflejo de cielo falso,
        brillo fuerte del sol, borde de luz y una banda de luz que cruza cada pieza y viaja de una monedita a
        la siguiente; el corazón, además, late con luz propia (`pulso`). Toma el color de la textura del
        modelo (`con_textura`).
      - **Destellos** (`destello.gdshader`, `Formas.destello`): estrellitas de cuatro puntas que titilan
        alrededor de cada monedita (tres) y del corazón (seis, rosadas, más un resplandor que late detrás).
        Van en una segunda superficie de la misma malla: no suman nodos.
      - **Animación y partículas:** las moneditas suben y bajan en ola a lo largo de la fila; al juntarlas se
        agrandan de golpe, suben girando y sueltan un puñado de estrellitas (`CPUParticles3D`, seis fuentes
        que se turnan, con `assets/ui/estrella.png`); el corazón suelta corazoncitos.
      Probado en la PC en el parque (piloto codicioso y prudente): sin errores. **Sin probar:** en la playa,
      con el renderer de respaldo y en el celular (cada monedita suma una superficie con mezcla aditiva y dos
      texturas de 2048 px más). Falta: los corazones del marcador de arriba y la monedita del contador siguen
      siendo los dibujos de la interfaz.
      **"Pasame el apk"** (Ezequiel, ese día): no se le pudo mandar por el chat (Remote Control admite hasta
      30 MiB y pesa 174); el archivo está en `build\Tiny-0.19.0.apk`. Se le ofreció instalarlo por USB.
      **Mediciones que quedaron abiertas:** las texturas comprimidas para la placa. La variante de prueba es
      `build/tiny-debug-0.18.1-astc.apk` (224,8 MB, código 42: la 0.18.0 con las 11 texturas de la playa en
      ASTC 4x4 de calidad alta, 5,6 MB cada una en memoria en vez de 22, misma resolución; 43 MB más de APK
      porque no se pueden guardar con pérdida). Hay que medir la memoria en el celular y comparar la calidad
      con las capturas de la 0.18.0 (`cel018/img/playa30.png` y `playa70.png`: mismas opciones); decide
      Ezequiel. En el proyecto quedó apagado (`LUGARES_EN_PLACA = False` en `build_assets.py`: la 0.19.0 lleva
      las texturas originales, como pidió). Para prenderlo: `True`, `--lugares` e importar. Otra salida sin
      probar: Basis Universal (chicas en el APK y comprimidas en la placa).
      CPU: importar texturas (comprimirlas o volver a pasarlas) marcó 91 a 104 % varias veces y la exportación
      de la 0.19.0, 90 % (Godot, con los 6 núcleos permitidos al tope): arriba del límite. El resto, entre 17
      y 54 %. **Para la próxima: importar muchas texturas grandes de una vez dispara la CPU; hacerlo de a
      pocas o bajar los núcleos de `run_limited.ps1`.**
      La 0.18.0, que es la que quedó en el celular, está en `build/tiny-debug-0.18.0.apk`.
- [ ] **Lugares de la Carrera: la playa (01/12/2026). Build 0.18.0 (`build/tiny-debug.apk`, 181,8 MB, código 41; en
      el celular de Ezequiel desde el 01/12/2026; la 0.17.2 quedó guardada en `build/tiny-debug-0.17.2.apk`).** Pedidos de Ezequiel: "Hagamos más escenarios", "Sí, la playa" y, ya
      empezada con formas simples: "Usemos modelos bien lindos para las cosas, linda agua, linda arena, lindos
      objetos, sombrillas, pelotas de playa, palmeras, verano playa! Todas las ideas que diste son perfectas
      también. Pero usá modelos lindos. Iluminación dinámica, etc". Los otros lugares que le propuse y aprobó
      como ideas: reino de dulces, show de estrella pop de noche, bosque de hadas, nieve y fondo del mar.
      Láminas: `docs/carrera_playa_modelos.jpg` (la playa con los modelos), `docs/carrera_playa_disenos.jpg`
      (las 12 imágenes de diseño) y `docs/carrera_playa_base.jpg` (la base, con piezas provisorias).
      - **La base:** el sistema de lugares; una rambla de madera de tres carriles con baranda de postes y
        soga; a la izquierda arena que baja hasta el mar (la orilla, a 2,6 m de la rambla, avanza y retrocede
        con la marea; espuma en el borde, líneas de espuma que llegan, destellos) y a la derecha médanos;
        cielo celeste; el sol con sombras de verdad (Tiny, los postes, las palmeras, las moneditas). Medio se
        corre ahí; en el modo libre se pasa del parque a la playa en el primer puesto (`LIBRE_TRAMO` pasó de
        170 a 168 m, múltiplo del largo de un tramo del piso: el lugar cambia justo en el arco) y el cielo y
        la niebla cambian de a poco.
      - **Los modelos (Meshy, 468 créditos, OK de Ezequiel: "OK, pedilos"):** palmera alta y palmera baja,
        sombrilla con reposera y balde, pelota de playa, castillo de arena, flotador de flamenco, tabla de
        surf sobre caballetes (la valla), caseta a rayas, velero, faro, puesto de helados y silla de
        guardavidas. Las 12 imágenes salieron bien a la primera y en la paleta de Tiny; los modelos, de 3 a
        9 mil triángulos cada uno, con una textura de color de 2048 px sin la luz pintada. Obstáculos altos:
        castillo, flotador y pelota (a 1,3 a 1,44 m de ancho: lo que choca es 1,44); bajo: la tabla (1,14 m
        de ancho, 0,5 de alto, estirada un poco para que se lea como valla). Lo demás es decorado.
        Quedó una sola pieza armada con formas: la baranda. Las piezas provisorias se borraron (una copia,
        en el scratchpad `plug/carrera_playa_provisoria.gd`).
      - **Texturas sin achicar** (Ezequiel, mientras las pasaba a 1024: "No achiques texturas nunca,
        dejemoslo original y testeamos"): van a 2048 px. Sin comprimir en la placa son unos 22 MB cada una
        con sus niveles: unos 260 MB entre las 12 (cuenta mía, sin medir). Si en el celular la memoria o la
        fluidez no dan, antes de achicar hay otra salida que no cambia la resolución: importarlas comprimidas
        para la placa (ASTC/ETC2), que ocupan la cuarta parte o menos. Decide él con el número a la vista.
      - **Cuándo se cargan:** los 12 modelos se piden en otro hilo cuando la Carrera ya está en pantalla y
        la playa se arma con el cartel de niveles quieto (99 ms en la PC); en el modo libre, antes de
        largar. Entrando directo a un nivel de playa con una opción de prueba se cargan ahí (0,9 s en la PC).
      Probado en la PC: la playa en 20:9 y al tamaño del celular (los modelos se ven nítidos de cerca), el
      parque igual que antes, el modo libre del parque a la playa (un solo cuadro de 81 ms al pasar el
      puesto, con la PC limitada), el cartel de niveles y el renderer de respaldo; sin errores. CPU: entre 6
      y 59 %; las compilaciones, 43 a 47 %, salvo una de 72 % (java, python y la app de Claude).
      **Medido en el celular (01/12/2026;** Ezequiel: "Ya está enchufado"; scratchpad `cel018/p.sh`; sin
      errores en el registro; lámina `docs/carrera_playa_celular.jpg`, con capturas que guarda el juego: se
      ve como en la PC). Todo con el piloto y LUCY_TEEN, en la misma build y en el mismo rato:
      - **Fluidez (ms por cuadro, promedios cada 3 s):** Medio en la playa, 16,7 casi siempre (tramos de
        16,8 a 17,3 la primera vez después de instalar; 16,7 a 17,0 la segunda); el mismo nivel en el parque
        (`--lugar=parque`), 16,7; la playa sin sombras (`--sin=sombras`), 16,7. **La playa va a 60 cuadros
        por segundo y las sombras no le cuestan nada que se vea** (cuánto margen queda no se sabe: la
        pantalla topea en 16,7).
      - **Modo libre:** al pasar del parque a la playa en el primer puesto, ningún tirón: unos diez cuadros
        sueltos de 31 a 34 ms (uno perdido cada vez) en 45 s.
      - **Entrada normal** (cartel de niveles y un toque en Medio: 865, 1368 en ese celular; Libre, 609,
        2033): los modelos se cargan y la playa se arma con el cartel en pantalla (186 ms: un cuadro de
        243 ms con la pantalla quieta); al tocar el nivel, dos cuadros de 33 y 44 ms y después 16,7.
        Entrando directo con `--level` (solo en las pruebas) todo se carga ahí: cuadros de 2,5 a 3,3 s.
      - **Memoria: es lo que cuesta.** En la Carrera, memoria de video 890 a 914 MB y total 1,19 a 1,30 GB;
        con la 0.17.x eran 626 a 633 MB y 0,93 a 0,94 GB. Son unos 280 MB más de video, por las 11 texturas
        de 2048 px sin achicar (lo calculado). Y el parque también los paga: los modelos de la playa se
        cargan siempre que se abre la Carrera. En su celular anda; en uno con poca memoria puede no andar.
        Salidas que no cambian la resolución, sin hacer (decide Ezequiel): texturas comprimidas para la
        placa (ASTC/ETC2: la cuarta parte o menos, con algo de pérdida de calidad) y cargar los modelos de
        la playa solo cuando se va a correr ahí.
      Sin probar: jugar la playa con el dedo y el sonido. El celular se bloqueó a mitad de la prueba y, al
      final, Ezequiel pasó a otra aplicación: no se tocó más (faltó la tercera captura).
      Queda: lo primero que se dibuja de la playa todavía no se dibuja antes a escondidas (puede trabar un
      cuadro al entrar o al pasar el puesto). Ideas sin hacer: el sol dibujado en el cielo, gaviotas, sonido de mar (se puede sintetizar
      gratis con `make_audio.py`), que la ficha de cada nivel muestre su lugar, y los otros cinco lugares.
- [ ] **Build 0.17.2 (01/12/2026, `build/tiny-debug.apk`, 174,1 MB, código 40; en el celular de Ezequiel): la
      0.17.1 sin el tironcito del Memotest cuando se arma la Tiny del festejo.** Pedido de Ezequiel al ver la
      medición de la 0.17.1: "Sí, sacalo". **Instalada el 01/12/2026.**
      - **Qué era:** el modelo se cargaba en otro hilo, pero crearlo (`CarreraTiny.armar` y `vestir`: el
        esqueleto de 107 a 228 huesos, las piezas, los materiales) se hacía de un saque en el hilo del juego:
        un cuadro de 104 a 112 ms a los 2,7 s de empezar la partida. Repartirlo en dos cuadros no alcanzaba
        (cada mitad seguía siendo larga).
      - **Qué se hizo** (`scripts/ui/festejo.gd`): (1) Tiny se crea en otro hilo (`WorkerThreadPool`,
        `_armar_fuera`) y fuera del árbol: los nodos que no están en el árbol se pueden armar desde cualquier
        hilo; en el hilo del juego queda colgarla de la vista 3D y dibujarla una vez, un paso por cuadro
        (`_armar_paso`). (2) El Memotest la pide con el cartel de niveles en pantalla (0,6 s después de que
        aparece), no al empezar la partida: lo normal es que esté lista antes de elegir el nivel. Si se
        elige muy rápido, `agitar()` hace esperar 2,6 s desde que se reparten las cartas, como antes. Al
        salir con Tiny a medio armar se espera al otro hilo y se la libera.
      - En `CarreraTiny.vestir`, el cuerpo y el pelo sueltan su dueño (`owner`) antes de cambiar de
        esqueleto: fuera del árbol nadie se lo sacaba y Godot avisaba ("will make owner inconsistent").
      Probado en la PC: armada durante el cartel (lista a los 0,8 s) y entrando directo a un nivel, con dos
      conjuntos, el festejo a la vista, el selector de conjuntos de la Carrera (los seis) y la comparación
      con `--sin=pasos`; sin errores ni avisos. CPU: entre 17 y 35 %; la compilación, 54 %. Sin créditos.
      **Medido en el celular** (con `--largo=22`, que avisa de cada cuadro de más de 22 ms; el armado de
      antes y el nuevo, con la misma build y en el mismo rato): de un saque (`--sin=pasos`), al armarla un
      cuadro de 95 ms y otro de 38; en otro hilo, entrando directo a un nivel, dos cuadros de 30 y 26 ms (un
      cuadro perdido cada uno) y ninguno más; el hilo tarda 76 a 84 ms en armarla. Por el camino de verdad
      (cartel de niveles y un toque en Experta: 865, 1650 en ese celular): Tiny lista a los 0,6 s de pedirla
      (1,2 s después de aparecer el cartel), toda durante el cartel; al tocar el nivel, un solo cuadro de
      51 ms (crear las 16 cartas: no es Tiny) y después 16,7 a 16,8 sin cuadros largos. Lo que queda: mientras
      se carga el modelo (en el primer segundo del cartel) hay cuadros de 39 a 70 ms; es la carga, que antes
      caía sobre el reparto de las cartas. Sin errores; los archivos de Ezequiel, iguales.
      Ese día Ezequiel jugó una Carrera con la 0.17.2 (Medio: sin vidas a los 200 m, 240 puntos) y pidió:
      **"Hagamos más escenarios"** con ideas mías. Le propuse lugares nuevos para la Carrera, armados como
      el de hoy (con `Formas`, sin créditos): playa, reino de dulces, show de estrella pop de noche, bosque
      de hadas, nieve, fondo del mar; uno por nivel y, en el modo libre, uno distinto en cada puesto de
      control. Sin decidir cuáles ni por cuál empezar.
      A la vista en su registro, sin tocar: al entrar a la Carrera desde el menú el corazón se queda quieto
      0,79 s (armar a Tiny en el hilo del juego, `carrera: armada: 725 ms`): se puede sacar igual que acá,
      armándola en otro hilo. Hecho en la 0.24.1 (11/12/2026).
- [x] **Build 0.17.1 (01/12/2026, guardada en `build/tiny-debug-0.17.1.apk`, 174,1 MB, código 39; superada por la 0.17.2): la
      0.17.0 con un plugin de Android propio para Play Games en vez del bajado, que no cargaba.** En el juego
      no cambia nada a la vista (no hay tablas creadas). **Instalada el 01/12/2026** (Ezequiel: "Ya está
      enchufado"); él había jugado la 0.15.0 esa mañana (`records.cfg` nuevo): sus tres archivos quedaron
      iguales byte por byte.
      - **Lo que se vio en el celular con la 0.17.0:** abre y va igual que la 0.16.0 (abajo), pero el plugin
        bajado no cargaba: `GodotPluginRegistry: Unable to load Godot plugin GodotPlayGameServices ...
        IllegalStateException: PlayGamesSdk has not been initialized`. Al crearse (cuando arranca la app) pide
        los clientes de Play Games (`SignInProxy`), y eso exige el SDK ya iniciado: cuenta con el
        `PlayGamesInitProvider` que yo había sacado. Su "inicio a mano" no es tal. Con ese plugin, o Play
        Games se inicia al abrir la app (para cualquiera, antes de la pantalla de edad: no), o no hay plugin.
        El juego no se enteraba: seguía andando, con `Ranking._plugin()` en falso para siempre.
      - **El arreglo:** `TinyPlayGames` (Java, 130 renglones, `tools/tiny_android/`): `iniciar()` inicia el
        SDK y pregunta si hay sesión; `entrar()`, `mandar(tabla, valor)`, `abrirTablas()`; señal
        `sesion(bool)`. Nada de Play Games corre hasta `iniciar()`, que `Ranking` llama solo para quien pasó
        la pantalla de edad como grande. Sin reiniciar la app y sin código de terceros (se fueron el
        autoload, 60 archivos y la biblioteca gson). Se sacó `addons/GodotPlayGameServices` (queda la copia
        bajada en el scratchpad `pgs/descarga/addons.zip`; es la v3.4.0 de
        github.com/godot-sdk-integrations/godot-play-game-services). Sin bajar nada nuevo.
      - **Comprobado en el celular:** `Completed initialization for Godot plugin TinyPlayGames`;
        `ranking: plugin en el APK: true · tablas con id: 0 · hay servicio: false`; nuestro proceso no
        escribe nada de Play Games al abrir; el APK sigue sin permisos y sin `PlayGamesInitProvider`.
      - **Medido ahí, las tres en el mismo rato** (ms por cuadro; 0.16.0 sin Gradle | 0.17.0 | 0.17.1):
        arranque hasta la primera imagen (`am start -W`) 527 a 563 | 499 a 510 | 488 a 548 ms; menú 16,9 a
        17,0 las tres; Maquillaje sin ropa 19,7 y 24,4 a 24,5 | 19,7 y 24,3 a 24,4 | 19,6 a 19,7 y 24,3 a 24,4
        (normal y de cerca); con LUCY_TEEN, cuerpo entero 16,7 las tres, normal 18,3 a 20,7 | 18,2 a 18,4 |
        19,1 a 19,4, de cerca 24,1 a 24,4 | 21,3 a 23,4 | 22,3 a 24,7; al ponérsela, un cuadro de 236 | 250 |
        261 ms; Carrera Experta con el piloto y LUCY_TEEN 16,7 a 16,9 | 16,7 | 16,7 (llegó sin chocar);
        modo libre 70 s con el piloto (pasó dos puestos) 16,7 | 16,7; Memotest Experta resuelto solo 16,7 a
        17,3 las dos; Rompecabezas Difícil armado solo 16,7 a 16,8 las dos. Memoria (PSS): menú 591 | 595 |
        595 MB; Carrera 927 | 941 | 932 MB. **Exportar con Gradle no cambió la fluidez ni el arranque.**
      - **Lo pendiente desde la 0.12.3, medido ese día:** (1) la sombra de la ropa sobre el cuerpo: la
        0.12.2 (instalada con `-r -d`) y enseguida la 0.17.1: sin ropa 20,1 a 20,7 y 25,4 a 25,6 contra 20,8
        y 25,6 a 26,0; con LUCY_TEEN 19,0 a 19,1 y 22,1 a 24,5 contra 19,0 a 19,2 y 24,7. Igual, dentro de lo
        que se mueve la medición con el celular caliente (la misma 0.17.1 había dado 19,6 y 24,3 quince
        minutos antes). (2) El festejo del Memotest: Tiny queda lista a los 2,7 s de empezar la partida y
        armarla traba un cuadro de 104 a 112 ms (se ve como un tironcito con el juego ya en marcha); con ella
        cargada el Memotest ocupa 917 a 921 MB, casi como la Carrera (el menú, 591). (3) El modo libre y el
        final del Rompecabezas, a 60 cuadros por segundo (el Rompecabezas, un cuadro de 125 a 136 ms).
        Entrando directo a un juego con una opción de prueba (sin el telón) hay dos cuadros de 1,2 a 1,5 s:
        es la carga, que el telón del corazón tapa cuando se entra desde el menú.
      CPU: la compilación con Gradle marcó 76 % (java, powershell, audiodg); el resto, entre 13 y 28 %. Sin
      créditos. **Sin probar:** iniciar Play Games de verdad (`iniciar()` con la cuenta del celular): hace
      falta el juego creado en Play Console; con el id de relleno "0" no se intentó (usa su cuenta de Google).
      **Falta, de Ezequiel:** lo mismo que en la 0.17.0 (la cuenta, el juego, Play Games y las 13 tablas). Con
      eso: el id del juego va en `tiny_android/play_games_id` del preset y los de las tablas en
      `Ranking.TABLAS`.
- [x] **Build 0.17.0 (30/11/2026, guardada en `build/tiny-debug-0.17.0.apk`, 174,5 MB, código 38; superada por la
      0.17.1: su plugin de Play Games no cargaba): la 0.16.0 exportada con Gradle y con el plugin de Play Games adentro, apagado.** OK de
      Ezequiel a bajar el plugin y pasar la exportación a Gradle: "Sí, bajalo". En el juego no cambia nada a
      la vista (`Ranking.disponible()` sigue dando falso: no hay tablas creadas).
      - **Bajado:** el plugin (`addons.zip`, 200 KB, v3.4.0 del 20/07/2026; revisado antes de copiarlo: solo
        GDScript y una biblioteca de Android sin permisos, sin nombres que choquen con los del juego) y la
        plantilla de código de Android de Godot (`android_source.zip`, 214 MB, del paquete oficial: no la
        había nombrado al pedir el OK; hace falta para compilar con Gradle). Gradle bajó lo suyo a `~/.gradle`.
      - **Play Games se iniciaba solo.** La biblioteca de Google suma al manifiesto un componente,
        `PlayGamesInitProvider`, que al abrir la app llama a lo mismo que `PlayGamesSdk.initialize()` (visto
        desarmando la biblioteca con `javap`: los dos llaman a `zzbw.zza`). El "inicio a mano" que promete
        el plugin no alcanzaba: Play Games habría intentado entrar con la cuenta del celular al abrir el
        juego, para cualquiera y antes de la pantalla de edad. El plugin propio `addons/tiny_android` lo saca
        del manifiesto (`tools:node="remove"`); comprobado en el APK: no está. **Regla: después de sumar o
        actualizar una biblioteca de Android, mirar en el manifiesto del APK qué componentes arrancan solos**
        (`aapt2 dump xmltree build\tiny-debug.apk --file AndroidManifest.xml`).
      - **El APK:** sigue sin pedir ningún permiso; pesa 9,7 MB más que la 0.16.0 (el código de Java va sin
        comprimir, +5 MB, y las bibliotecas nativas quedan un poco menos comprimidas); trae el plugin y Play
        Games v2 adentro (se ve en `classes.dex`) y la marca `com.google.android.gms.games.APP_ID` con el id de
        relleno "0". Exportar tarda 1 minuto 20 segundos (antes, menos de la mitad).
      - **En `Ranking`:** al pasar la pantalla de edad como grande (o al abrir el juego si ya se pasó) se
        inicia el plugin, se pregunta si hay sesión (`isAuthenticated`, contesta la señal
        `userAuthenticated`); con sesión se mandan los récords que había y los puntajes de cada partida
        (`submitScore`); el botón del mundo abre las tablas de Google (`showAllLeaderboards`) y, si no hay
        sesión, antes pide entrar (`signIn`, una vez por toque). Nada de esto se pudo probar: hace falta el
        celular y un juego configurado en Play Console.
      Probado en la PC: el juego con el plugin adentro (chequeo sin errores; récords, pantalla de edad y los
      envíos con el simulacro; sin simulacro no corre nada del ranking). CPU: la primera compilación con
      Gradle marcó 100 % (bajó y compiló todo con todos los trabajadores; Java iba limitado a 6 de 22
      núcleos, con OneDrive activo); con dos trabajadores, 42 y 69 %. El resto, entre 12 y 44 %. Sin créditos.
      **Sin probar en el celular:** que el juego abra igual con la build de Gradle y vaya igual de fluido
      (medir contra `build/tiny-debug-0.16.0.apk`), que el plugin (compilado para Godot 4.5.1) cargue en
      4.7.2, y que al abrir no aparezca nada de Play Games en el registro. Y, cuando haya juego en Play
      Console: que el SDK entre bien iniciado tarde (Google lo piensa para iniciarse al abrir la app; si no
      anduviera, alternativa: reiniciar la app al pasar la pantalla de edad).
      **Falta, de Ezequiel:** la cuenta de desarrollador de Google Play con la app creada como juego, Play
      Games configurado (credenciales con las huellas SHA-1 de la clave de prueba y de la de release, él como
      tester) y las 13 tablas. Con eso: el id del juego va en `godot_play_game_services/game_id` del preset (desde
      la 0.17.1, `tiny_android/play_games_id`) y
      los ids de las tablas en `Ranking.TABLAS`.
      **La cuenta de Google Play (01/12/2026): Sebigus todavía no la tiene** (Ezequiel: "No, todavía"). Lo que
      piden las páginas de ayuda de Play Console leídas ese día: un pago único de US$25 con tarjeta de crédito o
      débito (no prepaga); el titular, mayor de 18, y Google puede pedir un documento y una tarjeta a su nombre;
      cuenta de **organización** para una empresa (la personal es para estudiantes y aficionados), que exige el
      **número D-U-N-S** de la empresa (gratis en Dun & Bradstreet, puede tardar hasta 30 días; sin él no se
      puede crear), con la razón social y el domicilio iguales a los de ese registro, sitio web y teléfono de
      la organización, y un mail y un teléfono de desarrollador que se muestran en Google Play junto con la
      razón social, el D-U-N-S y el domicilio; mails y teléfonos se verifican con un código, y la verificación
      del pago puede tardar hasta 5 días. Las cuentas personales nuevas además tienen que hacer una prueba
      cerrada con 12 testers durante 14 días antes de publicar; la página no dice nada de las de organización
      (guías de terceros dicen que no les toca: sin confirmar). Crear la cuenta, pagar y los códigos son de él.
      **17/12/2026: Ezequiel ya está creando la app en Play Console** (mandó una captura de la pantalla "Crear
      app" con el nombre "Tiny" puesto y pidió: "ayudame a completar esta info para publicar la app en Play
      Store"; no dijo si la cuenta es personal o de organización). Lo que le pasé para esa pantalla: nombre del
      paquete `ar.com.sebigus.tiny` (el del preset; no se cambia nunca más), idioma Español (Latinoamérica), Juego,
      Gratuita; las declaraciones del final las tilda él. Leído ese día en la ayuda de Google
      (developer.android.com/developer-verification/guides/google-play-console y
      support.google.com/googleplay/android-developer/answer/16984799, 16761055 y 16762301):
      - **Verificación de desarrolladores de Android:** desde el 30/09/2026 todo paquete de Play tiene que estar
        registrado. Al crear una app nueva, Play registra el nombre de paquete y lo asocia a la cuenta. Si lo usa
        otro desarrollador, pide elegir otro. "If you have been using the name outside of Google Play, you can
        still use it on Google Play". El nuestro estuvo instalado en su celular con la firma de prueba: si Play lo
        da por ya visto, pide demostrar una clave; con menos de 50 instalaciones conocidas sirve cualquier clave,
        por orden de llegada. La demostración: Play da un texto ("snippet"), va en un archivo
        `adi-registration.properties` en la carpeta `assets` del APK, se compila un APK de release firmado con esa
        clave y se sube en la página de verificación. Después se pueden sumar claves (pestaña de nombres de
        paquete, con el SHA-256). Las páginas no dicen cómo se relaciona esto con la firma de apps de Play (clave
        de firma y clave de subida): sin confirmar.
      - **Nivel de API:** las apps nuevas tienen que apuntar a Android 16 (API 36) desde el 31/08/2026; el APK
        apunta a 36 (`targetSdk=36`).
      - **Prueba cerrada:** las cuentas personales creadas después del 13/11/2023 tienen que hacer una prueba
        cerrada con 12 testers durante 14 días antes de pedir producción (página oficial, answer/14151465); que
        las de organización no, lo dicen guías de terceros (sigue sin confirmar).
      **Hecho ese mismo día** (a mi pregunta de si preparaba el paquete de release y el material de la ficha: "Sí,
      preparalos"): el AAB de release sin firmar y el script con el que lo firma él, los textos, el ícono, el
      gráfico de portada, las capturas y el borrador de la política de privacidad (ver la build 0.26.3 y, en
      Android, "Publicar en Google Play"). **De él:** correr `tools\firmar_play.ps1`, subir el paquete (conviene
      primero a la prueba interna), aceptar las declaraciones, la política de privacidad
      publicada en una dirección web, el cuestionario de clasificación de contenido, público objetivo (chicos y
      grandes), seguridad de los datos, y los testers si la cuenta es personal.
      Quedó en la PC una carpeta vacía mía, `C:\tmp_j` (de una prueba de Java): el control de seguridad de la
      consola no me deja borrarla; la puede borrar Ezequiel.
- [x] **Build 0.16.0 (30/11/2026, guardada en `build/tiny-debug-0.16.0.apk`, 164,8 MB, código 37; nunca se instaló: el celular estaba
      desenchufado; la última sin Gradle): la 0.15.0 más el trofeo del home con "mis récords" y, sin servicio todavía, la parte del
      juego para competir con otros jugadores.** Lámina: `docs/records_ranking_edad.jpg`.
      - **Decisión de Ezequiel (30/11/2026): el juego se declara para "Chicos y grandes"** (a mi pregunta de
        para qué público lo va a declarar en Play Console). Con eso se puede usar Play Games, pero detrás de una
        pantalla de edad neutral y sin que haga falta para jugar.
      - **Lo que se ve en esta build:** un trofeo redondo al lado del engranaje (no está en el diseño de
        Diseño: `TROFEO` en `main_menu.gd`, con las piezas de la interfaz) que abre "mis récords"
        (`RecordsPanel`): una fila por juego con su dibujo del home y una fichita por dificultad, del color del
        nivel: el mejor tiempo del Memotest y del Rompecabezas; los puntos y las estrellas de la Carrera y,
        debajo, el modo libre (puntos y puestos pasados). Sin récord, la fichita va apagada con una rayita.
        Íconos nuevos en `tools/ui_kit.py`: trofeo, mundo, borrar y ok.
      - **Lo que está hecho y no se ve** (no hay servicio: `Ranking.disponible()` da falso): el botón del
        mundo al pie de "mis récords"; la pantalla de edad (`Edad`), que se pregunta la primera vez que se
        toca el mundo y una sola vez (si contesta un chico, se cierra sin decir nada y el botón del mundo
        desaparece para siempre; se guarda solo el resultado); y los envíos: cada juego manda su puntaje al
        terminar (`Ranking.enviar`: los tiempos en milésimas, la Carrera en puntos) y, al iniciar el
        servicio, se mandan los récords que ya había. Los puntajes del piloto de prueba no se mandan.
      - **Qué pregunta la pantalla de edad.** Ezequiel, al ver que pedía día, mes y año: "¿No se puede leer la
        fecha de nacimiento desde la configuración de la cuenta de Google? ¿O preguntar si es mayor o menor de
        cierta edad? Porque poner la fecha completa de nacimiento suena invasivo". Averiguado: (1) ninguna API
        da la fecha; lo más parecido es la **Play Age Signals API** (beta, biblioteca 0.0.6 de noviembre de
        2026): devuelve una franja de edad (0-12, 13-15, 16-17, 18+) que el usuario comparte con un cartel
        de Google (o el padre, en Family Link), sin iniciar sesión en el juego; hoy anda en Brasil y un
        anuncio del 29/07/2026 dice que llegaría a todos "later this year": no encontré confirmado que ya
        ande en la Argentina, ni que sirva de reemplazo de la pantalla de edad; haría falta la compilación
        con Gradle y un plugin de Android propio: para probar más adelante. (2) Preguntar "¿tenés más de
        13?" no vale: Google da como mal hecha la pantalla que indica qué edad hace falta. (3) La fecha
        completa no es obligatoria: Google la da como "an example" y el ejemplo de la FTC es solo mes y
        año. Quedó por defecto **"¿Cuántos años tenés?"** (un número; cumple la definición de Google,
        aunque ni Google ni la FTC lo dan como ejemplo) y, como alternativa ya hecha, mes y año
        (`PREGUNTA` en `edad.gd`; sin el día, el mes del cumpleaños cuenta como que todavía no los cumplió).
        La edad mínima (`Ranking.EDAD_MINIMA`) es 13, decisión mía: al publicar en otros países hay que
        revisarla. Preguntado a Ezequiel cuál de las dos prefiere.
      - **Averiguado de Play Games y del plugin (30/11/2026):** Play Games v2 intenta entrar con la cuenta
        del celular apenas se inicia su SDK (no hay forma documentada de apagar eso, solo el cartel de crear
        perfil): por eso el SDK no se inicia hasta pasar la pantalla de edad. El plugin de Godot
        (github.com/godot-sdk-integrations/godot-play-game-services, v3.4.0, MIT; compilado con Godot 4.5.1,
        dice andar de 4.2 en adelante; 4.7 sin confirmar) lo permite: su `initialize()` se llama a mano. Pide
        compilar con Gradle (hoy el preset va sin Gradle), el id del juego en las opciones de exportación
        (`godot_play_game_services/game_id`) y una credencial OAuth de Android con el paquete y la huella
        SHA-1 de la clave (una para la de prueba y otra para la de release). Tablas: hasta 70; las de tiempo
        van en milésimas y "menos es mejor"; el orden no se puede cambiar después de publicarlas; conviene
        ponerles tope. Las páginas de Play Games no hablan de chicos ni de edades: que su inicio de sesión no
        esté aprobado para chicos sigue siendo deducción mía (la política da de ejemplo los servicios con
        OAuth).
      - **Falta, y depende de Ezequiel:** (1) la cuenta de desarrollador de Google Play y crear ahí la app
        como juego; (2) configurar Play Games Services (pantalla de consentimiento, credenciales con las
        huellas SHA-1, él como tester) y crear las 13 tablas; (3) su OK para bajar el plugin y pasar la
        exportación a Gradle (la primera vez baja Gradle y las bibliotecas de Google). Después, de mi lado:
        enchufar el plugin en `Ranking` (donde dice "acá va el plugin de Android"), cargar los ids en
        `TABLAS` y probar en el celular con su cuenta de tester. Además: la sección de seguridad de los
        datos y la política de privacidad de la ficha de Play van a tener que nombrar a Play Games.
      Probado en la PC (20:9, 9:16 y el renderer de respaldo): el trofeo con un toque de verdad; "mis
      récords" vacío y lleno; la pantalla de edad en sus dos variantes (vacía, tecleando, respuesta que no
      puede ser, chico, grande y el mes del cumpleaños); con el simulacro, cada juego manda su puntaje al
      terminar (memotest_0 = 1470, puzzle_0 = 800, carrera_0 = 720) y los récords al iniciar. Sin errores.
      CPU: entre 21 y 50 %, salvo dos capturas que marcaron 80 % con otros programas activos (pruebas con
      Python de otro proyecto, `C:\compras`, y la app de Claude). Sin créditos.
      **Sin instalar ni medir en el celular.** La 0.15.0, que es la que quedó ahí, está guardada en
      `build/tiny-debug-0.15.0.apk`.
- [x] **Build 0.15.0 (30/11/2026, guardada en `build/tiny-debug-0.15.0.apk`, 164,7 MB, código 36; en el celular de Ezequiel): la
      0.14.0 más el final nuevo del Rompecabezas, los récords de tiempo, el bonus por tres vidas y el modo
      libre de la Carrera.** **Instalada el 30/11/2026** (el celular apareció enchufado y bloqueado: se instaló
      sin tocar la pantalla; sus `ajustes.cfg` y `carrera.cfg` siguen ahí). **Sin probar ni medir ahí.**
      Lámina: `docs/records_libre_final_puzzle.jpg`. Pedidos de Ezequiel de ese día:
      - **Final del Rompecabezas** ("no mostremos a tiny festejando porque tapa toda la imagen. Dejemos en
        pantalla completa el rompecabezas unos segundos con brillitos (partículas) o algo así. Y después los
        botones de siempre para volver o repetir"): `Final`, en `puzzle.gd`. La imagen armada crece desde el
        tablero hasta casi todo el ancho (en 20:9, 1.008 px de 1.080), el resto se oscurece, 3,4 s de
        destellos de cuatro puntas (`Brillitos`: unos 22 por segundo, después quedan pocos) y recién ahí
        aparecen el marcador y los botones; un toque los adelanta. El Rompecabezas ya no carga a Tiny.
      - **Récords propios** ("ya tenemos que ir pensando un sistema de puntajes propio (personal record)";
        "En memotest y rompecabezas, tiempo de finalizado (por dificultad)"): `Records` y `Marcador`. El
        tiempo corre desde la primera carta que se toca (Memotest) o desde que las piezas quedan en la
        bandeja (Rompecabezas) hasta el último acierto. Al terminar: el reloj con el tiempo y la coronita con
        el récord del nivel (salta si se lo superó). En el cartel de niveles, cada ficha lleva una insignia
        con su mejor tiempo.
      - **Carrera** ("puntos totales (y bonus por 3 vidas). Un modo más que sea el modo libre donde se juega
        hasta que se pierde y cada "vuelta" o cada checkpoint por así decirlo, aumenta la dificultad"):
        llegar sin perder ninguna vida suma 200 más (`PUNTOS_TRES_VIDAS`; el cartel muestra "+200" al lado de
        los corazones; cuenta también en el puntaje "ideal" de las estrellas). **Modo libre:** una ficha
        amarilla a todo el ancho, con el infinito, debajo de los cuatro niveles. No hay llegada: cada 170 m
        hay un puesto de control (el arco de la llegada, con confeti) que vale 150 puntos y sube la
        dificultad (`_nivel_libre`: arranca como Fácil, 6 m/s y una fila cada 2,3 s; cada puesto suma 0,6
        m/s, hasta 12, y acorta la pausa un 10 %, hasta 1,15 s; las filas y las moneditas pasan a ser las de
        Medio, Difícil y Experta en los puestos 1, 2 y 3). Hay un corazón de vida por tramo. Termina al
        quedarse sin vidas: el cartel muestra la bandera con los puestos pasados en vez de las estrellas.
        Récord: los puntos (`puntos_libre` y `vueltas_libre` en `carrera.cfg`), con la coronita sobre la
        ficha. Arriba a la derecha, debajo de las moneditas, la bandera con los puestos pasados; la barrita
        muestra cuánto falta para el próximo. El mundo aprendió a agregar tramos (`CarreraMundo.extender`,
        que se llama 100 m antes de cada puesto y olvida lo que quedó atrás).
      Probado en la PC: la secuencia del final del Rompecabezas en 20:9 y 9:16; los tiempos y los récords
      (primero, mejor y peor que el récord); el modo libre con el piloto (pasó los puestos 1 y 2 sin chocar:
      6,6 y 7,2 m/s) y sin tocar nada (termina sin vidas, con su cartel); Experta entera con el piloto (990
      puntos, dos estrellas); el selector y los gestos con toques de verdad; el renderer de respaldo. Sin
      errores. CPU: entre 13 y 52 %. Sin créditos.
      Sin probar: el modo libre jugado con el dedo (si la subida de dificultad se siente bien y hasta dónde
      se llega); más allá del puesto 3 solo sale de las cuentas.
      **Competir con otros jugadores ("competencia con otros jugadores (playstore)"): lo que se averiguó ese día;
      cómo siguió, en la build 0.16.0.** La página de políticas de Familias de Google Play, leída ese día, dice que las
      apps solo para chicos no pueden llevar APIs que no estén aprobadas para servicios dirigidos a chicos, y
      pone de ejemplo los servicios que identifican al usuario con OAuth; las apps para chicos y grandes
      pueden, pero detrás de una pantalla de edad neutral y sin exigirlas para jugar; y para que los chicos
      intercambien información personal hace falta la acción de un adulto. La página no nombra a Play
      Games: que sus tablas de posiciones entran en eso (se entra con una cuenta de Google) es deducción mía.
      Caminos: (a) dejar el juego solo para chicos y competir sin cuentas (en el mismo celular, o contra
      metas); (b) declararlo para chicos y grandes y poner las tablas de Play Games detrás de la pantalla de
      edad; (c) una tabla propia anónima, con servidor. Ezequiel eligió (b): "Chicos y grandes".
- [x] **Build 0.14.0 (30/11/2026, guardada en `build/tiny-debug-0.14.0.apk`, 164,7 MB, código 35; nunca se instaló: la incluye la 0.15.0): la 0.13.0 con la interfaz rehecha
      con el estilo de los botones del home, el botón de volver y Tiny festejando al terminar.** Pedidos de
      Ezequiel: "Vamos a rehacer la UI con la misma temática que los botones del home. Pero para el resto de
      los menú. Que haya un botón de "Volver" cuando se entra a cualquier minijuego" y, con una captura del
      cartel de "¡Muy bien!" del Memotest: "Saquemos este cartel de "Muy bien" cuando termina un juego. Que
      aparezca la nueva tiny festejando". Lámina antes y ahora: `docs/ui_estilo_home.jpg`.
      - **Qué era "el estilo del home"** (medido en `PAGINA INICIO.jpg`): fichas de gelatina (cáscara de vidrio
        clara de unos 10 px, cuerpo pastel, una banda de brillo arriba que termina neta, un destello en la
        esquina y sombra violeta suave) con dibujos de caramelo adentro, y botones redondos con aro blanco, una
        luz arriba a la derecha y el ícono blanco liso con su sombra. Los menús usaban recortes de ese diseño
        con manchas (donde estaba el ícono), estirados, e íconos con contorno de tinta oscura.
      - **Piezas nuevas** (`tools/ui_kit.py` → `assets/ui/`, 52 PNG, 1,4 MB): se dibujan, no se recortan. Los
        pasteles de las fichas son los de las cuatro miniaturas (rosa f8a0dc, turquesa 9aedf5, violeta c8a4fc,
        lila e6b0fc) y los de los redondos, los de la casita y el engranaje.
      - **Carteles de niveles** (Memotest, Rompecabezas, Carrera): cuatro fichas de a dos, como las miniaturas
        del home, cada una con su dibujo (las cartas del nivel, el rompecabezas con sus piezas, las flechitas
        de velocidad) y el nombre abajo. En la Carrera las tarjetas de los conjuntos son fichitas (rosa la
        elegida) y entran cuatro y un pedazo de la quinta.
      - **Volver:** un botón redondo violeta con una flecha, arriba a la izquierda, en los cuatro juegos
        (`UI.volver`). Va por encima de los carteles: antes, al entrar a un juego, el cartel de niveles tapaba
        la casita y no había cómo volver sin elegir un nivel. Decisión mía: es una flecha, sin la palabra
        (la regla de casi sin texto); en los carteles del final sigue la casita.
      - **Festejo** (`scripts/ui/festejo.gd`): al terminar el Memotest o el Rompecabezas ya no hay cartel ni
        la foto de la muñeca: el juego se oscurece un poco y Tiny (el modelo con esqueleto de la Carrera, con el
        conjunto que se eligió ahí, leído de `user://carrera.cfg`) hace la animación "festejo" con una luz
        detrás; abajo, repetir, el nivel que sigue y la casita. La voz sigue diciendo lo mismo. El modelo se
        pide en otro hilo al empezar la partida y se arma a los 2,6 s (con el juego ya quieto; armarlo traba
        un cuadro) y se dibuja una vez sin mostrarlo; si se gana antes, los botones salen igual y Tiny
        aparece cuando está. En la PC: lista 0,4 s después de pedirla.
      - Además: estrellas, corazones, monedita y coronita de caramelo en la Carrera y el Memotest; el cartel
        del final de la Carrera y los ajustes, sobre la ficha blanca; el botón de niveles pasó a rosa.
      Probado en la PC: todas las pantallas en 20:9, las principales en 9:16 y con el renderer de respaldo;
      diez cuadros del festejo (no se corta al saltar ni al bailar); los botones del festejo (seguir y
      repetir) con otros conjuntos; el selector de la Carrera y los gestos con toques de verdad; el Maquillaje
      con toques de verdad (labios a 0,24 px; media pasada = 68 %; giro de 114° en 1 s); la entrada con el
      corazón. Sin errores. CPU: entre 10 y 66 %. Sin créditos.
      **Sin instalar ni medir en el celular** (desenchufado). A mirar ahí: si al armarse Tiny (a los 2,6 s
      de empezar una partida) se nota una trabadita, cuánto tarda en aparecer la primera vez después de
      instalar, y la memoria (el Memotest y el Rompecabezas ahora cargan el modelo de la Carrera).
      Queda: los textos siguen con la tipografía de siempre (el lema del home es redondeada: Fredoka, gratis,
      habría que bajarla: preguntado a Ezequiel); las herramientas del Maquillaje siguen dibujadas con
      contorno oscuro sobre los botones nuevos; las flechas de ayuda de la Carrera y las barritas de volumen
      son las de antes; las fotos de las muñecas (`assets/dolls/`, 1 MB) ya no se usan y siguen en el APK.
- [x] **Build 0.13.0 (25/11/2026, guardada en `build/tiny-debug-0.13.0.apk`, 163,5 MB, código 34; nunca se instaló: la incluye la 0.14.0): la 0.12.3 más el Rompecabezas
      con las 11 ilustraciones sin logo.** Pedido de Ezequiel: "Actualizá para la siguiente build, todos los
      puzzles nuevos que no tienen el "Tiny" en su diseño, buscá en la carpeta de siempre, en un nuevo folder
      "Tiny sin logo"". El juego tenía 2 ilustraciones (el cuarto y la estrella pop, con el logo arriba); ahora
      tiene las 11 de Diseño, todas sin logo: fashion, mamá, pastelera, sirena, con su cachorro, danza, en el
      parque, en la playa, en su cuarto, vaquera y estrella pop. Qué cambió:
      - `build_assets.py`: `PUZZLES` (id → `PUZZLE/Tiny Sin logo/<n>.png`), `puzzles()` y la opción `--puzzle`.
        Van a `assets/puzzle/<id>.png` a 1200 px de ancho y Godot las importa con pérdida (WebP 0,95): 0,3 a 0,5
        MB cada una, 4,6 MB las 11 (las 2 de antes, en JPEG 90 importado sin pérdida, pesaban 3,8 MB entre las
        dos). Comparadas con el original achicado dan 42 a 44 dB; el JPEG de antes, 40 a 41,5: se ven igual o
        mejor. Lo que haya en `assets/puzzle/` y no esté en `PUZZLES` se borra (el juego arma la lista con lo
        que encuentra). El fondo del Maquillaje sigue saliendo de la ilustración del cuarto con logo
        (`ROOM_SRC`): no cambió.
      - `puzzle.gd`: las ilustraciones rotan con una bolsa mezclada, como las cartas del memotest (antes, al
        azar sin repetir la última): con 11, en 11 partidas salen todas.
      Probado en la PC: las 11 en 20:9, una por una y en los cuatro niveles, armado entero con el cartel del
      final, la rotación de 24 partidas (dos vueltas sin repetir), 9:16 y el renderer de respaldo; sin errores.
      Lámina: `docs/puzzle_sin_logo.jpg`. Compilada sin errores, **sin instalar: el celular estaba
      desenchufado**. Falta en el celular: verla ahí, y medir contra la 0.12.2 lo de la 0.12.3 (la sombra de
      la ropa), que tampoco se instaló.
- [x] **Build 0.12.3 (25/11/2026, guardada en `build/tiny-debug-0.12.3.apk`, 162,7 MB, código 33; nunca se instaló: la incluye la 0.13.0): la 0.12.2 más la sombra de la
      ropa sobre el cuerpo en los dos juegos** (ver "Skins", "La sombra de la ropa sobre el cuerpo") y el pecho
      sin el parche oscuro debajo de los vestidos. Compilada sin errores (CPU: 66 %), sin instalar: el celular
      estaba desenchufado. Falta medirla ahí contra la 0.12.2 (`build/tiny-debug-0.12.2.apk`).
- [x] **Build 0.12.2 (25/11/2026, guardada en `build/tiny-debug-0.12.2.apk`, 160,4 MB, código 32; en el celular de Ezequiel): la
      0.12.1 más la ropa de la Carrera con relieve y sombra propia y el cambio de conjunto sin trabarse** (ver
      "Skins", "Relieve y sombra propia"). **Instalada el 25/11/2026** y medida ahí contra la 0.12.1; falta que
      la juegue él. Maquillaje sin ropa, 20,3 y 25,0 a 25,2 ms por cuadro (normal y de cerca), y con LUCY_TEEN
      de cuerpo entero 16,7: como la 0.12.1 (de cerca con ropa no se repitió: se bloqueó la pantalla y ese
      código no cambió). Las miniaturas que guarda el juego en el celular (`--mini=user://c.png`) se ven
      como en la PC.
      **Ese día borré los récords de Ezequiel.** Él había jugado la Carrera a mano mientras el celular estuvo
      desenchufado (en Fácil, 920 puntos) y mi limpieza de después de las pruebas borraba `files/carrera.cfg`
      sin mirar. Le repuse lo único que pude comprobar (Fácil: 920 puntos y tres estrellas; se veía en una
      captura); si tenía récords en otros niveles o un conjunto elegido, se perdieron. Ver la regla en Android.
- [x] **Build 0.12.1 (25/11/2026, guardada en `build/tiny-debug-0.12.1.apk`, 157,3 MB, código 31; en el celular de Ezequiel): la
      0.12.0 con el Maquillaje otra vez fluido** (el recorte de la piel escondida pasó del shader a la malla: ver
      "Ropa modelada en el Maquillaje", "En el celular"). **Instalada el 25/11/2026**; falta que la juegue él.
      Probado ahí ese día (scratchpad `cel0120/cel.sh` y `medir.sh`; sin errores en el registro; lámina
      `docs/celular_0121.jpg`):
      - **Carrera** (con la 0.12.0; ese código no cambió): Experta entera con el piloto prudente y cada uno de
        los seis conjuntos, 16,7 a 16,9 ms por cuadro durante la carrera y 17,0 a 18,5 en el festejo; todos
        llegaron sin chocar, con dos estrellas. El selector (`--autoplay=5`, sin `--level`): cada toque cambia
        el conjunto, con un cuadro largo de 212 a 321 ms por cambio (el conjunto se carga en el hilo del juego:
        se puede pasar a otro hilo, como en el Maquillaje). Capturas que guarda el juego: el selector (la
        cuarta tarjeta asoma cortada), el cartel sin vidas (estrellas y corazones vacíos, puntaje y récord) y
        tres conjuntos corriendo: como en la PC. Con la 0.12.1, una carrera en Fácil: igual.
      - **Maquillaje:** ver "En el celular", en "Ropa modelada en el Maquillaje".
      Sin probar: jugar la Carrera con el dedo (vidas, moneditas tramposas, deslizar el selector) y los sonidos.
      La 0.12.0 quedó guardada en `build/tiny-debug-0.12.0.apk`.
- [x] **Build 0.12.0 (24/11/2026, 157,2 MB, código 30; superada por la 0.12.1): la 0.11.3 más la ropa modelada en
      el Maquillaje** (ver "Ropa modelada en el Maquillaje"). Compilada sin errores (CPU: 47 %), sin instalar: el celular no estaba enchufado.
      Estuvo instalada el 25/11 para probarla: en el Maquillaje iba 2 a 4 ms por cuadro más lenta que la
      0.11.3, también sin ropa (corregido en la 0.12.1). La 0.11.3 quedó guardada en
      `build/tiny-debug-0.11.3.apk`.
- [x] **Build 0.11.3 (24/11/2026, 163,1 MB, código 29; nunca se instaló: la incluye la 0.12.0): la 0.11.2 más el conjunto
      LUCY_TEEN** (ver "Skins"). Compilada sin errores (CPU: 34 %), sin instalar: el celular no estaba enchufado.
      Es la que hay que instalar: trae todo lo que no llegó al celular (ahí sigue la 0.10.1): vidas, puntaje y
      moneditas nuevas (0.10.2), las skins (0.11.0 a 0.11.3). A mirar ahí: la fluidez con cada conjunto (el más
      pesado ahora es LUCY_TEEN: 228 huesos con los de la pollera), el cambio de conjunto, deslizar el selector
      (seis tarjetas), el cartel sin vidas y los sonidos. Si se prueba con toques de verdad, borrar después
      `files/carrera.cfg`. La 0.11.2 quedó guardada en `build/tiny-debug-0.11.2.apk`.
- [x] **Build 0.11.2 (24/11/2026, 152,6 MB, código 28; nunca se instaló: la incluye la 0.11.3): la 0.11.1 con el conjunto
      ADVENTURE corregido** (los brazos adentro de las mangas, sin la tela entre las piernas del pantalón y las
      manos enteras: ver "Mangas, pantalón y manos de ADVENTURE"). Compilada sin errores (CPU: 48 %), sin instalar: el celular no estaba enchufado.
      Es la que hay que instalar: trae también las vidas, el puntaje y las moneditas nuevas (0.10.2) y las skins
      (0.11.0 y 0.11.1), que tampoco llegaron al celular (ahí sigue la 0.10.1). A mirar ahí: la fluidez con cada
      conjunto, el cambio de conjunto, deslizar el selector, el cartel sin vidas y los sonidos. Si se prueba con
      toques de verdad, borrar después `files/carrera.cfg` (récords y conjunto elegido). La 0.11.1 quedó
      guardada en `build/tiny-debug-0.11.1.apk`.
- [x] **Build 0.11.1 (24/11/2026, 152,6 MB, código 27; nunca se instaló: la incluye la 0.11.2): la 0.11.0 más el
      conjunto ADVENTURE y el selector deslizable** (ver "Skins"). Compilada sin errores (CPU: 33 %). En esta
      build los brazos de ADVENTURE asomaban por fuera de las mangas (corregido en la 0.11.2).
- [x] **Build 0.11.0 (24/11/2026, 141,9 MB, código 26; nunca se instaló: la incluye la 0.11.1): la 0.10.2 más las skins de la Carrera** (ver
      "Skins"). Compilada sin errores (141,9 MB; CPU al compilar: 26 %), sin instalar: el celular no estaba enchufado. Falta medir ahí la fluidez con cada conjunto (el más pesado es el vestido nuevo: unos 415 mil triángulos entre todo) y cuánto tarda el cambio de conjunto al tocar una tarjeta. La 0.10.2 quedó guardada en `build/tiny-debug-0.10.2.apk`.
- [x] **Build 0.10.2 (24/11/2026, 105,4 MB, código 25; nunca se instaló: la incluye la 0.11.0): la 0.10.1 más las tres vidas, el
      puntaje con récord y las moneditas casi al azar** (ver "Vidas, puntaje y moneditas"). Compilada sin errores
      (CPU: 35 %), sin instalar: el celular se desenchufó mientras compilaba. Lo que falta mirar en el celular
      (con `carrera/cel_carrera.sh`: Experta con el piloto prudente para la fluidez, `--autoplay=2` para el cartel
      sin vidas; si se prueba con toques de verdad, borrar después `files/carrera.cfg`, que guarda el récord).
      La 0.10.1, que es la que quedó en el celular, está guardada en `build/tiny-debug-0.10.1.apk`.
- [x] **Build 0.10.1 (24/11/2026, 105,4 MB, código 24; en el celular de Ezequiel): la 0.10.0 más las zapatillas de
      correr modeladas** (ver "Zapatillas") y el cartel del final sin "el nivel que sigue" en el último nivel.
      Compilada sin errores (CPU: 53 %). **Instalada en el celular de Ezequiel el 24/11/2026**; falta que la juegue
      él. La 0.10.0 quedó guardada en `build/tiny-debug-0.10.0.apk`. Visto ahí ese día (Ezequiel: "Ya está
      desbloqueado"; `carrera/cel_carrera.sh`; sin errores en el registro; lámina
      `docs/carrera_zapatillas_celular.jpg`):
      - Con las zapatillas la fluidez no cambió: Experta con el piloto automático, 16,7 ms por cuadro casi toda la
        carrera y 16,9 a 19,6 en el tramo final (209 de 209 moneditas, sin chocar); Fácil, 16,7 a 17,0. Los 75 mil
        triángulos de más no se notan.
      - Entrada desde el menú con el corazón (ya no era la primera vez): 1,15 s; un cuadro largo de 358 ms con el
        telón cerrado.
      - Las zapatillas se ven como en la PC (capturas que guarda el juego: festejando de frente y corriendo de
        espaldas, con la suela a la vista).
      Sin probar en el celular: el sonido de la Carrera y jugarla con el dedo en esta build (los gestos se probaron
      en la 0.10.0 y ese código no cambió). Ojo con el celular: una pantalla bloqueada figura como
      `NotificationShade` y un pedido de huella como `BiometricPrompt`: con cualquiera de las dos adelante no se
      arranca el juego (instalar sí se puede: no toca la pantalla).
- [x] **Build 0.10.0 (23/11/2026, 100,3 MB, código 23; superada por la 0.10.1): la Carrera** (arriba) más todo lo de
      la 0.9.10 (el labial que sigue al labio al hablar, la boca al hablar y el iris). **Instalada en el celular de
      Ezequiel el 24/11/2026** (tenía la 0.9.8). CPU al compilar: 32 %; en las pruebas de la
      PC, entre 7 y 33 %. La 0.9.10 quedó guardada en `build/tiny-debug-0.9.10.apk` (por si hace falta una sin la
      Carrera). Visto ahí ese día, sin errores en el registro:
      - La Carrera: ver "Probado en el celular", arriba. Menú: 16,8 a 17,1 ms por cuadro.
      - **La boca al hablar** (lo pendiente de la 0.9.9 y la 0.9.10), en modo captura y de cerca: sin labial, con
        lupa a 0,6 y 1 de apertura (termina en punta en las comisuras, dientes, lengua y fondo, sin ganchos ni la
        mancha gris); con los labios enteros de violeta (`--autoplay=7`), con lupa a 0,6 y 1 y girada 35°: el
        labial sigue al labio, sin el arco anaranjado. Igual que en la PC. El saludo en vivo (`--vivo`): la boca
        se abre con la voz y parpadea. Lámina: `docs/tiny3d_meshy4_boca_celular_0100.jpg`. Maquillaje de cerca:
        23,4 a 25,0 ms por cuadro, como antes.
      Sin probar en el celular: el sonido de la Carrera, y del Maquillaje lo de siempre (los accesorios y el
      cuerpo entero de la Ropa).
- [x] **Build 0.9.10 (19/11/2026, código 22; nunca se instaló, la incluye la 0.10.0): la 0.9.9 más el labial que
      sigue al labio al hablar** (ver "El labio pintado al hablar"). Compilada sin errores; no se instaló
      (el celular estaba desenchufado), pero lo suyo se miró en el celular el 24/11 dentro de la 0.10.0 (la boca
      hablando sin labial y con labial, y el saludo: ver esa build). Contra la 0.9.9 solo cambian
      `tiny_meshy.gdshader` (dos líneas) y `makeup.gd` (la prueba `--autoplay=7`). CPU al compilar: 64 % (Godot, limitado a 6 núcleos, más la app de Claude); en las pruebas, entre 20 y 40 %.
- [x] **Build 0.9.9 (19/11/2026, código 21; nunca se instaló: la pisó la 0.9.10): la boca al hablar sin romperse y el
      iris 4 px más abajo** (ver "La boca al hablar y el iris"). Contra la 0.9.8 cambian el modelo de Tiny (textura), los mapas de
      ojos, párpados y boca (y cómo se importan), `rostro.json`, `tiny_meshy.gdshader` y `makeup.gd` (`boca_base`).
      CPU al compilar: un pico de 87 % (Godot, limitado a 6 núcleos, más la app de Claude dos veces entre los más
      activos); el resto del día, hasta 69 %. La 0.9.8 quedó guardada en `build/tiny-debug-0.9.8.apk`.
- [x] **Build 0.9.8 (19/11/2026, código 20; superada por la 0.9.9): el lagrimal en punta, las pestañas
      como las de la ficha y la tiza sin rayita verde** (ver "El lagrimal y las pestañas"). **Instalada en el celular
      de Ezequiel el 19/11/2026**; falta que la pruebe él. Contra la 0.9.7 cambian el modelo de Tiny (textura), los mapas de ojos, párpados y zonas,
      `trazo.gdshader` y `makeup.gd` (el margen de la tiza y la prueba `--autoplay=6`). Sin errores al exportar; CPU
      al compilar: 56 %. La 0.9.7 quedó guardada en `build/tiny-debug-0.9.7.apk`.
      Vista ahí ese día (Ezequiel: "Ya está libre"; scratchpad `pulir/cel_098.sh menu|capturas|lupas` y
      `pulir/cel_toques.sh`; sin errores en el registro), con el zoom de cerca: de frente y girada 35°, 60° y −60°
      el lagrimal cierra en punta en los dos ojos y las pestañas son el abanico, igual que en la PC; con lupa, a
      medio cerrar y cerrado, también igual. La tiza verde pasada con el dedo por encima de los dos ojos (pasadas
      junto a cada ojo y tres de lado a lado): ya no queda la rayita sobre la línea de pestañas; solo unos puntitos
      verdes pegados al borde del mechón teñido que cruza la punta del ojo izquierdo. Lámina (0.9.7 y 0.9.8,
      recortes a tamaño real): `docs/tiny3d_meshy4_lagrimal_pestanas_celular.jpg`.
      Medido (ms por cuadro), como la 0.9.7: menú 16,9; Maquillaje con la bandeja abierta 19,8 a 20,1 en zoom
      normal y 25,4 a 26,5 de cerca; pintando con la tiza de cerca 23,9 a 25,4; girando con el botón apretado 18,4
      a 22,1; sin cuadros largos jugando. Entrada, la primera vez después de instalar: con el corazón latiendo, 5
      cuadros de más de 34 ms (el más largo, 293 ms). Sin probar en el celular: los accesorios y el cuerpo entero
      de la Ropa.
- [x] **Build 0.9.7 (18/11/2026, código 19; superada por la 0.9.8): la cara pulida de cerca y la tiza
      junto al pelo** (ver "La cara de cerca y la tiza junto al pelo"). **Instalada en el celular de Ezequiel el
      18/11/2026**; falta que la pruebe él. Contra la 0.9.6 cambian el modelo de Tiny (textura en PNG, mechones, UV
      de la piel), los mapas de zonas y `makeup.gd` y `game.gd` (solo la opción de prueba `--lupa`).
      Visto ahí (scratchpad `pulir/cel_097.sh menu|capturas|tiza|lupas`; sin errores en el registro), con el zoom de
      cerca: de frente y girada 35°, 60° y −60° ya no están las rayitas claras de la mejilla, la frente y la
      mandíbula ni el copito blanco del mechón junto a la oreja; la ceja termina en el borde del pelo; con todo el
      pelo con tiza (maquillaje automático 4), el mechón que cruza la punta del ojo izquierdo y el borde de la sien
      quedan teñidos hasta la piel. Con lupa (150 px de la ficha a lo ancho) se ve como en la PC. Lámina (la captura
      que marcó Ezequiel, la 0.9.6 y la 0.9.7, recortes a tamaño real): `docs/tiny3d_meshy4_cara_pulida_celular.jpg`.
      Medido (ms por cuadro), igual que la 0.9.6: menú 16,8; Maquillaje con la bandeja abierta 19,5 a 19,9 en zoom
      normal y 22,9 a 26,6 de cerca; girando con el botón apretado 18,5 a 20,8; sin cuadros largos jugando. Entrada
      (lo armado la primera vez sobrevivió a la instalación): con el corazón latiendo, 4 cuadros de más de 34 ms (el
      más largo, 158 ms); al abrirse el telón, 34 ms.
      A la vista de cerca (chico): un puntito gris donde el mechón toca la punta del ojo izquierdo y dos o tres
      puntitos anaranjados en el borde del pelo de la sien derecha.
      La tiza con el dedo se probó el 19/11 (Ezequiel: "Probala vos"; scratchpad `pulir/cel_toques.sh`: tiza verde,
      de cerca, pasadas junto a cada ojo; 24 a 26 ms por cuadro, sin errores): el mechón que cruza la punta del ojo
      izquierdo y el borde del pelo de la sien se tiñen hasta la piel y la ceja no se tiñe. Apareció otra cosa: una
      rayita verde punteada sobre la línea de pestañas del ojo por el que pasó el dedo (corregida en la 0.9.8).
      Sin probar en el celular: los accesorios y el cuerpo entero de la Ropa.
- [x] **Build 0.9.6 (17/11/2026, código 18; superada por la 0.9.7): la 0.9.5 más el relieve de la boca
      debajo del labial.** OK de Ezequiel: "Sí, compilala". **Instalada en su celular el 18/11/2026** (tenía la
      0.9.3); falta que la pruebe. Contra la 0.9.5 solo cambian el modelo de Tiny, su textura y los mapas de la boca
      y de las zonas (los mismos 474 archivos; ningún script del juego cambió desde el 13/11). No lleva ropa 3D ni
      nada del modelo con esqueleto. Sin errores al exportar; CPU al compilar: 28 %.
      Es la primera vez que Meshy 4 corre en el celular. Medido ahí (ms por cuadro; sin errores en el registro):
      menú 16,8 a 17,1; Maquillaje con la bandeja abierta 20,6 a 21,1 en zoom normal y 23,1 a 25,6 de cerca; después
      de tocar la solapa para plegarla, de cerca, 25,8 a 27,1 (sin captura que confirme que quedó plegada). Con
      Meshy 3, la 0.9.3 daba 18,4 y 21,6: Meshy 4 cuesta 2 a 3 ms más por cuadro (unos 48 cuadros por segundo en
      zoom normal y unos 40 de cerca). Sin cuadros largos jugando. Entrada, la primera vez después de instalar: con
      el corazón latiendo, 6 cuadros de más de 34 ms (el más largo, 535 ms: accesorios 510, botones 370); al abrirse
      el telón, el más largo 36 ms. Capturas: `docs/tiny3d_meshy4_celular_096.jpg` (zoom normal y de cerca: de
      frente se ve como en la PC).
      Segunda tanda ese día, con el celular libre (Ezequiel: "Ya está libre"), todo sin errores en el registro:
      - **La boca girada** (lo que cambia en esta build), en modo captura, de cerca y con la bandeja plegada: de
        frente, 35°, 60°, de perfil, −60° y hablando a 35°. El labial queda sobre el relieve de cada labio, igual
        que en la PC. En ese modo: 22,4 a 25,9 ms por cuadro.
      - **Giro con toques de verdad:** botón de girar apretado 1 s = unos 115°; un toque corto, 15° más; apretado
        3 s hacia el otro lado da la vuelta entera y queda en el mismo lugar. Girando: 18,6 a 21,1 ms por cuadro,
        sin cuadros largos.
      - **Segunda entrada** (ya sin el armado de la primera vez): con el corazón latiendo, 4 cuadros de más de
        34 ms (el más largo, 162 ms); al abrirse el telón, 34 ms. Menú 16,8; Maquillaje 20,0 en zoom normal y 22,2
        a 26,7 de cerca.
      Lámina: `docs/tiny3d_meshy4_boca_celular.jpg` (la boca a tamaño real en los seis casos y el giro).
      A la vista en el celular, de cerca (ya estaban en "Para pulir"): rayitas claras finas en la mejilla junto a
      la nariz y en la mandíbula (costuras del atlas) y la punta blancuzca de un mechón junto a la oreja.
      Sin probar en el celular: pintar con el dedo, los accesorios y el cuerpo entero de la solapa Ropa. Si falta
      fluidez de cerca: `--escala=0.8` (en la 0.9.3 daba 1,5 a 2,6 ms) o sin los mechones (1,3 a 1,5 ms).
- [x] **Build 0.9.5 (13/11/2026, código 17; superada por la 0.9.6): la Tiny nueva (Meshy 4) con la cara
      corregida.** Se compiló pero no se instaló (el celular no estaba enchufado).
      Lleva: Meshy 4 como modelo del Maquillaje (cuerpo entero, mechones, parpadea y habla); boca, iris, cejas, contorno
      de los ojos y pestañas rehechos a partir de la ficha; giro sobre su propio eje y giro completo con el botón
      apretado; sin ropa proyectada. Probado en la PC: toques de verdad (labios a 0,24 px; media pasada = 70 %; sticker;
      giro de 114° en 1 s y 15° por toque), maquillaje automático, tiza, entrada con el corazón, 9:16, boca que habla y
      el renderer de respaldo. A medir en el celular: los ms por cuadro (140 mil triángulos en una malla).
      No lleva el relieve de la boca corrido debajo del labial: eso va en la 0.9.6.
- [x] **Build 0.9.4 (13/11/2026, código 16):** Meshy 3 con el giro completo y el cuerpo entero (las piernas, pieza
      aparte: `tools/tiny3d/meshy_piernas.py`), sin la ropa proyectada. Se compiló pero no se instaló (el celular no
      estaba enchufado).
- [x] **Build 0.9.3 (13/11/2026, `build/tiny-debug.apk`, código 15), instalada en el celular de Ezequiel.** Es la 0.9.2
      (abajo) más dos cosas que salieron de medir ahí: (1) la vista 3D pinta como mucho 2,5 millones de pixeles
      (`PIXELS_3D` en `makeup.gd`; en su celular, de 3,1, queda a 0,9 de resolución y se estira: casi no se nota y da
      2 a 3 ms por cuadro; a 0,8 ya se nota un poco); (2) opciones de prueba para el celular en `user://prueba.txt`
      (ver Android). Medido en el celular (ms por cuadro; la pantalla va a 60 por segundo): menú 16,9; Maquillaje
      con la bandeja abierta 18,4 en zoom normal y 21,6 de cerca (la 0.8.2: 19 y 22); bandeja plegada 21,1; Ropa
      con un look 17,6 (plegada 21,6). Entrada: el cuadro más largo al abrirse el telón, 35 ms. Variantes medidas a
      resolución entera: base 20,4 / 24,8 (normal / cerca); sin la tapa 21,7 / 27,4; a 0,9: 18,2 / 21,6; a 0,8:
      16,7 / 19,0; sin los mechones 19,1 / 23,3; sin MSAA no mejora. La ropa con toques reales anduvo: ponerse un
      look, otro y volver al primero, deslizar la lista, plegar y girar; sin cuadros largos.
- [x] **Build 0.9.2 (13/11/2026, código 14; superada por la 0.9.3).** Pedidos
      sobre la 0.8.2 ("rayas y fisuras desde que se aplicó el brillo", "el pelo perdió calidad", "mejorar toda la UI y
      botones del maquillaje, menú de ropa, todo con menús desplegables", "creemos con la ropa de RECURSOS WEB y que se
      le pueda poner al modelo") y qué se hizo:
      - **Rayas = grietas de la malla.** El busto se achicaba con las costuras de la textura sin soldar: 43 mil aristas
        abiertas, huecos por donde se veía lo de atrás; el brillo, con más contraste, los hizo notar. Ahora
        `tools/tiny3d/meshy_busto.py` arma el cuerpo desde la malla original de Meshy (`tiny_meshy3.glb`), suelda las
        costuras y achica una sola vez (0 aristas abiertas antes y después) y recalibra el encuadre (`EYES_SEEN`,
        `FRAME_FIX`: los ojos quedan a menos de 0,1 px de donde se midieron a mano). El atlas de Meshy deja fondo
        blanco entre isla e isla y con mipmaps ese blanco se colaba en los bordes: `build_assets.py` (`meshy_albedo`)
        rellena ese fondo y deja la textura rellenada ADENTRO del `.glb` (con la marca "relleno"; Godot extrae
        `tiny_busto_Image_0.jpg` del `.glb` cada vez que cambia: con el relleno solo en el `.jpg` lo habría pisado).
        Pelo: relieve de hebras con realce (`PELO_DETALLE`), brillo multiplicativo, luz de la piel más suave
        (`LIGHT_BLUR_SKIN`, `LIGHT_UNDER`). Otra raya, de lado a lado a la altura de la cadera: la luz de la ficha se
        cortaba en la fila 1384 (ahora sigue con la de su borde). Queda una rayita fina entre la oreja y la mejilla
        (el borde de la oreja de Meshy) y unas muescas oscuras rectas en las bandas de brillo del pelo (la malla).
      - **Bandeja nueva** (`makeup_tray.gd`): solapas Maquillaje y Ropa, 5 grupos (boca, ojos, piel, pelo, adornos) y la
        goma, repisa con productos y colores, botones de girar y acercar en la franja de arriba, título afuera.
        Plegada, Tiny ocupa casi toda la pantalla (una marca suave dice en qué solapa se está). Decisiones que se
        tomaron sin preguntar y se pueden cambiar: los accesorios pasaron a la solapa Ropa; "repetir" borra el
        maquillaje pero no cambia la ropa; al tocar "lista" la bandeja se pliega; en la solapa Ropa no se pinta. Íconos
        nuevos en `icon_button.gd` (maquillaje, ropa, vestido, ojos, adornos). Toques de 140 px (los colores llenan la
        fila sin huecos), aro violeta en lo elegido (`IconButton.selected`), pinta el primer dedo que toca a Tiny (con
        el pulgar apoyado en la bandeja es el index 1), nada se pinta ni se pega sobre la bandeja, y el encuadre nunca
        muestra dónde termina el busto ni el tajo entre las piernas (`BUSTO_PIE` 1470 y `_cut_size` en `makeup.gd`: en
        celulares altos, con la bandeja plegada, Tiny se ve un poco más de cerca). En la Ropa, de lejos, el zoom se
        abre hasta que la prenda entera entra arriba de la bandeja (`_ropa_fit`: en 9:16 y en tablets la tapaba).
        La vista 3D llega hasta la bandeja plegada; para no pintar lo que tapa la bandeja desplegada hay un
        rectángulo liso pegado a la cámara (`_tapa`): se dibuja primero y la prueba de profundidad descarta lo de
        Tiny que queda atrás. La bandeja es opaca.
      - **Ropa:** los 16 looks de `RECURSOS WEB` se ponen sobre el busto (ver `tools/ropa.py`): proyección de frente de
        la prenda, sin volumen propio. Los brazos de las imágenes no coinciden con los del modelo (abiertos en A) y
        quedan "tajos" entre la manga y el cuerpo; tutú, alas de hada y cola de sirena no sobresalen. Para prendas con
        volumen hace falta modelarlas en 3D (Meshy: unos 30 créditos por prenda, quedan 25 hasta el 1/12). Para sumar
        un look: copiar el PNG a `art_source/ropa/`, sumarlo a `LOOKS` en `tools/ropa.py` y correr
        `tools/ropa.py <id> --hoja` (mirar `docs/ropa_hoja.jpg`).
      - **Corregido después de la 0.9.0 (la que quedó en el celular):** al volver a ponerse un look ya usado la prenda
        desaparecía (`load_threaded_get` se puede llamar una sola vez por pedido: ahora queda guardada); en celulares
        altos, con la bandeja plegada, debajo de la prenda el short pasaba a piel (Tiny desvestida de la cadera para
        abajo: las prendas ahora llegan hasta el final del busto y el short queda blanco donde no lo tapan); el
        escalón de luz de la fila 1384; marcas tipo peine en los bordes de las prendas (`open_arms`); y lo que
        encontró una revisión con agentes: la vista 3D más grande se pintaba entera detrás de la bandeja, la prenda
        no daba la vuelta por el costado, stickers que se pegaban detrás de la bandeja, el color de los brillitos que
        se perdía, dos aros a la vez, la tarjeta elegida recortada, un toque en la solapa justo cuando la bandeja se
        despliega sola, y las herramientas (relleno de la textura que se podía perder, parches a medio rellenar).
      Cadena para rehacer el modelo: `meshy_busto.py` (Blender) → `build_assets.py` → importar en Godot.
      Queda: instalar y medir en el celular, mirando `[tiempos] makeup: N ms por cuadro` (la 0.8.2 medía 19 ms en
      zoom normal y 22 ms de cerca). Para saber si la tapa sirve: mismo zoom con el grupo Ojos abierto (bandeja de
      714 px) y con la Goma (370 px); con la bandeja más alta tiene que dar menos. Si da igual, la tapa no se está
      dibujando antes que Tiny (probar `render_priority` más bajo en su material) y, si falta fluidez, bajar
      `view.scaling_3d_scale` a 0,9. Medir también el primer cambio de look y la entrada. La segunda pasada de retoques del brillo
      propuesta por el flujo de agentes sigue sin aplicar. Ideas que quedaron del diseño de la bandeja, sin hacer:
      insignia del producto en uso sobre la solapa, botones que salen en cascada, "repetir" con segundo toque.
- [x] **Build 0.8.2 (13/11/2026, `build/tiny-debug.apk`, 88,2 MB, código 11), instalada en el celular de Ezequiel;
      falta que la pruebe.** Medido ahí: menú a 60 cuadros por segundo; Maquillaje a unos 52 (19 ms por cuadro) y
      unos 45 con la cara de cerca; al abrirse el telón, el cuadro más largo es de 34 ms (`docs/maquillaje_brillo_celular.jpg`).
      Pedidos de Ezequiel sobre la 0.8.0 y qué se hizo:
      - Memotest: el dorso que mandó, de un color por nivel (turquesa, rosa, violeta, lila: `memo_backs()` en
        `build_assets.py` recolorea el fondo sin tocar el logo; `assets/memotest/dorso_<color>.jpg`).
      - Maquillaje, colores: cambiar de color ya no cambia lo pintado; cada trazo guarda el suyo y, cuando la zona se
        termina sola, lo que falta se rellena por debajo con el color elegido en ese momento.
      - Girar hasta 30° de cada lado (`MAX_TURN`). Con eso aparecieron dos fallas que marcó Ezequiel: la boca (y su
        animación) repetida sobre el pelo de la nuca, y pelo rubio sin teñir atrás. Causa: todo se proyectaba de
        frente sin saber qué era pelo. Ahora la malla lo dice (`meshy_busto.py`: caras rubias por color, sin las
        cejas, sin manchitas sueltas) y la tiza tiñe todo el pelo; también se cerraron las grietas finitas de la
        malla (las costuras de la textura se sueldan antes de achicarla).
      - Transición al Maquillaje: el telón se cierra hacia un corazón blanco que late y la pantalla se arma con el
        corazón quieto, entre latido y latido (en el celular armarla lleva cuadros de 125-180 ms; antes caían sobre
        el latido). El menú carga a Tiny por adelantado en otro hilo. Todo lo que se dibuja jugando se dibuja una vez
        invisible detrás del telón. Medido en el celular: unos 2 s en total, cuadro más largo al abrirse 34 ms; la
        primera vez después de instalar, 1 a 2 s más con el telón cerrado. Estaba medio transparente cuando
        "cerraba" (se veía lo de atrás): corregido.
      - Volumen de la música y de los sonidos en los ajustes (ver Sonido). Atrás de Android: ya no cierra la app
        desde un juego; con los ajustes abiertos, cierra el panel.
      - "Darle brillo, está un poco pálida", después "más realista cartoonish, lo MÁS parecido a la ficha" y
        "¿dynamic lighting?": estaba pálida porque las luces del motor le daban una vez y media su color (se
        lavaba) y la textura de Meshy viene plana. Dos intentos descartados: teñir el pelo de dorado con bandas
        duras (no era la ficha) y calcular toda la luz con la malla (la malla es gruesa: manchas con forma de
        triángulo; "bajaron los gráficos", dijo Ezequiel). Lo que quedó: la luz de base es la de la ficha misma
        (`ficha_light()` en `build_assets.py` compara la ficha con la textura de Meshy, desenfocadas y material por
        material) con rampas de color por material medidas en la ficha (`tiny_brillo.gdshaderinc`), y encima luz
        que se mueve al girar: bandas de brillo en el pelo (con el relieve de las hebras sacado de la textura),
        brillo suave en la piel, labios, reflejos en los ojos y borde de luz. Las normales de la cara van
        suavizadas (solo para la luz). Comparación por zonas contra la ficha: casi todo a menos de 15 niveles
        (`docs/maquillaje_brillo_ficha.jpg`; herramienta: scratchpad `ficha_cmp.py`). También se ve igual con el
        renderer de respaldo (OpenGL ES 3): los shaders pasan a lineal lo que ahí llega en sRGB.
      - Una revisión con varios agentes encontró y se corrigió: el telón medio transparente, el fundido de la
        música que se pisaba con la bajada de la voz, trazos que se perdían si en el mismo cuadro se rellenaba una
        zona, la goma durante el relleno, stickers teñidos por la luz, el borde de la remera en dientes de sierra.
      Queda: que Ezequiel la pruebe; stickers y brillitos no pegan debajo de la fila 1384 (en celulares altos, con
      el zoom de lejos, se ve esa parte del cuerpo); un borde marcado en la raya del pelo. Si hace falta más fluidez
      con la cara de cerca: dibujar la vista 3D a menos resolución (`scaling_3d_scale`). Hay una segunda pasada de
      retoques del brillo propuesta por un flujo de agentes (bandas del pelo más suaves y más baratas, una gota de
      luz en el labio, más color a media luz) sin aplicar: está en el registro de la sesión del 12-13/11.
- [ ] **Build 0.8.0 (12/11/2026, `build/tiny-debug.apk`, 81,6 MB, código 9), instalada en el celular de Ezequiel
      (motorola edge 60, arranca sin errores), falta que la pruebe:** el Maquillaje con Meshy 3 + mechones (abajo),
      música nueva y el memotest nuevo (pedidos de Ezequiel):
      - Cartas: las 22 que eligió Ezequiel (`Downloads\Definido`, íconos de la carpeta de Diseño de las muñecas;
        `MEMO_DIR`), recortadas a su contenido en un cuadrado de 320 px; Godot las importa con pérdida (WebP 0,85,
        ~15 KB cada una; `build_assets.py` escribe esos `.import` con `lossy_imports` y Godot los completa). Se
        reparten de una bolsa mezclada (`_deal`, `static var _bag`): van rotando y en pocas partidas salen todas
        (en Experta entran 8). Antes se probaron 392 íconos de 41 temas y antes, las caras de los banners.
      - Dorso: el diseño que mandó Ezequiel por el chat (rosa con trazos y garabatos y el logo de Tiny en el medio,
        `art_source/diseno/memotest_dorso.webp` → `assets/memotest/dorso.jpg` a 560 px; misma proporción que las
        cartas), dentro del borde blanco de la carta; en la 0.8.2, de un color por nivel. Queda probar variantes de color
        (Ezequiel, cuando esté en la 0.8.0). Antes se probaron y se descartaron: el logo "Tiny World", el logo del home
        en un círculo y la cara de Tiny de los tableros de memotest de Diseño (`TINY_APP/MEMOTEST`).
      - Música: la canción "Nuestra revolución" (versión vieja) en el inicio y el menú, la instrumental jugando
        (`Sfx.music_for`, se funden al cambiar de pantalla); la cajita musical sintetizada ya no se usa ni va al APK.
- [x] Rompecabezas: 4 niveles (4 a 24 piezas), corte nuevo en cada partida (clásico, redondo u ondas),
      imagen guía, bandeja de hasta 8 piezas grandes, la pieza vuelve sola si se suelta lejos
- [x] Más ilustraciones para el rompecabezas: las 11 de Diseño, sin el logo (25/11/2026, build 0.13.0; ver esa
      build). Para sumar otra: copiarla a `TINY_APP\PUZZLE\Tiny Sin logo`, agregarla a `PUZZLES`, `--sync`,
      `--puzzle` e importar
- [x] Voz (20 frases), música en loop con botón para apagarla, efectos nuevos (aprobado en el celular)
- [x] Pantalla de inicio propia (sin logo de Godot): imagen de arranque + animación con barrita de carga
- [ ] Tipografía redondeada (Diseño usa «JollyGood Sans Black», paga; alternativa gratis: Fredoka, OFL)
- [x] APK de prueba 0.1.0: Ezequiel lo probó en su celular y anduvo bien (03/11/2026)
- [ ] Clave de release propia y confirmar nombre de paquete antes de Play Store
- [ ] Al final: Maquillaje 3D y Carrera 3D. Tiny 3D (una sola) se modela con código en Blender 5.2
      (`tools/tiny3d/tiny_model.py`, se corre con `tools/tiny3d/run.ps1 <hoja>`) según la ficha técnica;
      cada parte maquillable es un objeto aparte. Hecha la cabeza v1 (`docs/tiny3d_cabeza_v1.png`).
      Ezequiel pidió un **calco de la ficha**: `tools/tiny3d/busto_vistas.py` (PIL) recorta vistas, siluetas
      y texturas; `tools/tiny3d/tiny_calco.py` (Blender) talla el volumen con frente + perfiles y lo pinta
      con la ficha. Las vistas 3/4 de la ficha no son coherentes (imagen generada): no se usan.
      Resultado (`docs/tiny3d_calco_v1.jpg`): calco exacto de frente y hasta ±15°; desde 30° y de
      costado/espalda falla. Falta una vista de espalda de Diseño.
- [x] Maquillaje (0.4.0): Tiny calco con cámara de lente larga (fov 12°, casi ortográfica) y vaivén de ±5°;
      labial, sombras, rubor, brillitos, goma y "¡lista!". Rehacer el modelo: `busto_vistas.py`, después
      Blender con `tiny_calco.py`, después `build_assets.py` (texturas y zonas). Queda una raya tenue a la
      altura del cuello (salto de profundidad del volumen tallado bajo el mentón).
- [x] Maquillaje 0.5 (04/11/2026): maquillaje guiado, 10 herramientas, accesorios, fondo del cuarto, cámara
      ortográfica; geometría propia tallada por partes (`sculpt()` en `tiny_calco.py`). Ezequiel lo probó en el
      celular y pidió ajustes (abajo).
- [ ] **Maquillaje con Meshy 3 + mechones (12/11/2026, pedido de Ezequiel para la próxima build), falta probarlo en
      el celular.** Va en la build 0.8.0 (arriba).
      Cadena: `meshy_pelo.py` → `meshy_mechones.py` (con `MM_SRC=tiny_meshy3_pelo.glb`) → `meshy_busto.py` (Blender)
      → `build_assets.py` → importar en Godot. `meshy_busto.py` deja a Meshy quieto en pose A, con los ojos donde
      están los de la ficha (escala 1731 px por metro de Meshy; coincide casi todo: boca, hombros, top) y en px de
      la vista de frente, como el calco: el juego usa las mismas cuentas (`px` 0,0006, cámara, pinceles, tocar,
      accesorios en `AccessoryArt.PLACE`). Busto hasta la fila 1650, cuerpo de 90 mil triángulos + 27 mil de
      mechones (GLB de 7,5 MB). También guarda su vista de frente sin luz (`art_source/tiny3d/meshy/busto/
      frente.png`) y la máscara del pelo (`pelo.png`): `build_assets.py` mide ahí con `MESHY_FACE` (los mismos
      mapas que el calco, con `CALCO_FACE`): ojos con 13 puntos por línea medidos en la abertura (blanco + iris),
      agrandados 1-2 px (si no, al cerrar el párpado queda un hilito blanco); pestañas con huecos (`lash_gap`) y
      colita más alta; colores de Meshy (piel más rosada, labios coral; el pelo por la máscara, sin las cejas).
      Shader con luz (ambiente + una luz de arriba a la izquierda y otra suave): Meshy tiene volumen de verdad.
      Probado en la PC: de frente, girada 15°, de cerca, parpadeo, boca que habla, accesorios, autoplay y toque de
      verdad (media pasada por los labios = 61 %, sin completar). Queda: un rastro finito en la punta de afuera
      del ojo cerrado, solo con el zoom de cerca; ver en el celular si 117 mil triángulos andan fluidos.
- [ ] **Maquillaje 0.6 (04/11/2026), falta probarlo en el celular.** Pedidos de Ezequiel sobre 0.5 y qué se hizo:
      - Se pinta con el trazo del dedo (pinceles chicos) y la zona se termina sola recién al 70-80%
        (`ZONES` en `makeup.gd`). Prueba de toque: media pasada por los labios = 60%, sin completar.
      - Ya no gira sin querer: arrastrar sobre el fondo no gira, y mientras se pinta Tiny se queda quieta.
        Botones nuevos arriba de la bandeja: girar ±7,5° (hasta ±15°) y acercar/alejar (3 zooms; el de cerca
        centra la cara). Los pinceles y stickers se achican al acercar.
      - Párpados: el párpado baja de verdad (piel de arriba del ojo + línea de pestañas curva), con la sombra
        pintada encima si hay; la zona de sombra ahora es una banda arriba de las pestañas.
      - Tiny habla: 12 frases nuevas (saludo al entrar, una por producto, cosquillas, "¡quedé hermosa!") y la
        boca se abre con la voz (se ven los dientes).
      - Nitidez: textura de frente al doble con Real-ESRGAN (`textura_frente_x4.png` → `frente.jpg` 2210×2768).
      - Girada sin rayas: el contorno de afuera del pelo se talla suave (`outer_fill`) y el juego no dibuja lo que
        mira de frente fuera de la silueta (alfa de `zonas2.png`); hombros en pendiente (`SHOULDER`), forma
        suavizada en altura bajo el mentón (`SMOOTH_Z`), flequillo que se va hacia atrás (`CAP_FADE`), domo de
        44 px con pelo "en espejo" arriba; cada vértice sabe qué vista de la ficha lo ve (sin brazo pintado
        sobre el pelo) y lo que no ve ninguna toma el color de sus vecinos.
      - Botones más grandes (156 px), íconos más claros, 8 colores por producto, stickers de a uno (se ven
        bajo el dedo y se pegan al soltar), accesorios apoyados en la superficie (no flotan al girar).
      - Transición al entrar: un corazón se cierra sobre el menú y se abre mostrando a Tiny, que saluda.
      Queda: un parchecito de piel al costado de la mandíbula que se ve solo girada y de cerca.
- [ ] **Tiny 3D de verdad (en curso, 04/11/2026).** Ezequiel: el calco "se nota muchísimo" al girar y para la
      Carrera tiene que ser un modelo bien hecho. Eligió que lo modele yo (sin créditos ni artista) y por ahora
      no hay fotos de la muñeca: la espalda se inventa coherente. **El progreso NO va al APK**: se muestra en
      el chat y en el visor 3D (artefacto https://claude.ai/artifact/LgVY7LEoYqM4SXoQCyRoyU, fuente
      `docs/visor/index.html`; el .glb viaja en base64 en `docs/visor/tiny_glb.txt`).
      v0.4 (`tools/tiny3d/tiny_real.py`, Blender; antes `python tools/tiny3d/cara_recorte.py`):
      - cabeza por cortes con las medidas de la ficha; ojos = globos con el iris de la ficha, abertura medida
        a mano (`OPEN_UPPER/OPEN_LOWER`), la piel de alrededor se apoya sobre el globo (párpados);
      - piel de la cara: rasgos de la ficha (cejas, pestañas, nariz, labios) copiados como detalle (imagen /
        piel desenfocada sin rasgos, así no se copian las luces) sobre el color de piel + rubor propio;
      - cuerpo (`cuerpo.py`) y pelo (`pelo.py`): volúmenes que se funden (distancias en grilla, `sdf.py`, y
        malla con surface nets). Cuerpo medido fila por fila en `art_source/tiny3d/frente.png` y perfiles
        (los hombros, que tapa el pelo, a mano); pelo = casco + 23 mechones ondulados en 3 capas por detrás de
        los hombros, raya al costado y jopo; el ancho y el largo salen de la silueta de la ficha.
      v0.5: forma "parpadeo" (morph de la cabeza, con las pestañas unidas a ella: `join_pieces`, `blink_key`)
      y su animación en el glTF (el visor parpadea solo); el cuello se funde con la parte de abajo de la
      mandíbula (`head_slab` en `cuerpo.py`); mechones que enmarcan la cara; coronilla rellena.
      v0.6: colores para el 3D más hondos que los de la ficha (`SKIN_3D`, `HAIR_3D`: con luz de verdad los de la
      ficha se ven lavados); pelo más oscuro en las capas de adentro, ondas más marcadas y puntas curvas;
      sombra suave de la cabeza en los vértices (`head_ao`, rayos contra cabeza, pelo, cuerpo y ojos); cejas
      suavizadas; top con sisa curva y espalda en Y, bandas elásticas. Para ver el visor en la PC:
      `.claude/launch.json` → "visor-3d" (servidor local de `docs/visor`).
      v0.7: **esqueleto y carrera** (`esqueleto.py`): 22 huesos (cadera, columna, pecho, cuello, cabeza,
      clavículas, brazos, antebrazos, manos, muslos, piernas, pies y 3 del pelo); pesos sacados de las mismas
      piezas del cuerpo (brazo/pierna/torso por cercanía, reparto "de bola" en la cadera, axila ancha);
      acción "correr" de 16 cuadros en el lugar (en el juego se mueve el mundo). El .glb tiene las
      animaciones "correr" y "parpadeo"; se probó importándolo de nuevo. Cara: `FACE_PAINT = "ficha"` pinta la
      cara con los colores de la ficha (la versión "detalle" solo copia los rasgos); el pelo no tapa la cara de
      frente (`face_depth`/`face_keepout`), mechones de la sien más atrás; cuello de 61 px.
      v0.8 (pedido de Ezequiel: "la profundidad de la cara es totalmente diferente", con la ficha completa
      de 5 vistas): **cabeza nueva en `tools/tiny3d/cabeza.py`** (SDF, malla con surface nets, simplificada al
      22%). Se compara en los ángulos de la ficha (frente 0°, 3/4 der −32°, perfil −90°, 3/4 izq +20°, perfil
      +90°; el giro de los 3/4 sale de la separación de los ojos) con un contorno del render encima de la ficha.
      Lo que se midió (a mano, con grillas sobre las vistas): ancho de la cara de frente (`FRONT_HW`), contorno
      lejano del cachete en los dos 3/4 (`SIL_34`), piel vista de perfil (`SIDE_PTS`: cejas, rabillo, cachetes,
      comisura), oreja (de perfil entre 0 y 48 px detrás del eje, filas 300-385; de frente asoma hasta ±170).
      Hallazgo: vista desde arriba la cara de la ficha es **en punta** (la ceja va de −130 en x=80 a −85 en
      x=122; lo más ancho de los cachetes está ~70 px *delante* de la oreja); la vieja era chata y cuadrada.
      Cada corte: adelante, Bézier de (a, yc) a (0, F0) con tangentes k1/k2 (sin aristas; mínimo por fila en
      `K_MIN`: en punta a la altura de los ojos para que de perfil se vea el ojo hasta el rabillo, redondo en
      frente y cachetes), ajustada por fila a esas medidas y suavizada (gaussiana de 20 filas); atrás, media
      elipse hasta `BACK` (nuca y mandíbula). Nariz, labios y mentón: lo que el perfil sobresale del corte, con
      el ancho de `FEAT`. Ojos: globo de radio 52 corrido ~6 px hacia la nariz (el rabillo cae en su borde),
      la piel lo cubre (cáscara R+2,5) y se apoya en él cerca de la abertura; la abertura se corta en la
      dirección del globo pegado a él y de frente más afuera (sin astillas ni "antiparras"). La textura de la
      cara se desluce: la sombra de la ficha según hacia dónde mira la piel (`m["facing"]`) se divide.
      Las vistas de 3/4 de la ficha son menos profundas que el perfil en nariz y labios (imagen generada):
      manda el perfil para el medio. Parpadeo: párpados aparte (`eyelids`), tapitas de esfera escondidas bajo
      la piel que en la forma "parpadeo" bajan girando alrededor del centro del globo, con las pestañas; la piel
      no se estira (`blink_key`). Pelo: rulo del jopo sobre la frente (`ROLL`), casco que se afina en la línea del pelo, nada
      de pelo alrededor de las orejas (`EAR_KEEP`), brillo en la cresta de cada onda (colores de los vértices)
      y textura de hebras finas (`HAIR_LIT`). El cuerpo usa el color de la cara sin luz (`m["skin_base"]`).
      v0.9 (pedido de Ezequiel: "que si miro el perfil de la ficha y el del modelo 3d, que se vean iguales"):
      se compara la cara de cerca (2 px por px) con la ficha en los dos perfiles, ficha | modelo | mezcla
      (`perfil_test.py` cabeza sola, `perfil_full.py` modelo completo, `perfil_vs.py`, `zoom_vs.py` en el
      scratchpad). Cejas medidas de perfil (punta de adentro 158, lo más alto 110, punta de afuera 60 px delante
      del eje): la frente es en punta a esa altura. Ojo: globo de radio 54 hasta 140 px adelante y córnea que
      sale 10 (`BULGE`): de perfil el iris se ve ancho y llega a 150, como en la ficha; blanco parejo hasta los
      costados. Pestañas en 3D: 17 mechoncitos finos por ojo (de frente parecen las de la ficha; de perfil, el
      flequillo oscuro). Oreja con concha honda abierta hacia adelante y más rojiza (`CONCHA`, `ear_tint`).
      Atrás de cada corte, superelipse (`BACK_N`): el costado de la mandíbula no mira hacia abajo. Textura: la
      piel de afuera es el color de la ficha (`SKIN_3D`), sin rubor extra; la pintura se apaga antes del
      contorno y sus colores de piel siguen desenfocados (sin borde de máscara); la abertura del ojo se rellena
      con piel (sin aro claro de perfil); sombra de los vértices más suave y promediada. El pelo pasa más atrás
      de las orejas (se ven enteras de perfil).
      v0.10 (pedido de Ezequiel: "hacelo perfecto", con la grilla comparativa en varios ángulos): además de las
      grillas, tablas fila por fila contra la ficha (scratchpad: `sil_cmp.py` el perfil, borde contra el fondo
      salteando las rayitas rojas de medida, mechones, pestañas y brillos; `front_cmp.py` el contorno de frente;
      `perfil_test.py` imprime la profundidad del frente por x y fila y dónde termina la cabeza por abajo).
      Perfil (`PROFILE_SKIN`): el borde medido en los dos perfiles, promediado; nariz, boca y mentón a ±1,5 px.
      La base de la cara detrás de la nariz y de la boca (`NOSE_BASE`, filas 318-448) entra en el ajuste de los
      cortes (antes reemplazaba el frente del corte entero: comisuras 12 px adelante y un escalón de lado a lado
      debajo de la nariz); en la boca el frente puede ser más en punta (`K_MIN`) y las comisuras (x ±57) quedan
      a 140 px, como de perfil y en el 3/4. Aletas más chicas y atrás (en el 3/4 no asoman detrás de la nariz).
      Mandíbula de frente medida (`FRONT_HW`, ±1 px) y "U" del mentón que se cierra en la fila 490 (`CHIN_ROW`):
      sin la placa plana de abajo, el cuello ya no muestra una "V". Ojo: el globo 15 px más atrás (córnea a 135
      y rabillo a ~85, en los dos perfiles; los 150 de la v0.9 eran del perfil izquierdo medido con el eje del
      cuerpo); los 3/4 de la ficha no coinciden entre sí (dan 118 y 140) y quedan a 5-9 px. De perfil la ficha
      dibuja el ojo ~10 filas más alto que de frente: manda el frente. Textura: alrededor de cada ojo se pinta
      aunque esté cerca del contorno (línea de pestañas y pestañas), pero solo donde la piel mira adelante (la
      colita pintada de frente se estiraba en una raya hasta la oreja: la hacen las pestañas 3D); la abertura se
      rellena al final, con todo armado (sin el blanco del ojo de la ficha en el borde del párpado). Pestañas 3D:
      30, barridas hacia el rabillo de afuera y más largas ahí, anchas en la base (de frente se juntan en la
      franja tupida de la ficha; de perfil se ven de canto). Oreja más inclinada y más afuera (`EAR`: de
      frente asoma hasta ±170, de perfil mide 40 px). Pelo: `face_keepout` borraba todo el pelo debajo de la
      mandíbula hasta el contorno de la cara (donde el rayo de frente no tocaba la cabeza la tomaba "muy atrás"):
      de frente quedaba un hueco de 35-40 px entre la mandíbula o el cuello y el pelo; ahora ahí puede haber pelo,
      y hay una cortina de adentro (2 mechones por lado) pegada atrás de la mandíbula y del cuello; las capas de
      adentro más oscuras y su sombra cuenta el cuello y los hombros (`sdf.occlusion`: afuera de una grilla es
      aire). Cuello: arranca en la fila 404, adentro de la cabeza, y su grilla llega a la 372 (empezaba en la 450
      y entre la nuca y el cráneo quedaba un hueco que de costado dejaba ver el fondo). Cuenca del ojo: con el
      globo más hondo, de perfil se veía una mancha oscura detrás del ojo: la línea gruesa de pestañas de la
      ficha (10-14 px encima de la abertura), pintada de frente, cae sobre el párpado que se curva sobre el globo.
      Ahora el párpado es liso (queda una línea fina junto al borde y el resto toma el color del párpado de al
      lado) y la línea gruesa la hace el tubo 3D (más grueso) con las pestañas. Además, en los ojos lo que de
      frente queda tapado lleva piel lisa (`front_uv` con `m["front_y"]`) y la sombra de los vértices es más
      suave cerca de los ojos (`head_ao(..., eyes=)`).
      Simplificación de la cabeza: en el simplificador de Blender un vértice con peso 0 no se
      simplifica nunca (la cara sola se aplastaba en triángulos gigantes): ahora todos tienen peso y la cara
      menos. Soles de los renders con ángulo de 24° (sombras suaves, como la ficha). Láminas:
      `docs/tiny3d_real_v10.jpg` (cabeza con pelo en los 5 ángulos) y `docs/tiny3d_real_v10_grilla.jpg` (cara:
      ficha | modelo | mezcla con grilla); visor publicado como versión 10 del artefacto.
      v0.11 (Ezequiel sobre la v0.10: "el cuello sigue pensado para afuera ... los ojos o córneas súper salidos,
      las cuencas raras ... la textura y color de piel no alcanza a cubrir todo"). Cuello: de perfil la ficha
      tiene pelo delante del cuello y se tomaba ese borde (frente a 98 px); ahora `NECK` lo pone a 84, redondo
      (±64 de frente). Ojos (medido con un corte vertical por el iris, `cuenca.py` en el scratchpad): la córnea
      quedaba 14 px delante de los párpados y debajo del ojo había un escalón de 15-18 px hasta el cachete; ahora
      el globo llega a 130 y la córnea sale 5 (sigue en 135 de perfil), el párpado mide 3,5 y se apoya en una
      franja de 20 px (12 del lado de la nariz, para no hundir la piel junto al puente; 32 abajo, así el párpado
      de abajo baja de a poco al cachete sin pliegue). Piel: la pintura de la ficha traía su luz y el sombreado
      del contorno (mandíbula 40-50 puntos más oscura, sienes y mentón 10-20) y en 3D la cara era una máscara con
      borde; ahora la textura armada se divide por su color de fondo (desenfocado, solo piel sin rasgos ni rubor)
      y se multiplica por la piel de siempre (`SKIN_3D`, la misma del cuerpo); donde hay poca piel para medir (el
      borde de la cara) va derecho a esa piel (medido con el contorno de la cara: medido con la piel sola, los
      labios y las pestañas contaban como borde y se borraban). Láminas `docs/tiny3d_real_v11.jpg` y
      `docs/tiny3d_real_v11_grilla.jpg`; visor publicado como versión 11 del artefacto.
      v0.12 (Ezequiel sobre la v0.11, marcando el 3/4: "tiene mucha mandíbula todavía, no se alinea bien ... de
      perfil sigue teniendo desviación el cuello, es como si tuviera la nuez"). Mandíbula: comparando con pelo en
      los dos (en la ficha, debajo de la oreja el borde es donde empieza el pelo), en el 3/4 der la piel llegaba
      13-36 px más afuera: de frente el ancho estaba bien, pero detrás de lo más ancho la mandíbula era cuadrada
      (`BACK_N` 2,6-3,4); ahora se angosta hacia el cuello (`BACK_N` 1,5-1,8, ajustado fila por fila contra el
      3/4). Cuello: hacía una "nuez" (84 → 96 → 80 px entre las filas 520 y 620) por un punto a mano en la 565
      (104) y por la ficha del cuerpo, que hasta la fila ~600 mide el pelo que cae delante del cuello; ahora baja
      derecho (84 → 79) y el pecho se toma de la ficha desde la 605. El rubor se apaga de a poco antes del contorno
      (en la ficha está en el borde de la cara de frente; cortado ahí, en el 3/4 se veía el borde de una mancha).
      Resultado: en el 3/4 der, debajo de la oreja, de -8 a +3 px hasta la fila 414 (antes hasta 36 afuera).
      Láminas `docs/tiny3d_real_v12.jpg` y `docs/tiny3d_real_v12_grilla.jpg`; visor: versión 12 del artefacto.
      Ezequiel avisó (06/11) que Giuli dejó "el único modelo 3D de Tiny" en `TINY_APP\RECURSOS WEB`: ahí y en
      todo `TINY_APP` no hay ningún archivo 3D (el .ai es el diseño 2D de la app, el .html un juego 2D de vestir y
      los .png son imágenes de frente de sus looks); quedó en pedirle a Giuli el archivo o el link.
      v0.13 (Ezequiel sobre la v0.12, marcando el 3/4 y el perfil izquierdo: "el cuello cae en línea recta ...
      la piel tiene incrustada en ciertas zonas la textura de Tiny: aplicá el color base y listo, no su textura; el
      blush no lo pongas ... revisá cejas"). Piel: `FACE_PAINT = "base"` (`skin_texture_base`): el color base de
      Tiny parejo y encima solo los rasgos recortados de la ficha con su forma: cejas (de un color parejo, la
      mediana de las de la ficha), la boca (los labios tal cual) y la línea fina de pestañas junto al borde del ojo
      (~4 px); sin rubor, sin luz ni sombreado de la ficha (el modo "ficha" sigue en el código). Cejas: la de la
      izquierda salía cortada (la máscara de la cara terminaba antes de su punta) y las dos como barras rectas;
      recortadas de la ficha salían con pelo pegado (junto a las sienes el pelo es tan marrón como ellas): ahora se
      dibujan con la forma medida columna por columna en la de la izquierda (comienzo romo a ±33, lo más alto a
      ±100, cola en punta a ±133), en el marrón de la ficha. Labios: solo lo bien rojo (sin la sombra rosada de
      alrededor) y el brillo pintado se tapa con el color del labio (el brillo lo pone la luz). Cabeza redonda:
      Ezequiel mandó una captura del visor girada ~50° ("está re deforme"), un ángulo que la ficha no tiene: con
      cortes horizontales (`vistas_giro.py` en el scratchpad) se vio que de los ojos para abajo lo más ancho de cada
      corte saltaba 60 px adelante (los pómulos, por los 3/4 de la ficha) y de ahí a la oreja el costado era una
      pared con un pliegue delante de la oreja; ahora lo más ancho va a lo sumo 32 px adelante (`YC_MIN`) y el
      cachete da la vuelta hasta la oreja (los 3/4 quedan 1-5 px adentro). La "arruga" vertical delante de la
      oreja que seguía viéndose era la sombra del pelo guardada en los vértices de la cara: `head_ao` ya no cuenta el
      pelo y es más suave y pareja (0,18; en la cuenca 0,11), porque con la piel lisa toda diferencia es mancha. Cuello: la nuca a 73 px detrás del eje (en el 3/4 der el borde
      del cuello baja de debajo de la oreja, como en la ficha; con 43 se veía la esquina de la mandíbula) y la unión
      con la cabeza más suave (`head_slab` con k 28): de perfil, el pliegue del borde de la mandíbula hacía una "Y".
      En el 3/4 der el cuello queda a ±2 px de la ficha (antes 11-12 adentro). Láminas `docs/tiny3d_real_v13.jpg`,
      `docs/tiny3d_real_v13_grilla.jpg` y `docs/tiny3d_real_v13_giro50.jpg` (girada 45° y 55°); visor: versión 13.
      v0.14 (Ezequiel: "Después de publicar, mejorá bien el pelo"; captura desde abajo). **Pelo nuevo** (`pelo.py`):
      medido con la silueta entera fila por fila en las 5 vistas (scratchpad `pelo_sil.py` + `pelo_cmp.py`), al
      pelo de la v0.13 le faltaban 30-190 px por lado entre la sien y los hombros (era un casco que recién se abría
      debajo de los hombros). Ahora el volumen sale de la ficha: en cada fila, hasta dónde llega la figura en cada
      vista es la "función soporte" del corte en 8 direcciones; una spline periódica de esa función da una curva
      suave que toca las 8 rectas (`Envelope`, con los ejes y giros de la cabeza en todas las filas: con los del
      cuerpo las vistas se contradicen). Relleno hasta `INSET` px de ese contorno, casco fino sobre el cuero cabelludo
      y encima 16 mechones de afuera cada 14° (más 4 que se ven al costado de la cara) con ondas en S en fase con
      los vecinos (franjas, como la ficha; con fases sueltas quedaba grumoso). Lo que cada vista muestra como piel
      el pelo no lo tapa (`Views`): la máscara de piel sale de la textura (el pelo de la ficha tiene hebras, la piel
      es lisa; el pelo es la masa que toca el borde de arriba), más ojos con cejas, nariz, boca y orejas (tienen
      detalle fino y se confundían con pelo); se usa la de frente (cara, orejas, cuello, hombros, brazos) y la de
      perfil solo en la cabeza: con los 3/4 y los hombros de perfil la talla dejaba fragmentos y paredes. Delante
      de las orejas el pelo no se aleja de la cabeza (`CAP`; si no, visera sobre la frente y estantes al costado de
      la cara) y junto a la línea del pelo se afina hasta la piel; al costado de la cara el relleno va detrás de
      orejas y mandíbula, y abajo detrás del cuello y los hombros (`front_limit`). Hebras: UV por mechón
      (`lock_uvs`, las rayas siguen las ondas; se fueron las vetas de madera). Color medido contra la ficha (tonos
      medios y claros a ±5 niveles; sombras castaño anaranjadas). **Labios desde abajo:** la pintura de frente se
      estiraba en lo que mira abajo (las comisuras salían como colitas): en la boca, lo que mira más de 60° abajo o
      al costado va con piel lisa (`front_uv`), y los labios tienen el borde de costado más definido (`FEAT`).
      **Visor:** botón "La de la app hoy" con la Tiny calco del maquillaje (`tools/tiny3d/visor_app.py` hornea en
      una textura la cuenta de `tiny_calco.gdshader`), y las fotos de la ficha sin estirar.
      Renders en `art_source/tiny3d/real/` (`cara_parpadeo*.png` con los ojos cerrados). Falta: pelo (el jopo como
      una onda enrollada, mechones más definidos y brillos claros como la ficha), boca que habla con la geometría
      (necesita boca por dentro), exportarlo al juego (reemplaza a tiny_busto.glb) y mudar el maquillaje.
- [ ] Carrera 3D (**empezada el 23/11/2026: ver "Carrera", más arriba**): necesita a Tiny de cuerpo entero (el modelo nuevo de `tiny_real.py`, con esqueleto). Hoy la Tiny que eligió Ezequiel y que ya
      tiene esqueleto y corre es Meshy 4 (`art_source/tiny3d/meshy4/tiny_meshy4_corre.glb`; ver "Tiny nueva: Meshy 4"). Ya
      tiene el salto en carrera ("valla") y la ronda de muestra "corre_salta", con las velocidades, la altura del piso y
      el cuadro de empalme medidos (ver "Salto en carrera")
