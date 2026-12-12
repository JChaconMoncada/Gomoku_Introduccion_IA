# Mediciones sin interfaz. En la terminal: python experimentos.py
import csv
import io
import math
import random
import statistics
import time

from motor import *
from agentes import AGENTES
from posiciones import CASOS


def texto(jugada):
    return f"f{jugada[0] + 1} c{jugada[1] + 1}" if jugada else "-"


def nombre_prof(p):
    return "completa" if p == math.inf else p


def decidir(agente, estado, profundidad, rng=None):
    if profundidad == math.inf and agente != "aleatorio" and len(vacias(estado)) > 10:
        raise ValueError("Búsqueda completa: solo con 10 casillas vacías o menos")
    inicio = time.perf_counter()
    r = AGENTES[agente](estado, profundidad, rng)
    r["ms"] = (time.perf_counter() - inicio) * 1000
    return r


def comparar(casos, profundidad):
    filas = []
    for nombre, estado, esperado in casos:
        base = None
        for agente in ("minimax", "alfabeta"):
            corridas = [decidir(agente, estado, profundidad) for _ in range(3)]
            r = corridas[0]
            base = base or r["nodos"]
            filas.append({
                "estado": nombre, "tablero": "/".join(estado.tablero), "turno": estado.turno,
                "profundidad": nombre_prof(profundidad), "agente": agente,
                "acciones": len(jugadas_legales(estado)), "jugada": texto(r["jugada"]),
                "valor": r["valor"], "nodos": r["nodos"], "podas": r["podas"],
                "tiempo_ms": round(statistics.median(c["ms"] for c in corridas), 2),
                "reduccion_pct": round(100 * (1 - r["nodos"] / base), 1) if agente == "alfabeta" else "",
                "esperado": esperado,
            })
    return filas


def partidas(agente, profundidad, semilla):
    filas = []
    for i in range(10):
        lado = "X" if i < 5 else "O"
        rng = random.Random(semilla + i)
        e = estado_inicial()
        while not es_terminal(e):
            quien = agente if e.turno == lado else "aleatorio"
            e = aplicar(e, decidir(quien, e, profundidad, rng)["jugada"])
        g = ganador(e)
        filas.append({"agente": agente, "profundidad": nombre_prof(profundidad), "lado": lado,
                      "semilla": semilla + i,
                      "resultado": "empate" if not g else "victoria" if g == lado else "derrota"})
    return filas


def a_csv(filas):
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, filas[0].keys(), lineterminator="\n")
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue()


def guardar(nombre, filas):
    with open(nombre, "w", encoding="utf-8", newline="") as archivo:
        archivo.write(a_csv(filas))
    print("Guardado", nombre)


if __name__ == "__main__":
    casos = [(n, desde_filas(f), esp) for n, f, esp in CASOS]
    guardar("comparacion.csv", comparar(casos, 2) + comparar(casos, 3))
    guardar("partidas.csv", partidas("minimax", 2, 2026) + partidas("alfabeta", 2, 2026))
