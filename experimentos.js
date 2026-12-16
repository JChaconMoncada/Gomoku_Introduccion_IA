import { AGENTES, explorar, utilidad } from "./agentes.js";
import { aplicar, desdeFilas, esTerminal, ganador, jugadasLegales, estadoInicial, vacias } from "./motor.js";
import { CASOS } from "./posiciones.js";

export const MAX_VACIAS_COMPLETA = 10;
export const PROFUNDIDADES_COMPARACION = [2, 3];

export function texto(jugada) {
  return jugada ? `f${jugada[0] + 1} c${jugada[1] + 1}` : "-";
}

export function nombreProfundidad(profundidad) {
  return profundidad === Infinity ? "completa" : profundidad;
}

export function crearRng(semilla) {
  let estado = Number(semilla) >>> 0;
  return () => {
    estado += 0x6D2B79F5;
    let valor = estado;
    valor = Math.imul(valor ^ (valor >>> 15), valor | 1);
    valor ^= valor + Math.imul(valor ^ (valor >>> 7), valor | 61);
    return ((valor ^ (valor >>> 14)) >>> 0) / 4294967296;
  };
}

export function decidir(agente, estado, profundidad, rng = Math.random) {
  if (!AGENTES[agente]) throw new Error(`Agente desconocido: ${agente}`);
  if (profundidad === Infinity && agente !== "aleatorio" && vacias(estado).length > MAX_VACIAS_COMPLETA) {
    throw new Error(`Búsqueda completa: solo con ${MAX_VACIAS_COMPLETA} casillas vacías o menos`);
  }
  const inicio = performance.now();
  const resultado = AGENTES[agente](estado, profundidad, rng);
  return { ...resultado, ms: performance.now() - inicio };
}

export function cumpleCondicion(estado, resultado, condicion) {
  const { tipo } = condicion;
  const jugada = resultado.jugada;
  const legales = jugadasLegales(estado);
  if (tipo === "legal") {
    return !esTerminal(estado) && estado.turno === condicion.turno
      && (!("acciones" in condicion) || legales.length === condicion.acciones)
      && legales.some(legal => igualJugada(legal, jugada));
  }
  if (tipo === "jugada_ganadora") {
    return igualJugada(jugada, condicion.jugada)
      && legales.some(legal => igualJugada(legal, jugada))
      && ganador(aplicar(estado, jugada)) === condicion.ganador;
  }
  if (tipo === "jugada_exacta") {
    return igualJugada(jugada, condicion.jugada) && legales.some(legal => igualJugada(legal, jugada));
  }
  if (tipo === "victoria_forzada") {
    if (!legales.some(legal => igualJugada(legal, jugada)) || resultado.valor <= 0) return false;
    const siguiente = aplicar(estado, jugada);
    return jugadasLegales(siguiente).some(respuesta =>
      ganador(aplicar(siguiente, respuesta)) === condicion.ganador);
  }
  if (tipo === "terminal") {
    return esTerminal(estado) && ganador(estado) === condicion.ganador && jugada === null
      && resultado.valor === utilidad(estado);
  }
  throw new Error(`Condición de caso desconocida: ${tipo}`);
}

function igualJugada(a, b) {
  if (a === null || b === null) return a === b;
  return Array.isArray(a) && Array.isArray(b) && a[0] === b[0] && a[1] === b[1];
}

export function comparar(casos, profundidad, rngFactory = () => Math.random) {
  const filas = [];
  for (const [nombre, filasEstado, esperado, condicion] of casos) {
    const estado = desdeFilas(filasEstado);
    const resultados = {};
    const tiempos = {};
    for (const agente of ["minimax", "alfabeta"]) {
      const corridas = Array.from({ length: 3 }, (_, indice) =>
        decidir(agente, estado, profundidad, rngFactory(indice)));
      resultados[agente] = corridas[0];
      tiempos[agente] = Number((corridas.map(c => c.ms).sort((a, b) => a - b)[1]).toFixed(2));
    }
    const mm = resultados.minimax;
    const ab = resultados.alfabeta;
    const coinciden = igualJugada(mm.jugada, ab.jugada) && mm.valor === ab.valor;
    const dlsPorNivel = explorar(estado, profundidad);
    const dlsNodos = dlsPorNivel.reduce((a, b) => a + b, 0);
    for (const [agente, resultado] of Object.entries(resultados)) {
      filas.push({
        estado: nombre, tablero: estado.tablero.join("/"), turno: estado.turno,
        profundidad: nombreProfundidad(profundidad), agente,
        acciones: jugadasLegales(estado).length, jugada: texto(resultado.jugada),
        valor: resultado.valor, nodos: resultado.nodos, podas: resultado.podas,
        tiempo_ms_mediana_3: tiempos[agente],
        reduccion_pct: agente === "alfabeta"
          ? Number((100 * (1 - ab.nodos / mm.nodos)).toFixed(1)) : "",
        esperado, condicion_cumple: cumpleCondicion(estado, resultado, condicion) ? "SI" : "NO",
        mm_ab_coinciden: coinciden ? "SI" : "NO", dls_nodos_total: dlsNodos,
        dls_misma_cuenta_minimax: dlsNodos === mm.nodos ? "SI" : "NO",
        ...Object.fromEntries(Array.from({ length: 4 }, (_, nivel) =>
          [`dls_nivel_${nivel}`, dlsPorNivel[nivel] ?? 0])),
      });
    }
  }
  return filas;
}

export function generarSuite(casos = CASOS, profundidades = PROFUNDIDADES_COMPARACION) {
  return profundidades.flatMap(profundidad => comparar(casos, profundidad));
}

export function fallosSuite(filas) {
  return filas.filter(fila => fila.mm_ab_coinciden !== "SI"
    || fila.dls_misma_cuenta_minimax !== "SI"
    || (fila.profundidad === 3 && fila.condicion_cumple !== "SI"));
}

export function validarCasos(casos, agentes, profundidad) {
  return agentes.flatMap(agente => casos.map(([nombre, filasEstado, esperado, condicion]) => {
    const estado = desdeFilas(filasEstado);
    const resultado = decidir(agente, estado, profundidad);
    return {
      agente, caso: nombre, profundidad, esperado,
      cumple: cumpleCondicion(estado, resultado, condicion) ? "SI" : "NO",
      jugada: texto(resultado.jugada), valor: resultado.valor,
      nodos: resultado.nodos, podas: resultado.podas,
      tiempo_ms: Number(resultado.ms.toFixed(2)),
    };
  }));
}

export function partidas(agente, profundidad, semilla) {
  if (!["minimax", "alfabeta"].includes(agente)) {
    throw new Error("Elige Minimax o Alfa-beta como rival");
  }
  return Array.from({ length: 10 }, (_, indice) => {
    const lado = indice < 5 ? "X" : "O";
    const rng = crearRng(Number(semilla) + indice);
    let estado = estadoInicial();
    while (!esTerminal(estado)) {
      const modelo = estado.turno === lado ? agente : "aleatorio";
      estado = aplicar(estado, decidir(modelo, estado, profundidad, rng).jugada);
    }
    const victoria = ganador(estado);
    return {
      agente, profundidad: nombreProfundidad(profundidad), lado,
      semilla: Number(semilla) + indice,
      resultado: victoria === null ? "empate" : victoria === lado ? "victoria" : "derrota",
    };
  });
}

export function aCsv(filas) {
  if (!filas.length) return "";
  const columnas = Object.keys(filas[0]);
  const escapar = valor => {
    const textoValor = String(valor ?? "");
    return /[",\r\n]/.test(textoValor) ? `"${textoValor.replace(/"/g, '""')}"` : textoValor;
  };
  return [columnas, ...filas.map(fila => columnas.map(columna => fila[columna]))]
    .map(fila => fila.map(escapar).join(",")).join("\n") + "\n";
}
