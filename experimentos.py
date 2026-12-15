"""Mediciones sin interfaz. Ejecutar python experimentos.py --suite para la suite CSV."""
import argparse
import csv
import io
import math
import random
import statistics
import time

from motor import *
from agentes import AGENTES, explorar, utilidad
from posiciones import CASOS

MAX_VACIAS_COMPLETA = 10
PROFUNDIDADES_COMPARACION = (2, 3)


def texto(jugada):
    return f"f{jugada[0] + 1} c{jugada[1] + 1}" if jugada else "-"


def nombre_prof(p):
    return "completa" if p == math.inf else p


def decidir(agente, estado, profundidad, rng=None):
    if profundidad == math.inf and agente != "aleatorio" and len(vacias(estado)) > MAX_VACIAS_COMPLETA:
        raise ValueError(
            f"Búsqueda completa: solo con {MAX_VACIAS_COMPLETA} casillas vacías o menos"
        )
    inicio = time.perf_counter()
    r = AGENTES[agente](estado, profundidad, rng)
    r["ms"] = (time.perf_counter() - inicio) * 1000
    return r


def comparar(casos, profundidad):
    filas = []
    for nombre, filas_estado, esperado, condicion_caso in casos:
        estado = desde_filas(filas_estado)
        resultados = {}
        tiempos = {}
        for agente in ("minimax", "alfabeta"):
            corridas = [decidir(agente, estado, profundidad) for _ in range(3)]
            resultados[agente] = corridas[0]
            tiempos[agente] = round(statistics.median(c["ms"] for c in corridas), 2)

        minimax_resultado = resultados["minimax"]
        alfabeta_resultado = resultados["alfabeta"]
        coinciden = (
            minimax_resultado["jugada"] == alfabeta_resultado["jugada"]
            and minimax_resultado["valor"] == alfabeta_resultado["valor"]
        )
        dls_por_nivel = explorar(estado, profundidad)
        dls_nodos = sum(dls_por_nivel)
        dls_coincide = dls_nodos == minimax_resultado["nodos"]

        for agente, r in resultados.items():
            condicion = cumple_condicion(estado, r, condicion_caso)
            filas.append({
                "estado": nombre, "tablero": "/".join(estado.tablero), "turno": estado.turno,
                "profundidad": nombre_prof(profundidad), "agente": agente,
                "acciones": len(jugadas_legales(estado)), "jugada": texto(r["jugada"]),
                "valor": r["valor"], "nodos": r["nodos"], "podas": r["podas"],
                "tiempo_ms_mediana_3": tiempos[agente],
                "reduccion_pct": round(
                    100 * (1 - alfabeta_resultado["nodos"] / minimax_resultado["nodos"]), 1
                ) if agente == "alfabeta" else "",
                "esperado": esperado,
                "condicion_cumple": "SI" if condicion else "NO",
                "mm_ab_coinciden": "SI" if coinciden else "NO",
                "dls_nodos_total": dls_nodos,
                "dls_misma_cuenta_minimax": "SI" if dls_coincide else "NO",
                **{
                    f"dls_nivel_{nivel}": (
                        dls_por_nivel[nivel] if nivel < len(dls_por_nivel) else 0
                    )
                    for nivel in range(max(PROFUNDIDADES_COMPARACION) + 1)
                },
            })
    return filas


def generar_suite(casos=CASOS, profundidades=PROFUNDIDADES_COMPARACION):
    """Compara ambos métodos en todos los casos y profundidades solicitados."""
    return [
        fila
        for profundidad in profundidades
        for fila in comparar(casos, profundidad)
    ]


def fallos_suite(filas):
    """Devuelve discrepancias; las condiciones de los casos se exigen a profundidad 3."""
    return [
        fila for fila in filas
        if fila["mm_ab_coinciden"] != "SI"
        or fila["dls_misma_cuenta_minimax"] != "SI"
        or (
            fila["profundidad"] == 3
            and fila["condicion_cumple"] != "SI"
        )
    ]


def cumple_condicion(estado, resultado, condicion):
    tipo = condicion["tipo"]
    jugada = resultado["jugada"]
    legales = jugadas_legales(estado)

    if tipo == "legal":
        return (
            not es_terminal(estado)
            and estado.turno == condicion["turno"]
            and ("acciones" not in condicion or len(legales) == condicion["acciones"])
            and jugada in legales
        )

    if tipo == "jugada_ganadora":
        if jugada != condicion["jugada"] or jugada not in legales:
            return False
        return ganador(aplicar(estado, jugada)) == condicion["ganador"]

    if tipo == "jugada_exacta":
        return jugada == condicion["jugada"] and jugada in legales

    if tipo == "victoria_forzada":
        if jugada not in legales or resultado["valor"] <= 0:
            return False
        siguiente = aplicar(estado, jugada)
        return any(
            ganador(aplicar(siguiente, respuesta)) == condicion["ganador"]
            for respuesta in jugadas_legales(siguiente)
        )

    if tipo == "terminal":
        return (
            es_terminal(estado)
            and ganador(estado) == condicion["ganador"]
            and jugada is None
            and resultado["valor"] == utilidad(estado)
        )

    raise ValueError(f"Condición de caso desconocida: {tipo}")


def validar_casos(casos, agentes, profundidad):
    filas = []
    for agente in agentes:
        for nombre, filas_estado, esperado, condicion in casos:
            estado = desde_filas(filas_estado)
            resultado = decidir(agente, estado, profundidad)
            cumple = cumple_condicion(estado, resultado, condicion)
            filas.append({
                "agente": agente,
                "caso": nombre,
                "profundidad": profundidad,
                "esperado": esperado,
                "cumple": "SI" if cumple else "NO",
                "jugada": texto(resultado["jugada"]),
                "valor": resultado["valor"],
                "nodos": resultado["nodos"],
                "podas": resultado["podas"],
                "tiempo_ms": round(resultado["ms"], 2),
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


def pedir_profundidad():
    texto = input("Profundidad de búsqueda [3]: ").strip()
    if not texto:
        return 3
    try:
        profundidad = int(texto)
    except ValueError:
        print("La profundidad debe ser un número entero.")
        return None
    if profundidad < 1:
        print("La profundidad debe ser al menos 1.")
        return None
    return profundidad


def menu():
    while True:
        print("\n=== Experimentos Gomoku ===")
        print("1. Validar un método contra los casos")
        print("2. Comparar Minimax y Alpha-Beta")
        print("0. Salir")
        opcion = input("Selecciona una opción: ").strip()

        if opcion == "0":
            return

        if opcion == "1":
            print("1. Minimax")
            print("2. Alpha-Beta")
            print("3. Ambos")
            seleccion = input("Método(s): ").strip()
            agentes = {
                "1": ["minimax"],
                "2": ["alfabeta"],
                "3": ["minimax", "alfabeta"],
            }.get(seleccion)
            if agentes is None:
                print("Selección de método no válida.")
                continue

            profundidad = pedir_profundidad()
            if profundidad is None:
                continue
            filas = validar_casos(CASOS, agentes, profundidad)
            guardar("validacion_casos.csv", filas)
            aprobados = sum(fila["cumple"] == "SI" for fila in filas)
            print(f"Casos aprobados: {aprobados}/{len(filas)}")
            continue

        if opcion == "2":
            filas = generar_suite()
            guardar("comparacion.csv", filas)
            print(f"Filas generadas: {len(filas)}; incidencias: {len(fallos_suite(filas))}")
            continue

        print("Opción no válida.")


def main():
    parser = argparse.ArgumentParser(description="Pruebas y mediciones de Gomoku.")
    parser.add_argument(
        "--suite",
        action="store_true",
        help="ejecuta todos los casos a profundidad 2 y 3 y guarda un CSV",
    )
    argumentos = parser.parse_args()
    if not argumentos.suite:
        menu()
        return

    filas = generar_suite()
    guardar("resultados_comparacion.csv", filas)
    fallos = fallos_suite(filas)
    print(
        f"Suite completada: {len(CASOS)} casos × {len(PROFUNDIDADES_COMPARACION)} "
        f"profundidades × 2 métodos = {len(filas)} filas."
    )
    print(f"Validaciones aprobadas: {len(filas) - len(fallos)}/{len(filas)} filas.")
    if fallos:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
