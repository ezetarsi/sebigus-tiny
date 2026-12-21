# Tablas de posiciones (Google Play Games)

Cómo dejar andando las tablas para competir: una con **todos los jugadores** y otra con **amigos**. Las dos las da
Google Play Games para cada tabla que se crea: la vista "pública" (todos los que comparten su actividad de juego) y
la vista "social" (los amigos del jugador en Play Games). No hay que crear dos tablas distintas.

El juego ya tiene hecha su parte: el trofeo del inicio abre "mis récords" y, ahí, el botón del mundo abre las tablas
de Google. Hoy ese botón no aparece porque las tablas todavía no existen en Play Console.

## Para quién aparecen

Las tablas de Play Games piden entrar con una cuenta de Google, y la política de Familias de Google Play solo deja
ofrecer eso detrás de una pantalla de edad neutral. Por eso:

- La primera vez que se toca el botón del mundo, el juego pregunta la edad (una sola vez; se guarda solo el
  resultado).
- Quien contesta 13 años o más ve las tablas. Quien contesta menos no las ve, y el botón del mundo desaparece.
- Todo el juego y los récords propios andan igual sin esto.

Es decir: **los chicos de menos de 13 años no entran en estas tablas.** Para que también compitan ellos haría falta
una tabla propia del juego (sin cuentas), que hoy no existe.

## Qué hay que hacer en Play Console

Son pasos de la cuenta, así que los hace quien administra Play Console. Los nombres de los menús pueden haber
cambiado: si alguno no coincide, conviene sacar una captura y revisarlo.

1. En la app, abrir **Servicios de juegos de Play** y configurarlos para este juego (crea un proyecto de juego nuevo).
2. Cargar las **credenciales** de Android: el nombre del paquete (`ar.com.sebigus.tiny`) y la huella SHA-1 de cada
   firma con la que se instala el juego. Hace falta una credencial por firma:
   - la **clave de firma de la app** que administra Google Play (la huella está en Play Console, en la sección de
     firma de la app): es la de las versiones que se bajan de Play;
   - la **clave de subida** y la **clave de prueba**, solo si se quiere probar con versiones instaladas por cable.
3. Agregar como **verificadores** las cuentas de Google que van a probar antes de publicar.
4. Crear las **13 tablas** de la lista de abajo.
5. Anotar el **id del proyecto de juego** (un número largo) y el **id de cada tabla** (un texto que empieza con
   `Cgk`). Con esos ids el juego queda conectado.
6. **Publicar** el proyecto de Play Games. Hasta que una tabla no está publicada, su vista de amigos queda vacía.

## Las 13 tablas

En todas: el ícono puede ser `icono_512.png` de esta carpeta. **El orden (mayor o menor es mejor) no se puede cambiar
después de publicar la tabla.**

| Clave en el juego | Nombre | Formato | Orden |
|---|---|---|---|
| `memotest_0` | Memotest · Fácil | Tiempo | Menor es mejor |
| `memotest_1` | Memotest · Medio | Tiempo | Menor es mejor |
| `memotest_2` | Memotest · Difícil | Tiempo | Menor es mejor |
| `memotest_3` | Memotest · Experta | Tiempo | Menor es mejor |
| `puzzle_0` | Rompecabezas · Fácil | Tiempo | Menor es mejor |
| `puzzle_1` | Rompecabezas · Medio | Tiempo | Menor es mejor |
| `puzzle_2` | Rompecabezas · Difícil | Tiempo | Menor es mejor |
| `puzzle_3` | Rompecabezas · Experta | Tiempo | Menor es mejor |
| `carrera_0` | Carrera · Fácil | Numérico, sin decimales | Mayor es mejor |
| `carrera_1` | Carrera · Medio | Numérico, sin decimales | Mayor es mejor |
| `carrera_2` | Carrera · Difícil | Numérico, sin decimales | Mayor es mejor |
| `carrera_3` | Carrera · Experta | Numérico, sin decimales | Mayor es mejor |
| `carrera_libre` | Carrera · Modo libre | Numérico, sin decimales | Mayor es mejor |

Notas:

- Las de **tiempo** reciben milésimas de segundo (el juego ya las manda así).
- **Límites** (opcionales, para descartar puntajes imposibles): en las de tiempo, de 1 segundo a 1 hora; en las de
  la Carrera por nivel, de 0 a 10.000 puntos; en el modo libre, de 0 a 1.000.000.
- La **protección contra trampas** viene activada en las tablas nuevas: se deja así.
- Play Games admite hasta 70 tablas por juego y arma solo las versiones del día, de la semana y de siempre.

## Lo que falta del lado del juego

Con los ids: cargarlos (el del juego en la exportación de Android y los de las tablas en `scripts/ranking.gd`),
compilar y probar en un celular con una cuenta verificadora. Recién ahí se confirma cómo muestra Google las dos
vistas (todos y amigos) en su pantalla de tablas.
