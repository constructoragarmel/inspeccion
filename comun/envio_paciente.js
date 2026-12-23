// ── 184. El envío espera al relevo, y si se corta pregunta antes de darlo por pendiente (14-oct-2026) ──
// El relevo archiva, arma el PDF y empuja a Smartsheet dentro de la misma llamada: con muchas fotos pasa de los
// 90 s que el formulario esperaba, decía «La señal no alcanzó para enviar» y el inspector volvía a tocar Enviar.
// En el registro había 34 reenvíos del mismo número entre 1 y 4 minutos después del anterior, 17 solo el 14-oct,
// casi todos a 85-120 s (SR-T04-261007-GM se mandó cuatro veces en seis minutos). Lo que cambia:
//   · se espera hasta PLAZO_ENVIO_MS (5 min) con el contador de segundos a la vista;
//   · si aun así se corta, se le pregunta al relevo (`accion: 'existe'`) si ese número ya está archivado, dos
//     veces con _REINTENTO_EXISTE_MS entre una y otra, y si existe se marca como enviado y no se reenvía;
//   · si no existe, el mensaje dice que todavía no aparece archivado (no que «no llegó»), se recuerda el corte en
//     `_cortes`, y el próximo Enviar de ese número vuelve a preguntar antes de mandarlo.
// El mismo número de un envío anterior no cuenta: solo vale un archivo creado desde que empezó este intento
// (`hace`, medido en el relevo, contra lo que lleva esperando el teléfono, con dos minutos de margen) o, en los
// formularios que mandan `guardado`, el mismo guardado. La consulta lleva `nro` y no `numero` a propósito: un relevo
// sin la acción contesta «Faltan numero…» en vez de archivar un informe vacío con ese número.
let PLAZO_ENVIO_MS = 300000;
let _REINTENTO_EXISTE_MS = 15000;
// 201 (2-nov-2026): los cortes se recuerdan en el teléfono, no solo en memoria: si la app se cierra después de un corte, el
// próximo Enviar de ese número igual pregunta primero si ya llegó. Se olvidan a los tres días.
// 218 (23-dic-2026): cada corte guarda además la HUELLA de lo que se intentó mandar, con sus fotos. Antes guardaba solo la hora: si
// después del corte se corregía el informe, el próximo Enviar encontraba en Drive la versión de antes, lo marcaba «enviado» y la
// corrección no viajaba nunca. Ahora solo se da por llegado si lo que se va a mandar es lo mismo que se intentó; si cambió, se
// manda. Un corte anotado por una versión vieja (solo la hora) no trae huella: se manda, que una copia -r2 se puede borrar y una
// corrección perdida no se recupera.
const _cortes = (function(){
  let base = {};
  try { base = JSON.parse(localStorage.getItem('garmel_cortes') || '{}') || {}; } catch (e) { base = {}; }
  const hora = function(v){ return v && typeof v === 'object' ? v.t : v; };
  const ahora = Date.now(); Object.keys(base).forEach(function(k){ if (!(ahora - hora(base[k]) < 3 * 864e5)) delete base[k]; });
  const guardar = function(){ try { localStorage.setItem('garmel_cortes', JSON.stringify(base)); } catch (e) {} };
  return new Proxy(base, { set: function(o, k, v){ o[k] = v; guardar(); return true; },
                           deleteProperty: function(o, k){ delete o[k]; guardar(); return true; } });
})();
// Huella corta de un texto (cyrb53). De una foto se miran el largo y una muestra: leer enteras 36 fotos trabaría el teléfono.
function _huellaTexto(t, paso){
  let a = 0xdeadbeef, b = 0x41c6ce57; t = String(t || '');
  for (let i = 0; i < t.length; i += (paso || 1)) { const c = t.charCodeAt(i); a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); }
  a = Math.imul(a ^ (a >>> 16), 2246822507) ^ Math.imul(b ^ (b >>> 13), 3266489909);
  b = Math.imul(b ^ (b >>> 16), 2246822507) ^ Math.imul(a ^ (a >>> 13), 3266489909);
  return (4294967296 * (2097151 & b) + (a >>> 0)).toString(36);
}
function _huellaFoto(dato){ dato = String(dato || ''); return dato.length.toString(36) + '.' + _huellaTexto(dato, Math.max(1, Math.floor(dato.length / 4000))); }
// Lo que cambia solo, sin que nadie corrija nada, no cuenta: la hora de guardado, las marcas de envío, el número y el orden de las
// claves. Lo vacío tampoco: un informe recién abierto trae '' donde el guardado no trae nada.
const _NO_CUENTA_218 = { id: 1, nro: 1, timestamp: 1, guardado: 1, enviado: 1, editadoTras: 1, fotosDB: 1, fotosEnIdb: 1, fotosEnviadas: 1, uso: 1, planilla: 1, app: 1 };
function _huellaEnvio(d, fotos){
  const limpio = function(v){
    if (Array.isArray(v)) { const l = v.map(function(x){ const y = limpio(x); return y === undefined ? null : y; }); while (l.length && l[l.length - 1] === null) l.pop(); return l.length ? l : undefined; }
    if (v && typeof v === 'object') { const o = {}; let n = 0; Object.keys(v).sort().forEach(function(k){ const y = limpio(v[k]); if (y !== undefined) { o[k] = y; n++; } }); return n ? o : undefined; }
    return v === '' || v === null || v === undefined || v === false ? undefined : v;
  };
  const c = {}; Object.keys(d || {}).forEach(function(k){ if (!_NO_CUENTA_218[k] && !(k === 'fotos' && !Array.isArray(d[k]))) c[k] = d[k]; });
  const f = (fotos || []).map(function(x){ return x.nombre + '=' + _huellaFoto(x.dato); }).sort();
  return _huellaTexto(JSON.stringify([limpio(c) || null, f]));
}
function _anotarCorte(nro, desde, huella, guardado){ _cortes[nro] = { t: desde, h: huella, g: guardado || '' }; }
// El corte de ese número, solo si lo que se intentó mandar es lo mismo que se va a mandar ahora.
function _corteIgual(nro, huella){
  const c = _cortes[nro]; if (!c) return null;
  if (typeof c === 'object' && c.h && c.h === huella) return c;
  console.warn(nro, 'tuvo un corte, pero lo de ahora es distinto de lo que se intentó: se manda sin preguntar');
  return null;
}
// Cuándo se logró el último envío de cada número: un archivo de antes de esa hora es el de aquel envío, no el de este.
const _logrados218 = (function(){ let g = {}; try { g = JSON.parse(localStorage.getItem('garmel_logrados') || '{}') || {}; } catch (e) { g = {}; }
  Object.keys(g).forEach(function(k){ if (!(Date.now() - g[k] < 864e5)) delete g[k]; }); return g; })();
function _envioListo(nro){ delete _cortes[nro]; _logrados218[nro] = Date.now(); try { localStorage.setItem('garmel_logrados', JSON.stringify(_logrados218)); } catch (e) {} }
async function _yaArchivado(clave, nro, sector, torre, tipo, desde, repetir, guardado){
  for (let intento = 0; intento < (repetir ? 2 : 1); intento++) {
    if (intento) await new Promise(function(r){ setTimeout(r, _REINTENTO_EXISTE_MS); });
    const corte = new AbortController(); const reloj = setTimeout(function(){ corte.abort(); }, 25000);
    try {
      const cuerpo = { clave: clave, accion: 'existe', nro: nro, sector: sector, torre: torre };
      if (tipo) cuerpo.tipo = tipo;
      const pregunta = Date.now();
      const r = await fetch(RELEVO_URL, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
                                          body: JSON.stringify(cuerpo), signal: corte.signal });
      const j = await r.json();
      if (j && j.ok && j.existe) {
        const ventana = Math.round((Date.now() - (desde || Date.now())) / 1000) + 120;
        // 218: si los dos traen la hora de guardado, manda ella: otra hora es otra versión, aunque sea de hace un minuto. Si no la
        // traen (obra), vale la ventana de siempre, salvo que el archivo sea de antes del último envío logrado.
        const conHora = !!(guardado && j.guardado), previo = _logrados218[nro];
        const deAntes = !conHora && previo && typeof j.hace === 'number' && j.hace >= Math.floor((pregunta - previo) / 1000);
        if (conHora ? j.guardado === guardado : (!deAntes && (typeof j.hace !== 'number' || j.hace <= ventana))) {
          console.warn(nro, 'ya estaba archivado aunque la respuesta no llegó:', j.ultimo, 'hace', j.hace, 's');
          return j.ultimo || true;
        }
        console.warn(nro, 'hay un archivo con ese número pero es de otro envío (hace', j.hace, 's, ventana', ventana, 's)');
      }
    } catch (e) { console.warn('No se pudo comprobar si', nro, 'ya está archivado:', (e && e.message) || e); }
    finally { clearTimeout(reloj); }
  }
  return false;
}
function _minutosDeEspera(){ return Math.max(1, Math.round(PLAZO_ENVIO_MS / 60000)); }
