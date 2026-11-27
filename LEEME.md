# Python Chess Engine

Un motor de ajedrez escrito desde cero en Python puro, junto con **Heracles**, un bot de búsqueda construido sobre él y una pequeña interfaz gráfica en Tkinter para jugar contra él.

El objetivo de este proyecto es que todo esté hecho a mano: representación del tablero, generación de movimientos legales, hash de posiciones, funciones de evaluación, ordenación de movimientos y una búsqueda alfa-beta con profundización iterativa. No tiene dependencias externas: solo la librería estándar de Python. Solo se ha permitido usar las siguientes tres excepciones: math, time y Tkinter para la interfaz.

> El código fuente y sus comentarios están escritos en español. Hay una versión en inglés de este documento en [`README.md`](README.md).

## Características

- **Reglas completas del ajedrez**: enroque, captura al paso, promoción (las cuatro piezas), jaque, jaque mate, rey ahogado, triple repetición y regla de los 50 movimientos.
- **Generación de movimientos legales** basada en la detección de clavadas y jaques, con tablas de ataque precalculadas para cada casilla.
- **Hacer y deshacer movimientos de forma incremental**: la puntuación de material, el hash de la posición, el estado de jaque y los derechos de enroque y captura al paso se actualizan al mover y se restauran al deshacer.
- **Hash de posiciones por producto de primos**: cada posición tiene una clave entera única construida con potencias de números primos (teorema fundamental de la aritmética), que se actualiza de forma incremental.
- **Tres funciones de evaluación**: solo material, una heurística (movilidad, clavadas, avance de peones, seguridad del rey) y una evaluación con tablas de valor por casilla que se mezclan entre apertura y final (la que usa el bot para jugar).
- **Búsqueda (Heracles)**:
  - Poda alfa-beta con tabla de transposiciones (entradas exactas, cota inferior y cota superior)
  - Búsqueda de reposo (capturas y promociones, y todos los movimientos si hay jaque)
  - Profundización iterativa con límite de tiempo y búsqueda opcional de varias variantes
  - Movimientos asesinos y heurística de historia
  - Reutilización de la variante principal entre iteraciones
  - Puntuación de mate según la distancia (`1000 - ply`)
  - Respuesta inmediata cuando solo hay un movimiento legal
- **Interfaz gráfica** (Tkinter): se mueve con clics, se resaltan los movimientos legales, y hay ventanas para la promoción y para el final de la partida.

## Requisitos

- Python 3.8 o superior
- Tkinter (viene con la mayoría de instaladores de Python; en Debian/Ubuntu se instala con `sudo apt install python3-tk`)

No hace falta ejecutar `pip install`.

## Uso

Ejecuta el juego desde la carpeta del proyecto:

```bash
python hVSb.py
```

- Juegas con **blancas**; Heracles juega con **negras**.
- Haz clic en una de tus piezas para seleccionarla (amarillo); sus destinos legales se resaltan (naranja). Haz clic en un destino para mover.
- Cuando un peón llega a la última fila, una ventana pregunta a qué pieza quieres promocionar.
- El bot piensa hasta **30 segundos** por movimiento. La consola muestra la profundidad de búsqueda, la evaluación y la variante principal que ha encontrado.
- Una ventana anuncia el jaque mate, el rey ahogado, las tablas por repetición o las tablas por la regla de los 50 movimientos.

Los movimientos son listas con la forma `[pieza, origen, destino, promoción]` y las casillas son índices `0..63` (ver [Representación del tablero](#representación-del-tablero)).

## Estructura del proyecto

| Archivo | Función |
|---|---|
| `hVSb.py` | **Punto de entrada.** Interfaz Tkinter para humano contra bot, bucle de la partida y detección del final. |
| `heraclesbot.py` | El bot: búsqueda alfa-beta, búsqueda de reposo, tabla de transposiciones, heurísticas de asesinos e historia y profundización iterativa. |
| `reglas.py` | La clase `Posicion`: generación de movimientos legales, detección de jaques y clavadas, `mover` / `deshacerMovimiento` y clave de la posición. |
| `orderings.py` | Heurísticas de ordenación de movimientos (versiones V1 a V6; la V6 es la que usa la búsqueda). |
| `evaluaciones.py` | Funciones de evaluación: material estático, `evaluacionV2` (heurística) y `evaluacionV3` (tablas por casilla con mezcla apertura/final). |
| `tablasEvaluacion.py` | Tablas de valor por casilla para apertura y final; las negras son el reflejo de las blancas. |
| `tablasAtaque.py` | Tablas de ataque precalculadas (rayos en 8 direcciones, caballo, rey y peones) para cada una de las 64 casillas. |
| `tablasPrimos.py` | Los 64 primeros números primos y sus potencias precalculadas, usados para el hash de posiciones. |
| `tablero.py` | Posición inicial y valores iniciales del hash. |
| `piezas.py` | Códigos de las piezas y valores de material. |

## Cómo funciona

### Representación del tablero

El tablero es una lista plana de 64 enteros. Índice de casilla = `columna + 8 * fila`, así que `0` es a1, `7` es h1, `56` es a8 y `63` es h8.

Cada pieza es un número de dos cifras: la **cifra de las decenas es el color** (`1` blanco, `2` negro) y la **cifra de las unidades es el tipo de pieza**.

| Tipo | Rey | Reina | Alfil | Caballo | Torre | Peón |
|---|---|---|---|---|---|---|
| Cifra | 1 | 2 | 3 | 4 | 5 | 6 |
| Valor de material | 0 | 9 | 3 | 3 | 5 | 1 |

Así, `16` es un peón blanco, `24` es un caballo negro y `0` es una casilla vacía. El color se obtiene con `pieza // 10` y el tipo con `pieza % 10`.

### Estado de la posición

Una `Posicion` guarda el tablero, el turno, los derechos de enroque (una tupla de 5 indicadores por bando), los indicadores de captura al paso, el estado de jaque, el último movimiento y la última captura, el contador de 50 movimientos, una pila de entradas de historial para deshacer movimientos, la puntuación de material incremental y el hash de la posición.

La clave de posición que se usa para detectar repeticiones y para la tabla de transposiciones combina el hash, el turno, los derechos de enroque, los indicadores de captura al paso (y el último movimiento cuando es posible una captura al paso).

### Hash de posiciones

Para cada color, la clave es el producto, sobre las piezas de ese color, de `primo[casilla] ** tipoDePieza`. Al mover una pieza se divide entre su término anterior y se multiplica por el nuevo. Como la factorización en primos es única, dos colocaciones distintas de las piezas nunca comparten clave.

### Evaluación

- `evaluarEstatica`: solo material.
- `evaluacionV2`: material más movilidad de las piezas (suavizada con una sigmoide), avance de peones, bonificaciones por peones y refugio del rey, y una penalización por las piezas clavadas alrededor de los reyes.
- `evaluacionV3` (**la que usa el bot**): material más tablas de valor por casilla. Los peones y los reyes tienen tablas distintas para apertura y final, y ambas se mezclan según cuántas piezas que no sean peones (reyes incluidos) quedan en el tablero: `(n * apertura + (16 - n) * final) / 16000 + material`.

Las puntuaciones positivas favorecen a las blancas y las negativas a las negras. El jaque mate se puntúa como `±(1000 - ply)`.

### Búsqueda

`heraclesbot.profiterativak` realiza la profundización iterativa. Busca profundidades que crecen en pasos de `k1` hasta el máximo pedido y, opcionalmente, encuentra `k2` variantes principales distintas excluyendo los mejores movimientos anteriores. Si se agota el tiempo en mitad de una iteración, esa iteración parcial se descarta y se usa la última completada.

Dentro de cada iteración, `alphaBeta`:

1. Detecta tablas por repetición y por la regla de los 50 movimientos, y el mate o el rey ahogado.
2. Consulta la tabla de transposiciones y, según el caso, devuelve el valor, estrecha la ventana o reutiliza el mejor movimiento guardado.
3. En profundidad 0 llama a `relajar`, una búsqueda de reposo que solo explora capturas y promociones (todos los movimientos si hay jaque) hasta 8 jugadas adicionales.
4. Ordena los movimientos con `orderings.ordenarV6` y luego coloca al principio el movimiento de la tabla de transposiciones y los de la variante principal.
5. Registra los movimientos asesinos y las puntuaciones de historia en los cortes beta.

La ordenación `ordenarV6` prioriza: jaque descubierto, promoción, capturas (primero la víctima de mayor valor), movimientos asesinos, jaques, puntuación de historia y, por último, la centralidad de la casilla de destino.

### Profundidad de búsqueda durante la partida

`hVSb.py` elige la profundidad máxima como `floor(10 - log2(n))`, donde `n` es el número de piezas con al menos un movimiento legal, sumado sobre las dos últimas posiciones. A medida que desaparecen piezas y la posición se simplifica, el bot busca más profundo. Después llama a:

```python
heraclesbot.profiterativak(30, evaluaciones.evaluacionV3, posicion, profund, 2, 2, 0, True)
```

es decir, 30 segundos por movimiento, paso de profundidad 2 y 2 variantes.

## Configuración

Estos valores se cambian directamente en el código:

| Qué | Dónde |
|---|---|
| Tiempo por movimiento (segundos), paso de profundidad y número de variantes | la llamada a `profiterativak(...)` en `hVSb.py` |
| Fórmula de la profundidad | `profund = math.floor(10 - math.log2(numpiezas))` en `hVSb.py` |
| Función de evaluación usada | segundo argumento de esa misma llamada |
| Profundidad de la búsqueda de reposo | el `8` que se pasa a `relajar` en `alphaBeta` (`heraclesbot.py`) |
| Valores por casilla | `tablasEvaluacion.py` |
| Tamaño del tablero / título de la ventana | `tamTablero` y `ventana.title(...)` en `hVSb.py` |

`heraclesbot.py` también incluye al final bucles de prueba comentados (alfa-beta a profundidad fija y profundización iterativa) que imprimen los nodos buscados y la tasa de aciertos de la tabla de transposiciones. Descoméntalos para medir el rendimiento.

## Verificación

La generación de movimientos reproduce los recuentos estándar de nodos de perft desde la posición inicial en las profundidades 1, 2 y 3 (20, 400 y 8.902).

## Limitaciones conocidas

- El humano siempre juega con blancas y el bot siempre con negras; no se puede elegir color ni hay modo bot contra bot o humano contra humano.
- No se pueden cargar posiciones FEN, no hay soporte del protocolo UCI ni lista de movimientos o exportación a PGN.
- No se detectan las tablas por material insuficiente.
- Está en Python puro, así que la velocidad de búsqueda es muy inferior a la de los motores compilados.
- `orderings.py` conserva versiones antiguas de la ordenación (V1 a V5) y `heraclesbot.py` conserva `profiterativa1`; no se usan en la partida actual.

## Online

Este bot está subido a la plataforma Lichess, allí se llama "Heraclesbot" y se puede jugar contra él en blitz y rápidas cuando está online

## Licencia

Publicado bajo la [licencia MIT](LICENSE).
