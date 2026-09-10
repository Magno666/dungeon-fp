# DISENO.md — Proyecto: dungeon crawler en primera persona (fork de Sprouted Pixel Dungeon)

## Contexto

Fork de Sprouted Pixel Dungeon (Java, **sin libGDX**) convertido a
**dungeon crawler en primera persona por turnos y en cuadrícula**, tipo
Legend of Grimrock / Eye of the Beholder, con destino principal
**Android / Google Play**.

**El motor es Noosa, el de Watabou, sobre `android.opengl.GLES20` crudo.**
Verificado compilando: 67 archivos bajo `com.watabou` (noosa, glwrap,
gltextures, input, utils, glscripts), cero referencias a libGDX o
badlogic. No asumir lo contrario.

Las mecánicas de Sprouted se conservan íntegras: turnos, cuadrícula,
identificación de pociones, maldiciones, jefes (Goo, Tengu, DM-300, Rey
Enano, Yog-Dzewa). Lo único que cambia es la capa de presentación:
de vista superior 2D a primera persona 3D.

## Restricción de licencia — no negociable

El código base es **GPL-3.0-or-later**. La prueba decisiva es que la
rama `v0.1.1` de dachhack — la que **sí trae el código** — incluye su
propio `LICENSE.txt` con el texto de la GPL **versión 3**, byte a byte
idéntico al del build (md5 `8aab2037d6ccded90e5a3a3849bc60dc`). Eso es
la concesión del proyecto entero, archivo por archivo o no.

Las cabeceras lo confirman y son consistentes: de 952 `.java`, **914**
dicen "either version 3 of the License, or (at your option) any later
version" y **cero** mencionan la versión 2. Los **38 restantes no llevan
cabecera ninguna** (`QuickSlot.java`, `WelcomeScene.java`, varios
sprites, los anillos). Por eso el `LICENSE.txt` del repo es el argumento
y no las cabeceras: si sólo contaran las cabeceras, esos 38 quedarían
sin concesión declarada. Todo el proyecto
queda GPLv3 y su código será público. No incorporar dependencias con licencias incompatibles
(nada propietario, nada CC-BY-NC en assets de código). Los assets de
arte que yo cree son míos y van con licencia aparte, indicada en el repo.

Antes de distribuir: cambiar `appName`, ícono y pantalla de título para
no confundirse con Sprouted. **La clase principal todavía se llama
`ShatteredPixelDungeon.java`**, así que el renombrado también le toca.

Créditos obligatorios: **Watabou** (Pixel Dungeon y el motor Noosa),
**Evan Debenham** (Shattered) y **dachhack** (Sprouted, el upstream
directo). Omitir a dachhack no es descortesía sino incumplimiento: la GPL
exige preservar sus avisos de copyright.

## Regla de arquitectura principal

**La capa de lógica no se toca.** Los paquetes de `actors`, `items`,
`levels`, `mechanics` y `scenes` de lógica son la fuente de verdad y se
usan tal cual. El trabajo está en reemplazar la capa de render.

Si una tarea parece requerir modificar la lógica del juego, **para y
pregúntame**. Casi siempre significa que entendí mal el problema, no
que la lógica esté mal.

## Fases

### Fase 0 — Spike de sensación (Godot 4, desechable)  ✅ CERRADO
Proyecto aparte, código de tirar. No entra al repo del fork.
Objetivo: contestar una sola pregunta — ¿se siente bien moverse por
casillas en primera persona en un teléfono?

Contenido mínimo:
- Una sala. Cuatro paredes de color plano. Sin texturas, sin arte.
- Movimiento por casillas con interpolación (ver "Feel" abajo).
- Cámara libre 360° independiente del movimiento.
- Un enemigo que se teletransporta por la sala (prueba de Tengu).
- Export a APK para probar en teléfono real.

Voy a iterar los números yo, a mano, con el teléfono. Tu trabajo es
dejarme esos números expuestos y fáciles de cambiar.

Cumplido: el spike se aprobó y las Fases 1 y 2 ya están hechas. La
compuerta "no avanzar hasta que yo diga" queda como registro histórico,
no como bloqueo.

### Fase 1 — Compilar el fork  ✅ HECHO
Clonar Sprouted y hacerlo compilar. **"Sin modificar" resultó imposible**,
y conviene saber por qué antes de repetirlo:

**El build salió de combinar dos repos, y esto es lo que hay que saber
para reproducirlo:**

- **Código de juego**: `dachhack/SproutedPixelDungeon`, rama **`v0.1.1`**
  (su `master` solo tiene README y LICENSE). 872 archivos. Es el vainilla
  y es el que manda.
- **Motor y andamio Gradle**: `esunsatyr/SproutedPixelDungeon-Gradle`,
  rama `master`. Ese sí trae los 67 archivos de `com.watabou` y un
  proyecto Gradle armado. **Su código de juego NO sirve** — le agregó
  ~40 hechizos que no compilan, por eso se sustituye por el de dachhack.
- `jcenter()` murió en 2021; `_` es palabra reservada desde Java 9 y los
  layouts del Sokoban la usan como variable; `android.util.FloatMath`
  desapareció en el API 23.

Receta paso a paso en `/root/proyectos/sprouted-build/tools/README.md`.

**VEREDICTO DEL MOTOR — ya verificado, no hay que volver a preguntarlo.**
Sprouted forkeó Shattered ~0.2.4, muy anterior a la migración a libGDX.
Usa el motor viejo de Watabou. La comprobación que sirve no es buscar
gradle (no existe) sino los imports:

    grep -r "com.badlogic.gdx" src/     # cero resultados
    grep -r "com.watabou.noosa" src/    # todo el juego

### Fase 2 — Capa de render 3D sobre Noosa  ✅ HECHO
Quedarse en Java sigue siendo lo correcto —reusa el 100% de la lógica sin
traducir una línea— pero **no porque libGDX traiga API 3D, que no está**.
Reemplazar la escena de mazmorra por render en primera persona, leyendo
el mismo `Dungeon.level.map` que ya usa el juego.

Había dos caminos y **se tomó el primero**: escribir el 3D sobre
Noosa/GLES20 en vez de reemplazar Noosa por libGDX. La razón decisiva la
dio el código: `PixelScene.uiCamera` es una cámara aparte de `Camera.main`,
así que cambiar solo lo que dibuja `Camera.main` **deja intacto todo el
inventario, la toolbar y las ventanas**. Meter libGDX habría significado
reescribir esa UI entera.

Y resultó que Noosa ya tenía la tubería: su shader es
`gl_Position = uCamera * uModel * aXYZW`, con posición vec4. Solo faltaba
una cámara en perspectiva, vértices con Z, y un búfer de profundidad —
que Noosa no pedía (`setEGLConfigChooser(false)`).

### Fase 3 — Arte
Sólo **paredes, pisos y puertas**. Esta fase es mía, no tuya.

**Los monstruos se quedan como están, y no son negociables.** Decidido
jugando la v24: mantenerlos conserva la esencia de Pixel Dungeon. Aquí
decía antes que los sprites originales eran vista superior y "no
servían", y eso era falso para las criaturas: verificado píxel a píxel
sobre `rat.png`, la rata está dibujada sentada, de tres cuartos, con los
ojos al frente y la cola apoyada en la base del cuadro. Watabou dibujó a
los actores como retratos verticales aunque el mapa fuera cenital — la
convención de siempre en el pixel art de mazmorras. Nunca hubo nada que
rehacer ahí.

Lo que sí era cenital es el suelo y las paredes, y eso ya lo reemplazó
la geometría de la Fase 2. Los tiles actuales se ven decentes en 3D, así
que rehacerlos es mejora, no requisito.

No proponer redibujar enemigos ni tratar los billboards actuales como
provisionales. El tamaño sale de la altura del frame del propio sprite
(**`Feel.mobHeight`**, **`Feel.mobReferencePx`** — no los campos de
`Billboards`, que `Feel.apply()` pisa en cada nivel), así que cualquier
arte nuevo debe conservar las dimensiones en píxeles que ya tienen.

### Fase 4 — Producto

Lo que separa esto de una demo. Todo es capa de presentación.

**Se ve bien en cualquier teléfono.** Las pantallas van de 16:9 a 21:9 y
la densidad de 1x a 4x. Nada que se mida en píxeles crudos sobrevive a
eso: el stick, el minimapa y los márgenes se calculan como fracción de
la pantalla o en DP (`Game.density`), nunca en px fijos. Un stick que en
un teléfono se alcanza con el pulgar y en otro queda a media pantalla es
un bug, no un detalle.

**Español de México.** El juego se traduce entero al español mexicano,
neutro para LATAM. Ya existe la tubería (`Lang.java`, que intercepta
`Utils.format` y `BitmapText.text` sin tocar las 242 clases donde están
escritas las cadenas); lo que falta es llenar el diccionario. Quien siga
traduces: nada de calcos del inglés, nada de español de España — es
"agarrar" y no "coger", "tú" y no "vos", "computadora" y no "ordenador".
Los nombres propios del bestiario se quedan como los conoce la gente.

**La cámara tiene que sentirse.** Ver un muro de cerca y no entender
dónde estás es un fallo de producto. La geometría puede ser correcta y
aun así leerse mal.

## Feel del movimiento — parámetros a exponer

Estos van en un solo archivo de configuración, con nombres claros, para
que yo los ajuste sin buscar por todo el código.

Ese archivo existe y es **`Feel.java`** (49 parámetros). `Feel.apply()`
corre en cada nivel y sobrescribe los campos de las demás clases, así
que **Feel manda**: editar el valor en otro sitio no sirve de nada.

Los nombres pedidos aquí y los que quedaron, con el motivo del cambio:

- `stepDurationMs` → **`Feel.stepSeconds`** (0.18, o sea los 180 ms
  pedidos, en segundos porque `Game.elapsed` viene en segundos).
- `stepEasing` → **no existe**. El desplazamiento usa suavizado
  exponencial fijo, que da ease-out y es independiente de los FPS. Si
  hace falta elegir curva, hay que añadirlo.
- `turnDurationMs` → **`Feel.turnSpeed`** (540 grados/s). Cambió de
  duración a velocidad angular porque mirar acabó siendo libre y
  continuo, no un giro de 90° por turno.
- `headBobAmplitude` → **`Feel.headBobAmplitude`** (0.040).
- `lookSensitivity` → **`Feel.lookSensitivity`** (35.5 grados/100 px).

Reglas duras del control:
- Mirar **nunca** consume turno ni tiene límite de ángulo.
- Moverse y girar sí consumen turno.
- Stick virtual izquierdo = movimiento por casillas.
- Área libre derecha = mirar, estilo COD Mobile / PUBG.

## Cómo quiero que trabajes

**El objetivo es un producto terminado, no una demo.** Esto se va a
publicar en Google Play y lo va a jugar gente que no me conoce. Si algo
se ve mal, se siente mal o está a medias, cuenta como trabajo pendiente
aunque nadie lo haya pedido.

- **Barra libre.** Ya no hace falta pedirme el visto bueno antes de
  escribir código. Decide, hazlo, pruébalo y cuéntame qué cambió.
- **Compilar no es probar.** Un cambio no está terminado hasta que
  corriste el juego y lo viste con tus ojos. Tienes emulador y `adb`
  en la laptop: instala, juega, saca captura y compara contra la
  anterior.
- Español para explicaciones, inglés para el código y los commits.
- Nada de dependencias nuevas sin preguntar. Eso sigue en pie.
- **La capa de lógica se sigue sin tocar.** Sigue siendo la regla dura.
  Si un arreglo parece exigirlo, para y pregúntame: casi siempre
  significa que hay una forma de hacerlo desde la capa de presentación.

## Play Store — pendientes administrativos

No son código, pero bloquean el lanzamiento:
- Cuenta de Google Play Developer con verificación de identidad
- Política de privacidad publicada en una URL
- Cuestionario de clasificación de contenido
- Firma de la app (upload key + Play App Signing)
