| Herramienta | Tarea | Propuesta | Modificación del equipo | Verificación |
| --- | --- | --- | --- | --- |
| Claude | Código base | Apoyo para el motor, la interfaz y los experimentos. | Se adaptó el código a las reglas y necesidades del equipo. | Revisión de los casos definidos. |
| Copilot SDK en VS Code | DLS y métricas | Hacer visible el recorrido y resumir resultados por turno. | Se añadieron validaciones automáticas y estadísticas temporales en el duelo. | `python -m unittest -v`: 2 pruebas aprobadas; suite: 32/32 filas. |

La IA generativa apoyó el desarrollo; no decide jugadas durante la partida ni se consulta un LLM o motor externo.

Decisiones técnicas del equipo:
- Mantener legales todas las casillas vacías, sin filtro por cercanía.
- Usar DLS para visualizar el recorrido y distinguirlo de la decisión estratégica.
