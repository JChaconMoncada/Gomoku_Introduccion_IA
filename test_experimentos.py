import unittest
import random

from agentes import AGENTES, alfabeta, aleatorio, explorar, minimax, utilidad
from experimentos import cumple_condicion, fallos_suite, generar_suite
from motor import Estado, desde_filas, es_terminal, estado_inicial, jugadas_legales
from posiciones import CASOS


class PruebasComparacion(unittest.TestCase):
    def test_aleatorio_devuelve_jugada_legal_reproducible_y_registrada(self):
        estado = estado_inicial()
        primera = aleatorio(estado, 2, random.Random(101))
        segunda = aleatorio(estado, 2, random.Random(101))

        self.assertIn("aleatorio", AGENTES)
        self.assertEqual(primera, segunda)
        self.assertIn(primera["jugada"], jugadas_legales(estado))
        self.assertEqual(primera["valor"], 0)
        self.assertEqual(primera["nodos"], 1)
        self.assertEqual(primera["podas"], 0)

    def test_aleatorio_no_juega_en_estado_terminal(self):
        estado = Estado(("XXXX.", ".....", ".....", ".....", "....."), "O")
        resultado = aleatorio(estado, rng=random.Random(101))

        self.assertIsNone(resultado["jugada"])
        self.assertEqual(resultado["valor"], utilidad(estado, "X"))

    def test_minimax_alfabeta_y_dls_en_todos_los_casos(self):
        for nombre, filas, _, condicion in CASOS:
            estado = desde_filas(filas)
            for profundidad in (2, 3):
                with self.subTest(caso=nombre, profundidad=profundidad):
                    resultado_mm = minimax(estado, profundidad)
                    resultado_ab = alfabeta(estado, profundidad)

                    self.assertEqual(resultado_mm["jugada"], resultado_ab["jugada"])
                    self.assertEqual(resultado_mm["valor"], resultado_ab["valor"])
                    if es_terminal(estado):
                        self.assertIsNone(resultado_mm["jugada"])
                    else:
                        self.assertIn(resultado_mm["jugada"], jugadas_legales(estado))

                    self.assertEqual(
                        sum(explorar(estado, profundidad)),
                        resultado_mm["nodos"],
                    )

                    if profundidad == 3:
                        self.assertTrue(cumple_condicion(estado, resultado_mm, condicion))
                        self.assertTrue(cumple_condicion(estado, resultado_ab, condicion))

    def test_suite_genera_csv_comparable_y_sin_incidencias(self):
        filas = generar_suite()
        self.assertEqual(len(filas), len(CASOS) * 2 * 2)
        self.assertTrue(all(fila["mm_ab_coinciden"] == "SI" for fila in filas))
        self.assertTrue(
            all(fila["dls_misma_cuenta_minimax"] == "SI" for fila in filas)
        )
        self.assertEqual(fallos_suite(filas), [])


if __name__ == "__main__":
    unittest.main()
