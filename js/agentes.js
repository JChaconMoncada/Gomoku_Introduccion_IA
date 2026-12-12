/* ===== ESPACIO DEL EQUIPO: aquí se implementan los modelos =====
   Disponible (motor.js): jugadasLegales, aplicar, ganador, esTerminal, VENTANAS, otro.
   Cada agente devuelve { jugada: [f,c] | null, valor: number | null, nodos, podas }.
   opciones = { profundidad (en ply; Infinity = completa), rng () => [0,1) }          */
const pendiente = n => { throw new Error(`Pendiente: implementar ${n} en js/agentes.js`); };

// Valor de un estado terminal desde MAX. Debe dominar a cualquier evaluar().
function utilidad(estado, max) { pendiente('utilidad'); }

// Heurística no terminal desde MAX: ventanas de cuatro, extremos libres, amenazas múltiples.
function evaluar(estado, max) { pendiente('evaluar'); }

const Agentes = {
  // Uniforme entre las acciones legales, usando opciones.rng (semilla registrada).
  aleatorio(estado, opciones) { pendiente('aleatorio'); },

  // MAX = estado.turno en la raíz (fijo en todo el árbol). Revisar terminal ANTES del corte.
  // nodos: +1 por cada llamada recursiva. Desempate: se conserva la primera mejor jugada.
  minimax(estado, opciones) { pendiente('minimax'); },

  // Igual que minimax (orden, evaluación, desempate). podas: cortes que omiten >= 1 sucesor.
  alfabeta(estado, opciones) { pendiente('alfabeta'); },
};

// BFS, DFS o DLS hasta `limite`. Devuelve { porNivel: [n0, n1, ...], maxProfundidad }.
function explorar(estado, limite) { pendiente('explorar (BFS/DFS/DLS)'); }
