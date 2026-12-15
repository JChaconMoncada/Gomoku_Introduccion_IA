# Casos de prueba: (nombre, filas, descripción, condición verificable)
CASOS = [
    (
        "Inicial",
        [".....", ".....", ".....", ".....", "....."],
        "25 acciones legales; juega X",
        {"tipo": "legal", "turno": "X", "acciones": 25},
    ),
    (
        "Intermedia dispersa",
        [".....", ".O...", "..X..", ".....", "....."],
        "Juega X; no terminal",
        {"tipo": "legal", "turno": "X"},
    ),
    (
        "Victoria inmediata",
        ["OX...", ".OX..", "...X.", ".....", "O...."],
        "X juega fila 4, col 5 y gana",
        {"tipo": "jugada_ganadora", "jugada": (3, 4), "ganador": "X"},
    ),
    (
        "Bloqueo",
        ["XXX..", ".O...", ".....", ".....", "....O"],
        "O bloquea en fila 1, col 4",
        {"tipo": "jugada_exacta", "jugada": (0, 3)},
    ),
    (
        "Amenaza abierta doble",
        ["O....", ".....", ".XXX.", ".....", "....O"],
        "O no puede tapar ambos extremos",
        {"tipo": "victoria_forzada", "ganador": "X"},
    ),
    (
        "Terminal: victoria diagonal",
        ["XOOO.", ".X...", "..X..", "...X.", "....."],
        "Gana X",
        {"tipo": "terminal", "ganador": "X"},
    ),
    (
        "Límite: línea con hueco",
        ["O...O", ".....", "XX.XX", ".....", "..O.O"],
        "No es victoria; X gana en fila 3, col 3",
        {"tipo": "jugada_ganadora", "jugada": (2, 2), "ganador": "X"},
    ),
    (
        "Empate",
        ["XXOOX", "OOXXO", "XXOOX", "OOXXO", "XXOOX"],
        "Terminal sin ganador",
        {"tipo": "terminal", "ganador": None},
    ),
]
