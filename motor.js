export const N = 5;

export const VENTANAS = Array.from({ length: N }, (_, f) =>
  Array.from({ length: N }, (_, c) =>
    [[0, 1], [1, 0], [1, 1], [1, -1]]
      .filter(([df, dc]) => f + 3 * df < N && c + 3 * dc >= 0 && c + 3 * dc < N)
      .map(([df, dc]) => Array.from({ length: 4 }, (_, i) => [f + df * i, c + dc * i]))
  ).flat()
).flat();

export function otro(jugador) {
  return jugador === "X" ? "O" : "X";
}

export function estadoInicial() {
  return { tablero: Array(N).fill("....."), turno: "X" };
}

export function desdeFilas(filas) {
  if (!Array.isArray(filas) || filas.length !== N
      || filas.some(fila => typeof fila !== "string" || fila.length !== N || /[^XO.]/.test(fila))) {
    throw new Error("Se esperan 5 filas de 5 caracteres (X, O o .)");
  }
  const diferencia = filas.reduce((total, fila) =>
    total + [...fila].filter(marca => marca === "X").length
      - [...fila].filter(marca => marca === "O").length, 0);
  if (diferencia !== 0 && diferencia !== 1) {
    throw new Error("Cantidad de fichas inalcanzable");
  }
  return { tablero: [...filas], turno: diferencia ? "O" : "X" };
}

export function ganador(estado) {
  for (const ventana of VENTANAS) {
    const [primera, ...resto] = ventana.map(([f, c]) => estado.tablero[f][c]);
    if (primera !== "." && resto.every(marca => marca === primera)) return primera;
  }
  return null;
}

export function vacias(estado) {
  const resultado = [];
  for (let f = 0; f < N; f += 1) {
    for (let c = 0; c < N; c += 1) {
      if (estado.tablero[f][c] === ".") resultado.push([f, c]);
    }
  }
  return resultado;
}

export function jugadasLegales(estado) {
  return ganador(estado) ? [] : vacias(estado);
}

export function esTerminal(estado) {
  return jugadasLegales(estado).length === 0;
}

export function aplicar(estado, jugada) {
  const [f, c] = jugada ?? [];
  if (!Number.isInteger(f) || !Number.isInteger(c) || f < 0 || f >= N || c < 0 || c >= N
      || estado.tablero[f][c] !== "." || ganador(estado)) {
    throw new Error("Jugada ilegal");
  }
  const tablero = [...estado.tablero];
  tablero[f] = tablero[f].slice(0, c) + estado.turno + tablero[f].slice(c + 1);
  return { tablero, turno: otro(estado.turno) };
}
