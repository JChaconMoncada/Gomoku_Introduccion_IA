import { aplicar, desdeFilas, esTerminal, estadoInicial, ganador, jugadasLegales, vacias } from "./motor.js";
import { explorar } from "./agentes.js";
import {
  aCsv, comparar, crearRng, decidir, MAX_VACIAS_COMPLETA, partidas, texto,
} from "./experimentos.js";
import { CASOS } from "./posiciones.js";

const el = id => document.getElementById(id);
let estado = estadoInicial();
let rng = Math.random;
let filasCsv = [];
let version = 0;

function profundidad() {
  return el("prof").value === "completa" ? Infinity : Number(el("prof").value);
}

function actualizarCompleta() {
  const disponible = el("agente").value === "aleatorio" || vacias(estado).length <= MAX_VACIAS_COMPLETA;
  el("prof-completa").disabled = !disponible;
  if (!disponible && el("prof").value === "completa") el("prof").value = "2";
}

function pintar(aviso = "") {
  actualizarCompleta();
  const victoria = ganador(estado);
  el("estado").textContent = aviso || (victoria ? `Gana ${victoria}`
    : esTerminal(estado) ? "Empate" : `Turno de ${estado.turno}`);
  el("tablero").replaceChildren();
  estado.tablero.forEach((fila, f) => [...fila].forEach((marca, c) => {
    const boton = document.createElement("button");
    boton.className = marca;
    boton.dataset.f = String(f);
    boton.dataset.c = String(c);
    boton.setAttribute("aria-label", `fila ${f + 1}, columna ${c + 1}`);
    boton.textContent = marca === "." ? "" : marca;
    el("tablero").append(boton);
  }));
}

function tocaIa() {
  return el("agente").value !== "humano" && estado.turno !== el("lado").value && !esTerminal(estado);
}

async function turnoIa() {
  version += 1;
  const miVersion = version;
  await new Promise(resolve => setTimeout(resolve, 50));
  if (miVersion !== version || !tocaIa()) return;
  const agente = el("agente").value;
  try {
    const resultado = decidir(agente, estado, profundidad(), rng);
    estado = aplicar(estado, resultado.jugada);
    pintar();
    el("metricas").textContent = `Agente: ${agente}\nJugada: ${texto(resultado.jugada)}\n`
      + `Valor: ${resultado.valor}\nNodos: ${resultado.nodos}\nPodas: ${resultado.podas}\n`
      + `Tiempo: ${resultado.ms.toFixed(2)} ms`;
  } catch (error) {
    pintar(error.message);
  }
}

function cargar(tablero = null) {
  version += 1;
  try {
    estado = tablero ? desdeFilas(tablero) : estadoInicial();
    rng = crearRng(Number(el("semilla").value));
  } catch (error) {
    pintar(error.message);
    return;
  }
  el("metricas").textContent = "Sin decisiones todavía.";
  pintar();
  void turnoIa();
}

function escapar(valor) {
  return String(valor).replace(/[&<>"']/g, caracter => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[caracter]);
}

function tabla(datos, resumen = "") {
  filasCsv = datos;
  if (!datos.length) {
    el("salida").textContent = resumen;
    return;
  }
  const columnas = Object.keys(datos[0]);
  const cabecera = columnas.map(columna => `<th>${escapar(columna)}</th>`).join("");
  const cuerpo = datos.map(fila => `<tr>${columnas.map(columna =>
    `<td>${escapar(fila[columna])}</td>`).join("")}</tr>`).join("");
  el("salida").innerHTML = `${resumen ? `<p>${escapar(resumen)}</p>` : ""}`
    + `<table><thead><tr>${cabecera}</tr></thead><tbody>${cuerpo}</tbody></table>`;
}

async function correr(tarea) {
  el("salida").textContent = "Calculando…";
  await new Promise(resolve => setTimeout(resolve, 0));
  try {
    tarea();
  } catch (error) {
    el("salida").textContent = error.message;
  }
}

el("tablero").addEventListener("click", event => {
  const boton = event.target.closest("button[data-f]");
  if (!boton || tocaIa() || esTerminal(estado)) return;
  const jugada = [Number(boton.dataset.f), Number(boton.dataset.c)];
  if (jugadasLegales(estado).some(([f, c]) => f === jugada[0] && c === jugada[1])) {
    estado = aplicar(estado, jugada);
    pintar();
    void turnoIa();
  }
});

el("reiniciar").addEventListener("click", () => cargar());
el("agente").addEventListener("change", () => {
  actualizarCompleta();
  void turnoIa();
});
el("lado").addEventListener("change", () => void turnoIa());
el("caso").addEventListener("change", () => cargar(CASOS[Number(el("caso").value)][1]));
el("comparar").addEventListener("click", () => {
  const condicion = esTerminal(estado)
    ? { tipo: "terminal", ganador: ganador(estado) }
    : { tipo: "legal", turno: estado.turno };
  const casoActual = [["actual", [...estado.tablero], "Posición actual", condicion]];
  void correr(() => tabla(comparar(casoActual, profundidad())));
});
el("casos").addEventListener("click", () => {
  void correr(() => tabla(comparar(CASOS, profundidad())));
});
el("partidas").addEventListener("click", () => void correr(() => {
  const resultados = partidas(el("agente").value, profundidad(), Number(el("semilla").value));
  const conteo = ["victoria", "empate", "derrota"].map(resultado =>
    [resultado, resultados.filter(fila => fila.resultado === resultado).length]);
  tabla(resultados, conteo.map(([resultado, cantidad]) =>
    `${resultado}: ${cantidad} (${cantidad * 10}%)`).join(", "));
}));
el("explorar").addEventListener("click", () => void correr(() => {
  const valor = el("limite-dls").value.trim();
  const limite = valor ? Number(valor) : NaN;
  if (!Number.isInteger(limite) || limite < 0 || limite > 3) {
    throw new Error("El límite DLS debe ser un número entero entre 0 y 3.");
  }
  let acumulado = 0;
  const filas = explorar(estado, limite).map((nodos, nivel) => {
    acumulado += nodos;
    return { nivel, nodos, acumulado };
  });
  tabla(filas);
}));
el("csv").addEventListener("click", () => {
  if (!filasCsv.length) return;
  const url = URL.createObjectURL(new Blob([aCsv(filasCsv)], { type: "text/csv;charset=utf-8" }));
  const enlace = document.createElement("a");
  enlace.href = url;
  enlace.download = "resultados.csv";
  enlace.click();
  URL.revokeObjectURL(url);
});

CASOS.forEach(([nombre], indice) => el("caso").add(new Option(nombre, String(indice))));
cargar();
