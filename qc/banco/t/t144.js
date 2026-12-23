// TANDA 144 · Servicios, SHA y urbanismo, v218 (23-dic-2026): lo mismo que t143 en el motor. Corre en servicios.html, sha.html y
// urbanismo.html (?prueba=1), a 375×812, en un navegador de verdad, con el relevo falso.
// 1-2 tras un corte de señal (no solo de tiempo) · 3 si el relevo dice que NO pudo, no se da por enviado aunque haya un archivo ·
// 4 fotos que no se pueden leer · 5 la foto sola en un enviado · 6 lo guardado mientras viaja · 7 «Borrar» dice cuál · 8 dos ventanas
const pagina = /sha\.html/.test(location.pathname) ? 'sha' : /urbanismo\.html/.test(location.pathname) ? 'urbanismo' : 'servicios';
localStorage.setItem('garmel_clave_envio', 'qc'); localStorage.setItem(CLAVE_LISTA, '[]'); Object.keys(_cortes).forEach(k => delete _cortes[k]);
await Q.relevo({ borrar: true, tipos: ['inspeccion', 'servicios', 'sha', 'urbanismo'], caido: false, fallar: [], lento: 0, colgar: 0, cortar: 0, perder: false });
const opciones = s => [...s.options].map(o => o.value).filter(v => v && v !== 'ZONA');
const cabecera = async (k) => {
  Q.aceptar = true; nuevoInforme(); await esperar(150); if ($('#aviso-historial .no')) $('#aviso-historial .no').click();
  const s = $('#sector'); if (s && !s.value) { Q.elegir(s, opciones(s)[0]); await esperar(100); }
  const c = $('#convenio'); if (c && !c.value) { Q.elegir(c, opciones(c).includes('Convenio Bielorrusos') ? 'Convenio Bielorrusos' : opciones(c)[0]); await esperar(100); }
  const t = $('#torre'); Q.elegir(t, opciones(t)[k]); await esperar(200); if ($('#aviso-historial .no')) $('#aviso-historial .no').click();
  Q.elegir($('#inspectores select'), INSPECTORES_DB[0]); if (pagina === 'sha') { const e = $('#estatus'); Q.elegir(e, opciones(e)[0]); }
  Q.escribir($('#obs_general'), 'uno');
  const it = $('.srv .item'), sid = it.closest('.srv').id.replace('srv-', ''); if (it.closest('.cuerpo').hidden) plegar(sid);
  if (pagina === 'urbanismo') Q.escribir(it.querySelector('.hoy') || it.querySelector('.cant'), '10'); else marcarSN(it.querySelector('.sino').children[0], 'SI');
  await esperar(100); guardar(false); return listaGuardada().find(x => x.id === idActual);
};
const de = d => listaGuardada().find(x => x.id === d.id) || {}, enviosDe = async d => (await Q.envios()).filter(e => e.numero === d.nro);
const foto = async s => { const g = document.getElementById(GRID_MINUTAS), i = document.createElement('canvas'); i.width = 40; i.height = 30; const x = i.getContext('2d'); x.fillStyle = 'hsl(' + s * 70 + ' 80% 50%)'; x.fillRect(0, 0, 40, 30);
  pintarFotos(g, [{ pie: '', dato: i.toDataURL('image/jpeg') }], true); _fotosSucias = true; marcar(); };
const mandar = async () => { Q.dialogos = []; await enviar(); await esperar(250); return Q.dialogos.join('|'); };
_REINTENTO_EXISTE_MS = 300;
const conCorte = async () => { await Q.relevo({ colgar: 1.5, cortar: 1 }); const p = mandar(); await esperar(800); await Q.relevo({ caido: true }); await p; await Q.relevo({ caido: false, colgar: 0, cortar: 0 }); };

let d = await cabecera(0); await conCorte(); const p1 = !de(d).enviado; await mandar();
ok('1 · Corte y reenvío sin cambios: reconoce que ya llegó y no lo repite', p1 && !!de(d).enviado && (await enviosDe(d)).length === 1, 'pendiente=' + p1 + ' envíos=' + (await enviosDe(d)).length);
d = await cabecera(1); await conCorte(); Q.escribir($('#obs_general'), 'dos'); await mandar();
{ const e = await enviosDe(d); ok('2 · Corte, corrección y reenvío: la corrección viaja', e.length === 2 && e[1].datos.obs_general === 'dos' && !!de(d).enviado && !de(d).editadoTras, 'envíos=' + e.length + ' ' + e.map(x => x.datos.obs_general)); }

// El relevo archivó los datos, se cayó con las fotos y contesta ok:false: `existe` dice que sí.
d = await cabecera(2); await foto(1); guardar(false); await _escrituraFotos;
await fetch('http://127.0.0.1:8776/exec', { method: 'POST', body: JSON.stringify(Object.assign(sobreDe(de(d), 'qc', {}), { fotos: [] })) });
await Q.relevo({ fallar: [d.nro] }); const t3 = await mandar(); const p3 = !de(d).enviado; await Q.relevo({ fallar: [] }); await mandar();
{ const e = (await enviosDe(d)).slice(-1)[0]; ok('3 · Si el relevo contesta que no pudo, sigue pendiente aunque haya un archivo; al reenviar va con su foto', p3 && /sin enviar/.test(t3) && !!de(d).enviado && e.fotos.length === 1, 'pendiente=' + p3 + ' fotos=' + JSON.stringify(e.fotos)); }

d = await cabecera(3); await foto(2); guardar(false); await _escrituraFotos; const _l = FotosDB.leer; FotosDB.leer = () => Promise.reject(new Error('lectura simulada'));
const t4 = await mandar(), n4 = (await enviosDe(d)).length; Q.aceptar = false; Q.dialogos = []; await enviarSolo(d.id); const t4b = Q.dialogos.join('|'), n4b = (await enviosDe(d)).length; Q.aceptar = true;
let una = 0; FotosDB.leer = function(){ return una++ ? _l.apply(this, arguments) : Promise.reject(new Error('una vez')); }; await mandar(); FotosDB.leer = _l;
{ const e = await enviosDe(d); ok('4 · Fotos que no se pueden leer: no sale incompleto, de a uno pregunta y respeta el «no»; si falló una vez, se repite y sale con su foto', n4 === 0 && /1 foto\(s\) no se pudieron leer/.test(t4) && /SIN esas fotos/.test(t4b) && n4b === 0 && e.length === 1 && e[0].fotos.length === 1, [n4, n4b, e.length].join(' ') + ' · ' + t4.slice(0, 90)); }

guardar(false); const limpio = !de(d).editadoTras; cargarInforme(d.id); await _fotosCargando; guardar(false); const limpio2 = !de(d).editadoTras;
await foto(3); guardar(false); await _escrituraFotos; const m5 = !!de(d).editadoTras; await enviarSolo(d.id); await esperar(200);
{ const e = await enviosDe(d); ok('5 · En un enviado, sin tocar nada no se marca; una foto agregada sola sí, y al reenviar viaja', limpio && limpio2 && m5 && e.length === 2 && e[1].fotos.length === 1 && !de(d).editadoTras, [limpio, limpio2, m5].join(' ') + ' ' + JSON.stringify(e.map(x => x.fotos))); }

d = await cabecera(4); await Q.relevo({ colgar: 1.5 }); { const p = mandar(); await esperar(700); Q.escribir($('#obs_general'), 'mientras'); guardar(false); await p; } await Q.relevo({ colgar: 0 });
const m6 = !!de(d).enviado && !!de(d).editadoTras; await enviarSolo(d.id); await esperar(200);
{ const e = await enviosDe(d); ok('6 · Lo guardado mientras viaja queda «editado después» y al reenviar llega', m6 && e.length === 2 && e[1].datos.obs_general === 'mientras' && !de(d).editadoTras, m6 + ' ' + e.map(x => x.datos.obs_general)); }

d = await cabecera(5); Q.aceptar = false; Q.dialogos = []; borrarInforme(d.id); Q.aceptar = true;
ok('7 · «Borrar» nombra el informe', Q.dialogos.join('|').includes(d.nro) && !!de(d).id, Q.dialogos.join('|').slice(0, 120));

const l8 = [1, 2, 3].map(i => Object.assign(JSON.parse(JSON.stringify(de(d))), { id: 'v' + i, nro: d.nro + '-V' + i })); nuevoInforme(); await esperar(200); vaciarFormulario(); idActual = null; clearTimeout(temporizador); sucio = false;
localStorage.setItem(CLAVE_LISTA, JSON.stringify(l8)); await Q.relevo({ colgar: 0.6 }); const antes = (await Q.envios()).length;
const marco = document.createElement('iframe'); marco.style.cssText = 'width:375px;height:812px;position:absolute;left:-9999px'; marco.src = location.href; document.body.appendChild(marco); await new Promise(r => marco.onload = r); await esperar(1500);
const V = marco.contentWindow, dV = []; V.alert = t => { dV.push(t); }; V.confirm = () => true;
await Promise.all([enviar(), esperar(150).then(() => V.enviar())]); await Q.relevo({ colgar: 0 }); marco.remove();
ok('8 · Dos ventanas tocan «Enviar»: cada informe sale una vez y la segunda lo dice', (await Q.envios()).length - antes === 3 && listaGuardada().every(x => x.enviado) && /otra ventana/.test(dV.join('|')), 'envíos=' + ((await Q.envios()).length - antes) + ' · ' + dV.join('|').slice(0, 90));
_REINTENTO_EXISTE_MS = 15000; localStorage.setItem(CLAVE_LISTA, '[]');
