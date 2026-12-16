# Gomoku 5×5 · Equipo 06

## Ejecución

El proyecto está implementado en JavaScript y no usa librerías ni servicios externos.

1. Instala Node.js 18 o una versión más reciente si aún no está instalado.
2. Abre una terminal en esta carpeta y ejecuta `npm start`.
3. Abre `http://127.0.0.1:8080` en el navegador.

El servidor solo publica archivos en tu equipo. No instala dependencias ni requiere internet al jugar. Para detenerlo, pulsa `Ctrl+C` en la terminal.

- `index.html`: juego y herramientas de experimentación.
- `duelo.html`: partida entre modelos con métricas locales.
- `motor.js`, `agentes.js`, `experimentos.js` y `posiciones.js`: reglas, agentes, experimentos y casos.

## Pruebas y comparación

Con Node.js instalado, ejecuta `npm test` para verificar el motor, los agentes y los ocho casos. La interfaz permite comparar métodos y descargar resultados como CSV.

El juego incluye Minimax, Alpha-Beta, agente aleatorio y exploración DLS. DLS cuenta estados por nivel; no selecciona jugadas ni modela por sí solo las respuestas estratégicas del oponente. Minimax alterna MAX/MIN y Alpha-Beta conserva su resultado podando ramas que ya no pueden cambiarlo.

El duelo muestra estadísticas de la partida en curso, pero los métodos reciben tableros distintos en turnos distintos. No es una comparación controlada del mismo estado.

## Reglas y uso de IA

Tablero 5×5; X inicia; gana quien conecte cuatro o más en fila, columna o diagonal. Todas las casillas vacías son legales. La IA generativa se usó como apoyo de desarrollo, no para escoger jugadas. Ver [Registro IA.md](./Registro%20IA.md).
