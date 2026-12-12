// Reglas compartidas por todos los agentes. Los estados son inmutables.
const N = 5, VENTANAS = [];
for (let f = 0; f < N; f++) for (let c = 0; c < N; c++)
  for (const [df, dc] of [[0,1],[1,0],[1,1],[1,-1]]) {
    const ff = f + 3*df, cc = c + 3*dc;
    if (ff < N && cc >= 0 && cc < N) VENTANAS.push([0,1,2,3].map(i => [f+df*i, c+dc*i]));
  }
const otro = j => j === 'X' ? 'O' : 'X';
const crear = (t, turno) => Object.freeze({ tablero: Object.freeze(t.map(r => Object.freeze([...r]))), turno });
const estadoInicial = () => crear(Array.from({length: N}, () => Array(N).fill('.')), 'X');
function desdeFilas(filas) {
  if (!Array.isArray(filas) || filas.length !== N || !filas.every(r => /^[XO.]{5}$/.test(r)))
    throw new Error('Se esperan 5 filas de 5 caracteres (X, O o .)');
  const t = filas.map(r => [...r]), n = j => t.flat().filter(x => x === j).length;
  const d = n('X') - n('O');
  if (d !== 0 && d !== 1) throw new Error('Cantidad de fichas inalcanzable');
  return crear(t, d ? 'O' : 'X');
}
function ganador({tablero: t}) {
  for (const v of VENTANAS) {
    const [a, ...r] = v.map(([f, c]) => t[f][c]);
    if (a !== '.' && r.every(x => x === a)) return a;
  }
  return null;
}
const vacias = ({tablero}) => tablero.flatMap((r, f) => r.flatMap((x, c) => x === '.' ? [[f, c]] : []));
// Orden fijo por filas: sirve como desempate determinista.
const jugadasLegales = e => ganador(e) ? [] : vacias(e);
const esTerminal = e => jugadasLegales(e).length === 0;
function aplicar(e, [f, c]) {
  if (ganador(e) || e.tablero[f]?.[c] !== '.') throw new Error('Jugada ilegal');
  const t = e.tablero.map(r => [...r]);
  t[f][c] = e.turno;
  return crear(t, otro(e.turno));
}
