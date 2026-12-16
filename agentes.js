import { aplicar, esTerminal, jugadasLegales, otro, VENTANAS, vacias, ganador } from "./motor.js";

const PESOS = { 1: 1, 2: 10, 3: 50, extremos: 5, doble: 2000, inmediata: 5000 };

export function utilidad(estado, jugadorMax = "X") {
  const victoria = ganador(estado);
  if (victoria === null) return 0;
  const premio = 100000 + vacias(estado).length;
  return victoria === jugadorMax ? premio : -premio;
}

export function evaluar(estado, jugadorMax = "X") {
  const rival = otro(jugadorMax);
  const amenazas = { X: new Set(), O: new Set() };
  let puntos = 0;
  for (const ventana of VENTANAS) {
    const marcas = ventana.map(([f, c]) => estado.tablero[f][c]);
    const propias = marcas.filter(marca => marca === jugadorMax).length;
    const ajenas = marcas.filter(marca => marca === rival).length;
    if ((propias && ajenas) || !(propias || ajenas)) continue;
    const signo = propias ? 1 : -1;
    const cantidad = propias || ajenas;
    puntos += signo * PESOS[cantidad];
    if (cantidad === 2 && marcas[0] === "." && marcas[3] === ".") {
      puntos += signo * PESOS.extremos;
    }
    if (cantidad === 3) {
      const indice = marcas.indexOf(".");
      const [f, c] = ventana[indice];
      amenazas[propias ? jugadorMax : rival].add(`${f},${c}`);
    }
  }
  for (const jugador of [jugadorMax, rival]) {
    const signo = jugador === jugadorMax ? 1 : -1;
    const cantidad = amenazas[jugador].size;
    if (cantidad && estado.turno === jugador) puntos += signo * PESOS.inmediata;
    else if (cantidad >= 2) puntos += signo * PESOS.doble;
  }
  return puntos;
}

function ordenarJugadas(jugadas, ordenar) {
  if (!ordenar) return jugadas;
  return [...jugadas].sort((a, b) =>
    Math.abs(a[0] - 2) + Math.abs(a[1] - 2) - Math.abs(b[0] - 2) - Math.abs(b[1] - 2)
    || a[0] - b[0] || a[1] - b[1]);
}

function respuesta(jugada = null, valor = null, nodos = 0, podas = 0) {
  return { jugada, valor, nodos, podas };
}

export function aleatorio(estado, _profundidad = 0, rng = Math.random) {
  if (esTerminal(estado)) return respuesta(null, utilidad(estado, "X"), 1);
  const jugadas = jugadasLegales(estado);
  return respuesta(jugadas[Math.floor(rng() * jugadas.length)] ?? null, 0, 1);
}

export function explorar(estado, limite) {
  if (!Number.isInteger(limite) || limite < 0) {
    throw new Error("El límite de profundidad no puede ser negativo.");
  }
  const porNivel = Array(limite + 1).fill(0);
  function dls(actual, nivel) {
    porNivel[nivel] += 1;
    if (nivel < limite && !esTerminal(actual)) {
      for (const jugada of jugadasLegales(actual)) dls(aplicar(actual, jugada), nivel + 1);
    }
  }
  dls(estado, 0);
  return porNivel;
}

export function minimax(estado, profundidad = 2, _rng = null, ordenar = false, jugadorMax = "X") {
  let nodos = 1;
  function buscar(actual, prof) {
    nodos += 1;
    if (esTerminal(actual)) return utilidad(actual, jugadorMax);
    if (prof <= 0) return evaluar(actual, jugadorMax);
    const valores = ordenarJugadas(jugadasLegales(actual), ordenar)
      .map(jugada => buscar(aplicar(actual, jugada), prof - 1));
    return actual.turno === jugadorMax ? Math.max(...valores) : Math.min(...valores);
  }
  if (esTerminal(estado)) return respuesta(null, utilidad(estado, jugadorMax), 1);
  if (profundidad <= 0) return respuesta(null, evaluar(estado, jugadorMax), 1);

  const esMax = estado.turno === jugadorMax;
  let mejorJugada = null;
  let mejorValor = esMax ? -Infinity : Infinity;
  for (const jugada of ordenarJugadas(jugadasLegales(estado), ordenar)) {
    const valor = buscar(aplicar(estado, jugada), profundidad - 1);
    if ((esMax && valor > mejorValor) || (!esMax && valor < mejorValor)) {
      mejorValor = valor;
      mejorJugada = jugada;
    }
  }
  return respuesta(mejorJugada, mejorValor, nodos);
}

export function alfabeta(estado, profundidad = 2, _rng = null, ordenar = false, jugadorMax = "X") {
  let nodos = 1;
  let podas = 0;
  if (esTerminal(estado)) return respuesta(null, utilidad(estado, jugadorMax), nodos, podas);
  if (profundidad <= 0) return respuesta(null, evaluar(estado, jugadorMax), nodos, podas);

  function buscar(actual, prof, alfa, beta) {
    nodos += 1;
    if (esTerminal(actual)) return utilidad(actual, jugadorMax);
    if (prof <= 0) return evaluar(actual, jugadorMax);
    const esMax = actual.turno === jugadorMax;
    let mejor = esMax ? -Infinity : Infinity;
    const jugadas = ordenarJugadas(jugadasLegales(actual), ordenar);
    for (let i = 0; i < jugadas.length; i += 1) {
      const valor = buscar(aplicar(actual, jugadas[i]), prof - 1, alfa, beta);
      if (esMax) {
        mejor = Math.max(mejor, valor);
        alfa = Math.max(alfa, mejor);
      } else {
        mejor = Math.min(mejor, valor);
        beta = Math.min(beta, mejor);
      }
      if (alfa >= beta) {
        if (i < jugadas.length - 1) podas += 1;
        break;
      }
    }
    return mejor;
  }

  const esMax = estado.turno === jugadorMax;
  let mejorJugada = null;
  let mejorValor = esMax ? -Infinity : Infinity;
  let alfa = -Infinity;
  let beta = Infinity;
  const jugadas = ordenarJugadas(jugadasLegales(estado), ordenar);
  for (const jugada of jugadas) {
    const valor = buscar(aplicar(estado, jugada), profundidad - 1, alfa, beta);
    if ((esMax && valor > mejorValor) || (!esMax && valor < mejorValor)) {
      mejorValor = valor;
      mejorJugada = jugada;
    }
    if (esMax) alfa = Math.max(alfa, mejorValor);
    else beta = Math.min(beta, mejorValor);
  }
  return respuesta(mejorJugada, mejorValor, nodos, podas);
}

export const AGENTES = { aleatorio, minimax, alfabeta };
