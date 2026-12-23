// ── 219. La versión en cada informe, la fecha en grande y un nombre para cada control (23-dic-2026) ──────────────────────
// Lo mismo en obra, servicios, SHA y urbanismo. Va al final, para envolver lo que ya envolvieron los demás.
//
// (a) La versión de la app viaja en `datos.app`: así se sabe quién no ha actualizado. Se pone al armar el envío, no al guardar, y
//     no cuenta para saber si un informe cambió (_huellaInforme, _NO_CUENTA_218).
if (typeof _sinFotos === 'function') { const _base219s = _sinFotos; _sinFotos = function(){ const d = _base219s.apply(this, arguments); if (d) d.app = APP_VERSION; return d; }; }
if (typeof sobreDe === 'function') { const _base219o = sobreDe; sobreDe = function(){ const s = _base219o.apply(this, arguments); if (s && s.datos) s.datos.app = APP_VERSION; return s; }; }

(function(){
  // (b) La fecha escrita completa bajo su casilla, con «hoy» o «no es hoy».
  const iso = function(d){ return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
  function pintarFecha(){
    const f = document.getElementById('fecha'); if (!f) return;
    let r = document.getElementById('fecha-grande');
    if (!r) { r = document.createElement('div'); r.id = 'fecha-grande'; r.className = 'solo-pantalla'; r.setAttribute('role', 'status'); f.parentNode.insertBefore(r, f.nextSibling); }
    const v = f.value, hoy = iso(new Date()), m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(v);
    const txt = m ? new Date(+m[1], +m[2] - 1, +m[3]).toLocaleDateString('es-VE', { weekday: 'long', day: 'numeric', month: 'long' }) + (v === hoy ? ' · hoy' : (v.slice(0, 4) !== hoy.slice(0, 4) ? ' de ' + m[1] : '') + ' · ⚠️\u00a0no\u00a0es\u00a0hoy') : '';
    if (r.textContent !== txt) r.textContent = txt;
    r.classList.toggle('otra', !!m && v !== hoy);
  }

  // (c) El nombre que lee el lector de pantalla. «B», «NO» u «Observaciones...» se repiten decenas de veces: se les suma la
  // partida. Lo visible va primero, para que también sirva a quien maneja el teléfono con la voz.
  const limpio = function(t){ return String(t || '').replace(/[^\p{L}\p{N}\s.,;:()\/%°²³-]/gu, ' ').replace(/\s*(\.\.\.|…)\s*$/, '').replace(/\s+/g, ' ').trim(); };
  const visible = function(el){ return limpio(el && [].filter.call(el.childNodes, function(n){ return n.nodeType === 3 || !/^(INPUT|SELECT|TEXTAREA|BUTTON|DIV)$/.test(n.nodeName); }).map(function(n){ return n.textContent; }).join(' ')); };
  const EV = { B: 'B, conforme', R: 'R, con defectos', M: 'M, mal ejecutado', NA: 'N/A, no aplica' };
  function partidaDe(el){
    const it = el.closest('.item'), tr = !it && el.closest('tr');
    const caja = it ? it.querySelector('.nombre, .nombre-libre') : tr && tr.querySelector('.desc');
    if (!caja) return '';
    const i = caja.matches('input') ? caja : caja.querySelector('input[type="text"], input:not([type])');
    return i ? limpio(i.value) || 'partida agregada' : limpio((caja.firstChild && caja.firstChild.nodeType === 3 && caja.firstChild.textContent.trim()) || visible(caja));
  }
  function seccionDe(el){
    const s = el.closest('.srv'); if (s) { const b = s.querySelector('.titulo-srv .abrir'); return limpio(b && [].filter.call(b.childNodes, function(n){ return n.nodeType === 3; }).map(function(n){ return n.textContent; }).join(' ')); }
    let p = el.parentElement; for (let k = 0; p && k < 8; k++, p = p.parentElement) { const h = p.querySelector('.p-hdr h2'); if (h) return limpio(h.textContent); }
    return '';
  }
  function campoDe(el){
    const c = el.closest('.field, .campo'), l = c && c.querySelector('label'); if (l) return visible(l);
    const obst = el.closest('[data-id]'), on = obst && obst.querySelector('.nombre'); if (on) return 'Observación · ' + limpio(on.textContent);
    for (let p = el, k = 0; p && k < 2; k++, p = p.parentElement) for (let h = p.previousElementSibling; h; h = h.previousElementSibling) if (h.tagName === 'LABEL') return visible(h);   // «Observación general»: la etiqueta va encima, suelta
    return limpio(el.placeholder);
  }
  function nombre(el){
    const mas = function(t, x){ return x ? t + ' · ' + x : t; }, esBoton = el.tagName === 'BUTTON';
    let partida = partidaDe(el);
    if (partida && typeof TIPO_INFORME !== 'undefined' && TIPO_INFORME === 'urbanismo') partida = mas(partida, seccionDe(el));   // «Topografía» está en siete secciones
    if (el.type === 'file') {
      const slot = el.closest('.foto-slot'); if (slot) return mas('Elegir ' + (visible(slot.querySelector('span')) || 'foto').toLowerCase(), seccionDe(el));
      return mas(visible(el.closest('label')) || 'Elegir foto', partida || seccionDe(el));
    }
    if (esBoton && el.classList.contains('foto-remove')) { const sl = el.closest('.foto-slot'); return mas('Quitar ' + (visible(sl && sl.querySelector('span')) || 'foto').toLowerCase(), seccionDe(el)); }
    if (esBoton && el.classList.contains('btn-remove-item')) return mas('Quitar', campoDe(el));
    if (esBoton && el.classList.contains('ev-btn')) return mas(EV[el.classList.contains('NA') ? 'NA' : el.textContent.trim()] || visible(el), partida);
    if (esBoton && el.classList.contains('ayuda-btn')) return mas('Qué incluye', partida);
    if (esBoton) { const t = limpio(el.textContent); return partida && t ? mas(t, partida) : /inspeccionado|^Agregar (ítem|partida)/i.test(t) ? mas(t, seccionDe(el)) : ''; }
    if (el.closest('.nombre, .nombre-libre, td.desc')) return 'Descripción de la partida agregada';
    if (partida) {
      const et = el.closest('.cant-fila'), rot = et && et.querySelector('.et'), ud = et && et.querySelector('.ud');
      const que = /^pr_/.test(el.id) ? 'Cantidad proyectada' : /^pm_/.test(el.id) ? 'Porcentaje de avance'
        : el.title && el.title.length < 60 ? limpio(el.title) : /^ej_/.test(el.id) ? 'Cantidad ejecutada'
        : rot ? limpio(rot.textContent + ' ' + (ud ? ud.textContent : '')) : (el.closest('label') ? visible(el.closest('label')) : '') || limpio(el.placeholder);
      return que && mas(que, partida);
    }
    if (el.labels && el.labels.length) return '';
    const sec = el.placeholder && el.closest('.srv, .p-body, .partida') ? seccionDe(el) : '';
    return sec ? mas(limpio(el.placeholder), sec) : campoDe(el);
  }
  function nombrar(raiz, otraVez){
    raiz.querySelectorAll('input:not([type="hidden"]), select, textarea, button').forEach(function(el){
      if (el._n219 ? !otraVez : (el.hasAttribute('aria-label') && !el.classList.contains('ayuda-btn'))) return;
      if (el.closest('#planilla, #pl-entrada')) return;   // la planilla trae los suyos
      el._n219 = true;
      const n = nombre(el); if (n) el.setAttribute('aria-label', n);
    });
  }
  let espera = null;
  const repaso = function(){ espera = null; try { nombrar(document.body); pintarFecha(); } catch (e) { console.warn('219:', e); } };
  const pedir = function(){ if (!espera) espera = setTimeout(repaso, 350); };
  function arrancar(){
    const st = document.createElement('style');
    st.textContent = '#fecha-grande{font-size:17px;font-weight:800;line-height:1.3;color:#1a237e;margin-top:6px}#fecha-grande:empty{display:none}#fecha-grande::first-letter{text-transform:uppercase}' +
      '#fecha-grande.otra{background:#fef3c7;color:#78350f;border-radius:8px;padding:6px 10px}@media print{#fecha-grande{display:none!important}}';
    document.head.appendChild(st);
    repaso();
    new MutationObserver(pedir).observe(document.body, { childList: true, subtree: true });   // las filas se dibujan y se vuelven a dibujar
  }
  document.addEventListener('input', function(e){ if (e.target && e.target.id === 'fecha') pintarFecha(); });
  document.addEventListener('change', function(e){
    const t = e.target; if (!t || !t.closest) return;
    pedir();
    const fila = t.closest('.nombre, .nombre-libre, td.desc') && t.closest('.item, tr'); if (fila) nombrar(fila, true);   // se le cambió el nombre a una fila agregada
  });
  document.addEventListener('visibilitychange', pintarFecha);   // la app quedó abierta de un día para otro
  if (document.readyState !== 'loading') setTimeout(arrancar, 0); else document.addEventListener('DOMContentLoaded', arrancar);
})();
