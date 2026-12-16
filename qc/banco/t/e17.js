// ESTRÉS 17 · la planilla con el historial REAL de Drive (avance-torre.json de cada torre, copiado al banco en /reales/ el 2-nov-2026):
// EZ-T08 (lo que vio Liz), EZ-T58 (la que cargó Christian hoy), SR-T04 (nombres mezclados) y SB-D-08 (A07 y A7). En cada una:
// ningún apartamento con historial se pierde ni se repite, salen la PB y del 1 al 15 (o más), y el gris es el último % del archivo.
// Se corre en inspeccion.html?prueba=1 a 375×812.
localStorage.setItem('garmel_rol', 'inspector'); localStorage.setItem('garmel_clave_envio', 'qc'); localStorage.setItem('garmel_reports_list', '[]');
const limpiar = () => Object.keys(localStorage).filter(k => /^garmel_planilla_/.test(k)).forEach(k => localStorage.removeItem(k));
await Q.relevo({ caido: false, fallar: [], lento: 0, colgar: 0, perder: false, borrar: true });
const sel = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); e.dispatchEvent(new Event('input', { bubbles: true })); };
const E = () => _plEstado();
const TORRES = [['EZ', 'T-08', 'Convenio Bielorrusos'], ['EZ', 'T-58', 'Convenio Bielorrusos'], ['SR', 'T-04', 'Convenio Rusos'], ['SB', 'D-08', 'Convenio Chinos']];
for (const [sector, torre, conv] of TORRES) {
  const real = await (await fetch('/reales/' + sector + '-' + torre + '.json?' + Date.now())).json();
  const informes = {}; Object.keys(real.informes || {}).filter(k => k !== 'TORRE').forEach(k => { informes[k] = real.informes[k]; });
  await Q.relevo({ sembrarAvance: { sector, torre, prueba: true, informes } });
  limpiar(); nuevoFormulario(); await esperar(300); setAmbito('apartamento'); await esperar(200);
  sel('fecha', new Date().toISOString().slice(0, 10)); sel('convenio', conv); sel('torre', torre); await esperar(400);
  { const ins = document.querySelector('.inspector-select'); Q.elegir(ins, [...ins.options].map(o => o.value).filter(Boolean)[0]); await esperar(300); }
  if (!document.querySelector('#estatus .ck-lbl.on')) [...document.querySelectorAll('#estatus .ck-lbl')].find(l => /progreso/.test(l.textContent)).click();
  abrirPlanilla(); await hasta(() => E().P && E().P.origenPrev === 'del archivo', 15000); await esperar(250);
  const P = E().P, keys = P.aptos.map(x => x.k), hist = Object.keys(informes);
  // En la T-04 (letra + piso desde el 2-nov) «C7» del piso 7 se empalma como C07: cuenta como el mismo apartamento.
  // v217: en la D-08 la lista va piso + letra, como la señalética: «A07» y «A7» del piso 7 son el 7A.
  const alias = k => { const m = k.match(/^P(\d{2})A([A-J])0*(\d+)$/); if (!m || +m[3] !== +m[1]) return k;
    return torre === 'D-08' ? 'P' + m[1] + 'A' + (+m[3]) + m[2] : 'P' + m[1] + 'A' + m[2] + String(+m[3]).padStart(2, '0'); };
  // Desde el relevo r86 (9-nov) el archivo guarda la clave sin ceros (P10AC9) y la planilla la arma con el nombre escrito (P10AC09):
  // se comparan sin ceros.
  const sc = k => String(k).replace(/([A-Z])0+(?=\d)/g, '$1'), ksc = keys.map(sc);
  const perdidos = hist.filter(k => keys.indexOf(k) < 0 && keys.indexOf(alias(k)) < 0 && ksc.indexOf(sc(k)) < 0), dup = keys.filter((k, i) => keys.indexOf(k) !== i);
  const maxHist = Math.max(...hist.map(k => +k.slice(1, 3)));
  const viejasQueQuedan = torre === 'T-04' || torre === 'D-08' ? keys.filter(k => k !== alias(k)) : [];
  ok('E17 ' + sector + '-' + torre + ' · Los ' + hist.length + ' apartamentos con historial están todos, sin repetidos ni con su nombre viejo', !perdidos.length && !dup.length && !viejasQueQuedan.length, 'perdidos ' + perdidos.join(',') + ' · repetidos ' + dup.join(',') + ' · viejos ' + viejasQueQuedan.slice(0, 5).join(','));
  ok('E17 ' + sector + '-' + torre + ' · Pisos de la PB al ' + Math.max(15, maxHist), P.pisoMin === 0 && P.pisos === Math.max(15, maxHist), P.pisoMin + '–' + P.pisos);
  // El gris: para cada apartamento con historial, cada % del archivo es lo que muestra como anterior.
  const malos = []; hist.forEach(k => { const pc = (informes[k] || {}).pcts || {}; Object.keys(pc).forEach(c => { const pk = E().P.prev[k] ? k : alias(k); if (E().P.prev[pk] && E().P.prev[pk].pcts && E().P.prev[pk].pcts[c] !== pc[c] && E().P.prev[pk].nro === informes[k].nro) malos.push(k + ' ' + c); }); });
  ok('E17 ' + sector + '-' + torre + ' · El gris de cada casilla es el último % del archivo', !malos.length, malos.slice(0, 5).join(', '));
  // 11-nov: el gris tiene que llegar a la FILA (la clave con que se pinta), no solo estar en P.prev con otra clave.
  const sinGris = hist.filter(k => { const x = P.aptos.find(y => y.k === k || y.k === alias(k) || sc(y.k) === sc(k)); return !x || !E().P.prev[x.k] || !E().P.prev[x.k].pcts; });
  ok('E17 ' + sector + '-' + torre + ' · Cada apartamento con historial muestra su gris en su fila', !sinGris.length, sinGris.length + ' sin gris: ' + sinGris.slice(0, 6).join(','));
  const porPiso = p => P.aptos.filter(x => x.p === p).map(x => x.a).join(',');
  const muestra = sector === 'EZ' ? 'A1,A2,B1,B2' : sector === 'SR' ? 'A07,B07,C07,D07,E07,F07,G07,H07,I07,J07' : '7A,7B,7C,7D,7E,7F,7G,7H';
  const p7 = porPiso(7).split(',').filter(a => muestra.split(',').indexOf(a) >= 0).join(',');
  ok('E17 ' + sector + '-' + torre + ' · El piso 7 trae su juego completo (' + muestra + ')', p7 === muestra, porPiso(7));
  ok('E17 ' + sector + '-' + torre + ' · Un piso sin informe (el 14) también trae su juego', porPiso(14).split(',').length >= muestra.split(',').length, porPiso(14));
  cerrarPlanilla(); await esperar(200);
}
nuevoFormulario(); localStorage.setItem('garmel_reports_list', '[]'); limpiar();
