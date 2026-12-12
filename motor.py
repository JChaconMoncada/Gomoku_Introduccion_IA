# Reglas del juego. Los estados son inmutables (tuplas y textos).
from typing import NamedTuple

N = 5


class Estado(NamedTuple):
    tablero: tuple  # 5 textos de 5 caracteres: "X", "O" o "."
    turno: str


# Las 28 ventanas de 4 casillas en línea
VENTANAS = [
    [(f + df * i, c + dc * i) for i in range(4)]
    for f in range(N) for c in range(N)
    for df, dc in ((0, 1), (1, 0), (1, 1), (1, -1))
    if f + 3 * df < N and 0 <= c + 3 * dc < N
]


def otro(jugador):
    return "O" if jugador == "X" else "X"


def estado_inicial():
    return Estado((".....",) * N, "X")


def desde_filas(filas):
    if len(filas) != N or any(len(f) != N or set(f) - set("XO.") for f in filas):
        raise ValueError("Se esperan 5 filas de 5 caracteres (X, O o .)")
    d = sum(f.count("X") for f in filas) - sum(f.count("O") for f in filas)
    if d not in (0, 1):
        raise ValueError("Cantidad de fichas inalcanzable")
    return Estado(tuple(filas), "O" if d else "X")


def ganador(e):
    for v in VENTANAS:
        a, b, c, d = [e.tablero[f][col] for f, col in v]
        if a != "." and a == b == c == d:
            return a
    return None


def vacias(e):
    return [(f, c) for f in range(N) for c in range(N) if e.tablero[f][c] == "."]


def jugadas_legales(e):
    return [] if ganador(e) else vacias(e)  # orden fijo: desempate determinista


def es_terminal(e):
    return not jugadas_legales(e)


def aplicar(e, jugada):
    f, c = jugada
    if e.tablero[f][c] != "." or ganador(e):
        raise ValueError("Jugada ilegal")
    filas = list(e.tablero)
    filas[f] = filas[f][:c] + e.turno + filas[f][c + 1:]
    return Estado(tuple(filas), otro(e.turno))
