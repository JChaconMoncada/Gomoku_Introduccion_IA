import asyncio
import math
import random
from html import escape

from pyscript import document, window, when

from agentes import AGENTES
from experimentos import MAX_VACIAS_COMPLETA, decidir, texto
from motor import aplicar, estado_inicial, es_terminal, ganador, jugadas_legales, vacias

estado = estado_inicial()
rng = random.Random(2026)
historial = []


def el(id):
    return document.getElementById(id)


def profundidad():
    valor = el("profundidad-duelo").value
    return math.inf if valor == "completa" else int(valor)


def nombre_agente(agente):
    return {
        "minimax": "Minimax",
        "alfabeta": "Alpha-Beta",
        "aleatorio": "Aleatorio",
    }.get(agente, agente)


def actualizar_completa():
    modelos = (el("modelo-x").value, el("modelo-o").value)
    requiere_busqueda = any(modelo != "aleatorio" for modelo in modelos)
    disponible = (
        not requiere_busqueda or len(vacias(estado)) <= MAX_VACIAS_COMPLETA
    )
    completa = el("profundidad-completa-duelo")
    completa.disabled = not disponible
    if not disponible and el("profundidad-duelo").value == "completa":
        el("profundidad-duelo").value = "2"


def pintar_tablero():
    actualizar_completa()
    el("tablero-duelo").innerHTML = "".join(
        f'<button class="{marca}" disabled aria-label="fila {fila + 1}, columna {columna + 1}">'
        f'{"" if marca == "." else marca}</button>'
        for fila, linea in enumerate(estado.tablero)
        for columna, marca in enumerate(linea)
    )
    if es_terminal(estado):
        resultado = f"Gana {ganador(estado)}" if ganador(estado) else "Empate"
        el("estado-duelo").textContent = resultado
        el("siguiente-jugada").disabled = True
        return

    agente = el("modelo-x").value if estado.turno == "X" else el("modelo-o").value
    el("estado-duelo").textContent = (
        f"Turno de {estado.turno}: juega {nombre_agente(agente)}"
    )
    el("siguiente-jugada").disabled = False


def pintar_historial():
    if not historial:
        el("historial-duelo").textContent = "Todavía no se han realizado jugadas."
        return
    cabecera = "".join(f"<th>{escape(str(k))}</th>" for k in historial[0])
    cuerpo = "".join(
        "<tr>" + "".join(f"<td>{escape(str(valor))}</td>" for valor in fila.values()) + "</tr>"
        for fila in historial
    )
    el("historial-duelo").innerHTML = f"<table><tr>{cabecera}</tr>{cuerpo}</table>"


def pintar_estadisticas():
    if not historial:
        el("estadisticas-duelo").textContent = (
            "Las métricas aparecerán aquí y se borran al reiniciar."
        )
        return

    modelos = list(dict.fromkeys((
        nombre_agente(el("modelo-x").value),
        nombre_agente(el("modelo-o").value),
        *(fila["agente"] for fila in historial),
    )))
    cabecera = (
        "<tr><th>Método</th><th>Decisiones</th><th>Nodos totales</th>"
        "<th>Nodos promedio</th><th>Podas</th><th>Tiempo total (ms)</th>"
        "<th>Tiempo promedio (ms)</th></tr>"
    )
    filas_html = []
    for modelo in modelos:
        decisiones = [fila for fila in historial if fila["agente"] == modelo]
        cantidad = len(decisiones)
        if not cantidad:
            filas_html.append(
                f"<tr><td>{escape(modelo)}</td><td>0</td><td>0</td><td>0</td>"
                "<td>0</td><td>0</td><td>0</td></tr>"
            )
            continue
        nodos = sum(fila["nodos"] for fila in decisiones)
        podas = sum(fila["podas"] for fila in decisiones)
        tiempo = sum(fila["tiempo_ms"] for fila in decisiones)
        filas_html.append(
            f"<tr><td>{escape(modelo)}</td><td>{cantidad}</td><td>{nodos}</td>"
            f"<td>{nodos / cantidad:.1f}</td><td>{podas}</td>"
            f"<td>{tiempo:.2f}</td><td>{tiempo / cantidad:.2f}</td></tr>"
        )
    el("estadisticas-duelo").innerHTML = (
        f"<table>{cabecera}{''.join(filas_html)}</table>"
    )


def reiniciar():
    global estado, rng, historial
    estado = estado_inicial()
    rng = random.Random(int(el("semilla-duelo").value))
    historial = []
    el("decision-duelo").textContent = "Sin jugadas todavía."
    pintar_tablero()
    pintar_historial()
    pintar_estadisticas()


@when("click", "#reiniciar-duelo")
def al_reiniciar(event):
    try:
        reiniciar()
    except ValueError as error:
        el("estado-duelo").textContent = str(error)


@when("change", "#modelo-x")
def al_cambiar_modelo_x(event):
    actualizar_completa()
    pintar_tablero()
    pintar_estadisticas()


@when("change", "#modelo-o")
def al_cambiar_modelo_o(event):
    actualizar_completa()
    pintar_tablero()
    pintar_estadisticas()


@when("click", "#siguiente-jugada")
async def al_siguiente(event):
    global estado
    boton = el("siguiente-jugada")
    boton.disabled = True
    el("estado-duelo").textContent = f"Calculando jugada de {estado.turno}…"
    await asyncio.sleep(0.05)

    agente = el("modelo-x").value if estado.turno == "X" else el("modelo-o").value
    try:
        resultado = decidir(agente, estado, profundidad(), rng)
        jugada = resultado["jugada"]
        if jugada not in jugadas_legales(estado):
            raise ValueError(f"{nombre_agente(agente)} no devolvió una jugada legal.")

        turno = estado.turno
        estado = aplicar(estado, jugada)
        fin = f"Gana {ganador(estado)}" if ganador(estado) else (
            "Empate" if es_terminal(estado) else "En curso")
        historial.append({
            "ply": len(historial) + 1,
            "turno": turno,
            "agente": nombre_agente(agente),
            "jugada": texto(jugada),
            "valor (perspectiva X)": resultado["valor"],
            "nodos": resultado["nodos"],
            "podas": resultado["podas"],
            "tiempo_ms": round(resultado["ms"], 2),
            "resultado": fin,
            "tablero": "/".join(estado.tablero),
        })
        el("decision-duelo").textContent = (
            f"Modelo: {nombre_agente(agente)} ({turno})\n"
            f"Jugada: {texto(jugada)}\n"
            f"Valor (perspectiva X): {resultado['valor']}\n"
            f"Nodos: {resultado['nodos']}\n"
            f"Podas: {resultado['podas']}\n"
            f"Tiempo: {resultado['ms']:.2f} ms"
        )
        pintar_tablero()
        pintar_historial()
        pintar_estadisticas()
    except ValueError as error:
        el("estado-duelo").textContent = str(error)
        boton.disabled = False


etiquetas = {
    "minimax": "Minimax",
    "alfabeta": "Alpha-Beta",
    "aleatorio": "Aleatorio",
}
for agente in AGENTES:
    etiqueta = etiquetas.get(agente, agente)
    el("modelo-x").add(window.Option.new(etiqueta, agente))
    el("modelo-o").add(window.Option.new(etiqueta, agente))

if not AGENTES:
    el("estado-duelo").textContent = "No hay modelos registrados en AGENTES."
else:
    if "minimax" in AGENTES:
        el("modelo-x").value = "minimax"
    if "alfabeta" in AGENTES:
        el("modelo-o").value = "alfabeta"
    reiniciar()
