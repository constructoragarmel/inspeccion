#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye index.html — la pantalla que elige formulario.

POR QUÉ EXISTE. Hasta el 2-sep-2026 había un solo instrumento y `index.html` ERA
ese instrumento: el enlace que tienen los inspectores abría directamente el
formulario. Con tres —inspección, servicios y SHA— hace falta
una entrada que reparta.

⚠️ ESTO NO ES LA PORTADA QUE SE RETIRÓ. El cambio 42 de `construir.py` quitó una
portada porque «pedía un toque para no decidir nada». Esta sí decide: cuál de los
tres formularios se va a llenar. Un toque que elige no es el mismo que un toque
que solo estorba.

QUÉ HACE ADEMÁS DE REPARTIR, y es lo que la justifica del todo:

  · CAPTURA LA CLAVE del enlace de configuración. Antes la recogía el formulario;
    ahora la primera pantalla es esta, así que si no la recogiera, el enlace de
    configuración dejaría de funcionar.
  · PROPAGA EL MODO DE PRUEBA. El `?prueba=1` tiene que llegar al formulario, o
    el enlace de prueba deja de marcar los informes como prueba — que ya pasó una
    vez y acabó con tres informes de prueba archivados como reales.
  · DICE CUÁNTOS INFORMES VIVEN SOLO EN ESTE TELÉFONO, por formulario. Es el dato
    que más importa en obra y hasta ahora había que entrar para verlo.
"""
import os, sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "comun"))
import maestros  # noqa: F401  (se importa para que el menú falle si falta comun/)

SALIDA = os.path.join(RAIZ, "index.html")

# El tercero todavía no existe: falta que Birmania Rada diga qué necesita
# registrar (`PA-105`). Se muestra APAGADO en vez de esconderlo, para que se vea
# que viene y nadie lo pida por separado.
FORMULARIOS = [
    {"id": "inspeccion", "archivo": "inspeccion.html",
     "titulo": "Inspección de obra",
     "sub": "Por apartamento y por torre · doce hitos",
     "lista": "garmel_reports_list", "activo": True},
    {"id": "servicios", "archivo": "servicios.html",
     "titulo": "Servicios públicos",
     "sub": "Por torre · electricidad, CANTV, agua, gas",
     "lista": "garmel_srv_list", "activo": True},
    # Construido el 14-sep-2026 (sha.html); apagado hasta que el relevo lo
    # recibiera. Encendido el 15-sep-2026 por Stephanie González (v73).
    {"id": "sha", "archivo": "sha.html",
     "titulo": "SHA · Seguridad, Higiene y Ambiente",
     "sub": "Por torre o manzana · recaudos, hallazgos de campo y cierre",
     "lista": "garmel_sha_list", "activo": True},
    # Construido el 21-sep-2026 (urbanismo.html) a partir del borrador de ese
    # día y las respuestas de Skarlet; por manzana o lote, no por torre.
    {"id": "urbanismo", "archivo": "urbanismo.html",
     "titulo": "Urbanismo",
     "sub": "Por manzana o lote · drenaje, vialidad, acueductos, electricidad…",
     "lista": "garmel_urb_list", "activo": True},
]

PAGINA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#1a237e">
<link rel="manifest" href="manifest.json">
<title>Formularios de campo — GARMEL</title>
<style>
:root{--azul:#1a237e;--borde:#cbd5e1;--fondo:#f1f5f9}
*{box-sizing:border-box}
body{font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:var(--fondo);
     color:#1e293b;margin:0;padding:0;font-size:15px;line-height:1.45}
header{background:var(--azul);color:#fff;padding:18px 16px}
header h1{margin:0;font-size:17px;font-weight:700}
header p{margin:4px 0 0;font-size:13px;opacity:.85}
main{max-width:620px;margin:0 auto;padding:16px}
a.tarjeta,div.tarjeta{display:block;background:#fff;border:1px solid var(--borde);
     border-radius:12px;padding:16px;margin-bottom:12px;text-decoration:none;color:inherit;
     min-height:44px}
a.tarjeta:active{background:#eef2ff}
.tarjeta.apagada{opacity:.55;background:#f8fafc}
.tarjeta.mapa{border-style:dashed;border-color:#9fa8da;background:#f8f9ff;margin-top:20px}
.tarjeta.compilado{border-style:solid;border-color:#1565c0;background:#eef2ff}
.tarjeta.planilla{background:#1f6f8b;border-color:#1f6f8b}.tarjeta.planilla h2{font-size:19px;color:#fff}.tarjeta.planilla .sub{color:#fff;font-size:14px}
a.tarjeta.planilla:active{background:#185a71}
.tarjeta.mapa+.tarjeta.mapa{margin-top:0}
.tarjeta h2{margin:0;font-size:16px;font-weight:700;color:var(--azul)}
.tarjeta .sub{margin-top:4px;font-size:13px;color:#64748b}
.pend{display:inline-block;margin-top:10px;font-size:13px;font-weight:700;
     background:#fef3c7;border:1px solid #f59e0b;border-radius:999px;padding:4px 12px}
.pend.cero{background:#ecfdf5;border-color:#059669;color:#065f46;font-weight:600}
.clave-fila{display:flex;gap:8px;margin-top:10px}
.clave-caja{flex:1;display:flex;align-items:stretch;border:1.5px solid var(--borde);border-radius:8px;background:#fff;overflow:hidden}
.clave-caja input{flex:1;min-width:0;min-height:44px;font-size:16px;padding:0 12px;border:none;background:transparent}
.clave-caja .ojo{width:44px;min-height:44px;border:none;border-left:1px solid var(--borde);background:#f4f6fa;font-size:18px;padding:0}
.clave-fila button{min-height:44px;padding:0 16px;font-size:15px;font-weight:700;border:none;border-radius:8px;background:#1a237e;color:#fff}
.clave-fila button:disabled{opacity:.6}
.clave-msg{margin-top:8px;font-size:14px;min-height:1em}
.clave-msg.bien{color:#2e7d32;font-weight:700}
.clave-msg.mal{color:#c62828;font-weight:700}
.estado{background:#fff;border:1px solid var(--borde);border-radius:10px;padding:12px;
     font-size:13px;margin-bottom:12px}
.prueba{background:#fef3c7;border:1px solid #f59e0b;border-radius:10px;padding:12px;
     font-size:13px;font-weight:700;margin-bottom:12px}
.pie{text-align:center;font-size:12px;color:#64748b;padding:10px 16px 24px}
.instalar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;background:#eef2ff;border:1px solid #9fa8da;
     border-radius:12px;padding:14px 16px;margin-top:16px}
.instalar .txt{flex:1 1 200px;font-size:14px;color:#1e293b}
.instalar .txt b{color:var(--azul)}
.instalar button{min-height:44px;padding:0 18px;font-size:15px;font-weight:700;border:none;border-radius:8px;
     background:var(--azul);color:#fff;flex:0 0 auto}
.instalar button:disabled{opacity:.6}
.instalar.ios{display:block}
.instalar[hidden]{display:none}
a.tarjeta:focus-visible,div.tarjeta:focus-visible{outline:3px solid #1565c0;outline-offset:2px}
@media (max-width:700px),(max-height:520px),(pointer:coarse){
  body{font-size:16px}
}
</style>
</head>
<body>
<header>
  <h1>Formularios de campo</h1>
  <p>Constructora Garmel, C.A. · Ciudad Tiuna</p>
</header>
<main>
  <div id="prueba"></div>
  <div class="estado" id="estado" role="status">Comprobando este teléfono…</div>
  <a class="tarjeta planilla" id="tarjeta-planilla" href="inspeccion.html?planilla=1">
    <h2>📋 Planilla de la torre</h2>
    <div class="sub">El avance de varios apartamentos a la vez</div>
  </a>
  <div id="lista"></div>
  <a class="tarjeta mapa compilado" id="tarjeta-compilado" href="compilado.html">
    <h2>Compilado de la semana</h2>
    <div class="sub">Para la coordinación: la semana ya armada con los informes de la app —obra por contratista, con el % de avance físico de cada torre; servicios, urbanismo y SHA por torre, manzana o todo el urbanismo—, para revisarla, validarla y enviarla</div>
  </a>
  <a class="tarjeta mapa" id="tarjeta-mapa" href="mapa.html">
    <h2>Mapa de la obra</h2>
    <div class="sub">Para consultar: sectores, torres y contratistas · quién hace qué · cómo viaja un informe</div>
  </a>
  <div class="instalar" id="instalar" hidden>
    <div class="txt"><b>Tener la app en el teléfono</b><br>Queda con su ícono en la pantalla de inicio y abre sin señal. Es lo mismo que buscar «Instalar aplicación» en el menú de Chrome.</div>
    <button type="button" id="btn-instalar" onclick="instalarApp()">Instalar en el teléfono</button>
  </div>
  <div class="pie">● <span id="conexion">en línea</span> · @@VERSION@@</div>
</main>

<script>
const FORMULARIOS = @@FORMULARIOS@@;

// ── La clave de configuración ─────────────────────────────────────────────
// El enlace se abre UNA vez y este teléfono queda configurado para siempre. La
// clave va después del `#`, que es lo que hace que no viaje por la red ni quede
// en los registros de GitHub. Se borra de la barra de direcciones en el acto.
//
// Antes la recogía el formulario. Ahora la primera pantalla es esta, así que si
// no la recogiera aquí, el enlace de configuración dejaría de funcionar.
(function(){
  const m = (location.hash || '').match(/[#&]clave=([^&]+)/);
  if (m && m[1]) {
    try { localStorage.setItem('garmel_clave_envio', decodeURIComponent(m[1])); } catch(e){}
    // Se comprueba al cargar (más abajo): un enlace cortado por WhatsApp trae
    // media clave, y antes el menú la daba por buena hasta el primer envío.
    window.__claveDelEnlace = decodeURIComponent(m[1]).trim();
    history.replaceState(null, '', location.pathname + location.search);
  }
})();

// La clave que trajo el enlace se comprueba contra el relevo en cuanto hay
// señal. Si no es la correcta, se descarta y el aviso pide escribirla.
async function comprobarClaveDelEnlace(){
  const clave = window.__claveDelEnlace; if (!clave || !navigator.onLine) return;
  const corte = new AbortController(); const reloj = setTimeout(() => corte.abort(), 20000);
  try {
    const r = await fetch(RELEVO_URL, { method: 'POST', signal: corte.signal,
      headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify({ clave: clave, prueba: true }) });
    const res = await r.json();
    if (res.error === 'Clave incorrecta'){
      try { localStorage.removeItem('garmel_clave_envio'); } catch(e){}
      window.__avisoClave = 'El enlace lleg\u00f3 cortado o la clave no es la correcta. Escr\u00edbala aqu\u00ed tal como se la dieron en la oficina:';
      pintar();
    }
  } catch(e) { /* sin respuesta: se comprobará en el primer envío */ }
  finally { clearTimeout(reloj); }
}

// ── El modo de prueba viaja con el enlace ─────────────────────────────────
// Si no se propagara, el enlace de prueba abriría el menú en modo prueba y el
// formulario en modo real. Eso ya pasó una vez por otro camino, y acabó con tres
// informes de prueba archivados como inspecciones de verdad.
const ESPRUEBA = new URLSearchParams(location.search).get('prueba') === '1';
const QUERY = ESPRUEBA ? '?prueba=1' : '';

function sinEnviar(clave){
  if (!clave) return null;
  try {
    const l = JSON.parse(localStorage.getItem(clave) || '[]');
    return Array.isArray(l) ? l.filter(x => x && !x.enviado).length : 0;
  } catch(e){ return 0; }   // una lista ilegible no puede tumbar el menú
}

const RELEVO_URL = 'https://script.google.com/macros/s/AKfycbwWgYbgMkNcxwN2gAH89N4EVUe6LO_RXR2IzBBc6mFfgJJNjixd6omK_ElAOSiFH-EqYg/exec';

// Guarda la clave y, si hay señal, la comprueba contra el relevo: una clave mal
// escrita se descubre aquí y no en el primer envío dentro de la torre.
// Ver lo que se escribió: la clave lleva puntos y signos, y a ciegas se escribe mal.
function verClave(){
  const inp = document.getElementById('clave-menu');
  const oculta = inp.type === 'password';
  inp.type = oculta ? 'text' : 'password';
  const ojo = document.getElementById('btn-ojo');
  ojo.textContent = oculta ? '🙈' : '👁'; ojo.title = oculta ? 'Ocultar la clave' : 'Ver la clave'; ojo.setAttribute('aria-label', ojo.title);
  inp.focus();
}

async function configurarClave(){
  const inp = document.getElementById('clave-menu');
  const msg = document.getElementById('clave-msg');
  const btn = document.getElementById('btn-clave');
  const clave = (inp.value || '').trim();
  if (!clave){ msg.textContent = 'Escriba la clave.'; msg.className = 'clave-msg mal'; inp.focus(); return; }
  try { localStorage.setItem('garmel_clave_envio', clave); } catch(e){}
  if (!navigator.onLine){
    msg.textContent = 'Clave guardada. Se comprobará en el primer envío con señal.'; msg.className = 'clave-msg bien';
    setTimeout(pintar, 1500); return;
  }
  btn.disabled = true; msg.textContent = 'Comprobando…'; msg.className = 'clave-msg';
  const corte = new AbortController(); const reloj = setTimeout(() => corte.abort(), 20000);
  try {
    const r = await fetch(RELEVO_URL, { method: 'POST', signal: corte.signal,
      headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify({ clave: clave, prueba: true }) });
    const res = await r.json();
    if (res.error === 'Clave incorrecta'){
      try { localStorage.removeItem('garmel_clave_envio'); } catch(e){}
      msg.textContent = '❌ Esa clave no es la correcta. Revise mayúsculas, puntos y signos, o pídala de nuevo en la oficina.';
      msg.className = 'clave-msg mal'; btn.disabled = false; return;
    }
    msg.textContent = '✅ Este teléfono quedó configurado.'; msg.className = 'clave-msg bien';
    setTimeout(pintar, 1200);
  } catch(e) {
    msg.textContent = 'Clave guardada. No se pudo comprobar ahora; se verá en el primer envío.'; msg.className = 'clave-msg bien';
    setTimeout(pintar, 1500);
  } finally { clearTimeout(reloj); }
}

function pintar(){
  if (ESPRUEBA) document.getElementById('prueba').innerHTML =
    '<div class="prueba">⚠️ MODO DE PRUEBA — los informes se marcan como PRUEBA-</div>';

  let hay = false;
  try { hay = !!localStorage.getItem('garmel_clave_envio'); } catch(e){}
  // Si no está configurado, la clave se escribe AQUÍ, en lo primero que se ve.
  // Antes había que llegar al panel de envío de un formulario. Lo pidió Stephanie
  // el 8-sep-2026 al ver su iPhone: la app de la pantalla de inicio arranca sin la
  // clave que Safari sí tenía, y el enlace cortado por WhatsApp deja igual.
  document.getElementById('estado').innerHTML = hay
    ? '✓ Este teléfono está configurado para enviar.'
    : '⚠️ Este teléfono <b>todavía no está configurado</b>: se llenan informes igual, ' +
      'pero no se pueden enviar. ' + (window.__avisoClave || 'Escriba la clave que le dieron en la oficina:') +
      '<div class="clave-fila">' +
      '<div class="clave-caja"><input type="password" id="clave-menu" placeholder="Clave de envío" aria-label="Clave de envío" autocomplete="off" ' +
      'autocapitalize="off" spellcheck="false" inputmode="text">' +
      '<button type="button" class="ojo" id="btn-ojo" onclick="verClave()" title="Ver la clave" aria-label="Ver la clave">👁</button></div>' +
      '<button type="button" id="btn-clave" onclick="configurarClave()">Guardar</button></div>' +
      '<div id="clave-msg" class="clave-msg" role="status"></div>';

  document.getElementById('tarjeta-planilla').href = 'inspeccion.html?planilla=1' + (ESPRUEBA ? '&prueba=1' : '');
  document.getElementById('tarjeta-mapa').href = 'mapa.html' + QUERY;
  document.getElementById('tarjeta-compilado').href = 'compilado.html' + QUERY;
  const cont = document.getElementById('lista');
  cont.innerHTML = '';
  FORMULARIOS.forEach(f => {
    const n = sinEnviar(f.lista);
    let dentro = '<h2>' + f.titulo + '</h2><div class="sub">' + f.sub + '</div>';
    if (n !== null) dentro += n
      ? '<span class="pend">' + n + ' sin enviar — solo en este teléfono</span>'
      : '<span class="pend cero">Nada pendiente de enviar</span>';
    if (f.activo){
      const a = document.createElement('a');
      a.className = 'tarjeta';
      a.href = f.archivo + QUERY;
      a.innerHTML = dentro;
      cont.appendChild(a);
    } else {
      const d = document.createElement('div');
      d.className = 'tarjeta apagada';
      d.innerHTML = dentro;
      cont.appendChild(d);
    }
  });
}

const con = () => document.getElementById('conexion').textContent =
  navigator.onLine ? 'en línea' : 'sin señal — se puede llenar igual';
addEventListener('online', con); addEventListener('offline', con);
pintar(); con();
comprobarClaveDelEnlace();

if ('serviceWorker' in navigator) navigator.serviceWorker.register('./sw.js');

// ── Instalar desde la propia página (7-oct-2026) ──────────────────────────
// A una inspectora no le salía «Instalar aplicación» en el menú de Chrome y
// nadie supo decir por qué. Chrome deja que la página ofrezca la instalación
// ella misma: avisa con `beforeinstallprompt` cuando puede instalar en ESTE
// teléfono, y entonces se muestra el botón. Si no avisa, el botón no aparece:
// eso ya dice que es Chrome o el teléfono quien no deja, no una opción
// escondida. Si la app ya está instalada (abre a pantalla completa) tampoco
// se ofrece. En iPhone no existe el aviso: se explica el camino de Safari.
let _instalarEvt = null;
const _enApp = () => matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
addEventListener('beforeinstallprompt', function(e){
  e.preventDefault();
  _instalarEvt = e;
  if (!_enApp()) document.getElementById('instalar').hidden = false;
});
addEventListener('appinstalled', function(){
  _instalarEvt = null;
  const c = document.getElementById('instalar');
  c.innerHTML = '<div class="txt"><b>Lista.</b> La app ya está en la pantalla de inicio de este teléfono: búsquela como «Campo GARMEL».</div>';
});
async function instalarApp(){
  if (!_instalarEvt) return;
  const b = document.getElementById('btn-instalar'); b.disabled = true;
  try {
    _instalarEvt.prompt();
    const r = await _instalarEvt.userChoice;
    if (r && r.outcome === 'accepted') { _instalarEvt = null; return; }
  } catch(e) {}
  b.disabled = false;
}
(function(){
  const esIphone = /iPhone|iPad|iPod/.test(navigator.userAgent) && !window.MSStream;
  if (esIphone && !_enApp()) {
    const c = document.getElementById('instalar');
    c.className = 'instalar ios';
    c.innerHTML = '<div class="txt"><b>Tener la app en el teléfono</b><br>En iPhone: abra esta página en Safari, toque el botón de compartir (el cuadrado con la flecha hacia arriba) y luego «Agregar a pantalla de inicio».</div>';
    c.hidden = false;
  }
})();
</script>
</body>
</html>
"""


def construir():
    import json, re
    version = re.search(r"VERSION = 'garmel-inspeccion-(v\d+)'",
                        open(os.path.join(RAIZ, "sw.js"), encoding="utf-8").read()).group(1)
    p = (PAGINA
         .replace('@@FORMULARIOS@@', json.dumps(FORMULARIOS, ensure_ascii=False, indent=2))
         .replace('@@VERSION@@', version))
    if '@@' in p:
        sys.exit("✗ Quedaron marcadores sin sustituir")
    open(SALIDA, "w", encoding="utf-8").write(p)
    return p


if __name__ == "__main__":
    construir()
    print("✓ index.html (menú) construido — %d KB" % (os.path.getsize(SALIDA) // 1024))
    for f in FORMULARIOS:
        estado = "→ " + f["archivo"] if f["activo"] else "apagado"
        print("   %-22s %s" % (f["titulo"], estado))
