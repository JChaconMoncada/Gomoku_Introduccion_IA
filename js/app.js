// Interfaz y experimentos. No contiene lógica de decisión.
const $ = id => document.getElementById(id);
let estado = estadoInicial(), caso = CASOS[0], filas = [], reloj, rng;
const mulberry32 = a => () => { let t = a += 0x6D2B79F5; t = Math.imul(t ^ t>>>15, t|1); t ^= t + Math.imul(t ^ t>>>7, t|61); return ((t ^ t>>>14) >>> 0) / 4294967296; };
const prof = () => $('prof').value === 'completa' ? Infinity : +$('prof').value;
const texto = j => j ? `f${j[0]+1} c${j[1]+1}` : '-';

function decidir(nombre, e, p, azar) {
  if (p === Infinity && nombre !== 'aleatorio' && vacias(e).length > 10)
    throw new Error('Búsqueda completa: solo con 10 casillas vacías o menos');
  const t0 = performance.now();
  const r = Agentes[nombre](e, {profundidad: p, rng: azar});
  return {...r, ms: performance.now() - t0};
}
function pintar(aviso) {
  const g = ganador(estado);
  $('estado').textContent = aviso || (g ? `Gana ${g}` : esTerminal(estado) ? 'Empate' : `Turno de ${estado.turno}`);
  $('tablero').replaceChildren(...estado.tablero.flatMap((r, f) => r.map((x, c) => {
    const b = document.createElement('button');
    b.textContent = x === '.' ? '' : x; b.className = x;
    b.ariaLabel = `fila ${f+1}, columna ${c+1}: ${x === '.' ? 'vacía' : x}`;
    b.onclick = () => {
      const ia = $('agente').value !== 'humano' && estado.turno !== $('lado').value;
      if (x !== '.' || ia || esTerminal(estado)) return;
      estado = aplicar(estado, [f, c]); pintar(); turnoIA();
    };
    return b;
  })));
}
function turnoIA() {
  clearTimeout(reloj);
  const a = $('agente').value;
  if (a === 'humano' || estado.turno === $('lado').value || esTerminal(estado)) return;
  reloj = setTimeout(() => {
    try {
      const r = decidir(a, estado, prof(), rng);
      estado = aplicar(estado, r.jugada); pintar();
      $('metricas').textContent = `Agente: ${a}\nJugada: ${texto(r.jugada)}\nValor: ${r.valor ?? '-'}\nNodos: ${r.nodos}\nPodas: ${r.podas}\nTiempo: ${r.ms.toFixed(2)} ms`;
    } catch (err) { pintar(err.message); }
  }, 50);
}
function cargar(c) {
  clearTimeout(reloj);
  try { estado = c ? desdeFilas(c.filas) : estadoInicial(); caso = c || CASOS[0]; } catch (err) { return pintar(err.message); }
  rng = mulberry32(+$('semilla').value); $('metricas').textContent = 'Sin decisiones todavía.'; pintar(); turnoIA();
}
function tabla(datos) {
  filas = datos;
  const t = document.createElement('table'), cols = Object.keys(datos[0] || {});
  for (const [i, d] of [null, ...datos].entries()) {
    const tr = t.insertRow();
    for (const k of cols) tr.insertCell().textContent = i ? d[k] : k;
  }
  $('salida').replaceChildren(t);
}
// Mediana de 3 ejecuciones, sin pintar la interfaz entre ellas.
function medir(nombre, e, p) {
  const rs = [1,2,3].map(() => decidir(nombre, e, p)).sort((a, b) => a.ms - b.ms);
  return rs[1];
}
function comparar(lista) {
  const out = [];
  for (const {nombre, e, esperado} of lista) {
    let base;
    for (const agente of ['minimax', 'alfabeta']) {
      const r = medir(agente, e, prof());
      base ??= r.nodos;
      out.push({estado: nombre, profundidad: $('prof').value, agente, acciones: jugadasLegales(e).length,
        jugada: texto(r.jugada), valor: r.valor, nodos: r.nodos, podas: r.podas, tiempo_ms: r.ms.toFixed(2),
        reduccion_pct: agente === 'alfabeta' ? (100 * (1 - r.nodos / base)).toFixed(1) : '', esperado});
    }
  }
  tabla(out);
}
function partidas() {
  const a = $('agente').value;
  if (!['minimax', 'alfabeta'].includes(a)) throw new Error('Elige Minimax o Alfa-beta como rival');
  const out = [...Array(10).keys()].map(i => {
    const lado = i < 5 ? 'X' : 'O', semilla = +$('semilla').value + i, azar = mulberry32(semilla);
    let e = estadoInicial();
    while (!esTerminal(e)) e = aplicar(e, decidir(e.turno === lado ? a : 'aleatorio', e, prof(), azar).jugada);
    const g = ganador(e);
    return {agente: a, profundidad: $('prof').value, lado, semilla, resultado: !g ? 'empate' : g === lado ? 'victoria' : 'derrota'};
  });
  tabla(out);
  $('salida').prepend(['victoria','empate','derrota'].map(k => { const n = out.filter(o => o.resultado === k).length; return `${k}: ${n} (${n*10}%)`; }).join(', '));
}
const lento = fn => () => { $('salida').textContent = 'Calculando…'; setTimeout(() => { try { fn(); } catch (err) { $('salida').textContent = err.message; } }, 30); };

CASOS.forEach((c, i) => $('caso').add(new Option(c.nombre, i)));
$('caso').onchange = () => cargar(CASOS[$('caso').value]);
$('json').onchange = async ev => {
  try { cargar(JSON.parse(await ev.target.files[0].text())); } catch (err) { pintar(err.message); }
};
$('reiniciar').onclick = () => cargar();
$('lado').onchange = $('agente').onchange = turnoIA;
$('comparar').onclick = lento(() => comparar([{nombre: 'actual', e: estado, esperado: ''}]));
$('casos').onclick = lento(() => comparar(CASOS.map(c => ({...c, e: desdeFilas(c.filas)}))));
$('partidas').onclick = lento(partidas);
$('explorar').onclick = lento(() => {
  const r = explorar(estado, Math.min(prof(), 3));
  tabla(r.porNivel.map((nodos, nivel) => ({nivel, nodos, maxProfundidad: r.maxProfundidad})));
});
$('csv').onclick = () => {
  if (!filas.length) return;
  const q = v => `"${String(v ?? '').replaceAll('"', '""')}"`;
  const csv = [Object.keys(filas[0]), ...filas.map(Object.values)].map(r => r.map(q).join(',')).join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([csv], {type: 'text/csv'})); a.download = 'resultados.csv'; a.click();
};
cargar();
