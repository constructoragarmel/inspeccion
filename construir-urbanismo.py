#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construye urbanismo.html — el formulario de inspección de Urbanismo.

DERIVACIÓN del motor de `construir-servicios.py`, como `construir-sha.py`:
importa estilos, maqueta y JS y les aplica sustituciones con ancla. Si el motor
cambia y un ancla no aparece, este generador FALLA en vez de producir un
formulario a medias.

QUÉ HEREDA SIN TOCAR: guardado en el teléfono, fotos en IndexedDB, envío con
clave, rescate del envío y detalle del error, Mis informes, reenvío que
reemplaza, ítems agregados que el teléfono recuerda, visita anterior con
heredados en amarillo y aviso al enviar, modo de prueba, versión en el pie.

QUÉ CAMBIA (contenido en urbanismo/contenido.py; propuesta en Garmel,
implementacion/propuestas/formulario-urbanismo.md):
  · La unidad del informe es la MANZANA o LOTE de un sector, no la torre. El
    «torre» del motor lleva la manzana; el «convenio», el sector. Se pueden
    agregar manzanas desde el teléfono y se recuerdan.
  · Cada partida lleva cantidad ejecutada acumulada a la fecha con UNIDAD FIJA,
    calidad B / R / M / N-A y observación. En ?rol=planificacion se ve además la
    cantidad proyectada; con ella el formulario muestra el % de avance.
  · Se pueden agregar partidas (como ítems) y SECCIONES; se recuerdan.
  · Sin pestaña de apartamentos. Identificador URB-EZ-M1L2-260921-GB.
  · Tipo `urbanismo` para el relevo (r19): carpeta Zona › Urbanismo › manzana.
"""
import os, sys, json, importlib.util

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "comun"))
sys.path.insert(0, os.path.join(RAIZ, "urbanismo"))
import maestros
import contenido

spec = importlib.util.spec_from_file_location("motor", os.path.join(RAIZ, "construir-servicios.py"))
motor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(motor)

SALIDA = os.path.join(RAIZ, "urbanismo.html")
# Quienes inspeccionan urbanismo (Skarlet y Stephanie, 21-sep): dos por sector.
# Ezequiel Zamora: Gabriel Barrios y Mariana Rojas; Simón Rodríguez: Alejandro
# Bastidas y otro por definir (Gabriel asiste); Simón Bolívar: por definir. Van
# primero en el desplegable; el resto del padrón queda disponible después.
INSPECTORES_URB = ["Gabriel Barrios", "Mariana Rojas", "Alejandro Bastidas"]

cambios = []
def sustituir(s, viejo, nuevo, etiqueta, n=1):
    if s.count(viejo) < 1:
        sys.exit("✗ No se encontró el ancla de: %s" % etiqueta)
    cambios.append(etiqueta)
    return s.replace(viejo, nuevo, n)

# ══════════════════════════════════════════════════════════════════════════
# MAQUETA
# ══════════════════════════════════════════════════════════════════════════
H = motor.HTML
H = sustituir(H, "<title>Inspección de Servicios — GARMEL</title>", "<title>Inspección de Urbanismo — GARMEL</title>", "1· título")
H = sustituir(H, "<h1>INSPECCIÓN DE SERVICIOS PÚBLICOS</h1>", "<h1>INSPECCIÓN DE URBANISMO</h1>", "2· cabecera")
# Skarlet (21-sep): el sector va PRIMERO y condiciona la lista de manzanas. Sin
# sector se ven todas, cada una con el suyo; con sector, solo las de ese sector.
H = sustituir(H, """      <div class="campo">
        <label for="torre">Torre</label>
        <select id="torre"><option value="">— Seleccione torre —</option></select>
      </div>
      <div class="campo">
        <label for="convenio">Convenio</label>
        <select id="convenio"><option value="">—</option></select>
      </div>""",
"""      <div class="campo">
        <label for="convenio">Sector</label>
        <select id="convenio"><option value="">— Seleccione sector —</option>@@SECTORES@@</select>
      </div>
      <div class="campo">
        <label for="torre">Manzana / lote</label>
        <select id="torre"><option value="">— Seleccione manzana o lote —</option></select>
        <button type="button" class="btn-add" style="margin-top:6px" onclick="abrirNuevaManzana()">＋ Agregar manzana o lote</button>
        <div id="nueva-manzana" hidden style="margin-top:8px;padding:10px;border:1px dashed var(--azul);border-radius:8px;background:var(--azul-cl)">
          <label for="nm-sector">Sector</label>
          <select id="nm-sector">@@SECTORES@@</select>
          <label for="nm-nombre" style="margin-top:8px">Nombre (como en los planos)</label>
          <input type="text" id="nm-nombre" placeholder="Ej.: M-7, M-2 L3, Manzana B">
          <div style="display:flex;gap:8px;margin-top:8px">
            <button type="button" class="btn-add" onclick="guardarNuevaManzana()">Guardar</button>
            <button type="button" class="btn-add" onclick="document.getElementById('nueva-manzana').hidden=true">Cancelar</button>
          </div>
        </div>
      </div>""", "3· sector primero, manzana en vez de torre")
H = sustituir(H, 'placeholder="Se llena al elegir la torre"', 'placeholder="Se llena al elegir la manzana"', "5· placeholders", n=2)
H = sustituir(H, '<input type="text" id="residente" placeholder="Se llena al elegir la manzana">',
                 '<input type="text" id="residente" placeholder="Escriba el residente de hoy">', "5b· residente")
# 17-nov-2026 (Stephanie González): manda el maestro (v167). El residente escrito no se recuerda por manzana ni vuelve con
# «traer lo anterior», así que el campo ya no lo promete. El campo solo queda vacío cuando el maestro no tiene residente
# para la empresa; el texto mide 195 px y cabe a 375 px (el anterior medía 364 y se cortaba).
H = sustituir(H, """  <div class="tarjeta">
    <label style="font-weight:600;font-size:13px;color:#475569">Observación general</label>
    <textarea id="obs_general" placeholder="Lo que no cabe en ningún servicio..."></textarea>
  </div>""",
"""  <div class="tarjeta" id="agregar-seccion">
    <label style="font-weight:600;font-size:13px;color:#475569">¿Falta una sección?</label>
    <div style="display:flex;gap:8px;margin-top:6px">
      <input type="text" id="ns-nombre" placeholder="Nombre de la sección (ej.: Señalización)" style="flex:1">
      <button type="button" class="btn-add" style="width:auto;padding:0 14px" onclick="agregarSeccion()">＋ Agregar</button>
    </div>
  </div>
  <div class="tarjeta" id="tarjeta-actividades">
    <label style="font-weight:600;font-size:13px;color:#475569">Actividades en ejecución</label>
    <div class="act-pista">Lo que se está haciendo hoy en esta manzana. Lo que usted encontró o pidió corregir va abajo, en la observación general.</div>
    <textarea id="actividades" placeholder="Ej.: limpieza y desmalezamiento en la zona posterior; replanteo topográfico..."></textarea>
  </div>
  <div class="tarjeta">
    <label style="font-weight:600;font-size:13px;color:#475569">Observación general</label>
    <textarea id="obs_general" placeholder="Lo que no cabe en ninguna sección..."></textarea>
  </div>""", "6· agregar sección, actividades en ejecución (v114) y observación general")
# 6b · «Minutas de campo» (v116) la pone el motor antes de la observación general, que aquí quedó precedida por «¿Falta
# una sección?» y «Actividades en ejecución»: la tarjeta se baja para que vaya justo antes de la observación general, y
# «¿Falta una sección?» siga pegada a las secciones.
import re as _re
_min = _re.search(r'  <div class="tarjeta" id="tarjeta-minutas">.*?\n  </div>\n', H, _re.S)
if not _min:
    sys.exit("✗ No encontré la tarjeta de minutas del motor")
H = H.replace(_min.group(0), "", 1)
H = sustituir(H, """  <div class="tarjeta">
    <label style="font-weight:600;font-size:13px;color:#475569">Observación general</label>
    <textarea id="obs_general" placeholder="Lo que no cabe en ninguna sección..."></textarea>""",
_min.group(0).replace("Si en la visita se firmó una minuta", "Si en la visita se firmó una minuta") + """  <div class="tarjeta">
    <label style="font-weight:600;font-size:13px;color:#475569">Observación general</label>
    <textarea id="obs_general" placeholder="Lo que no cabe en ninguna sección..."></textarea>""", "6b· minutas, justo antes de la observación general")
H = sustituir(H, "<span id=\"lbl-siguiente\">Guardar y otra torre</span>", "<span id=\"lbl-siguiente\">Guardar y otra manzana</span>", "7· botón")
# 7c · El botón interno de Planificación (respuesta 4 de Skarlet): detrás del
# «⋯», enciende y apaga el campo «Proyectado» sin cambiar de enlace.
H = sustituir(H, """      <button type="button" class="hbtn hbtn-nuevo2" onclick="nuevoInforme()" title="Deja el formulario en blanco. Los informes guardados no se tocan">🧹 <span>Limpiar todo</span></button>""",
"""      <button type="button" class="hbtn hbtn-nuevo2" onclick="nuevoInforme()" title="Deja el formulario en blanco. Los informes guardados no se tocan">🧹 <span>Limpiar todo</span></button>
      <button type="button" class="hbtn hbtn-pdf" onclick="alternarPlanificacion()" title="Muestra u oculta el campo de cantidad proyectada, que carga Planificación">📊 <span>Proyectadas</span></button>""", "7c· botón de Planificación")
H = sustituir(H, 'title="Guarda este informe y prepara el de la siguiente torre, conservando inspector, fecha y estatus"',
                 'title="Guarda este informe y prepara el de la siguiente manzana, conservando inspector, fecha y estatus"', "7b· pie de botón")

C = motor.CSS
C = sustituir(C, ".pestanas{display:flex;gap:8px;margin:12px 0}", ".pestanas{display:none}", "8· sin pestañas")
C = sustituir(C, ".fila-apto.heredado{border-left:4px solid #f59e0b}",
""".fila-apto.heredado{border-left:4px solid #f59e0b}
.sino button.re-on{background:#b45309;color:#fff;border-color:#b45309}
.item.heredado .sino button.re-on{background:#fde68a;color:#78350f;border-color:#fcd34d}
.cant-fila{display:flex;gap:8px;align-items:center;margin-bottom:8px}
.cant-fila input{flex:1;min-width:0}
.cant-fila .ud{font-weight:700;color:#475569;min-width:44px;text-align:center}
.cant-fila select.ud-sel{flex:0 0 96px}
.cant-fila .et{font-size:12px;color:#475569;flex:0 0 78px}
.cant-fila input[readonly]{background:#f1f5f9;color:#0f172a;font-weight:700}
.cant-fila.ant-fila input{font-size:14px}.cant-fila .ud-ant{min-width:44px}
.proy{display:none}
body.plan .proy{display:flex}
body.plan .item{border-color:#1a237e}
.avance{font-size:13px;font-weight:700;color:#1a237e;min-width:44px;text-align:right}
body:not(.plan) .item.heredado.her-pr{border-left-color:transparent}
body:not(.plan) .item.heredado.her-pr .etq-her{display:none}
.cam-partida{margin:2px 0 6px;min-height:40px;font-size:13px}
.cam-aviso{font-size:12px;color:#166534;font-weight:600;margin:-2px 0 8px}
.cam-aviso:empty{display:none}
.camiones{margin:0 0 8px;padding:8px;border:1px dashed #94a3b8;border-radius:8px;background:#f8fafc}
.camiones:not(.con) .cam-base{display:none}
.camion{border-top:1px solid #e2e8f0;padding:6px 0}
.camion:first-child{border-top:0}
.cam-cab{display:flex;justify-content:space-between;align-items:center;font-size:13px;color:#334155;margin-bottom:4px}
.cam-cab .quitar-cam{background:none;border:0;color:#b91c1c;font-size:12px;padding:4px 10px;min-height:44px}   /* v163: 44 px como todo botón */
.cam-ayuda{font-size:12px;color:#475569;margin-top:3px}
.cam-ayuda:empty{display:none}
.camiones .cam-ant{margin-top:6px;border-style:solid}
.cam-campos{display:grid;grid-template-columns:1.5fr 1fr .7fr;gap:6px;align-items:end}
.cam-campos label{display:flex;flex-direction:column;font-size:11px;color:#64748b;min-width:0}
.cam-campos input{min-width:0;width:100%}
.cam-total{font-size:13px;font-weight:700;color:#1a237e;margin:4px 0}
/* v163: en Desmalezamiento y Movimiento de tierra los camiones son registro: sin acumulado anterior, y una nota lo dice */
.camiones.registro .cam-base{display:none!important}
.cam-nota{font-size:12px;color:#475569;margin:0 0 4px}
.maq{display:flex;flex-direction:column;font-size:12px;color:#64748b;margin:0 0 8px}
.maq input{min-width:0;width:100%;margin-top:3px;min-height:44px}
.cant[readonly]{background:#eef2ff}
.plan-aviso{background:#e8eaf6;border:1px solid #1a237e;color:#1a237e;border-radius:8px;padding:8px 12px;margin:0 12px 8px;font-size:13px;font-weight:700}""", "9· estilos de cantidad, calidad y planificación")

# ══════════════════════════════════════════════════════════════════════════
# MOTOR
# ══════════════════════════════════════════════════════════════════════════
J = motor.JS

# 10 · Identidad
J = sustituir(J, "(TEST_MODE ? 'PRUEBA-' : '') + 'SRV-' + sec", "(TEST_MODE ? 'PRUEBA-' : '') + 'URB-' + sec", "10a· prefijo URB")
J = sustituir(J, "id: idActual || ('srv_' + Date.now()),", "id: idActual || ('urb_' + Date.now()),", "10b· id local")
J = sustituir(J, "    tipo: 'servicios',\n", "    tipo: 'urbanismo',\n", "10c· tipo en los datos")
J = sustituir(J, "return { clave, numero: d.nro, tipo: 'servicios', ambito: 'torre',",
                 "return { clave, numero: d.nro, tipo: 'urbanismo', ambito: 'torre',", "10d· tipo en el sobre")
J = sustituir(J, "const TIPO_INFORME = 'servicios';", "const TIPO_INFORME = 'urbanismo';", "10g· tipo en la consulta del historial")
for k in ["items", "list", "torres", "actual"]:
    J = sustituir(J, "'garmel_srv_%s'" % k, "'garmel_urb_%s'" % k, "10e· clave garmel_urb_%s" % k)
J = sustituir(J, "indexedDB.open('garmel_servicios', 1)", "indexedDB.open('garmel_urbanismo', 1)", "10f· base de fotos propia")

# 11 · La cabecera: el sector se muestra con su nombre, la empresa sale del
# sector, las manzanas agregadas se recuerdan.
# 11a · El desplegable de sectores es fijo (viene del HTML): elegir una manzana
# no lo rehace, solo marca el sector de esa manzana.
J = sustituir(J, "  conv.innerHTML = '<option value=\"\">\u2014</option>';\n  aviso.innerHTML = '';",
                 "  aviso.innerHTML = '';", "11a· el desplegable de sectores no se rehace")
J = sustituir(J, """  const filas = entradasDe(t);
  filas.forEach(f => {
    const o = document.createElement('option');
    o.value = f.c; o.textContent = f.c; conv.appendChild(o);
  });
""", "  const filas = entradasDe(t);\n", "11a'· la manzana fija su sector")
# 11b · Elegir sector filtra las manzanas; si la elegida no es de ese sector, se
# suelta. Sin manzana, la empresa ya se sabe por el sector.
J = sustituir(J, """function alElegirConvenio(){
  const t = document.getElementById('torre').value;
  const c = document.getElementById('convenio').value;
""", """function alElegirConvenio(){
  const t = document.getElementById('torre').value;
  const c = document.getElementById('convenio').value;
  llenarManzanas(c);
  // Sin sector, o con otro, la manzana elegida ya no corresponde: se suelta.
  if (t && (!c || !entradasDe(t).some(x => x.c === c))){ document.getElementById('torre').value = ''; alElegirTorre(); }
  if (!document.getElementById('torre').value) { const _e = c ? (EMPRESA_POR_SECTOR[c] || '') : ''; document.getElementById('empresa').value = _e; document.getElementById('residente').value = residenteDe(_e); }   // v167
""", "11b· el sector filtra las manzanas")
J = sustituir(J, """  // QC de UX del 7-oct-2026: el mismo orden que en obra (por letra y número: D-08, J-07…, T-01…T-58).
  const natural = t => [t.replace(/-.*/, ''), parseInt(t.replace(/^[^0-9]*/, ''), 10) || 0];
  torresUnicas().sort((a, b) => { const x = natural(a), y = natural(b); return x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : x[1] - y[1]; }).forEach(t => {
    const o = document.createElement('option'); o.value = t; o.textContent = t; sel.appendChild(o);
  });
""", """  manzanasRecordadas().forEach(m => { if (!TORRES_DATA.some(x => x.t === m.t)) TORRES_DATA.push(m); });
  llenarManzanas('');
""", "11b'· arranque: manzanas recordadas y lista completa")
# 11c · Sin manzana, la empresa es la del sector elegido (tras «Sig. manzana» el
# sector se conserva y la empresa quedaba vacía hasta elegir manzana).
J = sustituir(J, "  if (!t) { document.getElementById('empresa').value = '';",
                 "  if (!t) { document.getElementById('empresa').value = EMPRESA_POR_SECTOR[conv.value] || '';", "11c· empresa del sector sin manzana")
J += r"""
// La lista de manzanas según el sector: con sector, solo las suyas; sin sector,
// todas, cada una con el suyo al lado para que M-2 de un sector no se confunda
// con M-2 de otro. Un sector sin manzanas cargadas lo dice en la propia lista.
function llenarManzanas(c){
  const sel = document.getElementById('torre');
  const actual = sel.value;
  const lista = torresUnicas().filter(t => !c || entradasDe(t).some(x => x.c === c));
  sel.innerHTML = '';
  const o0 = document.createElement('option'); o0.value = '';
  o0.textContent = !c ? '\u2014 Seleccione manzana o lote \u2014'
                 : lista.length ? '\u2014 Seleccione manzana o lote \u2014'
                 : '\u2014 Sin manzanas cargadas: agr\u00e9guela abajo \u2014';
  sel.appendChild(o0);
  lista.forEach(t => {
    const e0 = entradasDe(t)[0];
    const o = document.createElement('option'); o.value = t;
    o.textContent = c ? t : t + (e0 ? ' \u00b7 ' + (NOMBRE_SECTOR[e0.c] || e0.c) : '');
    sel.appendChild(o);
  });
  if (actual && lista.includes(actual)) sel.value = actual;
}
// Lo recordado se lee como lista o nada: una memoria que no es lista rompía
// el arranque (QC de estrés del 24-sep).
function manzanasRecordadas(){
  // 26-nov-2026: lo recordado con otro nombre («M6», «M02; T12»…) vuelve como la manzana de la lista (comun/ubicacion.js).
  try { const v = JSON.parse(localStorage.getItem(CLAVE_MANZANAS) || '[]'); return Array.isArray(v) ? v.filter(m => m && m.t && m.c).map(m => Object.assign({}, m, { t: manzanaCanonica(m.c, m.t) })) : []; } catch(e){ return []; }
}
function abrirNuevaManzana(){
  const caja = document.getElementById('nueva-manzana');
  caja.hidden = false;
  const c = document.getElementById('convenio').value;
  if (c) document.getElementById('nm-sector').value = c;
  document.getElementById('nm-nombre').focus();
}
// Una manzana nueva entra en el desplegable, con la empresa de su sector, y
// queda en este teléfono para los próximos informes.
function guardarNuevaManzana(){
  const c = document.getElementById('nm-sector').value;
  const nombre = manzanaCanonica(c, document.getElementById('nm-nombre').value);
  if (!c || !nombre){ alert('Elija el sector y escriba el nombre de la manzana o lote.'); return; }
  // 26-nov-2026: si lo escrito es una manzana de la lista de su sector («M6» en Simón Rodríguez), se elige esa.
  const deLista = TORRES_DATA.find(x => x.t === nombre && x.c === c);
  if (deLista){ document.getElementById('convenio').value = c; llenarManzanas(c); document.getElementById('torre').value = nombre; alElegirTorre();
    document.getElementById('nm-nombre').value = ''; document.getElementById('nueva-manzana').hidden = true; return; }
  // El nombre es único en todo el sitio, no por sector: la memoria de la visita
  // anterior va por nombre, y dos «M-2» mezclarían sus historiales.
  const ya = TORRES_DATA.find(x => x.t === nombre);
  if (ya){ alert('«' + nombre + '» ya está en la lista, en ' + (NOMBRE_SECTOR[ya.c] || ya.c) + '.' + (ya.c !== c ? '\n\nEl nombre tiene que ser distinto en cada sector: escríbalo con el sector, por ejemplo «' + nombre + ' ' + (NOMBRE_SECTOR[c] || '').split(' ').map(w => w[0]).join('') + '».' : '')); return; }
  const fila = { t: nombre, c: c, e: EMPRESA_POR_SECTOR[c] || '', r: residenteDe(EMPRESA_POR_SECTOR[c] || '') };   // v167
  TORRES_DATA.push(fila);
  const rec = manzanasRecordadas(); rec.push(fila);
  try { localStorage.setItem(CLAVE_MANZANAS, JSON.stringify(rec)); } catch(e){}
  document.getElementById('convenio').value = c;
  llenarManzanas(c);
  document.getElementById('torre').value = nombre; alElegirTorre();
  document.getElementById('nm-nombre').value = '';
  document.getElementById('nueva-manzana').hidden = true;
}
"""

# 11z · En urbanismo el N/A es de la CALIDAD (B / R / M / N/A), no una respuesta: no saca la partida del avance, que
# sale de la cantidad. La leyenda y la nota de servicios hablarían de un «NO» que aquí no existe, así que no van.
H = sustituir(H, "leyenda: '<b>N/A</b> es solo para lo que <b>no aplica en esta torre</b>. Si no existe o no está hecho, es <b>NO</b>.',", "leyenda: '',", "11z· sin leyenda de N/A")
H = sustituir(H, "nota: 'N/A = no aplica en esta torre. Si no existe o no está hecho, quite el N/A y marque NO.'", "nota: ''", "11z· sin nota de N/A")

# 12 · La fila de partida: cantidad ejecutada con unidad fija, proyectada (solo
# planificación), calidad B / R / M / N-A y observación.
J = sustituir(J, "  d.innerHTML =\n    '<div class=\"cab-item\">' +",
                 "  const ud = unidadDe(sid, nombre, fijo);\n  d.innerHTML =\n    '<div class=\"cab-item\">' +", "12a· unidad de la partida")
J = sustituir(J, r"""    '<div class="sino">' +
      '<button type="button" onclick="marcarSN(this,\'SI\')">SÍ</button>' +
      '<button type="button" onclick="marcarSN(this,\'NO\')">NO</button>' +
      '<button type="button" onclick="marcarSN(this,\'NA\')">N/A</button>' +
    '</div>' +""",
r"""    hoyHtml(sid, nombre, ud) +
    '<div class="cant-fila acum"><span class="et">' + (diario(sid, nombre) ? 'Acumulado' : 'Ejecutado') + '</span><input type="text" inputmode="decimal" class="cant" placeholder="' + (diario(sid, nombre) ? 'Anterior + hoy' : 'Cantidad a la fecha') + '"' + (diario(sid, nombre) ? ' readonly tabindex="-1"' : '') + ' oninput="numero(this); marcar()">' + ud + '</div>' +
    '<div class="cant-fila proy"><span class="et">Proyectado</span><input type="text" inputmode="decimal" class="pr" placeholder="Cantidad proyectada" oninput="numero(this); marcar()"><span class="avance"></span></div>' +
    camionesHtml(sid, nombre) + maquinariaHtml(sid, nombre) +
    '<div class="sino">' +
      '<button type="button" onclick="marcarSN(this,\'B\')">B</button>' +
      '<button type="button" onclick="marcarSN(this,\'R\')">R</button>' +
      '<button type="button" onclick="marcarSN(this,\'M\')">M</button>' +
      '<button type="button" onclick="marcarSN(this,\'NA\')">N/A</button>' +
    '</div>' +
    '<label class="btn-camara cam-partida">📷 Foto de esta partida<input type="file" accept="image/*" capture="environment" onchange="fotoDePartida(event, this)"></label>' +
    '<div class="cam-aviso"></div>' +""", "12b· cantidad, proyectada y calidad")
# 12c · La foto desde la partida (v113, 2-oct-2026, pedido de una inspectora de urbanismo: «en Desmalezamiento falta el
# ítem de fotos»). Las fotos de urbanismo son de la SECCIÓN y su bloque queda al final, después de todas las partidas:
# desde la primera no se ve. Cada partida tiene ahora su botón; la foto entra al mismo bloque de la sección, con el
# nombre de la partida como descripción, y la fila lo confirma. El tope sigue siendo el de la sección.
J += r"""
function fotoDePartida(ev, inp){
  const it = inp.closest('.item'), sid = it.parentElement.id.replace('items-', '');
  const n = it.querySelector('.nombre'), libre = it.querySelector('.nombre-libre');
  const nombre = ((n ? n.textContent : (libre ? libre.value : '')) || '').trim();
  const grid = document.getElementById('fotos-' + sid), cabian = MAX_FOTOS_SECCION - grid.children.length;
  const eran = (ev.target.files || []).length;
  tomarFotos(ev, 'fotos-' + sid, nombre);
  const aviso = it.querySelector('.cam-aviso');
  if (aviso) aviso.textContent = (eran && cabian > 0)
    ? '✓ Foto agregada a las fotografías de esta sección (abajo), con el nombre de la partida.' : '';
}
"""
J += r"""
// La cantidad es texto con teclado decimal, no type=number: en un teléfono con
// teclado es-VE el decimal es la coma, y un campo number la rechaza y queda
// vacío (QC del 21-sep). Aquí la coma pasa a punto, y solo entran dígitos: sin
// signo, así que no hay cantidades negativas.
function numero(el){
  let v = String(el.value || '').replace(/,/g, '.').replace(/[^0-9.]/g, '');
  const p = v.split('.'); if (p.length > 2) v = p[0] + '.' + p.slice(1).join('');
  if (v !== el.value) el.value = v;
}
function unidadDe(sid, nombre, fijo){
  const u = ((UNIDAD_DE[sid] || {})[nombre]) || '';
  if (fijo && u) return '<span class="ud">' + u + '</span>';
  return '<select class="ud-sel" onchange="marcar()"><option value="">unidad</option>' +
    UNIDADES.map(x => '<option' + (x === u ? ' selected' : '') + '>' + x + '</option>').join('') + '</select>';
}
function unidadLeida(it){
  const s = it.querySelector('.ud-sel'); if (s) return s.value || '';
  const e = it.querySelector('.ud'); return e ? e.textContent.trim() : '';
}
// Al heredar de la visita anterior pasa el acumulado, no los camiones: esos
// viajes ya están dentro del acumulado y contarlos otra vez lo inflaría.
function ponerCant(el, it, heredando){
  el.querySelector('.cant').value = it.cant || '';
  { const h = el.querySelector('.hoy'), a = el.querySelector('.ant');   // v188
    if (h && a) {
      if (heredando) { a.value = it.cant || ''; h.value = ''; }
      else { h.value = it.hoy || ''; a.value = it.anterior !== undefined ? it.anterior : (it.hoy ? '' : (it.cant || '')); }
      recalcHoy(el);
    } }
  el.querySelector('.pr').value = it.pr || '';
  const s = el.querySelector('.ud-sel'); if (s && it.ud) s.value = it.ud;
  if (!heredando) ponerCamiones(el, it);
  else {
    const c = el.querySelector('.camiones');
    if (c){ c._antes = ((it.camiones || []).length ? it.camiones : (it.camionesAntes || []))
                        .filter(x => clavePlaca(x.placa)).map(x => ({ placa: String(x.placa).trim().toUpperCase(), m3: String(x.m3 || '').trim() }));
            botonCamionesAnteriores(c); }
  }
  // v163: la maquinaria es del día: se restaura con el borrador y no se hereda de la visita anterior
  { const mq = el.querySelector('.maquinaria'); if (mq) mq.value = heredando ? '' : (it.maquinaria || ''); }
  actualizarAvance(el);
}
// % de avance = ejecutado / proyectado, solo cuando hay proyectado. Sin él no
// se inventa ningún porcentaje.
function actualizarAvance(it){
  const c = parseFloat(it.querySelector('.cant').value), p = parseFloat(it.querySelector('.pr').value);
  const a = it.querySelector('.avance');
  a.textContent = (p > 0 && c >= 0) ? Math.round(c / p * 100) + '%' : '';
}
function actualizarAvances(){ document.querySelectorAll('.item').forEach(actualizarAvance); }

// ── v188 · Lo del día y el acumulado (27-oct-2026, Diego Orta con Gabriel Barrios) ──────────────────────────────
// «El reporte que ellos hagan es lo que retiran en el día, y que se vaya sumando»: cada partida lleva «Hoy» (lo de esta
// visita) y «Anterior» (el acumulado de la visita anterior, que llega solo al heredar y se puede corregir), y el
// «Acumulado» se calcula: anterior + hoy. El dato sigue llevando `cant` = acumulado —el PDF, el compilado y Smartsheet
// lo leen igual— y suma `hoy` y `anterior`. Un borrador viejo (sin `hoy`) abre con su cantidad como anterior. En «Bote
// de material» lo de hoy ya lo dan los camiones (v163) y queda como estaba.
function diario(sid, nombre){ return (CAMIONES_CALCULAN[sid] || []).indexOf(nombre) < 0; }
function hoyHtml(sid, nombre, ud){
  if (!diario(sid, nombre)) return '';
  return '<div class="cant-fila hoy-fila"><span class="et">Hoy</span><input type="text" inputmode="decimal" class="hoy" placeholder="Lo ejecutado hoy" oninput="numero(this); recalcHoy(this); marcar()">' + ud + '</div>' +
    '<div class="cant-fila ant-fila"><span class="et">Anterior</span><input type="text" inputmode="decimal" class="ant" placeholder="0" oninput="numero(this); recalcHoy(this); marcar()"><span class="ud-ant"></span></div>';
}
function recalcHoy(el){
  const it = el.classList && el.classList.contains('item') ? el : el.closest('.item'); if (!it) return;
  const h = it.querySelector('.hoy'), a = it.querySelector('.ant'), c = it.querySelector('.cant'); if (!h || !a || !c) return;
  c.value = (h.value || a.value) ? redondear((parseFloat(a.value) || 0) + (parseFloat(h.value) || 0)) : '';
  actualizarAvance(it);
}
function hoyDe(it){
  const h = it.querySelector('.hoy'), a = it.querySelector('.ant'); if (!h || !a) return {};
  const o = {}; if (h.value.trim()) o.hoy = h.value.trim(); if (a.value.trim()) o.anterior = a.value.trim(); return o;
}

// ── Camiones (Skarlet, 24-sep) ─────────────────────────────────────────────
// En «Bote de material» se anota cada camión de la visita: placa, m³ que carga
// y viajes. El ejecutado sigue siendo el ACUMULADO a la fecha: es el acumulado
// anterior más lo de los camiones de hoy, y mientras haya camiones se calcula
// solo. El acumulado anterior se toma del ejecutado que había al agregar el
// primer camión —el heredado de la visita anterior, o lo escrito— y se puede
// corregir. Sin camiones, el ejecutado vuelve a escribirse a mano.
function camionesHtml(sid, nombre){
  if ((CAMIONES[sid] || []).indexOf(nombre) < 0) return '';
  // v163: fuera de «Bote de material» los camiones son registro y evidencia del día: no calculan el ejecutado.
  const calcula = (CAMIONES_CALCULAN[sid] || []).indexOf(nombre) >= 0;
  return '<div class="camiones' + (calcula ? '' : ' registro') + '">' +
    (calcula ? '' : '<div class="cam-nota">Los camiones de hoy quedan como registro. La cantidad ejecutada se escribe arriba, a mano.</div>') +
    '<div class="cant-fila cam-base"><span class="et">Acumulado anterior</span><input type="text" inputmode="decimal" class="base" placeholder="0" oninput="numero(this); recalcCamiones(this)"><span class="ud">m³</span></div>' +
    '<div class="cam-lista"></div><div class="cam-total"></div>' +
    '<button type="button" class="btn-add" onclick="agregarCamion(this)">🚚 ＋ Agregar camión</button>' +
    '<button type="button" class="btn-add cam-ant" style="display:none" onclick="traerCamionesAnteriores(this)"></button></div>';
}
// v163: «Maquinaria que operó hoy», texto libre por partida, mientras llega la lista de máquinas de Urbanismo.
function maquinariaHtml(sid, nombre){
  if ((MAQUINARIA[sid] || []).indexOf(nombre) < 0) return '';
  return '<label class="maq">Maquinaria que operó hoy<input type="text" class="maquinaria" placeholder="Ej.: retroexcavadora, patrol, vibrocompactador" oninput="marcar()"></label>';
}
function maquinariaDe(it){ const m = it.querySelector('.maquinaria'); const v = m ? m.value.trim() : ''; return v ? { maquinaria: v } : {}; }
function filaCamion(c, x){
  x = x || {};
  const esc = v => String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
  const f = document.createElement('div'); f.className = 'camion';
  f.innerHTML = '<div class="cam-cab"><b class="cam-n"></b><button type="button" class="quitar-cam" onclick="quitarCamion(this)">Quitar</button></div>' +
    '<div class="cam-campos">' +
      '<label>Placa o N° del camión<input type="text" class="placa" autocapitalize="characters" autocomplete="off" list="placas-conocidas" value="' + esc(x.placa) + '" onfocus="listaDePlacas()" onchange="alCambiarPlaca(this)"></label>' +
      '<label>m³ por viaje<input type="text" inputmode="decimal" class="m3" value="' + esc(x.m3) + '" oninput="numero(this); recalcCamiones(this)" onchange="recordarCamion(this.closest(\'.camion\'))"></label>' +
      '<label>Viajes<input type="text" inputmode="numeric" class="viajes" value="' + esc(x.viajes == null ? '1' : x.viajes) + '" oninput="this.value=this.value.replace(/\\D/g,\'\'); recalcCamiones(this)"></label>' +
    '</div><div class="cam-ayuda"></div>';
  c.querySelector('.cam-lista').appendChild(f);
  return f;
}
function agregarCamion(btn){
  const c = btn.closest('.camiones'), it = c.closest('.item');
  tocado(btn);
  if (!c.classList.contains('registro') && !c.querySelector('.camion')) c.querySelector('.base').value = it.querySelector('.cant').value;
  filaCamion(c).querySelector('.placa').focus();
  recalcCamiones(c); marcar();
}
function quitarCamion(btn){
  const f = btn.closest('.camion'), c = f.closest('.camiones');
  const placa = f.querySelector('.placa').value.trim();
  if ((placa || f.querySelector('.m3').value) && !confirm('¿Quitar el camión' + (placa ? ' ' + placa : '') + '?')) return;
  tocado(btn); f.remove(); recalcCamiones(c); marcar();
}
// Declarada con function y no con const: el arranque reabre el borrador —y
// con él sus camiones— antes de que se ejecute esta parte del código, y una
// const aquí rompía la reapertura (QC6 de estrés, 24-sep).
function redondear(x){ return String(Math.round(x * 100) / 100); }
function recalcCamiones(el){
  const c = el.closest('.camiones'); if (!c) return;
  const it = c.closest('.item'), cant = it.querySelector('.cant'), base = c.querySelector('.base');
  const filas = [...c.querySelectorAll('.camion')];
  let hoy = 0, viajes = 0;
  filas.forEach((f, k) => {
    f.querySelector('.cam-n').textContent = 'Camión ' + (k + 1);
    const v = parseInt(f.querySelector('.viajes').value, 10) || 0;
    hoy += (parseFloat(f.querySelector('.m3').value) || 0) * v; viajes += v;
  });
  const registro = c.classList.contains('registro');   // v163: no toca el ejecutado
  if (filas.length){
    c.classList.add('con');
    if (!registro){ cant.readOnly = true; cant.value = (base.value || hoy) ? redondear((parseFloat(base.value) || 0) + hoy) : ''; }
    c.querySelector('.cam-total').textContent = filas.length + ' camión(es) · ' + viajes + ' viaje(s) · ' + redondear(hoy) + ' m³ hoy' + (registro ? ' (registro)' : '');
  } else {
    c.classList.remove('con'); c.querySelector('.cam-total').textContent = '';
    if (!registro && cant.readOnly){ cant.readOnly = false; cant.value = base.value; }
  }
  botonCamionesAnteriores(c);
  actualizarAvance(it);
}
function camionesDe(it){
  const c = it.querySelector('.camiones'); if (!c) return {};
  const lista = [...c.querySelectorAll('.camion')].map(f => ({
    placa: f.querySelector('.placa').value.trim().toUpperCase(),
    m3: f.querySelector('.m3').value.trim(),
    viajes: f.querySelector('.viajes').value.trim()
  })).filter(x => x.placa || x.m3);
  const d = lista.length ? { camiones: lista, base: c.querySelector('.base').value.trim() } : {};
  if ((c._antes || []).length) d.camionesAntes = c._antes;
  return d;
}
function ponerCamiones(el, it){
  const c = el.querySelector('.camiones'); if (!c) return;
  c.querySelector('.cam-lista').innerHTML = '';
  c.querySelector('.base').value = it.base || '';
  (it.camiones || []).forEach(x => filaCamion(c, x));
  c._antes = it.camionesAntes || [];
  recalcCamiones(c);
}

// ── Memoria de camiones (1-oct-2026, pedido de los inspectores de urbanismo) ──
// Dos ayudas para no volver a escribir lo mismo cada día. NINGUNA trae viajes:
// los viajes son de hoy y los cuenta el inspector.
//  · Al escribir una placa que ya se anotó antes, se llenan sus m³ por viaje.
//    La memoria sale del último informe de cada manzana y de lo escrito en
//    este teléfono. Si los m³ ya están escritos, no se pisan.
//  · Si la visita anterior de la manzana tuvo camiones, un botón los trae a la
//    lista con los viajes en blanco. Esa lista viaja con el borrador
//    (camionesAntes), porque al guardar el borrador de hoy el «estado de la
//    manzana» pasa a ser el de hoy y la visita anterior ya no está a mano.
function clavePlaca(p){ return String(p || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); }
function camionesConocidos(){
  const m = {};
  const poner = x => { const k = clavePlaca(x && x.placa); if (k && parseFloat(x.m3) > 0) m[k] = { placa: String(x.placa).trim().toUpperCase(), m3: String(x.m3).trim() }; };
  try { const es = estadosDeTorres(); Object.keys(es).forEach(t => (es[t].general || []).forEach(g => (g.items || []).forEach(it => {
    (it.camionesAntes || []).forEach(poner); (it.camiones || []).forEach(poner); }))); } catch (e) {}
  // lo escrito en este teléfono es lo más reciente que se sabe de cada camión
  try { const g = JSON.parse(localStorage.getItem('garmel_urb_camiones') || '{}'); Object.keys(g).forEach(k => poner(g[k])); } catch (e) {}
  return m;
}
function recordarCamion(f){
  if (!f) return;
  const placa = f.querySelector('.placa').value.trim().toUpperCase(), m3 = f.querySelector('.m3').value.trim(), k = clavePlaca(placa);
  if (!k || !(parseFloat(m3) > 0)) return;
  try { const g = JSON.parse(localStorage.getItem('garmel_urb_camiones') || '{}'); g[k] = { placa: placa, m3: m3 };
        localStorage.setItem('garmel_urb_camiones', JSON.stringify(g)); } catch (e) {}
}
function listaDePlacas(){
  let d = document.getElementById('placas-conocidas');
  if (!d){ d = document.createElement('datalist'); d.id = 'placas-conocidas'; document.body.appendChild(d); }
  const m = camionesConocidos();
  d.innerHTML = Object.keys(m).sort().map(k => '<option value="' + escapar(m[k].placa).replace(/"/g, '&quot;') + '">' + escapar(m[k].m3) + ' m³</option>').join('');
}
function alCambiarPlaca(inp){
  const f = inp.closest('.camion'), c = f.closest('.camiones'), ay = f.querySelector('.cam-ayuda'), m3 = f.querySelector('.m3');
  inp.value = inp.value.trim().toUpperCase();
  const k = clavePlaca(inp.value), con = camionesConocidos()[k];
  let nota = '';
  if (k && [...c.querySelectorAll('.camion')].some(o => o !== f && clavePlaca(o.querySelector('.placa').value) === k)) nota = '⚠️ Ese camión ya está en esta lista.';
  else if (con && !m3.value.trim()){ m3.value = con.m3; nota = 'Se pusieron los m³ de la última vez que se anotó este camión. Corríjalos si cambió.'; }
  ay.textContent = nota;
  recordarCamion(f); recalcCamiones(c); marcar();
}
// Los camiones de la visita anterior que todavía no están en la lista de hoy.
function camionesPorTraer(c){
  const hoy = [...c.querySelectorAll('.camion .placa')].map(i => clavePlaca(i.value));
  return (c._antes || []).filter(x => clavePlaca(x.placa) && hoy.indexOf(clavePlaca(x.placa)) < 0);
}
function botonCamionesAnteriores(c){
  const b = c.querySelector('.cam-ant'); if (!b) return;
  const n = camionesPorTraer(c).length;
  b.style.display = n ? '' : 'none';
  b.textContent = '🚚 Traer ' + (n === 1 ? 'el camión' : 'los ' + n + ' camiones') + ' de la visita anterior (sin viajes)';
}
function traerCamionesAnteriores(btn){
  const c = btn.closest('.camiones'), it = c.closest('.item');
  tocado(btn);
  if (!c.classList.contains('registro') && !c.querySelector('.camion')) c.querySelector('.base').value = it.querySelector('.cant').value;
  camionesPorTraer(c).forEach(x => filaCamion(c, { placa: x.placa, m3: x.m3, viajes: '' }));
  recalcCamiones(c); marcar();
}
"""
# 13 · Cuatro calidades en vez de tres respuestas.
J = sustituir(J, "  const ya = ['si-on','no-on','na-on'].some(c => btn.classList.contains(c));",
                 "  const ya = ['si-on','re-on','no-on','na-on'].some(c => btn.classList.contains(c));", "13a· ya marcado")
J = sustituir(J, "classList.remove('si-on','no-on','na-on')", "classList.remove('si-on','re-on','no-on','na-on')", "13b· desmarcar", n=2)
J = sustituir(J, "  if (!ya || confirmar) btn.classList.add(v === 'SI' ? 'si-on' : v === 'NO' ? 'no-on' : 'na-on');",
                 "  if (!ya || confirmar) btn.classList.add({ B: 'si-on', R: 're-on', M: 'no-on', NA: 'na-on' }[v] || 'na-on');", "13c· marcar")
J = sustituir(J, """  if (v === 'SI') g.children[0].classList.add('si-on');
  if (v === 'NO') g.children[1].classList.add('no-on');
  if (v === 'NA') g.children[2].classList.add('na-on');""",
"""  if (v === 'B')  g.children[0].classList.add('si-on');
  if (v === 'R')  g.children[1].classList.add('re-on');
  if (v === 'M')  g.children[2].classList.add('no-on');
  if (v === 'NA') g.children[3].classList.add('na-on');""", "13d· poner")
J = sustituir(J, """  if (g.querySelector('.si-on')) return 'SI';
  if (g.querySelector('.no-on')) return 'NO';
  if (g.querySelector('.na-on')) return 'NA';""",
"""  if (g.querySelector('.si-on')) return 'B';
  if (g.querySelector('.re-on')) return 'R';
  if (g.querySelector('.no-on')) return 'M';
  if (g.querySelector('.na-on')) return 'NA';""", "13e· leer")

# 14 · La cantidad viaja, se restaura, se hereda y cuenta como contenido.
J = sustituir(J, "      obs: (it.querySelector('textarea').value || '').trim(),\n",
                 "      obs: (it.querySelector('textarea').value || '').trim(),\n      cant: (it.querySelector('.cant').value || '').trim(),\n      ...hoyDe(it),\n      pr: (it.querySelector('.pr').value || '').trim(),\n      ud: unidadLeida(it),\n      ...camionesDe(it),\n      ...maquinariaDe(it),\n", "14a· datos")
# 14a' · Una proyectada que vino de la visita anterior no es «sin revisar»: es la
# meta, y sigue vigente. El ítem que solo trae proyectado no viaja con la marca
# de heredado —el relevo la imprime en ámbar como «sin revisar» (r22)—.
J = sustituir(J, "      heredado: it.dataset.heredado || ''\n    }))\n    // Un agregado sin respuesta no viaja",
                 "      heredado: it.classList.contains('her-pr') ? '' : (it.dataset.heredado || '')\n    }))\n    // Un agregado sin respuesta no viaja", "14a'· proyectada heredada sin marca")
J = sustituir(J, "    .filter(i => !i.agregado || i.sn || i.obs),", "    .filter(i => !i.agregado || i.sn || i.obs || i.cant),", "14b· agregado con cantidad viaja")
J = sustituir(J, "        ponerSN(el, it.sn);\n        el.querySelector('textarea').value = it.obs || '';",
                 "        ponerSN(el, it.sn);\n        el.querySelector('textarea').value = it.obs || '';\n        ponerCant(el, it);", "14c· restaurar", n=1)
J = sustituir(J, "      ponerSN(el, it.sn);\n      el.querySelector('textarea').value = it.obs || '';\n      if (it.sn || it.obs){ el.classList.add('heredado');",
                 "      ponerSN(el, it.sn);\n      el.querySelector('textarea').value = it.obs || '';\n      ponerCant(el, it, true);\n      if (!(it.sn || it.obs) && (it.cant || it.pr)) el.classList.add('her-pr');   // v188: el acumulado heredado es el punto de partida, no «sin revisar»\n      if (it.sn || it.obs || it.cant || it.pr){ el.classList.add('heredado');", "14d· heredar con cantidad")
J = sustituir(J, "        nombre: i.nombre, agregado: i.agregado, sn: i.sn, obs: i.obs,",
                 "        nombre: i.nombre, agregado: i.agregado, sn: i.sn, obs: i.obs, cant: i.cant, pr: i.pr, ud: i.ud,\n"
                 "        // los camiones (placa y m³, sin viajes) y la lista de la visita anterior: de aquí salen la\n"
                 "        // memoria por placa y el botón «traer los camiones de la visita anterior» (v104)\n"
                 "        ...((i.camiones || []).length ? { camiones: i.camiones.map(x => ({ placa: x.placa, m3: x.m3 })) } : {}),\n"
                 "        ...((i.camionesAntes || []).length ? { camionesAntes: i.camionesAntes } : {}),", "14e· memoria de la manzana")
J = sustituir(J, "  const contestado = (d.general || []).some(g => (g.items || []).some(i => i.sn || i.obs)) ||",
                 "  const contestado = (d.general || []).some(g => (g.items || []).some(i => i.sn || i.obs || i.cant || i.pr || (i.camiones || []).length || (i.maquinaria || '').trim())) ||", "14f· contestado")
J = sustituir(J, "                                      (g.items || []).some(i => i.sn || (i.obs || '').trim())) &&",
                 "                                      (g.items || []).some(i => i.sn || i.cant || i.pr || (i.obs || '').trim() || (i.camiones || []).length || (i.maquinaria || '').trim())) &&", "14g· vacío")
J = sustituir(J, "  return ![...document.querySelectorAll('.item')].some(it =>\n    valorSN(it) || (it.querySelector('textarea').value || '').trim());",
                 "  return ![...document.querySelectorAll('.item')].some(it =>\n    valorSN(it) || it.querySelector('.cant').value || it.querySelector('.pr').value || (it.querySelector('textarea').value || '').trim() || it.querySelector('.camion') || (it.querySelector('.maquinaria') || {}).value);", "14h· en blanco")
J = sustituir(J, "  const items = [...document.querySelectorAll('.item')].filter(it => valorSN(it) || (it.querySelector('textarea').value || '').trim());",
                 "  const items = [...document.querySelectorAll('.item')].filter(it => valorSN(it) || it.querySelector('.cant').value || it.querySelector('.pr').value || (it.querySelector('textarea').value || '').trim());", "14i· solo heredado")
J = sustituir(J, "    const hechos = items.filter(i => valorSN(i)).length;",
                 "    const hechos = items.filter(i => valorSN(i) || i.querySelector('.cant').value).length;", "14j· cuenta")
J = sustituir(J, "    const her = items.filter(i => i.classList.contains('heredado') && valorSN(i)).length;",
# 14k · v188: el acumulado heredado de la visita anterior (her-pr) es el «Anterior», no algo por revisar; el aviso de «Enviar»
# ya no lo contaba y la cuenta de la sección sí («5/5 · 5 sin revisar» con nada por revisar, 17-nov-2026, t4). Se cuenta con la
# misma regla que el aviso: her-pr no cuenta, salvo lo copiado de otra manzana (18).
                 "    const her = items.filter(i => i.classList.contains('heredado') && !(i.classList.contains('her-pr') && !i.classList.contains('copiada')) && (valorSN(i) || i.querySelector('.cant').value)).length;", "14k· sin revisar en la cuenta")
J = sustituir(J, "  (d.general || []).forEach(g => (g.items || []).forEach(i => { if (i.heredado && i.sn) n++; }));",
                 "  (d.general || []).forEach(g => (g.items || []).forEach(i => { if (i.heredado && (i.sn || i.cant)) n++; }));", "14l· sin revisar al enviar")
J = sustituir(J, "function actualizarCuentas(){\n", "function actualizarCuentas(){\n  actualizarAvances();\n", "14m· avances al marcar")

# 14n · Al cambiar de manzana con solo lo heredado, el motor soltaba calidad y
# observación pero dejaba la CANTIDAD, el proyectado y la unidad: la manzana
# nueva arrancaba con los números de la anterior como si fueran de hoy (QC del
# 21-sep). Se sueltan los cuatro.
J = sustituir(J, "  document.querySelectorAll('.item.heredado').forEach(it => {\n    ponerSN(it, ''); it.querySelector('textarea').value = '';",
                 "  document.querySelectorAll('.item.heredado').forEach(it => {\n    ponerSN(it, ''); it.querySelector('textarea').value = '';\n    it.querySelector('.cant').value = ''; it.querySelector('.pr').value = ''; { const h = it.querySelector('.hoy'), a = it.querySelector('.ant'); if (h) h.value = ''; if (a) a.value = ''; } const us = it.querySelector('.ud-sel'); if (us) us.value = ''; actualizarAvance(it); it.classList.remove('her-pr');", "14n· soltar cantidades heredadas")
J = sustituir(J, "  if (it && it.classList.contains('heredado')){ it.classList.remove('heredado'); delete it.dataset.heredado; }",
                 "  if (it && it.classList.contains('heredado')){ it.classList.remove('heredado', 'her-pr'); delete it.dataset.heredado; }", "14o· tocar quita la marca de proyectado heredado")

# 15 · Secciones agregadas: entran en GENERAL, se recuerdan, y las que traiga un
# informe guardado o la visita anterior se crean solas.
J += r"""
function seccionesRecordadas(){
  try { const v = JSON.parse(localStorage.getItem(CLAVE_SECCIONES) || '[]'); return Array.isArray(v) ? v.filter(s => s && s.id) : []; } catch(e){ return []; }
}
// El número va por posición: una sección agregada que en su día fue la «9»
// pasa a la 10 ahora que Obras Preliminares es la 1.
function numerada(nombre){
  return (GENERAL.length + 1) + '. ' + String(nombre || '').replace(/^\d+\.\s*/, '');
}
function recordarSeccion(s){
  if (RETIRADA.test(s.id)) return;
  const rec = seccionesRecordadas();
  if (!rec.some(x => x.id === s.id)) rec.push({ id: s.id, nombre: s.nombre, items: [] });
  try { localStorage.setItem(CLAVE_SECCIONES, JSON.stringify(rec)); } catch(e){}
}
function cargarSeccionesRecordadas(){
  const rec = seccionesRecordadas(), vivas = rec.filter(s => !RETIRADA.test(s.id));
  if (vivas.length !== rec.length){
    try { localStorage.setItem(CLAVE_SECCIONES, JSON.stringify(vivas)); } catch(e){}
    const m = memoriaItems();
    rec.forEach(s => { if (RETIRADA.test(s.id)) delete m[s.id]; });
    guardarMemoriaItems(m);
  }
  vivas.forEach(s => { if (!GENERAL.some(g => g.id === s.id)) GENERAL.push({ id: s.id, nombre: numerada(s.nombre), items: [] }); });
}
function agregarSeccion(){
  const nombre = (document.getElementById('ns-nombre').value || '').trim();
  if (!nombre){ alert('Escriba el nombre de la sección.'); return; }
  const id = 'urb_x_' + limpiar(nombre).toLowerCase();
  if (GENERAL.some(g => g.id === id)){ alert('Esa sección ya existe.'); return; }
  if (RETIRADA.test(id)){ const d = GENERAL.find(g => g.id === destinoRetirada(id)); alert((d ? String(d.nombre).replace(/^\d+\.\s*/, '') : 'Esa sección') + ' ya es una sección fija: agregue ahí la partida que falte.'); return; }
  // Lo que hay en pantalla se guarda ANTES de sumar la sección (guardar lee
  // GENERAL y la sección aún no está pintada), se vuelve a pintar todo y se
  // reabre: pintar una sección sola exigiría partir el motor en dos.
  // «En blanco» aquí es el informe entero —notas de sección, fotos, NO
  // INSPECCIONADO—, no solo las partidas: con una nota y una foto y ninguna
  // partida, repintar sin guardar las borraba (QC del 21-sep).
  const habia = !informeVacio(datosDelFormulario());
  if (habia) guardar(false);
  const id0 = idActual;
  const s = { id, nombre: numerada(nombre.toUpperCase()), items: [] };
  GENERAL.push(s); recordarSeccion(s);
  pintarGeneral();
  if (habia && id0) cargarInforme(id0);
  document.getElementById('ns-nombre').value = '';
  plegar(id, true);
  document.getElementById('srv-' + id).scrollIntoView({ block: 'start', behavior: 'smooth' });
}
// Un informe guardado o heredado puede traer secciones que este teléfono no
// tiene: se crean antes de pintarlo.
// Lo de una sección retirada pasa a Obras Preliminares, donde las partidas con
// el mismo nombre caen en la fija. Si trae fotos se deja como está, sin
// recordarla: las fotos van por sección y moverlas no vale el riesgo.
function asegurarSecciones(general){
  let nuevas = false;
  (general || []).forEach(g => {
    if (!g || !RETIRADA.test(g.id || '') || (g.fotos || []).length) return;
    const dest = destinoRetirada(g.id);
    let t = general.find(x => x && x.id === dest);
    if (!t){ t = { id: dest, nombre: '', items: [], obs: '', fotos: [] }; general.push(t); }
    t.items = (t.items || []).concat(g.items || []);
    if ((g.obs || '').trim()) t.obs = [t.obs, g.obs].filter(x => (x || '').trim()).join('\n');
    g.items = []; g.obs = ''; g.retirada = true;
  });
  (general || []).forEach(g => {
    if (!g || !g.id || g.retirada || GENERAL.some(s => s.id === g.id)) return;
    const s = { id: g.id, nombre: numerada(g.nombre || g.id), items: [] };
    GENERAL.push(s); recordarSeccion(s); nuevas = true;
  });
  if (nuevas) pintarGeneral();
}
"""
# 15d · Una sección agregada sin nada dentro no viaja en el informe: si viajara,
# cualquier teléfono que abriera ese informe —o lo heredara del relevo— la
# crearía y la recordaría, y veinte secciones de prueba de un teléfono acabarían
# en todos (QC del 21-sep). Las fijas viajan siempre.
J = sustituir(J, "    general, apartamentos: aptos,",
                 "    general: general.filter(g => !/^urb_x_/.test(g.id) || g.items.length || g.obs || g.fotos.length || noInsp.indexOf(g.id) >= 0),\n    apartamentos: aptos,", "15d· secciones agregadas vacías no viajan")
J = sustituir(J, "    (d.general || []).forEach(g => {\n      const cont = document.getElementById('items-' + g.id); if (!cont) return;",
                 "    asegurarSecciones(d.general);\n    (d.general || []).forEach(g => {\n      const cont = document.getElementById('items-' + g.id); if (!cont) return;", "15a· abrir con secciones nuevas")
J = sustituir(J, "  (e.general || []).forEach(g => {\n    const cont = document.getElementById('items-' + g.id); if (!cont) return;",
                 "  asegurarSecciones(e.general);\n  (e.general || []).forEach(g => {\n    const cont = document.getElementById('items-' + g.id); if (!cont) return;", "15b· heredar con secciones nuevas")
J = sustituir(J, "  pintarGeneral(); pintarApartamentos(); addInspector();",
                 "  cargarSeccionesRecordadas();\n  pintarGeneral(); pintarApartamentos(); addInspector();\n  if (/[?&]rol=planificacion/.test(location.search)) alternarPlanificacion(true);", "15c· al arrancar")
J += r"""
// Planificación carga la cantidad proyectada por partida. Entra por el botón
// «Proyectadas» (detrás del «⋯») o por ?rol=planificacion; se ve un aviso.
function alternarPlanificacion(encender){
  const b = document.body;
  const on = encender === true ? true : !b.classList.contains('plan');
  b.classList.toggle('plan', on);
  let a = document.querySelector('.plan-aviso');
  if (on && !a){ a = document.createElement('div'); a.className = 'plan-aviso'; a.textContent = '📊 Modo Planificación: aquí se escribe la cantidad proyectada de cada partida. El inspector no ve este campo. Toque «Proyectadas» otra vez para salir.'; document.querySelector('.envoltorio').prepend(a); }
  if (!on && a) a.remove();
}
"""

# 16 · Freno: sin relevo que acepte 'urbanismo', no se envía.
J = sustituir(J, """async function enviar(){
  if (_tandaEnCurso){ alert('Ya hay un envío en curso. Espere a que termine.'); return; }""",
"""async function relevoAceptaUrbanismo(){
  try {
    const corte = new AbortController(); const reloj = setTimeout(() => corte.abort(), 15000);
    const r = await fetch(RELEVO_URL, { signal: corte.signal }); clearTimeout(reloj);
    const j = await r.json();
    return { ok: (j.tipos || []).indexOf('urbanismo') >= 0, version: j.version || '?' };
  } catch (e) { return { ok: false, error: String(e) }; }
}
async function frenoUrbanismo(){
  const a = await relevoAceptaUrbanismo();
  if (a.ok) return true;
  alert(a.error
    ? 'No hay señal, o el relevo no responde. El informe sigue guardado aquí.'
    : '⏸ El relevo (' + a.version + ') todavía no recibe informes de urbanismo.\\n\\n' +
      'El informe queda guardado en este teléfono y se enviará cuando la oficina lo active. No hay que hacer nada más.');
  return false;
}

async function enviar(){
  if (_tandaEnCurso){ alert('Ya hay un envío en curso. Espere a que termine.'); return; }""", "16a· freno del relevo")
J = sustituir(J, "  _tandaEnCurso = true;\n  let bien = 0; const fallos = [];",
                 "  _tandaEnCurso = true;\n  if (!(await frenoUrbanismo())){ _tandaEnCurso = false; return; }\n  let bien = 0; const fallos = [];", "16b· freno en la tanda")
J = sustituir(J, "  if (_tandaEnCurso){ alert('Ya hay un envío en curso. Espere a que termine.'); return; }\n  _tandaEnCurso = true;\n  try { cartel('📤 Enviando ' + d.nro",
                 "  if (_tandaEnCurso){ alert('Ya hay un envío en curso. Espere a que termine.'); return; }\n  _tandaEnCurso = true;\n  if (!(await frenoUrbanismo())){ _tandaEnCurso = false; return; }\n  try { cartel('📤 Enviando ' + d.nro", "16c· freno en el envío individual")

# 16d · Lo que falta se dice en el idioma de urbanismo, y una partida agregada
# con cantidad pero sin nombre no sale: viajaba con el nombre vacío (QC del 21-sep).
J = sustituir(J, "  if (!d.torre)    f.push('la torre');\n  if (!d.convenio) f.push('el convenio');",
                 "  if (!d.torre)    f.push('la manzana o lote');\n  if (!d.convenio) f.push('el sector');\n  (d.general || []).forEach(g => (g.items || []).forEach(i => { if (i.agregado && !i.nombre && (i.sn || i.obs || i.cant || i.pr)) f.push('el nombre de la partida agregada en ' + g.nombre); }));", "16d· faltan: manzana, sector y partidas sin nombre")
J = sustituir(J, "Complételo antes de pasar a otra torre.", "Complételo antes de pasar a otra manzana.", "16e· otra manzana")

# 17 · Textos: apartamentos no existen aquí.
J = sustituir(J, "(aptos ? ' · ' + aptos + ' apto(s)' : '')", "''", "17a· historial sin aptos")
J = sustituir(J, "(x.apartamentos || []).length + ' apto(s)</div>'", "(x.general || []).reduce((s, g) => s + (g.items || []).filter(i => i.sn || i.cant).length, 0) + ' partida(s)</div>'", "17b· fichas")
J = sustituir(J, "  const n = (e.general || []).reduce((s, g) => s + g.items.filter(i => i.sn).length, 0);",
                 "  const n = (e.general || []).reduce((s, g) => s + g.items.filter(i => i.sn || i.cant).length, 0);", "17c· el banner cuenta cantidades")
J = sustituir(J, "' ítem(s) contestado(s)'", "' partida(s) con dato'", "17d· partidas, no ítems")
J = sustituir(J, "Este servicio todavía no tiene lista de ítems.<br>' +\n              'Agréguelos abajo mientras Ingeniería la define.",
                 "Esta sección todavía no tiene partidas.<br>' +\n              'Agréguelas abajo; se recuerdan en este teléfono.", "17e· sección sin partidas")
J = sustituir(J, "＋ Agregar ítem</button>", "＋ Agregar partida</button>", "17f· agregar partida")
J = sustituir(J, 'placeholder="Observación del servicio..."', 'placeholder="Notas de la sección..."', "17g· notas de la sección")
J = sustituir(J, '<label class="rot-campo rot-obs">Observación de este servicio</label>', '<label class="rot-campo rot-obs">Observación de esta sección</label>', "17g2· título de la observación de la sección")
J = sustituir(J, 'placeholder="Escriba el ítem..."', 'placeholder="Escriba la partida..."', "17h· escriba la partida")
# 17i · Al reabrir o heredar, una sección con solo cantidades también se abre.
J = sustituir(J, "      if ((g.items || []).some(i => i.sn || i.obs || (i.agregado && i.nombre)) || g.obs || (g.fotos || []).length) plegar(g.id, true);",
                 "      if ((g.items || []).some(i => i.sn || i.obs || i.cant || i.pr || (i.agregado && i.nombre)) || g.obs || (g.fotos || []).length) plegar(g.id, true);", "17i· reabrir desplegada con cantidades")
J = sustituir(J, "    if ((g.items || []).some(i => i.sn || i.obs) || g.obs) plegar(g.id, true);",
                 "    if ((g.items || []).some(i => i.sn || i.obs || i.cant) || g.obs) plegar(g.id, true);", "17j· heredar desplegada con cantidades")

# 18 · Lo COPIADO de otra manzana conserva su marca aunque solo traiga cantidades (2-nov-2026). El 14a' quita la marca a una
# proyectada heredada de la visita anterior (es la meta y sigue vigente), y un ítem copiado con solo cantidades caía en la misma
# regla: viajaba sin `heredado` y «Enviar» no veía que estaba sin confirmar (t129, comprobación 4). Copiado, se queda marcado.
J = sustituir(J, "      heredado: it.classList.contains('her-pr') ? '' : (it.dataset.heredado || '')\n",
                 "      heredado: (it.classList.contains('her-pr') && !it.classList.contains('copiada')) ? '' : (it.dataset.heredado || '')\n",
                 "18· lo copiado no pierde la marca")

def manzanas_js():
    filas = []
    for m, c in contenido.MANZANAS:
        filas.append({"t": m, "c": c, "e": contenido.EMPRESA_POR_SECTOR.get(c, ""), "r": ""})
    return json.dumps(filas, ensure_ascii=False)


def inspectores_de_urbanismo():
    todos = json.loads(motor.js_de(maestros.INSPECTORES_JS))
    primero = [i for n in INSPECTORES_URB for i in todos if i.startswith(n)]
    if len(primero) != len(INSPECTORES_URB):
        sys.exit("✗ No encontré en el padrón a: %s" %
                 [n for n in INSPECTORES_URB if not any(i.startswith(n) for i in todos)])
    return primero + [i for i in todos if i not in primero]


def construir():
    sectores = ''.join('<option value="%s">%s</option>' % (c, n) for c, n in contenido.NOMBRE_SECTOR.items())
    general = [{"id": s["id"], "nombre": s["nombre"], "items": s["items"]} for s in contenido.GENERAL]
    unidad_de = {s["id"]: s["unidades"] for s in contenido.GENERAL}
    pagina = (H
        .replace('@@CSS@@', C)
        .replace('@@VERSION@@', motor.VERSION)
        .replace('@@SECTORES@@', sectores)
        .replace('@@TORRES@@', manzanas_js())
        .replace('@@SECTOR@@', motor.js_de(maestros.SECTOR_POR_CONVENIO_JS))
        .replace('@@INSPECTORES@@', json.dumps(inspectores_de_urbanismo(), ensure_ascii=False))
        .replace('@@GENERAL@@', json.dumps(general, ensure_ascii=False, indent=2))
        .replace('@@RENOMBRADOS@@', json.dumps(contenido.RENOMBRADOS, ensure_ascii=False))
        .replace('@@APARTAMENTOS@@', json.dumps(contenido.APARTAMENTOS, ensure_ascii=False))
        .replace('@@UNIDAD@@', json.dumps(contenido.UNIDAD_CANTIDAD))
        .replace('@@MAXFOTOS@@', str(MAX_FOTOS))
        .replace('@@MAXPX@@', str(motor.MAX_FOTO_PX))
        .replace('@@MAXMINUTAS@@', str(motor.MAX_MINUTAS))
        .replace('@@CALIDAD@@', str(motor.CALIDAD_FOTO))
        .replace('@@RELEVO@@', json.dumps(motor.RELEVO_URL))
        .replace('@@JS@@', PREFIJO + J)
        .replace('@@ENVIO_PACIENTE@@', motor.ENVIO_PACIENTE_JS)   # 184: el envío paciente, compartido con obra
        .replace('@@HEIC@@', motor.HEIC_JS)   # 186: las fotos HEIC se convierten en el teléfono
        .replace('@@TOPE@@', str(motor.TOPE_ALMACEN))
        .replace('@@NOMBRE_SECTOR@@', json.dumps(contenido.NOMBRE_SECTOR, ensure_ascii=False))
        .replace('@@EMPRESA_POR_SECTOR@@', json.dumps(contenido.EMPRESA_POR_SECTOR, ensure_ascii=False))
        .replace('@@UNIDADES@@', json.dumps(contenido.UNIDADES, ensure_ascii=False))
        .replace('@@UNIDAD_DE@@', json.dumps(unidad_de, ensure_ascii=False))
        .replace('@@CAMIONES@@', json.dumps(contenido.CAMIONES, ensure_ascii=False))
        .replace('@@RESIDENTE_POR_EMPRESA@@', json.dumps(contenido.RESIDENTE_POR_EMPRESA, ensure_ascii=False))
        .replace('@@CAMIONES_CALCULAN@@', json.dumps(contenido.CAMIONES_CALCULAN, ensure_ascii=False))
        .replace('@@MAQUINARIA@@', json.dumps(contenido.MAQUINARIA, ensure_ascii=False))
        .replace('@@RETIRADAS@@', json.dumps(contenido.RETIRADAS))
        .replace('@@ABSORBIDAS@@', json.dumps([[k, v] for k, v in contenido.ABSORBIDAS.items()], ensure_ascii=False)))

    # v167: el residente de la contratista se propone donde antes quedaba en blanco; lo recordado por manzana manda.
    for viejo, nuevo in [
        ("document.getElementById('residente').value = ''; return actualizarNro(); }",
         "document.getElementById('residente').value = residenteDe(document.getElementById('empresa').value); return actualizarNro(); }"),
        ("    document.getElementById('residente').value = filas[0].r || '';\n",
         "    document.getElementById('residente').value = filas[0].r || residenteDe(filas[0].e || '');\n"),
        ("    document.getElementById('empresa').value = EMPRESA_POR_SECTOR[conv.value] || '';\n    document.getElementById('residente').value = '';\n",
         "    document.getElementById('empresa').value = EMPRESA_POR_SECTOR[conv.value] || '';\n    document.getElementById('residente').value = residenteDe(document.getElementById('empresa').value);\n")]:
        if pagina.count(viejo) != 1:
            sys.exit('✗ v167: ancla del residente no encontrada o repetida: ' + viejo[:60])
        pagina = pagina.replace(viejo, nuevo)
    if '@@' in pagina:
        import re as _re
        sys.exit("✗ Quedaron marcadores sin sustituir: %s" % _re.findall(r'@@\w+@@', pagina))

    for viejo, nuevo in maestros.CORRECCIONES_EMPRESA + maestros.CORRECCIONES_TEXTO:
        pagina = pagina.replace(viejo, nuevo)

    open(SALIDA, "w", encoding="utf-8").write(pagina)
    return pagina


# Urbanismo cubre áreas grandes: seis fotos por sección, como los hitos de obra.
MAX_FOTOS = 6

# Las constantes propias van AL PRINCIPIO del código: el arranque del motor las
# usa (pintar las partidas, llenar el desplegable) antes de que una `const`
# declarada al final exista. Lo mismo que le pasó a SHA con las incidencias.
PREFIJO = """const NOMBRE_SECTOR = @@NOMBRE_SECTOR@@;
const EMPRESA_POR_SECTOR = @@EMPRESA_POR_SECTOR@@;
const CLAVE_MANZANAS = 'garmel_urb_manzanas';
const CLAVE_SECCIONES = 'garmel_urb_secciones';
const UNIDADES = @@UNIDADES@@;
const UNIDAD_DE = @@UNIDAD_DE@@;
const CAMIONES = @@CAMIONES@@;
const RESIDENTE_POR_EMPRESA = @@RESIDENTE_POR_EMPRESA@@;
function residenteDe(e){ return (typeof RESIDENTE_POR_EMPRESA !== 'undefined' && RESIDENTE_POR_EMPRESA[e]) || ''; }
const CAMIONES_CALCULAN = @@CAMIONES_CALCULAN@@;
const MAQUINARIA = @@MAQUINARIA@@;
const RETIRADA_PRELIM = new RegExp(@@RETIRADAS@@, 'i');
// v188: las absorbidas (Gas, Telecomunicaciones) se retiran igual, pero lo suyo va a su sección fija.
const ABSORBIDAS = (@@ABSORBIDAS@@).map(function(x){ return [new RegExp(x[0], 'i'), x[1]]; });
const RETIRADA = { test: function(id){ return RETIRADA_PRELIM.test(id) || ABSORBIDAS.some(function(x){ return x[0].test(id); }); } };
function destinoRetirada(id){ const a = ABSORBIDAS.find(function(x){ return x[0].test(id); }); return a ? a[1] : 'urb_preliminares'; }
"""

if __name__ == "__main__":
    p = construir()
    print("✓ urbanismo.html construido — %d KB · %d sustituciones sobre el motor de servicios" %
          (os.path.getsize(SALIDA) // 1024, len(cambios)))
    print("  secciones: %d · partidas: %d · manzanas: %d" % (len(contenido.GENERAL), contenido.total_items(), len(contenido.MANZANAS)))
    print("  firman primero: %s" % ", ".join(INSPECTORES_URB))
