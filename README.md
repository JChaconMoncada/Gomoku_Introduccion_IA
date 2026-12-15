# Gomoku 5×5 · Equipo 06

## Ejecución

En esta carpeta ejecuta `python -m http.server 8080 --bind 127.0.0.1` y abre `http://127.0.0.1:8080`. Necesita internet para cargar PyScript.

- `index.html`: juego y herramientas de exploración, incluido el conteo DLS con límite configurable.
- `duelo.html`: partida entre métodos con métricas acumuladas en pantalla (no se guardan).

## Pruebas y comparación

Ejecuta `python -m unittest -v` para validar el código y `python experimentos.py --suite` para generar `resultados_comparacion.csv` con los ocho casos a profundidades 2 y 3.

El duelo muestra estadísticas de la partida en curso, pero los métodos reciben tableros distintos en turnos distintos. No es una comparación controlada del mismo estado.

## DLS y decisiones adversariales

DLS cuenta los estados alcanzados por nivel desde la posición actual hasta el límite seleccionado en la interfaz; no elige jugadas ni modela por sí solo las respuestas estratégicas del oponente. Minimax alterna MAX/MIN y Alpha-Beta conserva su resultado, pero poda ramas que ya no pueden cambiarlo. BFS, UCS, Greedy y A* no sustituyen ese razonamiento adversarial sin incorporar turnos y utilidad del rival.

## Reglas y uso de IA

Tablero 5×5; X inicia; gana quien conecte cuatro o más en fila, columna o diagonal. Todas las casillas vacías son legales. La IA generativa se usó como apoyo de desarrollo, no para escoger jugadas. Ver [Registro IA.md](./Registro%20IA.md).
