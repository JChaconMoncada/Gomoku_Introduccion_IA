| Herramienta | Tarea | Propuesta | Modificación del equipo | Verificación |
| --- | --- | --- | --- | --- |
| Claude | Código base | Apoyo para el motor, la interfaz y los experimentos. | Se adaptó el código a las reglas y necesidades del equipo. | Revisión de los casos definidos. |
| Copilot SDK en VS Code | DLS y métricas | Contar estados por nivel hasta un límite configurable; apoyar las pruebas de los agentes. | Se integró el conteo DLS de Ángel, junto con validaciones y estadísticas temporales en el duelo. | `python -m unittest -v`: 4 pruebas aprobadas; suite de comparación sin incidencias. |

La IA generativa apoyó el desarrollo; no decide jugadas durante la partida ni se consulta un LLM o motor externo.

Decisiones técnicas del equipo:
- Mantener legales todas las casillas vacías, sin filtro por cercanía.
- Usar DLS solo para contar estados hasta un límite; no decide jugadas.
