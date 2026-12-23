// TANDA 143 · Obra, v218 (23-dic-2026): «enviado», «guardado» y «borrar» dicen la verdad. Corre en inspeccion.html?prueba=1, a
// 375×812, en un navegador de verdad (fotos e IndexedDB), con el relevo falso.
// 1-2 tras un corte: lo mismo no se repite, lo corregido sí viaja · 3 lo escrito mientras se envía queda «editado después» y se
// reenvía · 4-5 la foto agregada sola a un enviado cuenta; lo ya enviado, sin tocar, no · 6-7 fotos que no se pueden leer · 8
// memoria llena · 9 «Borrar» quita el que dice aunque la lista se corra · 10-11 dos ventanas · 12-13 la planilla con fecha vieja
localStorage.clear(); await Q.relevo({ borrar: true, caido: false, fallar: [], lento: 0, colgar: 0, cortar: 0, perder: false });
Object.keys(_cortes).forEach(k => delete _cortes[k]);
elegirRol('inspector'); await esperar(200); localStorage.setItem('garmel_clave_envio', 'qc'); Q.aceptar = true;
const put = (id, v) => { const e = document.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
const sel = (id, v) => { const e = document.getElementById(id); Q.elegir(e, v); e.dispatchEvent(new Event('input', { bubbles: true })); };
const d0 = new Date(), hoy = _iso192(d0), viejo = _iso192(new Date(d0.getTime() - 7 * 864e5));
const cabecera = async (apto) => {
  Q.aceptar = true; nuevoFormulario(); await esperar(250); setAmbito('apartamento'); sel('fecha', hoy); sel('convenio', 'Convenio Bielorrusos'); sel('torre', 'T-07'); await esperar(150);
  const o = [...$('#empresa').options].map(x => x.value).filter(Boolean); if (!$('#empresa').value) sel('empresa', o[0]);
  const i = $('.inspector-select'); Q.elegir(i, [...i.options].map(x => x.value).filter(Boolean)[0]);
  sel('piso', 'Piso 05'); put('apto', apto); if (!$('#estatus .ck-lbl.on')) $('#estatus .ck-lbl').click();
  await esperar(700); const no = $('#aviso-anterior .no'); if (no) no.click();
  put('pr_hito_acc_electricos_0', '8'); put('ej_hito_acc_electricos_0', '4'); saveDraft(true); return $('#nro-display').textContent;
};
const lista = () => getSavedReports(), de = n => lista().find(b => b.nro === n) || {}, enviosDe = async n => (await Q.envios()).filter(e => e.numero === n);
const mandar = async () => { $('#claveEnvio').value = 'qc'; $('#btn-enviar-relevo').disabled = false; await enviarAlRelevo(); await esperar(200); };
const ej = e => e.datos.partidas.hito_acc_electricos[0].ej, hito = _hitosDelAmbito()[0].id;
const poner = async (fi, s) => { loadFoto(hito, fi, { files: [await Q.foto(900, 700, s)] }); await hasta(() => /^data:/.test(($('#fimg_' + hito + '_' + fi) || {}).src || ''), 8000); await esperar(150); };
const PLAZO = PLAZO_ENVIO_MS, RE = _REINTENTO_EXISTE_MS; _REINTENTO_EXISTE_MS = 300;
// El envío llega a Drive, la respuesta no, y tampoco hay señal para preguntar.
const conCorte = async () => { await Q.relevo({ colgar: 1.5, cortar: 1 }); const p = mandar(); await esperar(700); await Q.relevo({ caido: true }); await p; await Q.relevo({ caido: false, colgar: 0, cortar: 0 }); };

let n = await cabecera('A1'); await conCorte(); const pend1 = !de(n).enviado, c1 = (await enviosDe(n)).length;
await mandar();
ok('1 · Corte y reenvío sin cambios: reconoce que ya llegó y no lo repite', pend1 && c1 === 1 && !!de(n).enviado && (await enviosDe(n)).length === 1, 'pendiente=' + pend1 + ' envíos=' + (await enviosDe(n)).length);
n = await cabecera('A2'); await conCorte(); put('ej_hito_acc_electricos_0', '7'); saveDraft(true); await mandar();
{ const e = await enviosDe(n); ok('2 · Corte, corrección y reenvío: la corrección viaja', e.length === 2 && ej(e[1]) === '7' && !!de(n).enviado && !de(n).editadoTras, 'envíos=' + e.length + ' ej=' + e.map(ej)); }

n = await cabecera('B1'); await Q.relevo({ colgar: 2 }); { const p = mandar(); await esperar(800); put('ej_hito_acc_electricos_0', '6'); await p; } await Q.relevo({ colgar: 0 });
const tras = !!de(n).editadoTras; Q.dialogos = []; await mandar();
{ const e = await enviosDe(n); ok('3 · Lo escrito mientras se envía queda «editado después», y al reenviar llega', tras && e.length === 2 && ej(e[0]) === '4' && ej(e[1]) === '6' && !de(n).editadoTras, 'editado=' + tras + ' ej=' + e.map(ej)); }

n = await cabecera('B2'); await poner(0, 1); saveDraft(true); await esperar(300); await mandar(); saveDraft(true); await esperar(200);
const limpio = !!de(n).enviado && !de(n).editadoTras;
nuevoFormulario(); await esperar(200); loadDraftData(lista().findIndex(b => b.nro === n)); await _fotosListas; saveDraft(true); const limpio2 = !de(n).editadoTras;
ok('4 · Enviado con foto y sin tocar nada (en pantalla y vuelto a abrir): no se marca «editado»', limpio && limpio2, limpio + ' ' + limpio2);
await poner(1, 2); saveDraft(true); await esperar(400); const m5 = !!de(n).editadoTras; nuevoFormulario(); await esperar(200);
await sendSavedDirect(lista().findIndex(b => b.nro === n)); await mandar();
{ const e = await enviosDe(n); ok('5 · Una foto agregada sola a un enviado: queda «editado después» y al reenviar viaja', m5 && e.length === 2 && e[1].fotos.length === 1 && !!de(n).enviado && !de(n).editadoTras, 'editado=' + m5 + ' fotos=' + JSON.stringify(e.map(x => x.fotos))); }

n = await cabecera('C1'); await poner(0, 3); saveDraft(true); await esperar(400); nuevoFormulario(); await esperar(200);
const _g = _fotosGet; _fotosGet = () => Promise.reject(new Error('lectura simulada')); Q.dialogos = []; await enviarPendientes();
const no6 = (await enviosDe(n)).length === 0 && !de(n).enviado && /no se pudieron leer sus fotos/.test(Q.dialogos.join('|'));
Q.aceptar = true; loadDraftData(lista().findIndex(b => b.nro === n)); await _fotosListas; Q.aceptar = false; Q.dialogos = []; await mandar(); Q.aceptar = true;
ok('6 · Fotos que no se pueden leer: «Enviar todos» no lo manda, y de a uno pregunta y respeta el «no»', no6 && /SIN esas fotos/.test(Q.dialogos.join('|')) && (await enviosDe(n)).length === 0, Q.dialogos.join('|').slice(0, 120));
let una = 0; _fotosGet = function(){ return una++ ? _g.apply(this, arguments) : Promise.reject(new Error('una vez')); }; saveDraft(true); nuevoFormulario(); await esperar(200); await enviarPendientes(); _fotosGet = _g;
{ const e = await enviosDe(n); ok('7 · Si la lectura falla una sola vez, se repite y el informe sale con su foto', e.length === 1 && e[0].fotos.length === 1, JSON.stringify(e.map(x => x.fotos))); }

n = await cabecera('C2'); const _s = Storage.prototype.setItem;
Storage.prototype.setItem = function(k){ if (k === 'garmel_reports_list') { const e = new Error('exceeded the quota'); e.name = 'QuotaExceededError'; throw e; } return _s.apply(this, arguments); };
put('ej_hito_acc_electricos_0', '5'); autoguardar(); const rot = $('#estado-guardado').textContent, sigue = _hayCambiosSinGuardar; Storage.prototype.setItem = _s;
autoguardar(); ok('8 · Memoria llena: dice «SIN GUARDAR» y lo sigue intentando; con sitio, «guardado»', /SIN GUARDAR/.test(rot) && sigue && /💾 guardado/.test($('#estado-guardado').textContent) && de(n).partidas.hito_acc_electricos[0].ej === '5', rot);

openSavedModal(); const x9 = lista().findIndex(b => b.nro === n), boton = $$('#savedListContent .saved-item')[x9].querySelector('.s-btn-del');
localStorage.setItem('garmel_reports_list', JSON.stringify([Object.assign({}, lista()[x9], { id: 'draft_otro', nro: 'PRUEBA-OTRO', apto: 'Z' })].concat(lista()))); const antes9 = lista().length;
Q.dialogos = []; boton.click(); await esperar(200); const t9 = Q.dialogos.join('|');
ok('9 · «Borrar» con la lista corrida: nombra el informe, dice que no se envió y quita ese, no otro', t9.includes(n) && /NO se ha enviado/.test(t9) && !de(n).id && !!de('PRUEBA-OTRO').id && lista().length === antes9 - 1, t9.slice(0, 160));
closeSavedModal(); Q.aceptar = true;

// Dos ventanas de la misma app: un marco con la misma página comparte memoria y turno.
localStorage.setItem('garmel_reports_list', '[]'); await cabecera('A1'); const m = lista()[0]; nuevoFormulario(); await esperar(200);
const cuatro = [1, 2, 3, 4].map(i => Object.assign({}, m, { id: 'draft_' + Date.now() + '_v' + i, nro: 'PRUEBA-EZ-T07-P05AD' + i + '-261223-XX', apto: 'D' + i }));
localStorage.setItem('garmel_reports_list', JSON.stringify(cuatro)); await Q.relevo({ borrar: true, colgar: 0.6 }); const antesT = (await Q.envios()).length;
const marco = document.createElement('iframe'); marco.style.cssText = 'width:375px;height:812px;position:absolute;left:-9999px'; marco.src = location.href; document.body.appendChild(marco); await new Promise(r => marco.onload = r); await esperar(1500);
const V = marco.contentWindow, dV = []; V.alert = t => { dV.push(t); }; V.confirm = () => true;
await Promise.all([enviarPendientes(), esperar(150).then(() => V.enviarPendientes())]); await Q.relevo({ colgar: 0 });
ok('10 · Dos ventanas tocan «Enviar todos»: cada informe sale una vez y la segunda lo dice', (await Q.envios()).length - antesT === 4 && lista().every(b => b.enviado) && /otra ventana/.test(dV.join('|')), 'envíos=' + ((await Q.envios()).length - antesT) + ' · ' + dV.join('|').slice(0, 90));
marco.remove();
localStorage.setItem('garmel_reports_list', JSON.stringify(cuatro)); const antesU = (await Q.envios()).length, _u = _enviarUno; let k = 0; Q.dialogos = [];
_enviarUno = async function(b){ if (!k++) { const l = lista(); l[2].enviado = 'desde otra ventana'; localStorage.setItem('garmel_reports_list', JSON.stringify(l)); } return _u.apply(this, arguments); };
await enviarPendientes(); _enviarUno = _u;
ok('11 · Uno que salió por otro lado a mitad de la tanda no se repite', (await Q.envios()).length - antesU === 3 && /otra ventana, no se repiten: 1/.test(Q.dialogos.join('|')), 'envíos=' + ((await Q.envios()).length - antesU));

localStorage.setItem('garmel_reports_list', '[]'); await cabecera('A1'); $('#fecha').value = viejo; delete _fechasOk192[viejo];
Q.aceptar = false; Q.dialogos = []; await abrirPlanilla(); await esperar(200); const cerrada = !$('#planilla') || $('#planilla').hidden, p12 = Q.dialogos.join('|');
Q.aceptar = true; Q.dialogos = []; abrirPlanilla(); await hasta(() => $('#planilla') && !$('#planilla').hidden, 5000); await esperar(1200);
const rotulo = ($('#planilla .pl-cab') || {}).textContent || '', sale = $('#planilla').scrollWidth > innerWidth + 1; cerrarPlanilla(); await esperar(400);
Q.dialogos = []; abrirPlanilla(); await esperar(900); const repite = Q.dialogos.some(t => /hoy es/.test(t)); cerrarPlanilla(); await esperar(400);
ok('12 · Planilla con fecha de otro día: pregunta; «Cancelar» no la abre; «Aceptar» la abre con «no es hoy» a la vista y no repite', cerrada && /hoy es/.test(p12) && /no es hoy/.test(rotulo) && !repite && !sale, [cerrada, rotulo.slice(0, 70), repite, sale].join(' · '));
$('#fecha').value = hoy; Q.dialogos = []; abrirPlanilla(); await esperar(900); const r13 = ($('#planilla .pl-cab') || {}).textContent || ''; cerrarPlanilla(); await esperar(300);
ok('13 · Con la fecha de hoy no pregunta ni marca nada', !Q.dialogos.some(t => /hoy es/.test(t)) && !/no es hoy/.test(r13) && /Visita del/.test(r13));
PLAZO_ENVIO_MS = PLAZO; _REINTENTO_EXISTE_MS = RE; localStorage.setItem('garmel_reports_list', '[]'); nuevoFormulario();
