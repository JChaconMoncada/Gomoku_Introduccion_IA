import { AGENTES } from "./agentes.js";
import { aplicar, esTerminal, estadoInicial, ganador, jugadasLegales, vacias } from "./motor.js";
import { crearRng, decidir, MAX_VACIAS_COMPLETA, texto } from "./experimentos.js";

const el = id => document.getElementById(id);
const ETIQUETAS = { minimax: "Minimax", alfabeta: "Alpha-Beta", aleatorio: "Aleatorio" };
let estado = estadoInicial();
let rng = crearRng(2026);
let historial = [];

function nombreAgente(agente) {
  return ETIQUETAS[agente] ?? agente;
}

function actualizarCompleta() {
  const busca = [el("modelo-x").value, el("modelo-o").value].some(modelo => modelo !== "aleatorio");
  const disponible = !busca || vacias(estado).length <= MAX_VACIAS_COMPLETA;
  el("profundidad-completa-duelo").disabled = !disponible;
  if (!disponible && el("profundidad-duelo").value === "completa") {
    el("profundidad-duelo").value = "2";
  }
}

function pintarTablero() {
  actualizarCompleta();
  el("tablero-duelo").replaceChildren();
  estado.tablero.forEach((fila, f) => [...fila].forEach((marca, c) => {
    const boton = document.createElement("button");
    boton.className = marca;
    boton.disabled = true;
    boton.setAttribute("aria-label", `fila ${f + 1}, columna ${c + 1}`);
    boton.textContent = marca === "." ? "" : marca;
    el("tablero-duelo").append(boton);
  }));
  if (esTerminal(estado)) {
    el("estado-duelo").textContent = ganador(estado) ? `Gana ${ganador(estado)}` : "Empate";
    el("siguiente-jugada").disabled = true;
    return;
  }
  const agente = estado.turno === "X" ? el("modelo-x").value : el("modelo-o").value;
  el("estado-duelo").textContent = `Turno de ${estado.turno}: juega ${nombreAgente(agente)}`;
  el("siguiente-jugada").disabled = false;
}

function escapar(valor) {
  return String(valor).replace(/[&<>"']/g, caracter => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[caracter]);
}

function pintarHistorial() {
  if (!historial.length) {
    el("historial-duelo").textContent = "Todavía no se han realizado jugadas.";
    return;
  }
  const columnas = Object.keys(historial[0]);
  const cabecera = columnas.map(columna => `<th>${escapar(columna)}</th>`).join("");
  const cuerpo = historial.map(fila => `<tr>${columnas.map(columna =>
    `<td>${escapar(fila[columna])}</td>`).join("")}</tr>`).join("");
  el("historial-duelo").innerHTML = `<table><thead><tr>${cabecera}</tr></thead>`
    + `<tbody>${cuerpo}</tbody></table>`;
}

function pintarEstadisticas() {
  if (!historial.length) {
    el("estadisticas-duelo").textContent = "Las métricas aparecerán aquí y se borran al reiniciar.";
    return;
  }
  const modelos = [...new Set([
    nombreAgente(el("modelo-x").value), nombreAgente(el("modelo-o").value),
    ...historial.map(fila => fila.agente),
  ])];
  const cabecera = "<tr><th>Método</th><th>Decisiones</th><th>Nodos totales</th>"
    + "<th>Nodos promedio</th><th>Podas</th><th>Tiempo total (ms)</th>"
    + "<th>Tiempo promedio (ms)</th></tr>";
  const filas = modelos.map(modelo => {
    const decisiones = historial.filter(fila => fila.agente === modelo);
    const cantidad = decisiones.length;
    const nodos = decisiones.reduce((total, fila) => total + fila.nodos, 0);
    const podas = decisiones.reduce((total, fila) => total + fila.podas, 0);
    const tiempo = decisiones.reduce((total, fila) => total + fila.tiempo_ms, 0);
    return `<tr><td>${escapar(modelo)}</td><td>${cantidad}</td><td>${nodos}</td>`
      + `<td>${cantidad ? (nodos / cantidad).toFixed(1) : "0"}</td><td>${podas}</td>`
      + `<td>${tiempo.toFixed(2)}</td><td>${cantidad ? (tiempo / cantidad).toFixed(2) : "0"}</td></tr>`;
  }).join("");
  el("estadisticas-duelo").innerHTML = `<table>${cabecera}${filas}</table>`;
}

function reiniciar() {
  estado = estadoInicial();
  rng = crearRng(Number(el("semilla-duelo").value));
  historial = [];
  el("decision-duelo").textContent = "Sin jugadas todavía.";
  pintarTablero();
  pintarHistorial();
  pintarEstadisticas();
}

el("reiniciar-duelo").addEventListener("click", () => {
  try {
    reiniciar();
  } catch (error) {
    el("estado-duelo").textContent = error.message;
  }
});
for (const id of ["modelo-x", "modelo-o"]) {
  el(id).addEventListener("change", () => {
    actualizarCompleta();
    pintarTablero();
    pintarEstadisticas();
  });
}
el("siguiente-jugada").addEventListener("click", async event => {
  const boton = event.currentTarget;
  boton.disabled = true;
  el("estado-duelo").textContent = `Calculando jugada de ${estado.turno}…`;
  await new Promise(resolve => setTimeout(resolve, 0));
  const agente = estado.turno === "X" ? el("modelo-x").value : el("modelo-o").value;
  try {
    const resultado = decidir(agente, estado,
      el("profundidad-duelo").value === "completa" ? Infinity : Number(el("profundidad-duelo").value), rng);
    const jugada = resultado.jugada;
    if (!jugadasLegales(estado).some(([f, c]) => f === jugada?.[0] && c === jugada?.[1])) {
      throw new Error(`${nombreAgente(agente)} no devolvió una jugada legal.`);
    }
    const turno = estado.turno;
    estado = aplicar(estado, jugada);
    const victoria = ganador(estado);
    const fin = victoria ? `Gana ${victoria}` : esTerminal(estado) ? "Empate" : "En curso";
    historial.push({
      ply: historial.length + 1, turno, agente: nombreAgente(agente),
      jugada: texto(jugada), "valor (perspectiva X)": resultado.valor,
      nodos: resultado.nodos, podas: resultado.podas,
      tiempo_ms: Number(resultado.ms.toFixed(2)), resultado: fin, tablero: estado.tablero.join("/"),
    });
    el("decision-duelo").textContent = `Modelo: ${nombreAgente(agente)} (${turno})\n`
      + `Jugada: ${texto(jugada)}\nValor (perspectiva X): ${resultado.valor}\n`
      + `Nodos: ${resultado.nodos}\nPodas: ${resultado.podas}\nTiempo: ${resultado.ms.toFixed(2)} ms`;
    pintarTablero();
    pintarHistorial();
    pintarEstadisticas();
  } catch (error) {
    el("estado-duelo").textContent = error.message;
    boton.disabled = false;
  }
});

for (const agente of Object.keys(AGENTES)) {
  el("modelo-x").add(new Option(nombreAgente(agente), agente));
  el("modelo-o").add(new Option(nombreAgente(agente), agente));
}
el("modelo-x").value = "minimax";
el("modelo-o").value = "alfabeta";
reiniciar();
