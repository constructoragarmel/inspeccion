// ── 218. Un solo envío a la vez, aunque haya dos ventanas abiertas (23-dic-2026) ─────────────────────────────────────────
// El 2-dic salieron 64 informes repetidos, idénticos, de las T-50 y T-51. «Ya hay un envío en curso» se recordaba en una variable
// de cada ventana: con el formulario abierto dos veces (la app instalada y una pestaña de Chrome) las dos mandaban la misma
// tanda. Ahora el turno lo da el navegador (Web Locks) y vale para todas las ventanas del teléfono; se suelta solo si la ventana
// se cierra. Donde el navegador no lo tiene queda lo de antes, y además cada tanda vuelve a leer el informe justo antes de
// mandarlo: si ya salió por otro lado, no lo repite. Va al final, para envolver lo que ya envolvieron los demás.
let _turnoAqui218 = false;
['enviarPendientes', 'enviarAlRelevo', 'enviar', 'enviarSolo', 'oficinaEnviarDefinitiva'].forEach(function(n){
  if (typeof window[n] !== 'function') return;
  const base = window[n];
  window[n] = async function(){
    const yo = this, arg = arguments;
    if (_turnoAqui218 || !navigator.locks || !navigator.locks.request) return base.apply(yo, arg);
    return navigator.locks.request('garmel-envio-' + ((typeof TIPO_INFORME !== 'undefined' && TIPO_INFORME) || 'obra'), { ifAvailable: true }, async function(turno){
      if (!turno) {
        alert('Ya se está enviando desde otra ventana de esta misma app.\n\nEspere a que termine, o cierre la otra ventana y vuelva a tocar Enviar. Sus informes siguen guardados.');
        return;
      }
      _turnoAqui218 = true;
      try { return await base.apply(yo, arg); } finally { _turnoAqui218 = false; }
    });
  };
});
