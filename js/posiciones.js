const CASOS = [
 {nombre:'Inicial', filas:['.....','.....','.....','.....','.....'], esperado:'25 acciones legales; juega X'},
 {nombre:'Intermedia dispersa', filas:['.....','.O...','..X..','.....','.....'], esperado:'Juega X; no terminal'},
 {nombre:'Victoria inmediata', filas:['OX...','.OX..','...X.','.....','O....'], esperado:'X juega fila 4, col 5 y gana'},
 {nombre:'Bloqueo', filas:['XXX..','.O...','.....','.....','....O'], esperado:'O bloquea en fila 1, col 4'},
 {nombre:'Amenaza abierta doble', filas:['O....','.....','.XXX.','.....','....O'], esperado:'O no puede tapar ambos extremos'},
 {nombre:'Terminal: victoria diagonal', filas:['XOOO.','.X...','..X..','...X.','.....'], esperado:'Gana X'},
 {nombre:'Límite: línea con hueco', filas:['O...O','.....','XX.XX','.....','..O.O'], esperado:'No es victoria; X gana en fila 3, col 3'},
 {nombre:'Empate', filas:['XXOOX','OOXXO','XXOOX','OOXXO','XXOOX'], esperado:'Terminal sin ganador'},
];
