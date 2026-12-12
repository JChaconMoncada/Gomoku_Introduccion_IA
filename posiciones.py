# Casos de prueba: (nombre, filas, resultado esperado)
CASOS = [
 ('Inicial', ['.....','.....','.....','.....','.....'], '25 acciones legales; juega X'),
 ('Intermedia dispersa', ['.....','.O...','..X..','.....','.....'], 'Juega X; no terminal'),
 ('Victoria inmediata', ['OX...','.OX..','...X.','.....','O....'], 'X juega fila 4, col 5 y gana'),
 ('Bloqueo', ['XXX..','.O...','.....','.....','....O'], 'O bloquea en fila 1, col 4'),
 ('Amenaza abierta doble', ['O....','.....','.XXX.','.....','....O'], 'O no puede tapar ambos extremos'),
 ('Terminal: victoria diagonal', ['XOOO.','.X...','..X..','...X.','.....'], 'Gana X'),
 ('Límite: línea con hueco', ['O...O','.....','XX.XX','.....','..O.O'], 'No es victoria; X gana en fila 3, col 3'),
 ('Empate', ['XXOOX','OOXXO','XXOOX','OOXXO','XXOOX'], 'Terminal sin ganador'),
]
