// TANDA 142 · v217 (16-dic-2026): J-07, J-08 y D-08 de Simón Bolívar con la señalética del ministerio, piso + letra (1A a 1H en el
// piso 1). La inspectora del sector no tenía lista y la planilla arrancaba vacía; los informes de antes dicen «A01». En
// inspeccion.html?prueba=1, a 375×812, con el relevo falso.
// 1-2 el desplegable del piso 1 y del 10 · 3 el número del informe · 4 al cambiar de piso sigue la letra · 5 «A01» de antes es el
// 1A y algo fuera de la lista no sale · 6-7 la planilla de la J-08 con historial «A01» y «A10» lo pone en 1A y 10A, con su gris
// y sin repetir · 8 la J-09 no cambia · 9 nada se sale a 375 px.
localStorage.setItem('garmel_rol', 'inspector'); localStorage.setItem('garmel_clave_envio', 'qc'); localStorage.setItem('garmel_reports_list', '[]');
const limpiar = () => Object.keys(localStorage).filter(k => /^garmel_planilla_/.test(k)).forEach(k => localStorage.removeItem(k));
limpiar();
await Q.relevo({ caido: false, fallar: [], lento: 0, colgar: 0, perder: false, borrar: true });
const sel = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); e.dispatchEvent(new Event('input', { bubbles: true })); };
const visible = e => !!e && e.style.display !== 'none' && e.getBoundingClientRect().height > 0;
const opts = () => [...$('#apto-sel').options].map(o => o.value).filter(Boolean).join(',');
nuevoFormulario(); await esperar(300); setAmbito('apartamento'); await esperar(200);
sel('fecha', new Date().toISOString().slice(0, 10)); sel('convenio', 'Convenio Chinos'); await esperar(200);
sel('torre', 'J-07'); await esperar(300);
{ const ins = document.querySelector('.inspector-select'); Q.elegir(ins, [...ins.options].map(o => o.value).filter(Boolean)[0]); await esperar(300); }
sel('piso', 'Piso 01'); await esperar(150);
ok('1 · J-07, piso 1: desplegable con 1A a 1H', visible($('#apto-sel')) && !visible($('#apto')) && opts() === '1A,1B,1C,1D,1E,1F,1G,1H', opts());
sel('torre', 'D-08'); await esperar(300); sel('piso', 'Piso 10'); await esperar(150);
const d08 = opts(); sel('torre', 'J-08'); await esperar(300); sel('piso', 'Piso 15'); await esperar(150);
ok('2 · D-08 piso 10: 10A a 10H; J-08 piso 15: 15A a 15H', d08 === '10A,10B,10C,10D,10E,10F,10G,10H' && opts() === '15A,15B,15C,15D,15E,15F,15G,15H', d08 + ' · ' + opts());
sel('torre', 'J-07'); await esperar(300); sel('piso', 'Piso 03'); await esperar(150);
$('#apto-sel').value = '3C'; $('#apto-sel').dispatchEvent(new Event('change', { bubbles: true })); await esperar(200);
ok('3 · El número lleva piso y apartamento: …-J07-P03A3C-…', /^PRUEBA-SB-J07-P03A3C-\d{6}-/.test($('#nro-display').textContent), $('#nro-display').textContent);
sel('piso', 'Piso 07'); await esperar(150);
ok('4 · Con 3C elegido, pasar al piso 7 lo deja en 7C y el número lo sigue', $('#apto').value === '7C' && $('#apto-sel').value === '7C' && /-P07A7C-/.test($('#nro-display').textContent), $('#apto').value + ' · ' + $('#nro-display').textContent);
const b1 = { convenio: 'Convenio Chinos', torre: 'J-07', piso: 'Piso 01', apto: 'A01' }, b2 = Object.assign({}, b1, { apto: 'Z9' }), b3 = Object.assign({}, b1, { piso: 'Piso 10', apto: 'A10' });
const r1 = _revisarApto192('A01', _listaAptosDelPiso(APARTAMENTOS_POR_TORRE['SB|J-07'], 'Piso 01')), r3 = _revisarApto192('A10', _listaAptosDelPiso(APARTAMENTOS_POR_TORRE['SB|J-07'], 'Piso 10'));
ok('5 · «A01» de antes se corrige solo a 1A (y «A10» a 10A); «Z9» no sale', r1 && r1.normal === '1A' && r3 && r3.normal === '10A' && !_aptoMal192(b1) && !!_aptoMal192(b2) && !_aptoMal192(b3), JSON.stringify([r1, r3, !!_aptoMal192(b2)]));
// La planilla de la J-08 con historial escrito como antes
const inf = (pares) => { const s = {}; pares.forEach(([p, a, pc]) => { const k = 'P' + String(p).padStart(2, '0') + 'A' + a; s[k] = { nro: 'PRUEBA-SB-J08-' + k + '-261103-EN', fecha: '2026-11-03', piso: 'Piso ' + String(p).padStart(2, '0'), apto: a, pcts: { '3.01': pc } }; }); return s; };
await Q.relevo({ sembrarAvance: { sector: 'SB', torre: 'J-08', prueba: true, informes: inf([[1, 'A01', 40], [1, 'D01', 60], [10, 'A10', 80], [2, 'A2', 30]]) } });
limpiar(); nuevoFormulario(); await esperar(300); setAmbito('apartamento'); await esperar(200);
sel('fecha', new Date().toISOString().slice(0, 10)); sel('convenio', 'Convenio Chinos'); sel('torre', 'J-08'); await esperar(400);
{ const ins = document.querySelector('.inspector-select'); Q.elegir(ins, [...ins.options].map(o => o.value).filter(Boolean)[0]); await esperar(300); }
if (!document.querySelector('#estatus .ck-lbl.on')) [...document.querySelectorAll('#estatus .ck-lbl')].find(l => /progreso/.test(l.textContent)).click();
const E = () => _plEstado();
abrirPlanilla(); await hasta(() => E().P && E().P.origenPrev === 'del archivo' && !!$('#pl-cuerpo .pl-g, #pl-cuerpo .pl-piso, #pl-cuerpo .pl-lead'), 15000); await esperar(250);
const P = E().P, delPiso = p => P.aptos.filter(x => x.p === p).map(x => x.a).join(',');
ok('6 · La planilla de la J-08 arranca con los 8 de cada piso: 1A…1H en el 1, 10A…10H en el 10, 15A…15H en el 15, sin nombres viejos',
   delPiso(1) === '1A,1B,1C,1D,1E,1F,1G,1H' && delPiso(10) === '10A,10B,10C,10D,10E,10F,10G,10H' && delPiso(15) === '15A,15B,15C,15D,15E,15F,15G,15H' && delPiso(2) === '2A,2B,2C,2D,2E,2F,2G,2H',
   '1: ' + delPiso(1) + ' · 2: ' + delPiso(2) + ' · 10: ' + delPiso(10));
const g = k => (E().P.prev[k] && E().P.prev[k].pcts || {})['3.01'];
ok('7 · El gris de «A01», «D01», «A2» y «A10» llega a 1A, 1D, 2A y 10A', g('P01A1A') === 40 && g('P01A1D') === 60 && g('P02A2A') === 30 && g('P10A10A') === 80 && !E().P.prev['P01AA01'], JSON.stringify(Object.keys(E().P.prev)));
const sale = document.documentElement.scrollWidth > innerWidth + 1 || $('#planilla').scrollWidth > innerWidth + 1;
cerrarPlanilla(); await esperar(150);
sel('torre', 'J-09'); await esperar(300); sel('piso', 'Piso 03'); await esperar(150);
ok('8 · La J-09 sigue con la nomenclatura del plano', opts() === 'E11,E12,D11,D12,A1,A2,C1,C2', opts());
ok('9 · A ' + innerWidth + ' px nada se sale (formulario y planilla)', !sale && document.documentElement.scrollWidth <= innerWidth + 1);
nuevoFormulario(); localStorage.setItem('garmel_reports_list', '[]'); limpiar();
