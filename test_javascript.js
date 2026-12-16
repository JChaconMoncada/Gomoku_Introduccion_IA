import test from "node:test";
import assert from "node:assert/strict";

import { AGENTES, alfabeta, aleatorio, explorar, minimax, utilidad } from "./agentes.js";
import { comparar, cumpleCondicion, fallosSuite, generarSuite } from "./experimentos.js";
import { desdeFilas, esTerminal, estadoInicial, jugadasLegales, VENTANAS } from "./motor.js";
import { CASOS } from "./posiciones.js";

test("el motor valida posiciones y genera las 28 ventanas de cuatro", () => {
  assert.equal(VENTANAS.length, 28);
  assert.equal(jugadasLegales(estadoInicial()).length, 25);
  assert.throws(() => desdeFilas(["....."]), /5 filas/);
  assert.throws(() => desdeFilas(["XXXXX", "XXXXX", ".....", ".....", "....."]), /inalcanzable/);
});

test("aleatorio es reproducible con una fuente sembrada y respeta terminales", () => {
  const generar = () => {
    let valor = 0.35;
    return () => (valor = (valor + 0.17) % 1);
  };
  const primero = aleatorio(estadoInicial(), 2, generar());
  const segundo = aleatorio(estadoInicial(), 2, generar());
  assert.deepEqual(primero, segundo);
  assert.ok(jugadasLegales(estadoInicial()).some(jugada => jugada[0] === primero.jugada[0]
    && jugada[1] === primero.jugada[1]));
  const terminal = { tablero: ["XXXX.", ".....", ".....", ".....", "....."], turno: "O" };
  assert.equal(aleatorio(terminal).jugada, null);
  assert.equal(aleatorio(terminal).valor, utilidad(terminal));
});

test("Minimax, Alpha-Beta y DLS coinciden en los casos del proyecto", () => {
  assert.deepEqual(Object.keys(AGENTES), ["aleatorio", "minimax", "alfabeta"]);
  for (const [nombre, filas, , condicion] of CASOS) {
    const estado = desdeFilas(filas);
    for (const profundidad of [2, 3]) {
      const resultadoMm = minimax(estado, profundidad);
      const resultadoAb = alfabeta(estado, profundidad);
      assert.deepEqual(resultadoAb.jugada, resultadoMm.jugada, `${nombre}, jugada, nivel ${profundidad}`);
      assert.equal(resultadoAb.valor, resultadoMm.valor, `${nombre}, valor, nivel ${profundidad}`);
      assert.equal(explorar(estado, profundidad).reduce((a, b) => a + b, 0), resultadoMm.nodos);
      if (profundidad === 3) {
        assert.ok(cumpleCondicion(estado, resultadoMm, condicion), `${nombre}, minimax`);
        assert.ok(cumpleCondicion(estado, resultadoAb, condicion), `${nombre}, alpha-beta`);
      }
      if (esTerminal(estado)) assert.equal(resultadoMm.jugada, null);
      else assert.ok(jugadasLegales(estado).some(([f, c]) =>
        f === resultadoMm.jugada[0] && c === resultadoMm.jugada[1]));
    }
  }
});

test("la suite de comparación no presenta discrepancias", () => {
  const filas = generarSuite();
  assert.equal(filas.length, CASOS.length * 2 * 2);
  assert.deepEqual(fallosSuite(filas), []);
  assert.equal(comparar([CASOS[5]], 2).every(fila => fila.mm_ab_coinciden === "SI"), true);
});
