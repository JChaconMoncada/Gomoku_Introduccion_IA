# Solo interfaz: conecta la página con la lógica en Python.
import asyncio
import json
import math
import random
from html import escape

from pyscript import document, window, when

from motor import *
from agentes import explorar
from posiciones import CASOS
from experimentos import MAX_VACIAS_COMPLETA, decidir, comparar, partidas, texto, a_csv

estado = estado_inicial()
rng = random.Random()
filas = []   # última tabla, para el CSV
version = 0  # cancela jugadas pendientes


def el(id):
    return document.getElementById(id)


def profundidad():
    v = el("prof").value
    return math.inf if v == "completa" else int(v)


def actualizar_completa():
    agente = el("agente").value
    disponible = agente == "aleatorio" or len(vacias(estado)) <= MAX_VACIAS_COMPLETA
    completa = el("prof-completa")
    completa.disabled = not disponible
    if not disponible and el("prof").value == "completa":
        el("prof").value = "2"


def pintar(aviso=None):
    actualizar_completa()
    g = ganador(estado)
    el("estado").textContent = aviso or (
        f"Gana {g}" if g else "Empate" if es_terminal(estado) else f"Turno de {estado.turno}")
    el("tablero").innerHTML = "".join(
        f'<button class="{x}" data-f="{f}" data-c="{c}" aria-label="fila {f+1}, columna {c+1}">'
        f'{"" if x == "." else x}</button>'
        for f, fila in enumerate(estado.tablero) for c, x in enumerate(fila))


def toca_ia():
    return (el("agente").value != "humano" and estado.turno != el("lado").value
            and not es_terminal(estado))


async def turno_ia():
    global estado, version
    version += 1
    mia = version
    await asyncio.sleep(0.05)
    if mia != version or not toca_ia():
        return
    agente = el("agente").value
    try:
        r = decidir(agente, estado, profundidad(), rng)
        estado = aplicar(estado, r["jugada"])
        pintar()
        el("metricas").textContent = (
            f"Agente: {agente}\nJugada: {texto(r['jugada'])}\nValor: {r['valor']}\n"
            f"Nodos: {r['nodos']}\nPodas: {r['podas']}\nTiempo: {r['ms']:.2f} ms")
    except ValueError as error:
        pintar(str(error))


def cargar(tablero=None):
    global estado, rng
    try:
        estado = desde_filas(tablero) if tablero else estado_inicial()
        rng = random.Random(int(el("semilla").value))
    except ValueError as error:
        pintar(str(error))
        return
    el("metricas").textContent = "Sin decisiones todavía."
    pintar()
    asyncio.ensure_future(turno_ia())


def tabla(datos, resumen=""):
    global filas
    filas = datos
    cabecera = "".join(f"<th>{k}</th>" for k in datos[0])
    cuerpo = "".join(
        "<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in d.values()) + "</tr>" for d in datos)
    el("salida").innerHTML = f"<p>{resumen}</p><table><tr>{cabecera}</tr>{cuerpo}</table>"


async def correr(tarea):
    el("salida").textContent = "Calculando…"
    await asyncio.sleep(0.05)
    try:
        tarea()
    except ValueError as error:
        el("salida").textContent = str(error)


@when("click", "#tablero")
def al_jugar(event):
    global estado
    casilla = event.target
    if not casilla.hasAttribute("data-f") or toca_ia() or es_terminal(estado):
        return
    jugada = (int(casilla.getAttribute("data-f")), int(casilla.getAttribute("data-c")))
    if jugada in jugadas_legales(estado):
        estado = aplicar(estado, jugada)
        pintar()
        asyncio.ensure_future(turno_ia())


@when("click", "#reiniciar")
def al_reiniciar(event):
    cargar()


@when("change", "#agente")
def al_cambiar_rival(event):
    actualizar_completa()
    asyncio.ensure_future(turno_ia())


@when("change", "#lado")
def al_cambiar_lado(event):
    asyncio.ensure_future(turno_ia())


@when("change", "#caso")
def al_elegir_caso(event):
    cargar(CASOS[int(el("caso").value)][1])


@when("change", "#json")
async def al_cargar_json(event):
    try:
        contenido = await el("json").files.item(0).text()
        cargar(json.loads(contenido)["filas"])
    except Exception as error:
        pintar(f"JSON no válido: {error}")


@when("click", "#comparar")
async def al_comparar(event):
    caso_actual = [("actual", list(estado.tablero), "Posición actual", {})]
    await correr(lambda: tabla(comparar(caso_actual, profundidad())))


@when("click", "#casos")
async def al_comparar_casos(event):
    await correr(lambda: tabla(comparar(CASOS, profundidad())))


def diez_partidas():
    agente = el("agente").value
    if agente not in ("minimax", "alfabeta"):
        raise ValueError("Elige Minimax o Alfa-beta como rival")
    datos = partidas(agente, profundidad(), int(el("semilla").value))
    conteo = [(k, sum(d["resultado"] == k for d in datos)) for k in ("victoria", "empate", "derrota")]
    tabla(datos, ", ".join(f"{k}: {n} ({n * 10}%)" for k, n in conteo))


@when("click", "#partidas")
async def al_jugar_partidas(event):
    await correr(diez_partidas)


@when("click", "#explorar")
async def al_explorar(event):
    try:
        limite = int(el("limite-dls").value)
    except (TypeError, ValueError):
        el("salida").innerHTML = "<p>Ingresa un límite DLS válido entre 0 y 3.</p>"
        return
    if limite < 0 or limite > 3:
        el("salida").innerHTML = "<p>El límite DLS debe estar entre 0 y 3.</p>"
        return

    conteos = explorar(estado, limite)
    acumulado = 0
    filas = []
    for nivel, nodos in enumerate(conteos):
        acumulado += nodos
        filas.append({"nivel": nivel, "nodos": nodos, "acumulado": acumulado})
    await correr(lambda: tabla(filas))


@when("click", "#csv")
def al_descargar(event):
    if filas:
        enlace = document.createElement("a")
        enlace.href = "data:text/csv;charset=utf-8," + window.encodeURIComponent(a_csv(filas))
        enlace.download = "resultados.csv"
        enlace.click()


for i, (nombre, _, _, _) in enumerate(CASOS):
    el("caso").add(window.Option.new(nombre, str(i)))
cargar()
