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

def aleatorio ():
    "Abel"
    # 1. Si el estado ya es terminal, devolver respuesta(None, utilidad(estado, "X"), 1, 0)
    # 2. Definir generador = rng if rng is not None else random
    # 3. Obtener las jugadas legales del estado con jugadas_legales(estado)
    # 4. Elegir una jugada con generador.choice(jugadas) (o None si no hay jugadas)
    # 5. Devolver respuesta(jugada_elegida, 0, 1, 0)

    "Para ver si esta bien el codigo prueba con un valor fijo, tipo si llamas a "
    "Random define el valor tipo random.Random(101) por ejemplo, deberia dar el mismo valor"

def explorar_pasos(estado, limite):
    """Genera las visitas DLS en orden, junto con el camino y los conteos por nivel."""
    if limite < 0:
        raise ValueError("El límite de profundidad no puede ser negativo.")

    por_nivel = [0] * (limite + 1)
    siguiente_id = 0

    def dls(e, nivel, padre, jugada, camino):
        nonlocal siguiente_id
        nodo_id = siguiente_id
        siguiente_id += 1
        por_nivel[nivel] += 1
        legales = jugadas_legales(e)
        opciones = legales if nivel < limite else []
        etiqueta = "Inicio" if jugada is None else f"f{jugada[0] + 1} c{jugada[1] + 1}"
        camino_actual = camino + (
            (nodo_id, nivel, etiqueta, len(legales), len(opciones)),
        )
        yield {
            "id": nodo_id,
            "padre": padre,
            "nivel": nivel,
            "jugada": jugada,
            "estado": e,
            "por_nivel": tuple(por_nivel),
            "camino": camino_actual,
        }
        if not opciones:
            return
        for siguiente in opciones:
            yield from dls(aplicar(e, siguiente), nivel + 1, nodo_id, siguiente, camino_actual)

    yield from dls(estado, 0, None, None, ())


def explorar(estado, limite):
    """Cuenta los nodos visitados por nivel mediante búsqueda en profundidad limitada."""
    por_nivel = [0] * (limite + 1)
    for visita in explorar_pasos(estado, limite):
        por_nivel = list(visita["por_nivel"])
    return por_nivel

def minimax(estado, profundidad=2, rng=None, ordenar=False, jugador_max="X"):
    #Carlos
    """Algoritmo Minimax con límite de profundidad y evaluación heurística."""
    nodos = 0

    def buscar(e, prof):
        nonlocal nodos
        nodos += 1
        if es_terminal(e):
            return utilidad(e, jugador_max)
        if prof <= 0:
            return evaluar(e, jugador_max)
        jugadas = ordenar_jugadas(jugadas_legales(e), ordenar)
        valores = [buscar(aplicar(e, j), prof - 1) for j in jugadas]
        return max(valores) if e.turno == jugador_max else min(valores)

    nodos += 1
    if es_terminal(estado):
        return respuesta(None, utilidad(estado, jugador_max), nodos)
    if profundidad <= 0:
        return respuesta(None, evaluar(estado, jugador_max), nodos)

    jugadas = ordenar_jugadas(jugadas_legales(estado), ordenar)
    es_max = estado.turno == jugador_max
    mejor_jugada = None
    mejor_valor = -math.inf if es_max else math.inf

    for j in jugadas:
        v = buscar(aplicar(estado, j), profundidad - 1)
        if (es_max and v > mejor_valor) or (not es_max and v < mejor_valor):
            mejor_valor = v
            mejor_jugada = j

    return respuesta(mejor_jugada, mejor_valor, nodos)

def alfabeta(estado, profundidad = 2, rng = None ,ordenar = False, jugador_max = "X"):
    "Jesus"

    nodos = 1
    podas = 0

    if es_terminal(estado):
        return respuesta(None, utilidad(estado, jugador_max), nodos, podas)

    if profundidad <= 0:
        return respuesta(None, evaluar(estado, jugador_max), nodos, podas)

    def buscar(e, prof, alfa, beta):
        nonlocal nodos, podas
        nodos += 1

        if es_terminal(e):
            return utilidad(e, jugador_max)

        if prof <= 0:
            return evaluar(e, jugador_max)

        es_max = e.turno == jugador_max
        mejor = -math.inf if es_max else math.inf
        jugadas = ordenar_jugadas(jugadas_legales(e), ordenar)

        for i,j in enumerate(jugadas):
            v = buscar(aplicar(e, j), prof - 1, alfa, beta)

            if es_max:
                mejor = max(mejor, v)
                alfa = max(alfa, mejor)
            else:
                mejor = min(mejor, v)
                beta = min(beta, mejor)

            if alfa >= beta:
                if i < len(jugadas) - 1:
                    podas += 1
                    break
        return mejor

    jugadas = ordenar_jugadas(jugadas_legales(estado), ordenar)
    es_max = estado.turno == jugador_max
    mejor_jugada = None
    mejor_valor = -math.inf if es_max else math.inf
    alfa = -math.inf
    beta = math.inf

    for j in jugadas:
        v = buscar(aplicar(estado, j), profundidad - 1, alfa, beta)

        if (es_max and v > mejor_valor) or (not es_max and v < mejor_valor):
            mejor_valor = v
            mejor_jugada = j

        if es_max:
            alfa = max(alfa, mejor_valor)
        else:
            beta = min(beta, mejor_valor)

    return respuesta(mejor_jugada, mejor_valor, nodos, podas)

AGENTES = {
    "minimax": minimax, "alfabeta": alfabeta,
}