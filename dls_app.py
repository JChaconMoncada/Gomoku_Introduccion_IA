from html import escape

from pyscript import document, when

from agentes import explorar_pasos
from motor import es_terminal, estado_inicial

estado = estado_inicial()
limite_actual = 0
iterador = None
visita_actual = None
por_nivel = []
finalizado = False
visitas_grafo = []
nodos_por_id = {}
MAX_NODOS_GRAFO = 700


def el(id):
    return document.getElementById(id)


def pintar_grafo(visita_activa):
    recientes = visitas_grafo[-MAX_NODOS_GRAFO:]
    ids_visibles = {visita["id"] for visita in recientes}
    for nodo_id in tuple(ids_visibles):
        padre = nodos_por_id[nodo_id]["padre"]
        while padre is not None and padre not in ids_visibles:
            ids_visibles.add(padre)
            padre = nodos_por_id[padre]["padre"]

    nodos = [nodos_por_id[nodo_id] for nodo_id in sorted(ids_visibles)]
    if len(nodos) == len(visitas_grafo):
        unidad = "nodo" if len(nodos) == 1 else "nodos"
        resumen_grafo = f"Árbol completo: {len(nodos)} {unidad}."
    else:
        resumen_grafo = (
            f"Mostrando {len(nodos)} de {len(visitas_grafo)} nodos visitados; "
            "la tabla conserva el conteo completo."
        )
    el("estado-grafo").textContent = resumen_grafo

    hijos = {nodo["id"]: [] for nodo in nodos}
    for nodo in nodos:
        if nodo["padre"] in hijos:
            hijos[nodo["padre"]].append(nodo["id"])

    coordenadas = {}
    hojas = 0
    compacto = len(nodos) <= 40
    separacion = 24 if compacto else 26
    salto_nivel = 140 if compacto else 100

    def ubicar(nodo_id):
        nonlocal hojas
        descendientes = hijos[nodo_id]
        if descendientes:
            posiciones = [ubicar(hijo) for hijo in descendientes]
            x = sum(posiciones) / len(posiciones)
        else:
            x = 50 + hojas * separacion
            hojas += 1
        coordenadas[nodo_id] = (
            x,
            55 + nodos_por_id[nodo_id]["nivel"] * salto_nivel,
        )
        return x

    raiz = next((nodo["id"] for nodo in nodos if nodo["padre"] is None), None)
    if raiz is None:
        el("grafo-dls").innerHTML = ""
        return
    ubicar(raiz)

    minimo_x = min(x for x, _ in coordenadas.values())
    maximo_x = max(x for x, _ in coordenadas.values())
    extension = maximo_x - minimo_x
    ancho = max(900, int(extension) + 190)
    desplazamiento = 150 + (ancho - 190 - extension) / 2 - minimo_x
    coordenadas = {
        nodo_id: (x + desplazamiento, y)
        for nodo_id, (x, y) in coordenadas.items()
    }
    alto = max(
        320,
        100 + max(nodo["nivel"] for nodo in nodos) * salto_nivel,
    )
    camino_actual = {nodo[0] for nodo in visita_activa["camino"]}
    elementos = []
    nivel_maximo = max(nodo["nivel"] for nodo in nodos)
    for nivel in range(nivel_maximo + 1):
        y = 55 + nivel * salto_nivel
        jugador = "Inicio" if nivel == 0 else (
            "X juega" if nivel % 2 else "O juega"
        )
        elementos.append(
            f'<text class="nivel-dls" x="12" y="{y - 2}">'
            f'Límite {nivel}<tspan x="12" dy="15">{jugador}</tspan></text>'
        )

    for nodo in nodos:
        padre = nodo["padre"]
        if padre not in coordenadas:
            continue
        x1, y1 = coordenadas[padre]
        x2, y2 = coordenadas[nodo["id"]]
        clase = " camino" if nodo["id"] in camino_actual else ""
        elementos.append(
            f'<line class="arista-dls{clase}" x1="{x1}" y1="{y1}" '
            f'x2="{x2}" y2="{y2}"></line>'
        )

    for nodo in nodos:
        nodo_id = nodo["id"]
        nivel = nodo["nivel"]
        x, y = coordenadas[nodo_id]
        clase = "actual" if nodo_id == visita_activa["id"] else (
            "camino" if nodo_id in camino_actual else "visitado"
        )
        jugada = nodo["jugada"]
        jugador = "" if nivel == 0 else ("X" if nivel % 2 else "O")
        ordinal = nodo["por_nivel"][nivel]
        movimiento = (
            "Inicio" if jugada is None
            else f"{jugador}{ordinal} · f{jugada[0] + 1} c{jugada[1] + 1}"
        )
        etiqueta = f"Límite {nivel} · {movimiento}"
        radio = 12 if compacto else 5
        fuente = 10 if compacto else 7
        etiqueta_visible = (
            "Inicio" if nivel == 0 else f"{jugador}{ordinal}"
        )
        elementos.append(
            f'<g class="nodo-dls {clase}">'
            f'<title>{escape(etiqueta)}</title>'
            f'<circle cx="{x}" cy="{y}" r="{radio}"></circle>'
            f'<text class="id-dls" style="font-size:{fuente}px" '
            f'x="{x}" y="{y - radio - 3}">{escape(etiqueta_visible)}</text>'
            f'</g>'
        )

    el("grafo-dls").innerHTML = (
        f'<svg role="img" aria-label="Árbol DLS con límites, jugadores y movimientos" '
        f'viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}">'
        + "".join(elementos)
        + "</svg>"
    )


def pintar_resumen():
    total = sum(por_nivel)
    profundidad_alcanzada = max(
        (nivel for nivel, cantidad in enumerate(por_nivel) if cantidad),
        default=0,
    )
    visitas = visita_actual["id"] + 1 if visita_actual else 0
    el("resumen-dls").textContent = (
        f"Límite actual: {limite_actual}\n"
        f"Visitas realizadas: {visitas}\n"
        f"Nodos visitados hasta ahora: {total}\n"
        f"Profundidad máxima alcanzada: {profundidad_alcanzada}"
    )

    acumulados = 0
    filas = []
    for nivel, cantidad in enumerate(por_nivel):
        acumulados += cantidad
        clase = ' class="actual"' if visita_actual and nivel == visita_actual["nivel"] else ""
        filas.append(
            f"<tr{clase}><td>{nivel}</td><td>{cantidad}</td><td>{acumulados}</td></tr>"
        )
    el("niveles-dls").innerHTML = (
        "<table><tr><th>Nivel</th><th>Nodos visitados</th>"
        "<th>Acumulado</th></tr>"
        + "".join(filas)
        + "</table>"
    )


def actualizar_botones():
    limite_maximo = int(el("limite-max").value)
    el("limite-actual").textContent = f"Límite actual: {limite_actual}"
    el("siguiente-limite").disabled = (
        limite_actual >= limite_maximo
    )
    el("siguiente-nodo").disabled = finalizado
    el("completar-limite").disabled = finalizado
    if limite_actual == 0:
        ayuda = "El límite 0 visita solo la raíz. Sube al límite 1 para expandir jugadas."
    elif finalizado and limite_actual >= limite_maximo:
        ayuda = "Este es el último límite seleccionado y ya terminó. Reinicia al límite 0 para comenzar otra vez."
    elif finalizado:
        ayuda = "Este límite terminó. Sube al siguiente para reiniciar desde la raíz con más profundidad."
    else:
        ayuda = "Explora el siguiente nodo paso a paso o completa todo este límite."
    el("ayuda-controles").textContent = ayuda


def mostrar_visita():
    tablero = visita_actual["estado"].tablero
    el("tablero-nodo").innerHTML = "".join(
        f'<button class="{marca}" disabled aria-label="fila {fila + 1}, columna {columna + 1}">'
        f'{"" if marca == "." else marca}</button>'
        for fila, linea in enumerate(tablero)
        for columna, marca in enumerate(linea)
    )
    pintar_grafo(visita_actual)
    pintar_resumen()
    nivel = visita_actual["nivel"]
    jugada = visita_actual["jugada"]
    etiqueta = "Inicio" if jugada is None else (
        f"{'X' if nivel % 2 else 'O'}{visita_actual['por_nivel'][nivel]} "
        f"(f{jugada[0] + 1} c{jugada[1] + 1})"
    )
    el("estado-dls").textContent = (
        f"Límite actual {limite_actual}: visita {visita_actual['id'] + 1}, "
        f"Límite {nivel} · {etiqueta}"
    )


def avanzar_nodo():
    global visita_actual, por_nivel, finalizado
    try:
        visita_actual = next(iterador)
    except StopIteration:
        finalizado = True
        if visita_actual:
            total = sum(por_nivel)
            el("estado-dls").textContent = (
                f"Límite {limite_actual} completado: {total} nodos visitados."
            )
        actualizar_botones()
        return

    visitas_grafo.append(visita_actual)
    nodos_por_id[visita_actual["id"]] = visita_actual
    por_nivel = list(visita_actual["por_nivel"])
    mostrar_visita()
    if visita_actual["id"] == 0 and (
        limite_actual == 0 or es_terminal(visita_actual["estado"])
    ):
        finalizado = True
    actualizar_botones()


def completar_limite():
    global visita_actual, por_nivel, finalizado
    for visita in iterador:
        visita_actual = visita
        visitas_grafo.append(visita)
        nodos_por_id[visita["id"]] = visita
    if visita_actual:
        por_nivel = list(visita_actual["por_nivel"])
        mostrar_visita()
    finalizado = True
    el("estado-dls").textContent = (
        f"Límite {limite_actual} completado: {sum(por_nivel)} nodos visitados."
    )
    actualizar_botones()


def preparar_limite():
    global iterador, visita_actual, por_nivel, finalizado, visitas_grafo, nodos_por_id
    iterador = iter(explorar_pasos(estado, limite_actual))
    visita_actual = None
    por_nivel = [0] * (limite_actual + 1)
    finalizado = False
    visitas_grafo = []
    nodos_por_id = {}
    el("grafo-dls").innerHTML = ""
    el("estado-grafo").textContent = ""
    avanzar_nodo()


@when("change", "#limite-max")
def al_cambiar_limite(event):
    global limite_actual
    limite_actual = 0
    preparar_limite()


@when("click", "#iniciar-dls")
def al_iniciar(event):
    global limite_actual
    limite_actual = 0
    preparar_limite()


@when("click", "#siguiente-limite")
def al_siguiente_limite(event):
    global limite_actual
    if limite_actual < int(el("limite-max").value):
        limite_actual += 1
        preparar_limite()


@when("click", "#siguiente-nodo")
def al_siguiente_nodo(event):
    avanzar_nodo()


@when("click", "#completar-limite")
def al_completar(event):
    completar_limite()


preparar_limite()
