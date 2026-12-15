import math
import random
from motor import *

PESOS = {1: 1, 2: 10, 3: 50, "extremos": 5, "doble": 2000, "inmediata": 5000}


def utilidad(estado, jugador_max="X"):
    """Valor de una partida terminada desde perspectiva fija MAX ('X'). Ganar pronto vale más."""
    g = ganador(estado)
    if g is None:
        return 0
    premio = 100000 + len(vacias(estado))
    return premio if g == jugador_max else -premio


def evaluar(estado, jugador_max="X"):
    """Estimación heurística de una partida sin terminar (perspectiva fija MAX = 'X')."""
    rival = otro(jugador_max)
    amenazas = {"X": set(), "O": set()}
    puntos = 0
    for v in VENTANAS:
        marcas = [estado.tablero[f][c] for f, c in v]
        a, b = marcas.count(jugador_max), marcas.count(rival)
        if (a and b) or not (a or b):
            continue
        signo, n = (1, a) if a else (-1, b)
        puntos += signo * PESOS[n]
        if n == 2 and marcas[0] == "." and marcas[3] == ".":
            puntos += signo * PESOS["extremos"]
        if n == 3:
            amenazas[jugador_max if a else rival].add(v[marcas.index(".")])
    for j in (jugador_max, rival):
        signo = 1 if j == jugador_max else -1
        k = len(amenazas[j])
        if k and estado.turno == j:
            puntos += signo * PESOS["inmediata"]
        elif k >= 2:
            puntos += signo * PESOS["doble"]
    return puntos


def ordenar_jugadas(jugadas, ordenar=False):
    """Ordenamiento determinista por cercanía al centro (solo comparación controlada)."""
    if not ordenar:
        return jugadas
    return sorted(jugadas, key=lambda fc: (abs(fc[0] - 2) + abs(fc[1] - 2), fc[0], fc[1]))


def respuesta(jugada=None, valor=None, nodos=0, podas=0):
    return {"jugada": jugada, "valor": valor, "nodos": nodos, "podas": podas}

def aleatorio(estado, profundidad=0, rng=None):
    """Agente aleatorio (Abel).

    Elige una jugada legal al azar sin evaluar el tablero ni usar la profundidad.
    - Si recibe un generador `rng` (p. ej. random.Random(101)), la eleccion es
      reproducible: con la misma semilla sale siempre la misma jugada.
    - Si `rng` es None, usa el modulo `random` normal.
    - `profundidad` se acepta por compatibilidad con los demas agentes, pero
      no se usa.
    """
    # 1. Si la partida ya termino (alguien gano o tablero lleno) no hay jugada:
    #    se devuelve la utilidad real del estado.
    if es_terminal(estado):
        return respuesta(None, utilidad(estado, "X"), 1, 0)

    # 2. Generador: el que nos pasen (pruebas reproducibles) o el random global.
    generador = rng if rng is not None else random

    # 3. Jugadas legales = todas las casillas vacias mientras no haya ganador.
    jugadas = jugadas_legales(estado)

    # 4. Elegir una casilla al azar; si no hay jugadas, devolver None.
    jugada_elegida = generador.choice(jugadas) if jugadas else None

    # 5. Un agente aleatorio no calcula utilidad (valor 0), explora 1 nodo y no poda.
    return respuesta(jugada_elegida, 0, 1, 0)

def explorar ():
    "Angel"
    # 1. Crear una lista por_nivel = [0] * (limite + 1)
    # 2. Crear una función interna dls(e, nivel):
    #    - Sumar 1 a por_nivel[nivel]
    #    - Si nivel < limite y not es_terminal(e):
    #         recorrer cada j en jugadas_legales(e) y llamar dls(aplicar(e, j), nivel + 1)
    # 3. Llamar dls(estado, 0)
    # 4. Retornar por_nivel

    "Para probarlo ejecuta explorar(estado, 2 (por dar el ejemplo)) en un tablero vacio 5 x 5"
    "y debe devolver exactamente [1,25,600] (1 raiz, 25 jugadas de X y 25 * 24 = 600)"
    "respuestas de 0 (el 24 sale de jugadas - 1 osea 25 - 1)"

def minimax():
    "Carlos"
    # 1. Si es_terminal(e) -> retornar utilidad(e, jugador_max)
        # 2. Si prof <= 0 -> retornar evaluar(e, jugador_max)
        # 3. Obtener jugadas = ordenar_jugadas(jugadas_legales(e), ordenar)
        # 4. Calcular valores = [buscar(aplicar(e, j), prof - 1) for j in jugadas]
        # 5. Retornar max(valores) si e.turno == jugador_max else min(valores)

    # 6. En la raíz: verificar si es_terminal(estado) o profundidad <= 0
    # 7. Recorrer las jugadas legales de la raíz, llamar a buscar(aplicar(estado, j), profundidad - 1)
    #    y quedarse con la jugada de mayor valor si turno == "X" (o menor valor si turno == "O")
    # 8. Retornar respuesta(jugada, valor, nodos)
    "Poner tres 'X' seguidas en una fila con turno de 'O' y verificar"
    "que minimax elige la casilla que bloquea la cuarta ficha"

def alfabeta():
    "Jesus"
    # 1. Si es_terminal(e) -> retornar utilidad(e, jugador_max)
        # 2. Si prof <= 0 -> retornar evaluar(e, jugador_max)
        # 3. es_max = (e.turno == jugador_max); mejor = -math.inf si es_max else math.inf
        # 4. Recorrer con enumerate(jugadas):
        #    - v = buscar(aplicar(e, j), prof - 1, alfa, beta)
        #    - Si es_max: actualizar mejor y alfa = max(alfa, v)
        #    - Si no es_max: actualizar mejor y beta = min(beta, v)
        #    - Si alfa >= beta: si i < len(jugadas) - 1 sumar podas += 1, y hacer break
        # 5. Retornar mejor

    # 6. En la raíz: manejar terminal/prof <= 0 y recorrer jugadas pasando alfa y beta actualizados
    # 7. Retornar respuesta(jugada, valor, nodos, podas)
    "Correr minimax(e, 3) (de Abel) y alfabeta(e, 3) (tuyo) sobre el mismo tablero"
    "y comprobar con assert que res_mm['jugada'] == res_ab['jugada']"
    "y res_mm['valor'] == res_ab['valor'], mientras res_ab['nodos'] "
    "< res_mm['nodos']"

AGENTES = {
    "aleatorio": aleatorio,
}