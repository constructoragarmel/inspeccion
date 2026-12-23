// TANDA 146 · Servicios, SHA y urbanismo, v219 (23-dic-2026): lo que comparten con obra. Corre en servicios.html, sha.html y
// urbanismo.html (?prueba=1), a 375×812, con el relevo falso.
// 1 la versión viaja · 2 y no marca «editado» · 3 la fecha escrita · 4 cada control con nombre · 5 la fila agregada toma el suyo
const pagina = /sha\.html/.test(location.pathname) ? 'sha' : /urbanismo\.html/.test(location.pathname) ? 'urbanismo' : 'servicios';
localStorage.setItem('garmel_clave_envio', 'qc'); localStorage.setItem(CLAVE_LISTA, '[]'); Q.aceptar = true;
await Q.relevo({ borrar: true, tipos: ['inspeccion', 'servicios', 'sha', 'urbanismo'], caido: false, fallar: [], lento: 0, colgar: 0, cortar: 0, perder: false });
const opciones = s => [...s.options].map(o => o.value).filter(v => v && v !== 'ZONA'), d2 = n => String(n).padStart(2, '0'), iso = d => d.getFullYear() + '-' + d2(d.getMonth() + 1) + '-' + d2(d.getDate());
nuevoInforme(); await esperar(200); const s = $('#sector'); if (s && !s.value) { Q.elegir(s, opciones(s)[0]); await esperar(100); }
const c = $('#convenio'); if (c && !c.value) { Q.elegir(c, opciones(c).includes('Convenio Bielorrusos') ? 'Convenio Bielorrusos' : opciones(c)[0]); await esperar(100); }
Q.elegir($('#torre'), opciones($('#torre'))[0]); await esperar(250); if ($('#aviso-historial .no')) $('#aviso-historial .no').click();
Q.elegir($('#inspectores select'), INSPECTORES_DB[0]); if (pagina === 'sha') Q.elegir($('#estatus'), opciones($('#estatus'))[0]); Q.escribir($('#obs_general'), 'uno');
const it = $('.srv .item'), sid = it.closest('.srv').id.replace('srv-', ''); if (it.closest('.cuerpo').hidden) plegar(sid);
if (pagina === 'urbanismo') Q.escribir(it.querySelector('.hoy') || it.querySelector('.cant'), '10'); else marcarSN(it.querySelector('.sino').children[0], 'SI');
await esperar(100); guardar(false); const id = idActual; await enviar(); await esperar(400);
const env = await Q.envios(), de = () => listaGuardada().find(x => x.id === id) || {};
ok('1 · La versión viaja en el informe', env.length === 1 && env[0].datos.app === APP_VERSION && /^v\d+$/.test(APP_VERSION), env.length + ' ' + (env[0] || { datos: {} }).datos.app);
guardar(false); await esperar(100); const x = de();
ok('2 · Y no lo marca como editado', !!x.enviado && !x.editadoTras && _huellaInforme(Object.assign({ app: 'v1' }, x)) === _huellaInforme(x) && _huellaEnvio(Object.assign({ app: 'v1' }, x), []) === _huellaEnvio(x, []));
nuevoInforme(); await esperar(600); const h1 = $('#fecha-grande').textContent; Q.elegir($('#fecha'), iso(new Date(Date.now() - 5 * 864e5))); await esperar(100); $('#fecha').dispatchEvent(new Event('input', { bubbles: true })); const h2 = $('#fecha-grande').textContent;
ok('3 · La fecha, escrita y grande', / · hoy$/.test(h1) && /no\ses\shoy/.test(h2) && parseFloat(getComputedStyle($('#fecha-grande')).fontSize) >= 17, h1 + ' | ' + h2);
await esperar(500);
const sin = $$('input:not([type=hidden]),select,textarea').filter(e => e.type !== 'checkbox' && !e.getAttribute('aria-label') && !(e.labels && e.labels.length) && !e.title), bt = $$('.item .sino button').map(e => e.getAttribute('aria-label') || '');
ok('4 · Cada control tiene nombre, y SÍ, NO, B, R… dicen de qué partida', !sin.length && bt.length > 9 && bt.every(t => / · ./.test(t)), sin.length + ' sin nombre: ' + sin.slice(0, 5).map(e => e.id || e.className || e.placeholder) + ' · ' + bt[0]);
const ag = $$('.srv button').find(e => /Agregar (ítem|partida)/.test(e.textContent)); if (ag) { const n0 = $$('.item').length; ag.click(); await esperar(600); const nu = $$('.item').find(e => e.dataset.fijo === '0' && e.querySelector('.nombre-libre')), inp = nu && nu.querySelector('.nombre-libre');
  if (inp) { Q.escribir(inp, 'Prueba QC'); inp.dispatchEvent(new Event('change', { bubbles: true })); await esperar(500); }
  ok('5 · La fila agregada toma el nombre que se le escribe', !!inp && /Prueba QC/.test((nu.querySelector('.sino button') || nu.querySelector('textarea')).getAttribute('aria-label')), n0 + '→' + $$('.item').length + ' ' + (nu ? (nu.querySelector('.sino button') || {}).outerHTML : 'sin fila')); }
else ok('5 · Esta página no agrega filas', true);
