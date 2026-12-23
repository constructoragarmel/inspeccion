// TANDA 145 · Obra, v219 (23-dic-2026): entrar a la planilla sin recorrer el formulario. Corre en inspeccion.html?prueba=1, a 375×812,
// en un navegador de verdad, con el relevo falso.
// 1 el botón, arriba · 2-4 la hoja de entrada · 5-6 lo que recuerda y lo que no · 7 con todo puesto, abre directo · 8 la torre ya
// elegida no se cambia ahí · 9-11 desde el menú (?planilla=1): el informe a medias no se toca, y la planilla a medias se reabre ·
// 12 la versión viaja y no marca «editado» · 13 la fecha escrita · 14 cada control con su nombre · 15 la descripción con comillas
localStorage.clear(); await Q.relevo({ borrar: true, caido: false, fallar: [], lento: 0, colgar: 0, cortar: 0, perder: false });
elegirRol('inspector'); await esperar(200); localStorage.setItem('garmel_clave_envio', 'qc'); Q.aceptar = true;
const put = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
const cambia = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('change')); };
const hoy = _iso192(new Date()), viejo = _iso192(new Date(Date.now() - 7 * 864e5)), E = () => window._plEstado(), abierta = () => !!(E().P && !$('#planilla').hidden);
const cierra = async () => { cerrarPlanilla(); await esperar(750); };
nuevoFormulario(); await esperar(400); scrollTo(0, 0);
const b = $('#btn-planilla').getBoundingClientRect();
ok('1 · «Planilla de la torre» se ve al abrir, sin bajar', b.top > 0 && b.bottom < innerHeight / 2 && b.height >= 44 && b.width > 280, Math.round(b.top) + '-' + Math.round(b.bottom));
Q.dialogos = []; $('#btn-planilla').click(); await esperar(100);
ok('2 · Con la cabecera vacía abre la hoja, sin alertas, con la fecha de hoy', !!$('#pl-entrada') && !Q.dialogos.length && /· hoy$/.test($('#pe-dia').textContent), $('#pe-dia').textContent);
$('#pe-abrir').click(); await esperar(100);
ok('3 · Dice lo que falta y no abre', /sector.*torre.*inspector.*estatus/.test($('#pe-falta').textContent) && !abierta(), $('#pe-falta').textContent);
cambia('pe-sector', 'Convenio Chinos'); const nCh = $('#pe-torre').options.length; cambia('pe-sector', 'Convenio Bielorrusos'); const nBi = $('#pe-torre').options.length;
cambia('pe-torre', 'T-07'); const insp = $('#pe-insp').options[1].value; cambia('pe-insp', insp); $$('.pe-est button')[1].click();
const est = $('.pe-est button[aria-pressed="true"]').dataset.v; $('#pe-abrir').click(); await hasta(() => abierta(), 5000); await esperar(500);
ok('4 · Solo ofrece las torres del sector, y abre con lo elegido', nCh < 15 && nBi > 20 && nCh !== nBi && abierta() && E().P.torre === 'T-07' && E().P.cab.fecha === hoy && E().P.cab.inspectores[0] === insp && E().P.cab.estatus.join() === est && !$('#pl-entrada'), nCh + '/' + nBi + ' ' + E().P.torre);
const cab = $('#planilla .pl-fecha'), px = parseFloat(getComputedStyle(cab).fontSize), txt = cab.textContent; await cierra();
nuevoFormulario(); await esperar(400); $('#torre').value || $('#btn-planilla').click(); await esperar(150);
ok('5 · La próxima vez propone sector e inspector, pero no la torre', !!$('#pl-entrada') && $('#pe-sector').value === 'Convenio Bielorrusos' && $('#pe-insp').value === insp && !$('#pe-torre').value, $('#pe-sector').value + '|' + $('#pe-torre').value);
cambia('pe-torre', 'T-07'); const mismo = ($('.pe-est [aria-pressed="true"]') || { dataset: {} }).dataset.v;
ok('6 · Si es la misma torre, propone también su estatus', mismo === est, mismo);
$('#pe-abrir').click(); await hasta(() => abierta(), 5000); await esperar(500); await cierra(); $('#btn-planilla').click(); await esperar(700);
ok('7 · Con la cabecera completa abre directo', abierta() && !$('#pl-entrada')); await cierra();
Q.elegir($('.inspector-select'), ''); await esperar(50); $('#btn-planilla').click(); await esperar(100);
ok('8 · Si el formulario ya tiene torre, en la hoja no se cambia', !!$('#pl-entrada') && $('#pe-torre').disabled && $('#pe-torre').value === 'T-07'); $('#pe-form').click();

// Desde el menú, en otra ventana del mismo teléfono: hay un informe a medias.
nuevoFormulario(); await esperar(300); setAmbito('apartamento');
const cabecera = async apto => { Q.elegir($('#convenio'), 'Convenio Bielorrusos'); Q.elegir($('#torre'), 'T-07'); await esperar(200); const i = $('.inspector-select'); Q.elegir(i, insp); Q.elegir($('#piso'), 'Piso 05'); put('apto', apto); if (!$('#estatus .ck-lbl.on')) $('#estatus .ck-lbl').click(); await esperar(600); const no = $('#aviso-anterior .no'); if (no) no.click(); put('ej_hito_acc_electricos_0', '4'); saveDraft(true); return $('#nro-display').textContent; };
const nro = await cabecera('A1'), antes = JSON.stringify(getSavedReports()), actual = localStorage.getItem('garmel_actual');
const marco = async () => { const f = document.createElement('iframe'); f.style.cssText = 'position:fixed;left:0;top:0;width:375px;height:812px'; f.src = 'inspeccion.html?planilla=1&prueba=1'; document.body.appendChild(f); await new Promise(r => f.onload = r); f.contentWindow.confirm = () => true; f.contentWindow.alert = () => {}; return f; };
let f = await marco(); await hasta(() => f.contentDocument.getElementById('pl-entrada'), 5000); await esperar(1500);
ok('9 · Desde el menú sale la hoja, y el informe a medias no se abre ni se toca', !!f.contentDocument.getElementById('pl-entrada') && !f.contentDocument.getElementById('apto').value && JSON.stringify(getSavedReports()) === antes && localStorage.getItem('garmel_actual') === actual);
f.contentDocument.getElementById('pe-form').click(); await esperar(300); await hasta(() => f.contentDocument.readyState === 'complete' && f.contentWindow._idEnEdicion !== undefined || (f.contentDocument.getElementById('apto') || {}).value, 6000); await hasta(() => (f.contentDocument.getElementById('apto') || {}).value === 'A1', 6000);
ok('10 · «Ir al formulario completo» lo recupera, y conserva el modo de prueba', f.contentDocument.getElementById('apto').value === 'A1' && f.contentWindow.location.search === '?prueba=1', f.contentWindow.location.search); f.remove();
const k = JSON.parse(localStorage.getItem('garmel_planilla_cab'));
localStorage.setItem('garmel_planilla_EZ|T-08', JSON.stringify({ est: { N: { P01A1: { [Object.keys(PARTIDAS)[0] + '_0']: 50 } }, C: {} }, dia: hoy }));
localStorage.setItem('garmel_planilla_abierta', JSON.stringify({ sector: 'EZ', torre: 'T-08', cab: { ambito: 'apartamento', convenio: 'Convenio Bielorrusos', torre: 'T-08', fecha: hoy, inspectores: [insp], estatus: k.estatus }, piso: 1 }));
f = await marco(); await hasta(() => f.contentWindow._plEstado && f.contentWindow._plEstado().P, 7000); await esperar(300); const P2 = f.contentWindow._plEstado().P;
ok('11 · Si quedó una planilla a medias, abre esa', !!P2 && P2.torre === 'T-08' && !f.contentDocument.getElementById('pl-entrada') && !/planilla=/.test(f.contentWindow.location.search), P2 && P2.torre); f.remove();
localStorage.removeItem('garmel_planilla_abierta'); localStorage.removeItem('garmel_planilla_EZ|T-08');

$('#claveEnvio').value = 'qc'; $('#btn-enviar-relevo').disabled = false; await enviarAlRelevo(); await esperar(300);
const env = (await Q.envios()).filter(e => e.numero === nro), i0 = getSavedReports().findIndex(x => x.nro === nro);
nuevoFormulario(); await esperar(200); loadDraftData(i0); await esperar(400); saveDraft(true); const g = getSavedReports().find(x => x.nro === nro);
ok('12 · La versión viaja en el informe, y reabrirlo no lo marca «editado»', env.length === 1 && env[0].datos.app === APP_VERSION && /^v\d+$/.test(APP_VERSION) && !!g.enviado && !g.editadoTras && _huellaEnvio(g, []) === _huellaEnvio(Object.assign({ app: 'v1' }, g), []), env.length + ' ' + (env[0] || { datos: {} }).datos.app);
nuevoFormulario(); await esperar(500); const h1 = $('#fecha-grande').textContent; Q.elegir($('#fecha'), viejo); $('#fecha').dispatchEvent(new Event('input', { bubbles: true })); await esperar(100); const h2 = $('#fecha-grande').textContent;
ok('13 · La fecha, escrita y grande: en la planilla y en el formulario', px >= 17 && /· hoy/.test(txt) && / · hoy$/.test(h1) && /no\ses\shoy/.test(h2), h1 + ' | ' + h2);
Q.elegir($('#fecha'), hoy); await esperar(500);
const ctl = $$('input:not([type=hidden]),select,textarea').filter(e => !e.closest('#planilla') && (e.offsetParent || e.type === 'file') && e.type !== 'checkbox' && !e.disabled);
const sin = ctl.filter(e => !e.getAttribute('aria-label') && !(e.labels && e.labels.length) && !e.title), ev = $$('.ev-btn').map(e => e.dataset.rid + e.getAttribute('aria-label')), torreL = $('#torre').getAttribute('aria-label');
ok('14 · Cada control tiene nombre, y B, R, M y N/A dicen de qué partida', !sin.length && ev.every(x => / · ./.test(x)) && new Set(ev).size === ev.length && torreL === 'Torre', sin.length + ' sin nombre: ' + sin.slice(0, 4).map(e => e.id || e.className) + ' · ' + torreL);
const pid = _hitosDelAmbito()[0].id; addRow(pid, 'Tubo de 1/2" <b>x</b>', '1', '1', ''); await esperar(100); const di = $$('[id^="desc_"]').pop();
ok('15 · La descripción con comillas de una fila agregada llega entera', di.value === 'Tubo de 1/2" <b>x</b>', di.value);
