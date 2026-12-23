# QC de los formularios

Baterías con Playwright a 375×812 (iPhone), escritas el 14 y 15-sep-2026. Corren contra el generado local
(`../servicios.html`, `../sha.html`) con un **relevo falso** que acepta todo, salvo las dos marcadas «publicado»,
que abren el sitio publicado y hablan con el relevo real en modo `?prueba=1`.

```bash
cd qc && npm init -y && npm i playwright@1.47.2 && npx playwright install chromium
node qc-servicios.js         # 54 comprobaciones funcionales de servicios
node estres-servicios.js     # 49 de estrés: fotos, IndexedDB, 20 torres, red caída, textos raros
node qc-sha.js               # 20 funcionales de SHA
node estres-sha.js           # 39 de estrés de SHA
GARMEL_CLAVE='…' node publicado.js            # 25 contra el sitio publicado y el relevo real (deja PRUEBA- en Drive)
GARMEL_CLAVE='…' node publicado-historial.js  # el historial de T-12 llega del relevo a un teléfono limpio
node insp-humo.js            # inspección abre y tiene el padrón completo
```

La clave del relevo va **solo** por la variable de entorno `GARMEL_CLAVE`; nunca en un archivo. Las pruebas
contra el relevo real dejan informes `PRUEBA-` en Drive y en el registro: se limpian con
`enviarPruebasAPapelera` y `borrarPruebasSmartsheet` desde el editor de Apps Script.

Lo que cada batería vigila está escrito en sus propios mensajes; cuando una cambia de resultado por un cambio
del formulario, se corrige el guion o el formulario, nunca se borra la comprobación. Tres lecciones que
costaron tiempo: el relevo falso tiene que contestar `accion: 'historial'` sin contarlo como envío; en SHA hay
que esperar la bandera `_tandaEnCurso`, no solo el cartel, porque el freno pregunta al relevo antes de mostrar
nada; y con el service worker activo las rutas falsas de Playwright no interceptan, así que las baterías locales
lo bloquean (`serviceWorkers: 'block'`).

## El banco sin Node: `banco/`

Escrito el 21-sep-2026 para los 10 QC de urbanismo, incidencias de SHA y el botón «Inicio», en un Mac sin
Node ni Playwright. Corre en el navegador integrado de la app de Claude (o en cualquier Chrome) contra una
copia de los cinco HTML con el relevo falso en Python:

```bash
python3 qc/banco/preparar.py /tmp/banco      # copia los HTML con el relevo falso y sin service worker
python3 /tmp/banco/relevo-falso.py &         # relevo falso: acepta los cuatro tipos, historial por (tipo, torre)
python3 /tmp/banco/estatico.py &             # sirve /tmp/banco en 127.0.0.1:8777
```

Y en la consola del navegador, a 375×812, sobre `http://127.0.0.1:8777/urbanismo.html?prueba=1`:

```js
eval(await (await fetch('/t/correr.js')).text()); await __correr('t1');
```

Tandas: `t1` cabecera y manzanas · `t2`/`t2b` partidas, unidades, secciones · `t3` Planificación · `t4` visita
anterior y relevo · `t5` 48 fotos y envíos · `t6` incidencias de SHA (en `sha.html`) · `t7a…t7i` botón «Inicio»
en los cuatro y el menú (cada letra en la página que dice) · `t8` volumen: 30 manzanas, 30 informes, cuota
llena · `t9a`/`t9b` autoguardado, recargas, `?rol=planificacion`, datos corruptos · `t10` maqueta (en cada
página y ancho) · `t11` regresión de los arreglos del 21-sep · `t12` quitar hallazgo con fotos (SHA) ·
`t19` Obras Preliminares, camiones de «Bote de material» y retiro de las secciones agregadas a mano (24-sep; se
corre dos veces: la primera prepara el teléfono y recarga). · `t20` + `t20b` (tras recargar) diez QC de estrés
de lo mismo, con `pdf/t20pdf.js` como QC10 contra la plantilla del PDF (24-sep: encontró que un borrador con
camiones no se reabría, v90).

El relevo falso se gobierna por `POST /control` con `{tipos, caido, fallar: [nros], lento: segundos, borrar}`
y anota cada envío en `envios.jsonl`. **El navegador tiene que estar a la vista**: oculto, Chrome estrangula
los temporizadores y una foto tarda 11 s en vez de 0,1 s, y las tandas se cortan.

## Probar el PDF del relevo sin Apps Script: `banco/pdf/`

Escrito el 23-sep-2026 para el defecto de las fotos de los hallazgos. `PDF.gs` es JavaScript normal: se puede
ejecutar en el navegador con cuatro sustitutos (los dos logos, `_nombreDeSector`, `_servicioDeApto` y
`Utilities`) y comprobar **en qué sección cae cada fotografía** sin desplegar nada.

```bash
cp ~/512/Garmel/implementacion/relevo-drive/{PDF.gs,Smartsheet.gs} qc/banco/pdf/   # Smartsheet.gs trae HITOS
python3 qc/banco/pdf/sirve.py &                                                    # 127.0.0.1:8781
```

Se arma un `casos.json` con `[{numero, tipo, sector, torre, datos, fotos}]` —`datos` es el JSON archivado del
informe y cada foto lleva `dato: 'ID:<nombre>'` en vez de la imagen— y en la consola se llama a la plantilla que
toque (`_pdfHtml`, `_pdfHtmlServicios`, `_pdfHtmlSha`, `_pdfHtmlUrbanismo`); las `src="ID:…"` del HTML dicen qué
foto salió y dónde. Así se vio que a seis informes reales les faltaban fotos, y así se comprobó el arreglo contra
los 30 informes archivados y contra un sobre nuevo de cada uno de los cuatro formularios (`t15` urbanismo,
`t16` inspección, `t17` servicios, `t18` SHA, todos con tildes y ñ en cada texto que nombra una foto).

## Lista v2 (29-sep-2026): `t21` a `t25`

Cinco tandas nuevas para la lista v2 (v91/v92): `t21` humo de la medición, `t22` partidas y cálculo (cifras esperadas
calculadas aparte desde `comun/lista_v2.py`), `t23` borradores (30 borradores, viejos de la lista anterior y «por
hitos», autoguardado), `t24` fotos y envío (48 fotos, relevo caído, doble toque, «Enviar todos» con viejo y nuevo) y
`t25` maqueta (se corre a 375×812 y a 320×640). Encontraron cuatro cosas, ya arregladas en la v92: el borrador «por
hitos» se abría en ese modo, Enviar no guardaba antes de mandar, los avisos largos se salían de la pantalla y a 320 px
la fila de conteo ensanchaba la tabla.

Tres trampas del banco, las tres costaron tiempo esa noche:

- **Con la pestaña oculta** Chrome estrangula `setTimeout`: `runner.js` espera con `MessageChannel` si `document.hidden`.
- **Nunca copiar un HTML al banco a mano**: `preparar.py` anula las dos formas de registrar el service worker
  (`'./sw.js'` y `'sw.js'`). Una copia hecha a mano registró uno, y desde entonces Chrome sirvió copias viejas del
  formulario **y del `envios.jsonl`**: las tandas leían envíos de la corrida anterior. Si pasa, desregistrarlo y borrar
  `caches` desde la consola del origen `127.0.0.1:8777`.
- **Una tanda a la vez**: dos tandas simultáneas comparten el relevo falso y se leen los envíos una a la otra.

## El informe anterior (29/30-sep-2026): `t26` a `t30`

Veinticinco comprobaciones del cambio 151 (v93/v94): `t26` lo básico (del teléfono, del archivo, cantidades «hay»,
cuándo no se ofrece, torre), `t27` bordes (el más reciente de dos, borrador de la lista anterior, relevo caído y sin clave,
lo traído se envía sin la evaluación vieja, «4» = «04»), `t28` interacción (cambiar de torre con el aviso a la vista,
«Traer» no pisa lo ya medido, solo el «hay» de conteo, unidades ml/kg y % en torre, la consulta lleva bloque y marca de
prueba), `t29` estrés (autoguardado, «Limpiar todo», 42 borradores, «Enviar todos», impresión) y `t30` UX (a 375 y 320).
Encontraron tres cosas, arregladas en la v94: el aviso quedaba ~1.000 px debajo del apartamento (ahora va justo debajo), no
se anunciaba a lectores de pantalla (`role="status"`) y salía al imprimir. El relevo falso contesta `tipo: 'obra'` igual
que el r27.


## Lo que ya sabían servicios y SHA (30-sep-2026): `t32` a `t35`

Veinte comprobaciones del cambio 153 (v96): `t32` fotos en IndexedDB (12 fotos, reabrir y guardar mientras se pintan,
quitar una, «Enviar todos» desde IndexedDB, borrador viejo con las fotos dentro), `t33` borradores vacíos y «Enviar todos»
(incompletos, motivo de cada fallo, corte por tiempo con el plazo acortado, guarda lo de pantalla), `t34` enviado por id,
abrir sin perder, abierto incompleto y «editado después», y deja un informe a medias para `t34b`, que se corre **después de
recargar sin borrar nada** (`recargar()` en el marco) y comprueba que vuelve solo; `t35` coma decimal, conteo como texto,
lo traído de la visita anterior (marcas, «Sigue igual», heredado en el envío) y «Finalizar».

Encontraron dos cosas. Al abrir un informe con otro sin guardar en pantalla, se guardaba el de pantalla, la lista se corría
y se abría el equivocado (se arregló buscando por id). Y **un fallo que venía de antes**: tras «Finalizar», el siguiente
informe se guardaba encima del recién finalizado, porque el id seguía puesto (cambio 153j).

## «¿Dónde es?» (30-sep-2026): `t36` a `t38`

Diez comprobaciones del selector de lugar (v97, `comun/ubicacion.js`). `t36` en `servicios.html` cubre:
- por defecto, una sola torre;
- «Varias», con chips, número `+N` y empresa de todas;
- envío único y reapertura;
- «Toda la zona», con la zona donde va el convenio y el número `ZONA`;
- la vuelta a una torre.

`t37` en `urbanismo.html` prueba los rótulos de manzana, la opción ZONA que sobrevive a elegir el sector y
«Siguiente». `t38` en `sha.html` prueba dos empresas asignadas a la vez y el ancho a 375 y a 320.

Encontraron que «Enviar» revisaba los borradores pendientes con el modo de la pantalla y no con el de cada uno. Se
arregló: `faltan` lee la ubicación del borrador.

La regresión de las pruebas viejas de urbanismo y SHA da lo mismo que la v96 publicada, corrida sobre
`*-base.html` (copias de `git show HEAD:`). Eso incluye las expectativas vencidas de `t1`, `t2`, `t4`, `t5` y `t6`,
escritas antes de arreglos posteriores (la coma decimal, entre otros).

## Primero el sector (30-sep-2026): `t39` a `t41`

Diez comprobaciones de la v99:
- `t39`, en `inspeccion.html`: el orden y el rótulo; que Simón Rodríguez oculte las torres de otros sectores y
  tome la T-07 sin preguntar; que cambiar de sector suelte la torre ajena; que sin sector todo funcione como antes;
  y que un borrador de la T-07 de otro sector se abra bien.
- `t40`, en `servicios.html`: el caso real del 30-sep (T-15 + T-14 + T-13 ya no suma a Master) y la T-13 en los
  dos sectores.
- `t41`, en `sha.html`: «el sector» en lo que falta, y el borrador de otro sector.

Encontraron que en inspección las opciones del sector no traían `value`: el valor salía del texto y, al cambiar el
texto al nombre del sector, cambiaba también el valor. Se arregló fijando el `value` antes de cambiar el rótulo.

## Lo que decidió la Ing. Beatriz Sevilla (30-sep-2026): `t42`

Seis comprobaciones de la v100:
- en torre aparecen las 11 subpartidas nuevas de torre (56 filas) y el hito 12 queda con gabinetes y extintores
  (12.02 y 12.03); en apartamento, las 4 suyas (50 filas);
- el ascensor se mide «comprado» y «en obra» con Sí / No;
- un borrador hecho antes, con el hito 12 de 5 filas, se abre con cada medición en su fila (`_reubicarV2`);
- lo traído de una visita anterior de antes, igual;
- el envío de torre lleva las filas nuevas en su lugar.

`t21` a `t24` y `t28` tenían escritas las cuentas viejas (46 y 48 filas, 8 hitos de torre, 48 fotos) o medían el hito 12
por estado. Se corrigieron las cifras sin quitar comprobaciones: ahora son 50 y 56 filas, 11 hitos de torre y 66 fotos.
`t21`–`t35`, `t39` y `t42` en verde sobre la v100.

**`t43` (1-oct-2026), diez QC más de la v100.** Ocho en `inspeccion.html`, corridos a 320×640:
1. cada fila nueva con su control;
2. el % del hito 1;
3. N/A en una fila nueva;
4. «opcional» con el presupuesto de la T-56; el relevo falso contesta su lista nueva;
5. el cambio de ámbito;
6. un borrador de la v99 con el ascensor de 4 filas;
7. «Usar las cantidades» de una visita con el hito 12 viejo;
8. que a 320 px nada se salga.

La 8 pasaba al principio sin mirar nada, porque los hitos estaban cerrados. Ahora los abre y exige ver las filas
nuevas: son 11 a la vista.

Las otras dos, del relevo, están en `pdf/t43relevo.js`:

9. un informe de antes en el PDF y en las filas de Smartsheet;
10. que los pesos sean coherentes con la lista y que las torres de la Inmobiliaria salgan sin presupuesto.

Las 10 en verde.

**`t44minutas` (1-oct-2026), diez QC de la minuta automática del relevo (r31).** No es del formulario: prueba
`Minutas.gs`, que arma la minuta de cada reunión desde `SEG_Reuniones`. Corre en `pdf/minutas.html` con **reuniones
inventadas** (este repositorio es público: lo que se dice en una reunión no va aquí):

```bash
cp ~/512/Garmel/implementacion/relevo-drive/{Logos.gs,PDF.gs,Contactos.gs,Reuniones.gs,Minutas.gs} qc/banco/pdf/
python3 qc/banco/pdf/sirve.py &      # 127.0.0.1:8781 → abrir minutas.html
# en la consola:  eval(await (await fetch('t44minutas.js')).text())
# para ver una minuta dibujada:  minutas.html?id=REU-2026-10-05-SR
```

1. qué reuniones llevan minuta (desde el 28-sep, con empresas);
2. cómo se separan los puntos de una celda (« / » y salto de línea, pero no dentro de un paréntesis);
3. la minuta de un lunes: columnas, una fila por empresa, torre como se dice y total de cemento y bloques;
4. la de un martes: sin procura y sin línea de cemento;
5. compromisos con fecha: orden, fecha al inicio o al final, torres y responsable;
6. por confirmar: lo de la reunión y lo de cada empresa;
7. texto con etiquetas, «Por Garmel» sin correo y la huella del contenido;
8. primera vuelta: agrega las dos columnas, crea un PDF por reunión en su carpeta y deja el enlace;
9. segunda vuelta sin cambios no escribe; una corrección reemplaza el mismo archivo;
10. no pisa un enlace puesto a mano; si Drive no deja reemplazar, papelera y archivo nuevo; `mirarMinutas` no escribe.

Las 8 a 10 corren contra un Smartsheet y un Drive falsos. Las 10 en verde. El conversor de Google no es Chrome: el
papel de verdad se revisó aparte, con las cuatro minutas del 28 y el 29-sep generadas en Apps Script.

**`t45borrador` (1-oct-2026), diez QC del borrador del informe semanal (relevo r32).** Tampoco es del formulario: prueba
`BorradorInforme.gs`, que toma el `.pptx` del informe de la semana anterior y le actualiza la portada y las láminas de
materiales con lo que las contratistas declararon en la reunión del lunes. Corre en `pdf/borrador.html` con **un informe
y unas reuniones inventados**:

```bash
cp ~/512/Garmel/implementacion/relevo-drive/{Smartsheet.gs,Tablero.gs,Contactos.gs,Reuniones.gs,Minutas.gs,BorradorInforme.gs} qc/banco/pdf/
python3 qc/banco/pdf/sirve.py &      # 127.0.0.1:8781 → abrir borrador.html
# en la consola:  eval(await (await fetch('t45borrador.js')).text())
```

1. el corte es el viernes de la semana;
2. toma la reunión de contratistas de esta semana y suma las filas repetidas de una empresa;
3. recorre las láminas en el orden en que se ven;
4. portada: fecha de corte y mes, sin tocar otras fechas;
5. materiales: cada empresa recibe lo suyo aunque el nombre esté escrito distinto;
6. dos datos, dos renglones con el formato de la celda; las celdas combinadas no se tocan; el XML queda bien formado;
7. la fecha del cuadro y el cartel de «no hubo requerimiento»;
8. un sector sin reunión no se toca; una lámina que no es de materiales se ignora;
9. una empresa sin fila en la reunión no hereda el texto viejo;
10. de punta a punta: qué partes cambian, las notas amarillas y el relato de lo hecho.

Las 10 en verde. Lo que este banco no prueba es abrir y cerrar el `.pptx` (`Utilities.unzip` y `zip`): eso se comprobó
en Apps Script con el informe real, y el archivo que salió se abrió con python-pptx y con LibreOffice.

**`t46` (1-oct-2026, v104), memoria de camiones en urbanismo.** Doce comprobaciones sobre `urbanismo.html?prueba=1` a
375×812 (la tanda recarga la página una vez: se corre dos veces):

- una placa que ya se anotó llena sus m³ por viaje, sin pisar lo que ya esté escrito;
- la memoria sale del último informe de cada manzana y de lo escrito en el teléfono;
- una placa repetida en la lista de hoy avisa;
- al traer la visita anterior llega el acumulado y **no** los camiones: aparece el botón «Traer los N camiones de la
  visita anterior (sin viajes)», que los pone con los viajes en blanco;
- el borrador conserva la lista de ayer (`camionesAntes`) y la visita siguiente parte de lo de hoy.

La tanda encontró que la memoria de la manzana (`anotarEstadoTorre`) no guardaba los camiones: sin eso el botón no
habría aparecido en un teléfono de verdad. Corregido en la misma v104. Regresión: `t19` 26/26. **`t4` da 21/23 y ya
los daba en la v103** (los dos de «heredado con su número de origen»): es el guion el que quedó viejo, falta revisarlo.

**`t47` (1-oct-2026, v105), el ámbito «Estructura».** Once comprobaciones en `inspeccion.html`, a 375×812 y a 320×640:
el tercer botón de «Ámbito del informe» deja solo las 6 filas del hito de estructura; el número lleva `ESTR`
(`EZ-T07-ESTR-261001-CJ`); en los datos viaja `ambito: 'torre'` y `vista: 'estructura'`; ir a «Torre completa» o a
«Apartamento» y volver no pierde nada; el borrador reabre en su vista; el envío sale solo con estructura; y la visita
anterior de estructura no se cruza con la de torre completa, ni en el archivo ni en el teléfono. El relevo falso aprendió
lo mismo que el relevo r33.

**Regresión del 1-oct sobre la v105** (cada tanda sola y en página recién cargada; dos navegadores a la vez contra el
mismo relevo falso se pisan): `t21` a `t33`, `t35`, `t39`, `t42`, `t43` (a 320) y `t47` en inspección; `t19`, `t37` y
`t46` en urbanismo; `t36` y `t40` en servicios; `t38` y `t41` en SHA. Todas en verde. Tres guiones estaban viejos desde
la v100 y se corrigieron: `t26` medía una fila del hito 12 que se retiró, `t31` contaba 46 filas de apartamento (son 50)
y el relevo falso seguía con la lista de 79 subpartidas. Queda por revisar `t4` de urbanismo (21 de 23, igual que antes).

**`t48camiones` (1-oct-2026), la hoja de camiones del relevo (r34).** `Camiones.gs` lee los informes de urbanismo ya
archivados y deja una fila por camión y por informe en `OPE_Camiones_Urbanismo`. Siete comprobaciones en `pdf/`, con
Drive y Smartsheet de mentira: una fila por camión con su «m³ del día», mirar no escribe, la primera carga salta los
`PRUEBA-`, la segunda no hace nada, un informe corregido (`-r2`) reemplaza sus filas, y el mismo camión escrito distinto
otro día lleva la misma «Clave del camión».

**`t49` y `t49b` (1-oct-2026, v106).** Dos cosas que salieron de la primera corrida en obra con la v105:

- **Una fila agregada en campo no daba porcentaje.** Al inspector se le ocultaba la casilla del total, así que
  escribía lo hecho y el % se quedaba en «—». Ahora se llena «hechas de total», como las de conteo (`t49`, 1 a 6).
- **Tomar la foto ahí mismo.** En los Android recientes el selector de fotos ya no ofrece la cámara. Cada bloque de
  fotos tiene un botón «📷 Tomar foto» (`capture="environment"`) y conserva la galería. En inspección la foto cae en el
  primer hueco libre del hito (`t49`, 7 a 9); en servicios, SHA y urbanismo entra al bloque (`t49b`, seis
  comprobaciones en cada página; servicios y SHA admiten 3 fotos por bloque y urbanismo 6).

**`headless.py`: correr tandas sin ventana.** Con el navegador oculto Chrome estrangula los temporizadores y las
tandas de fotos tardan diez minutos o no terminan. `python3 qc/banco/headless.py <banco> inspeccion:t21,t24
urbanismo:t46` corre cada tanda en un Chrome sin ventana, con perfil limpio y tiempo virtual. Dos límites: el ancho
mínimo ahí es 500 px (la maqueta a 375 y 320 se mira en un navegador de verdad), y las tandas que esperan al relevo
«caído» o «lento» (`t32`, `t33`, `t36`, `t37`, `t38`) no terminan con tiempo virtual: esas se corren a la vista.

Regresión del 1-oct sobre la v106: `t21` a `t33`, `t35`, `t39`, `t42`, `t43`, `t47` y `t49` en inspección; `t19`,
`t37`, `t46` y `t49b` en urbanismo; `t36`, `t40` y `t49b` en servicios; `t38`, `t41` y `t49b` en SHA. Todas en verde.

**`t50` y `t50relevo` (1-oct-2026, v107 y relevo r35): que el N/A deje de usarse para «todavía no está hecho».** Dos
días seguidos llegaron informes con N/A en lo pendiente, y esas filas salen del avance. Catorce comprobaciones en
`inspeccion.html`:

- la casilla del conteo se llama «total» (antes «hay», que se leía como «cuántas hay puestas»);
- un cero escrito da 0 % aunque falte el total, en el conteo, en las cantidades y en las filas agregadas; vacío no es
  cero, y «3 puestas» sin total sigue sin porcentaje;
- al marcar N/A la fila dice debajo qué significa, y se quita al desmarcar;
- con tres N/A o más se pregunta una vez antes de enviar, y «Cancelar» no envía; con dos no pregunta;
- el borrador conserva el cero y las notas caben a 375 px.

Del lado del relevo (`pdf/t50relevo.js`, seis comprobaciones): `_pdfPctFila` y `_pct` dan 0 con el cero escrito, N/A
sigue fuera y lo demás no cambia. Regresión sobre la v107: `t21` a `t31`, `t35`, `t39`, `t42`, `t43`, `t47`, `t49` y
`t50` en inspección; `t19`, `t46` y `t49b` en urbanismo; `t40` y `t49b` en servicios; `t41` y `t49b` en SHA; y `t32` y
`t33` a la vista. Todas en verde.

**v108 (1-oct-2026): la leyenda del N/A al inicio de cada hito.** Pedido de Planificación: que lo diga antes de la
primera subpartida, no solo al marcar. `t50` pasa a 16 comprobaciones (15 y 16: cada hito abre con la leyenda, cabe a
375 px y no sale en el PDF). Regresión: `t21` a `t31`, `t35`, `t39`, `t42`, `t43` (a 320), `t47`, `t49` y `t50`, en verde.

**v109 (1-oct-2026): «Placa o N° del camión» en urbanismo.** Tres camiones no tienen placa y se anotan con su número
de identificación. Cambia el rótulo de la casilla y el aviso de repetido («Ese camión ya está en esta lista»); las tres
casillas quedan alineadas abajo. `t46` pasa a 13 comprobaciones; `t46`, `t19` y `t49b` de urbanismo en verde, y `t46` a
375 px a la vista.

**`t51consolidado` (1-oct-2026), el PDF único por torre y día (relevo r36).** `Consolidado.gs` junta los informes de
obra de una torre con la misma fecha en un solo PDF. Trece comprobaciones en `pdf/`, con Drive y registro de mentira e
informes inventados: qué entra en un grupo (sin `PRUEBA-`, sin «Estructura», sin otros tipos, sin lo viejo); mirar no
escribe; el primero se crea con su huella; el documento trae una sección por apartamento y una firma por inspector; sin
cambios no hace nada (aunque pierda su memoria); un tercer apartamento o una corrección `-r2` lo reemplazan en sitio;
el de torre completa va primero; con un solo informe no hay consolidado; uno recién llegado espera a la vuelta
siguiente; con más de 60 fotos va sin fotografías; y el mismo residente escrito distinto firma una sola vez.

**`t52` (2-oct-2026, v110): «qué incluye» cada subpartida, al tocar el «?» de la fila.** Una línea corta por
subpartida, que solo se ve si alguien toca el «?» junto al nombre. Los textos vienen de la lista v2 (`AYUDA_JS` en
`comun/lista_v2.py`, generado). Diez comprobaciones en `inspeccion.html`: las 89 tienen su línea, sin montos; cada
fila a la vista trae su «?» con la ayuda cerrada; tocar abre y volver a tocar cierra; el texto es el de su código; no
viaja en los datos ni cambia el avance; las filas agregadas no lo llevan; el «?» y las ayudas abiertas caben en la
pantalla; no sale en el PDF; y un borrador reabre con las ayudas cerradas. En verde a 375 y a 320 px en navegador, y
la regresión (`t21` a `t31`, `t35`, `t39`, `t42`, `t43`, `t47`, `t49`, `t50`) también.

**v111 (2-oct-2026): el N/A, igual en los formularios que lo usan como respuesta.** Dos cosas:

- **Inspección:** la leyenda de cada hito y la nota de cada fila nombraban «No iniciado», un botón que solo existe en
  las filas de estado. Ahora nombran lo que ese hito (y esa fila) tiene: «No iniciado», «No» o escribir 0. La leyenda
  se rehace al cambiar de ámbito. `t50` pasa a 19 comprobaciones.
- **Servicios y SHA:** la misma leyenda al inicio de cada bloque y la misma nota al marcar N/A, con sus palabras
  («no aplica en esta torre» / «a esta contratista»; lo que falta es NO). Vive en el motor (`TXT_NA` en
  `construir-servicios.py`) y cada derivado cambia los textos. **Urbanismo no las lleva**: ahí el N/A es de la calidad,
  no saca la partida del avance y no hay un «NO» que ofrecer. `t53` (6 en servicios, 6 en SHA, 2 en urbanismo).

No se generalizó, y por qué: el **cero escrito** (los otros tres no calculan % desde piezas contadas), la **pregunta al
enviar con tres N/A** (en servicios el N/A es legítimo y frecuente: una torre sin red de gas) y el **«?» de cada fila**
(no hay de dónde sacar una línea por ítem de servicios, SHA o urbanismo sin inventarla). Regresión completa de los
cuatro formularios, en verde; `t50` y `t53` también a 375 px en navegador.

**v112 (2-oct-2026): la leyenda del N/A, plegable.** La primera vez sale abierta; «Entendido · ocultar» la pliega en
todos los hitos o bloques a una pastilla de una línea («ⓘ ¿Cuándo va N/A?») y se recuerda en el teléfono
(`garmel_leyenda_na`, la misma clave en inspección, servicios y SHA). La nota al marcar N/A sigue saliendo aunque esté
plegada. `t50` pasa a 23 comprobaciones y `t53` a 8 en servicios y SHA.

**Teléfono y escritorio.** La regresión de los cuatro formularios se corrió dos veces con `headless.py`: a 500 px (29
tandas, en verde) y a 1280 px (`--ancho 1280 --alto 900`; 23 tandas). A 1280 solo falla `t25` punto 17, que mide que
los botones tengan 44 px para el dedo: en escritorio miden 25 px a propósito, se usan con el ratón. A 375 px en
navegador: `t50`, `t52` y `t53` en verde. Capturas de escritorio de inspección (leyenda abierta y plegada, «?» abierto,
nota del N/A) y de servicios, revisadas a ojo: la nota del N/A se centró bajo los botones en escritorio.

**`t54` y `t54relevo` (2-oct-2026, v113 y relevo r37): «Desmontaje de obstáculos» en SHA.** Pedido de Planificación:
una cuarta pestaña con cinco filas fijas (torres grúa, chatarra, camiones y maquinaria averiados, ascensores de carga y
andamios); en cada una lo retirado a la fecha (acumulado) y lo que queda, y la chatarra en % a criterio del inspector.

- `t54` (9, en `sha.html`): las cinco filas y sus casillas; solo números y % hasta 100; lo que viaja; guardar y reabrir;
  el envío con su foto `obst-1`; la visita siguiente trae las cantidades (no la observación); cambiar de torre las
  suelta, salvo que el inspector ya las haya tocado; un informe solo con obstáculos no está vacío; y las cuatro
  pestañas caben. **Hace un envío: se corre en navegador, no con `headless.py`.**
- `t54relevo` (4, en `pdf/`): la sección del PDF con las filas que tienen dato; sin dato no sale; las filas de
  Smartsheet (el % de las que se cuentan sale de las dos cantidades); y el empuje no hace nada si la hoja no existe.

**`t55` (2-oct-2026, v113): la foto desde cada partida, en urbanismo.** Una inspectora avisó que en «Desmalezamiento»
faltaba dónde poner fotos: las fotos de urbanismo son de la sección y su bloque queda al final, lejos de la primera
partida. Cada partida tiene ahora «📷 Foto de esta partida»; la foto entra al bloque de la sección con el nombre de la
partida como descripción y la fila lo confirma. Ocho comprobaciones. `t49b` se ajustó para mirar solo los botones de
bloque. **No se llevó a servicios ni a SHA**: ahí el tope es de 3 fotos por bloque y un botón por ítem lo agotaría al
tercero; ni a inspección de obra, donde las fotos son del hito y el botón ya está en el hito.

Regresión sobre la v113: las 29 tandas de siempre a 500 px y diez a 1280 px, en verde (una pasada de `t49b` en SHA
falló por tiempos y al repetirla pasó); `t54` y `t55` también a 375 px en navegador.

**`t56`, `t57` y `t57relevo` (2-oct-2026, v114 y relevo r38): lo que pide el informe semanal de las coordinaciones.**
Planificación pidió que el informe de cada coordinación salga de los informes de campo. La plantilla de ese informe
tiene «Actividades en ejecución» y «Observaciones técnicas»; el formulario solo tenía lo segundo. Y la matriz de SHA
tiene «Solución» y «Responsable del correctivo», que tampoco estaban.

- `t56` (14, en `inspeccion.html`): la tarjeta «Actividades en ejecución» antes de las observaciones generales, con la
  frase que dice qué va en cada una; lo escrito viaja en los datos; el apartamento siguiente de la misma torre y el
  mismo día lo trae propuesto y lo avisa; lo propuesto no cuenta como contenido (no siembra fichas vacías); tocarlo lo
  hace propio; cambiar de torre o de fecha lo retira, salvo que el inspector lo haya escrito a mano; el borrador lo
  conserva; «Limpiar todo» lo quita; y la huella de un informe enviado antes de que existiera el campo no cambia.
- `t57` (8 en `sha.html`, 4 en `urbanismo.html`, 1 en `servicios.html`): en SHA, los cuatro campos del hallazgo en el
  orden de la matriz, con rótulo y pista, no obligatorios, que se guardan, se reabren y vuelven en la visita siguiente;
  en urbanismo, «Actividades en ejecución» antes de la observación general; servicios no lleva campo nuevo (ahí lo que
  se está haciendo se escribe en la observación de cada servicio) y SHA tampoco lleva actividades.
- `t57relevo` (11, en `pdf/`, con `Particion.gs`, `Sha.gs`, `Urbanismo.gs` y `Consolidado.gs` cargados): la fila de
  actividades en el PDF de obra y en el de urbanismo; en el consolidado del día sale una sola vez aunque venga repetida
  en cada apartamento; solución y responsable en el PDF de SHA y en la hoja de hallazgos; `_hallazgoDe` separa los
  cuatro campos en cualquier orden y sigue leyendo los informes viejos; y las plantillas de las hojas.

A 375 px en navegador: `t56` 14/14, `t57` 8/8 en SHA y 4/4 en urbanismo. Regresión sin ventana a 500 px: las tandas
que fallan (`t1`, `t2`, `t11` de urbanismo, `t10` de SHA por el botón «Entendido» de 26 px, y las que envían) fallan
igual con la v113: no son de este cambio.

**`t58lunes` (2-oct-2026, relevo r39): el resumen de los lunes.** En `pdf/`, con `ResumenLunes.gs` cargado; 12
comprobaciones con filas inventadas (no toca Smartsheet ni Drive): la fecha del lunes al que corresponde; el estatus
reconocido por su texto; de un tablero, lo abierto y lo cerrado en siete días; el orden (vencido, prioridad, estatus,
antigüedad); el documento sin emoji y con el vencido marcado; el tablero vacío dicho en palabras; y en SHA, cada
hallazgo una vez con su último estatus, desde cuándo está abierto, su solución y su responsable, los recaudos en NO de
la última visita a cada torre, las incidencias sin cerrar y el cuadro por contratista.

**`t59` (2-oct-2026, v115): la vista previa del informe.** Pedido de un inspector de urbanismo: ver el PDF antes de
enviarlo. La plantilla es **la misma del relevo**: `vista-previa.js` se genera desde su `PDF.gs` y su `Logos.gs`
(`Garmel/implementacion/generar-vista-previa.py`; `publicar.sh` lo regenera si el repositorio está al lado), se carga
la primera vez que se pide y queda en la copia local (`sw.js`). Se arma en el teléfono con el mismo sobre que viajaría,
sin enviar nada. Sirve en servicios, SHA y urbanismo; inspección de obra no la lleva, porque su PDF incluye el avance
según el presupuesto, que sale de pesos que no pueden estar en este repositorio.

Se corre en `urbanismo.html`, `servicios.html` y `sha.html` (15 comprobaciones en teléfono, 14 en escritorio): el botón
detrás del «⋯»; en blanco avisa y no abre; la hoja con el título, el número y lo escrito; la foto tomada; **ningún
envío**; el aviso si falta algo de la cabecera; la hoja entera a lo ancho, dibujada a 794 px y achicada (no
reacomodada), en el mismo modo que el conversor de Google (`BackCompat`: con `srcdoc` las tablas salían con la letra a
la mitad); «Ampliar» y «Ajustar»; «Cerrar» deja el formulario como estaba; «👁 Ver» en cada informe sin enviar del
panel, con sus fotos; y un informe enviado no lo ofrece. **El punto 9 lee fotos de IndexedDB: se corre en navegador**
(sin ventana da «fotos 0»). En navegador: 15/15 a 375 px en los tres, 14/14 a 1280 px.


**`t60torres` (2-oct-2026, relevo r41).** En `pdf/`, con `Codigo.gs` y `Sha.gs` cargados; 4 comprobaciones de
`_torresDeSha`: una torre, varias (la del informe primero, sin repetir), las de Simón Bolívar, y que «Toda la zona» o
una manzana no metan nada que no sea una torre del padrón.

**`t61`, `t62` y `t61varias` (2-oct-2026, v116 y relevo r42): minutas de campo y los informes de varias torres.**

- **Minutas de campo.** Un bloque de fotos más en los cuatro formularios (`PA-116`): la minuta firmada en la visita,
  hoja por hoja, hasta 6. Viaja como `minutas-N`, se archiva con el informe y el relevo la imprime como anexo del PDF.
  Una hoja se guarda a 1600 px (una foto de obra, a 1280) para que se pueda leer.
  - `t61` (11, en `servicios.html`, `sha.html` y `urbanismo.html`): la tarjeta antes de la observación general; el
    tamaño de la hoja; lo que viaja en los datos y en el sobre; el tope de 6 aunque las fotos de sección sean 3; el
    anexo en la vista previa; «Nuevo» lo vacía; guardar y reabrir; y que cabe.
  - `t62` (9, en `inspeccion.html`): lo mismo en obra, donde el bloque es fijo, al final del informe, y usa las
    funciones de las fotos de los hitos con el grupo `minutas`.
- **Varias torres.** Un informe de varias torres se archiva una vez, en la principal. Ahora en las otras queda un
  acceso directo al PDF, y su «visita anterior» lo encuentra: el teléfono lo anota en la memoria de cada torre (`t61`,
  puntos 10 y 11) y el relevo lo marca en sus propiedades (`t61varias`).
  - `t61varias` (14, en `pdf/`, con `Codigo.gs`, `Sha.gs`, `Urbanismo.gs`, `Consolidado.gs`, `Particion.gs` y
    `VariasTorres.gs`, contra un Drive de mentira): los accesos directos y las marcas, sin duplicar al repetir; el
    historial de la otra torre trae el compartido, salvo que tenga uno propio más nuevo; un reenvío actualiza la marca;
    urbanismo por manzana; y el anexo de minutas en los cuatro PDF, después de las firmas y en página nueva.

Los puntos que leen IndexedDB (`t61` 8, `t62` 6) y `t61` en SHA y urbanismo se corren en navegador: sin ventana la foto
de 3000 px no termina de reducirse. En navegador a 375 px: `t61` 11/11 en los tres y `t62` 9/9. `t49` 7a pasó a contar
solo los botones de cámara de los hitos.


**`t58lunes` ampliada (3-oct-2026, relevo r43).** Pasó de 12 a 17 comprobaciones: el reparto de los puntos de obra por
sector (por la columna «Sector» o por el prefijo de las torres; el de dos sectores va a los dos; lo que no tiene sector,
en un cuadro aparte en cada uno) y el resumen de urbanismo armado desde sus informes de los últimos siete días (calidad
regular o mala, observaciones sin repetir la de la sección, y el aviso cuando no llegó ningún informe).

**`t63` (5-oct-2026, v129): «Borrar los enviados» pregunta antes y no se lleva lo que falta reenviar.** Planificación
preguntó qué hacía el botón. En servicios, SHA y urbanismo borraba sin preguntar, y en los cuatro formularios se llevaba
también el informe «editado después de enviarlo», cuya corrección vive solo en el teléfono hasta que se reenvía. Ahora
pregunta en los cuatro, deja ese informe en la lista y lo dice. Se corre en los cuatro: 5 comprobaciones en inspección
y 6 en los demás, en verde con `headless.py`.

**`t64` (6-oct-2026, v132): lo que pidió la Coordinación de inspección de Simón Bolívar.** Once comprobaciones en
`inspeccion.html`: la casilla de % exacto solo en las filas de cinco estados (no en las de Sí / No); escribir 60 da 60 % con
el mismo dato que los botones (100 proyectada, 60 ejecutada) y ningún botón encendido; tocar un botón pone su número en la
casilla; vaciarla deja la fila sin marcar; 150 se recorta a 100; el rótulo dice «Sector» y las opciones nombran los
sectores; en torre la ayuda de «Cerámica en paredes» no habla de la cocina y en apartamento sí (`body.amb-torre`);
`_rutaDrive()` dice sector › Torres › torre › Informe; la casilla es solo de pantalla. **La lista v2.1** (ADR-0043) sube
las cuentas: 91 subpartidas (`t52`), 51 filas de apartamento (`t31`, `t42`, `t47`), 57 de torre (`t47`), 9 en puertas (`t42`);
el relevo falso (`relevo-falso.py`) devuelve la lista de 91. `t65relevo` (nueve comprobaciones) cubre el relevo r46:
observaciones por hito, avance por piso, sin fila de convenio.

**`t66` (6-oct-2026, v133): el modo oficina (PA-124, ADR-0044).** Diez comprobaciones en `inspeccion.html` con el relevo
falso, que desde esta versión contesta `oficina-lista` y `oficina-abrir` con lo que recibió: en el teléfono (500 px) el panel
no se ve y forzando `_ES_OFICINA` sí; un informe enviado «desde campo» aparece en la lista de la torre como Preliminar con su
número; abrirlo carga el mismo número, el 50 % de frisos, la observación del hito, la general y la foto (que vuelve de
IndexedDB, por eso se espera con `hasta`), marcado como abierto desde el archivo; en la lista local queda enviado, con la
marca de oficina y las fotos aparte (no vacías); «Cerrar versión definitiva» deja `{por, fecha, desde}` y abre el envío de
siempre; el reenvío dice que es la definitiva y la lista lo muestra como Definitiva, revisión 2, una sola vez; el relevo
guardó la revisión 2 con la observación limpia y la misma foto; un informe nuevo no es definitivo.

**`t69` (7-oct-2026, v139): copiar las mediciones de otro apartamento o de otra torre parecida.** Diez comprobaciones en
`inspeccion.html` contra el relevo falso (`copiar-fuentes`, `copiar-abrir`): el botón aparece con torre, piso y apartamento y nada
medido; el panel lista el apartamento guardado en el teléfono; copiar llena las filas y las marca «≈ Copiado de T-01 · Piso 02 apto A1»
con «Confirmado en sitio»; el dato lleva `copiadoDe` y cada fila copiada el número de origen; **no se puede enviar con filas
copiadas sin confirmar** (avisa y no manda nada); guardar y reabrir conserva las marcas; confirmar quita la marca y la fila sigue
contando como copiada; con todas confirmadas sí envía; en torre, el panel ofrece la torre de la misma contratista; con algo medido el
botón no se ofrece; y (v140, comprobación 11) las torres de otra contratista solo aparecen al tocar «Buscar también en las
demás torres del sector», bajo su propio rótulo. En el relevo, `t70relevo` (6) prueba la fila «Mediciones a partir de» del PDF y `Copiar.gs`.

**`t71` (7-oct-2026, v140): reenviar un informe ya enviado sin cambios avisa.** Tres comprobaciones en `inspeccion.html`: un informe
nuevo se envía sin preguntar por cambios; reabierto sin tocar nada, Enviar avisa «no cambió nada desde entonces … revisión idéntica» y
con Cancelar no manda nada; con un cambio no pregunta eso y envía la revisión. Lo pidió Diego en la reunión del 7-oct al abrir un
informe en la computadora solo para verlo.

**`t68` (7-oct-2026, v137): el desplegable de torre sale del maestro, no de la plantilla.** Seis comprobaciones en
`inspeccion.html`. Lo vio Diego el 7-oct: la T-43 de Simón Rodríguez entró al maestro (`comun/maestros.py`) el 4-oct y la tabla
`TORRES` la tenía, pero el `<select>` de torre venía escrito a mano desde la plantilla de agosto y nadie lo actualizaba, así que
no se podía elegir. Servicios y SHA no tenían el problema: ahí las opciones se arman desde `TORRES_DATA`. Comprueba que las
opciones son exactamente las torres del maestro, que la T-43 está, que con el sector Simón Rodríguez se ve (y la T-45 no), que
elegirla llena la empresa y el número de informe, y que con Ezequiel Zamora se esconde y la torre se suelta.

**`t67` (6-oct-2026, v135): el orden en pantalla del apartamento sigue la secuencia de obra (PA-121).** Siete comprobaciones en
`inspeccion.html`: en apartamento los bloques visibles van tabiquería → instalaciones → accesorios sanitarios → accesorios
eléctricos → puertas → ventanas → acabados → pruebas; «Instalación de servicios» agrupa por disciplina con rótulo (Sanitarias:
aguas blancas, desagüe, CP, TR · Eléctricas · Gas) y los accesorios eléctricos separan Voz y data; la numeración sigue lo que se
ve; lo marcado en el centro de piso se guarda en el índice de 3.20 (el dato no se mueve); en torre vuelve el orden de la lista sin
rótulos; al abrir un borrador de apartamento vuelve la secuencia con el dato en su fila.

**`t66` se corre en navegador real**, como `t59` #9, `t61` y `t62` #6: las fotos vuelven de IndexedDB y sin ventana (tiempo
virtual) la tanda no termina. En el navegador de prueba del 6-oct dio 9/10 a 1024 px (el «rojo» es la comprobación 1, que
espera 500 px: ahí el panel se ve, que es lo correcto). Las otras nueve en verde, foto incluida.


**QC end to end del 7-oct-2026 sobre la v140 → v141.** Lo que cambió entre el 6 y el 7-oct (v132 a v140) se recorrió a
mano en el navegador integrado a 375 px y a 1280 px, y se corrió la regresión completa: sin ventana a 500 px, 25 tandas
de inspección (`t21` a `t31`, `t35`, `t39`, `t42`, `t43`, `t47`, `t49`, `t50`, `t52`, `t56`, `t63`, `t64`, `t67`, `t68`,
`t71`), 4 de servicios, 4 de SHA y 6 de urbanismo; en navegador, las que necesitan ventana (`t66`, `t69`, `t71`, `t62`,
`t24`, `t32`, `t33` en obra; `t49b`, `t59`, `t61`, `t37` en urbanismo; `t54`, `t61`, `t38`, `t12` en SHA; `t61`, `t36` en
servicios). Lo visto a mano: el botón «Instalar en el teléfono» del menú solo sale cuando llega `beforeinstallprompt`;
«Sector» con los tres nombres y la T-43 en el desplegable; el orden de obra del apartamento con los rótulos Sanitarias ·
Eléctricas · Gas · Voz y data; 3.20 y 3.21 debajo del desagüe y «Puertas de servicios» solo en torre; la casilla de %
exacto en 13 filas de estado y en ninguna de Sí / No; copiar de otro apartamento (de este teléfono y del archivo), el
bloqueo del envío sin confirmar, el toast «Quedó en Drive › sector › Torres › torre › Informe», el aviso del reenvío sin
cambios con Cancelar; y el modo oficina: pide la torre, con el relevo caído dice que no hay conexión con la oficina,
abre la revisión 2 y la cierra como definitiva con la fecha local.

- **Cuatro rojos eran tandas atrasadas, no el formulario**: `t21` 5 y `t22` 1 contaban 19 y 56 filas (desde la v134 el
  hito 3 tiene 21 y la torre 58); `t39` 4 buscaba «dos zonas» (desde la v132 el aviso dice «dos sectores»); y `t35` 18
  escribía el 150 % en la primera casilla `.pct-man` del DOM, que en apartamento es una fila oculta de torre, y esa fila
  quedaba en el borrador como `fueraDeAmbito` y la 18 la contaba como traíble. Las cuatro se ajustaron. `t49b` 3 de
  urbanismo falló sin ventana por tiempos de la foto y pasó en navegador.
- **Un detalle de verdad, arreglado en la v141**: al copiar las mediciones de otro apartamento, la oferta de la visita
  anterior («¿Usar los totales de otro apartamento de esta torre?») seguía en pantalla encima de las filas copiadas.
  Tocarla no hacía nada (ya hay mediciones), pero confundía. `_copiarAplicar` la retira; `t69` suma la 3b (12 en total).
- Las tandas viejas del botón «Inicio» (`t7a`, `t7c`, `t7d`) no corren sin ventana: son de navegador, en la página que
  dice cada una.

**`t72` y `t73` (7-oct-2026, v142): coherencia entre los cuatro formularios.** Francisco vio que en la computadora el
formulario de obra no tenía «🏠 Inicio» (los otros tres sí): `.hdr-inicio` estaba en `display:none` y solo lo encendía el
media query del teléfono. Ahora sale siempre, a la derecha del título (`t72`, 3 comprobaciones, a 1280 y a 500 px). Y lo que
la v140 hizo en inspección (reenviar sin cambios avisa) tenía su equivalente pendiente en el motor de servicios: `guardar`
marcaba «editado después» a todo informe enviado que se guardara, aunque no cambiara nada, e «Inicio» guarda al salir; así
que abrir uno solo para verlo lo dejaba con «🔁 Reenviar» y fuera de «Borrar los enviados». Ahora `guardar` compara la huella
(`_huellaInforme`, claves ordenadas, sin hora de guardado ni marcas de envío) y no toca el informe si es igual (`t73`, 5
comprobaciones en servicios, SHA y urbanismo). No se replican a los otros tres el modo oficina ni «copiar mediciones»: son
decisiones de alcance, no detalles.

**v143 (7-oct-2026): las quince mejoras del QC de UX** (`qc/UX-2026-10-07.md`, sección «Hecho en la v143»). Regresión completa:
sin ventana a 500 px las 26 tandas de inspección más `t72`, 5 de servicios, 5 de SHA y 7 de urbanismo, y a 1280 px `t72`, `t64` y
`t67`; en navegador a 375 px `t66`, `t69`, `t71`, `t62`, `t24`, `t32`, `t33` (obra), `t12`, `t54`, `t61`, `t38` (SHA), `t11`,
`t59`, `t61`, `t37` (urbanismo), `t61` y `t36` (servicios). Tandas ajustadas por lo que cambió a propósito: el orden de los
sectores (`t6`, `t12`, `t17`, `t18`, `t61` eligen el sector por valor), el título de la tarjeta de la visita anterior (`t26`, `t28`,
`t35`) y el primer hito abierto (`t49`, `t50` solo abren lo que está cerrado; la fila 0 de cerramientos es de torre y en
apartamento no se ve, por eso antes «abrir» tocaba la cabecera). `t2` de urbanismo y `t6` de SHA son tandas viejas con
comprobaciones atrasadas y dependientes del estado: contra la v142 original dan 24/36 y 26/30, contra la v143 25/36 y 28/30.

**`t74`, `t75` y `t76` (7-oct-2026, v144 y relevo r50): el modo oficina y «copiar de otra torre» en servicios, SHA y
urbanismo; y un informe en blanco ya no se guarda en obra.** Pedido de Francisco: lo que obra tiene desde la v133 y la
v139, en los otros tres. El código vive en `comun/oficina_copiar_motor.js` y entra al final del motor de servicios: envuelve
funciones del motor (datosDelFormulario, guardar, cargarInforme, vaciarFormulario, enviar, enviarSolo, tocado, marcar,
ofrecerHistorial) y reutiliza `traerHistorial` para volcar la fuente —se inyecta como estado de esta torre, se trae y se
restaura—, así SHA y urbanismo lo heredan con sus propios campos. El relevo r50 atiende `oficina-lista`, `oficina-abrir`,
`copiar-fuentes` y `copiar-abrir` por `tipo` y echa el tipo de vuelta; el formulario lo comprueba y, contra un relevo viejo,
dice que hace falta el r50 en vez de mezclar informes de obra. Los tres PDF dicen «Versión».

- `t74` (10, en los tres, con `?oficina=1` o a 1280 px): el panel; un informe de campo con foto enviado al relevo falso;
  la lista lo trae como Preliminar; abrirlo carga número, respuesta, observación y foto, marcado como abierto desde el
  archivo; en la lista local queda enviado, con la marca de oficina y sin «editado después»; cerrar la definitiva deja
  {por, fecha, desde}, reenvía la revisión 2 con la observación limpia y la lista lo muestra como Definitiva; un informe
  nuevo no es definitivo. El relevo falso contesta por tipo.
- `t75` (10, en los tres, a 375 px): el botón con la torre elegida y nada contestado; el panel lista la fuente de este
  teléfono; copiar marca «≈ copiado de T-01 · tocar para confirmar»; el dato lleva copiadoDe y cada respuesta el número de
  origen; no se envía con copiadas sin confirmar; guardar y reabrir conserva las marcas; tocar la etiqueta confirma; con
  todas confirmadas envía; la otra contratista solo al pedir «las demás torres del sector» (en urbanismo, las manzanas del
  sector); con algo contestado no se ofrece.
- `t76` (6, en `inspeccion.html`, sin ventana): cambiar de torre cuatro veces con el autoguardado no deja ningún borrador
  (lo vio la coordinación desde la laptop: un borrador en blanco por torre, uno cada 2-3 s); «Guardar» a mano avisa; con
  algo medido sí guarda; un borrador que ya existía y se vació se conserva; «Informes» ofrece «Quitar los N borradores en
  blanco». `t42` y `t43` siembran a mano el borrador viejo que antes creaban guardando en blanco.
- Lado del relevo: `t70relevo` acepta r50; `t54relevo`, `t57relevo` y `t65relevo` se corren con `Oficina.gs` cargado
  (desde el r47 `_versionDelInforme` vive ahí). Los cuatro en verde contra el r50.

**Envío real del 7-oct-2026 (v145, relevo r50 desplegado como Versión 33).** Desde el Chrome del usuario, con la clave
de producción y `?prueba=1`, en los tres formularios: un informe PRUEBA- con una respuesta, una observación y una foto se
envió y el relevo contestó la carpeta de Drive (`… › T-01 › Servicios`, `… › T-01 › SHA`, `… › Urbanismo › M-1 L1`); el
panel de oficina lo listó como Preliminar junto a los informes reales de la torre, lo abrió con su foto y su observación,
y «Cerrar versión definitiva» lo reenvió como revisión 2 (la lista lo mostró «Definitiva · Prueba QC rev. 2»); y desde la
torre o manzana vecina «Copiar de otra…» lo encontró en el archivo (`copiar-fuentes`) y volcó la respuesta marcada
(`copiar-abrir`). Quedan en Drive y en el registro `PRUEBA-SRV-EZ-T01-261007-HE`, `PRUEBA-SHA-EZ-T01-261007-AS` y
`PRUEBA-URB-EZ-M1L1-261007-GB`, con dos revisiones cada uno: se limpian con `enviarPruebasAPapelera` y
`borrarPruebasSmartsheet` desde el editor de Apps Script. Nota de tiempos: contra el relevo real, abrir con foto y cerrar
la definitiva tarda más de 45 s en urbanismo, así que esa prueba va en pasos cortos.

**v148 (8-oct-2026, cambio 177 y relevo r52): sin cuentas mientras los presupuestos se actualizan.** Decisión de la
Gerencia Técnica en la reunión del 8-oct (ADR-0048 del repositorio Garmel): ni el teléfono ni el PDF hacen cuentas
hasta tener los presupuestos aprobados. En pantalla se esconden el total «% AVANCE GENERAL», el resumen por hito y el
«% Avance Hito» de cada hito (siguen en el DOM: la lógica los lee; `t22` pasó a leerlos con `textContent`, porque
`innerText` de un elemento oculto devuelve vacío). En el PDF, `PDF_SIN_CUENTAS = true` apaga el recuadro de totales,
el promedio de cada hito y la columna «Peso», y pone en su lugar la nota «REGISTRO DE LO OBSERVADO». Queda lo que el
inspector pone fila por fila, y el % escrito a mano del modo por hitos («Avance declarado»). `t77relevo` (9) prueba
lo que se ve hoy, incluido que con la variable en `false` vuelven los dos totales del r51; `t72relevo` enciende la
variable para probar ese código dormido. Smartsheet sigue recibiendo el ponderado: el retroactivo no pierde nada.

**t78 (13-oct-2026, v151): la página «Compilado de la semana» (`compilado.html`).** El relevo falso contesta
`compilado-semana` con una semana de prueba (tres apartamentos en dos pisos, un informe de torre con un avance declarado,
cuatro notas, una con foto) y `compilado-guardar` anota el envío en `envios.jsonl`. La tanda prueba el pedido (sector,
torres filtradas, el jueves anterior por defecto, sin clave, clave mala), lo que se pinta (título, matriz con n/i, — y %,
áreas comunes con el declarado marcado, notas, la nota de los porcentajes, el membrete), el envío (sin texto no manda; con
texto archiva con quién valida y borra el borrador local; la segunda vez «actualiza»), una torre sin informe de torre y
que ningún control baje de 44 px. Se corre como `compilado:t78`; `preparar.py` copia también `compilado.html`.

**t79, t79b y t80 (13-oct-2026, v153): lo que podía fallar en el proceso del compilado**, pedido por Stephanie antes de avisar
al grupo. `t79` (compilado): el texto del miércoles sigue el jueves (el borrador va por la semana, `desde`, y no por el día del
envío: con `hasta` se perdía), emojis, comillas y saltos de línea intactos en el envío, el archivo nombrado por la semana y con
PRUEBA en modo de prueba, el relevo caído al generar y al enviar (aviso, botón habilitado, lo escrito se conserva), fechas al revés.
`t79b` (tras recargar, en un navegador de verdad): un nombre recordado que ya no está en la lista deja «— Seleccione —». `t80`
(index, inspeccion, servicios, sha, urbanismo): la tarjeta y los botones «Compilado» llevan a `compilado.html` con el modo de
prueba y guardan antes. Lo que no se pudo probar con datos reales: dos informes del mismo apartamento en la misma semana (ninguna
torre lo tiene todavía); la regla es la fecha del número y luego la revisión.

**QC de experiencia de usuario del compilado (13-oct-2026, v154), pedido por Stephanie: diez comprobaciones a 375 × 812 y
320 × 568 en un navegador de verdad contra el relevo falso, más una impresión a PDF con Chrome sin ventana.** Lo que falló y se
corrigió: (1) el mensaje de espera quedaba debajo del botón, fuera de la pantalla del teléfono, y no daba señales de vida (ahora
se desplaza a la vista y cuenta los segundos); (2) al pintar, la página saltaba 120 px porque el aviso de espera se escondía
después de calcular el salto (ahora se esconde antes y queda en el inicio del resultado); (3) la matriz en el teléfono perdía el
apartamento al deslizar (columna fija, con una pista de «deslice»); (4) «n/i» en naranja por todas partes y con contraste 2,5:1
(ahora gris 4,8:1 y chico); (5) el inspector con su CIV ensanchaba la matriz (nombre corto; el completo va en membrete y notas);
(6) las notas sin texto ocupaban una tarjeta cada una (van juntas en una línea con sus enlaces); (7) no se sabía si lo escrito
estaba guardado ni si tras enviar había que reenviar («Borrador guardado ✓ hh:mm»; el botón pasa a «Enviar de nuevo» y avisa
cuando hay cambios sin archivar); (8) recargar obligaba a esperar otra vez (la última semana generada se repinta con aviso y con
lo escrito); (9) al imprimir salía la pista de deslizar (fuera). Verde sin cambios: nada por debajo de 44 px, ningún desborde
horizontal a 375 ni a 320, y la impresión a PDF (dos páginas, con los textos de la validación y sin botones ni cabecera).

**Tercera ronda de experiencia y ronda del circuito completo (13-oct-2026, v155 y v156).** Experiencia, en el navegador a 375 px:
el rótulo del piso también queda fijo al deslizar la matriz (pedido de Stephanie), los cuadros de la validación crecen con el texto
(en el teléfono no se pueden estirar), el «guardado ✓» se ve arriba de los cuadros, una torre sin informes lo dice en un aviso claro
y no solo con tablas vacías, y la fecha de «Generado» va en el formato de la casa. Circuito completo, con el relevo real en modo de
prueba (r56): el pedido de la semana lleva `prueba: true` y el relevo incluye los informes `PRUEBA-`; un informe de prueba con foto
entró por `doPost`, el compilado lo mostró junto con el informe de torre real del día, el envío dejó JSON, PDF y una fila en
`OPE_Compilados_Obra`, y `mirarCompiladosValidados` tomó las tres líneas de la coordinadora para el borrador. Hallazgo corregido por
el camino (r57): un compilado validado después de que el borrador del jueves ya se armó no lo rehacía; ahora la fecha de la hoja de
compilados entra en la huella de la semana.

**t81 (13-oct-2026, v157): lo que vio la coordinación de Ezequiel Zamora en obra.** «Copias» del apartamento ya hecho al salir
a WhatsApp y volver, y el apartamento escrito «A-2» que no casa con «A2». La tanda recarga la página entre fases, como el teléfono
que descarga la pestaña: el apartamento se normaliza al salir del campo (179), salir y volver sin recargar no duplica, recargar
recupera el informe y sigue siendo uno, seguir llenando guarda en el mismo, perder el hilo del borrador y guardar el mismo contenido
no crea copia (180: mismo número y misma huella, sin enviar, es el mismo borrador), y cambiar de apartamento sí crea su ficha. El
camino exacto que produjo las copias en obra no se encontró leyendo; la defensa 180 cubre cualquiera.

**t82 (13-oct-2026, v158): el apartamento como desplegable donde hay nomenclatura.** Planificación mandó la de Ezequiel Zamora
(A1, A2, B1, B2 por piso; `APARTAMENTOS_POR_SECTOR` en comun/maestros.py). En ese sector el campo de texto se esconde y aparece
el desplegable, que escribe en el mismo campo; «Guardar y otro apto» lo deja vacío; en un sector sin nomenclatura sigue el campo
libre; un borrador con un apartamento fuera de la lista se abre con el campo libre y lo conserva; el desplegable mide 44 px.

**t83 (13-oct-2026, v160): el compilado también para servicios, urbanismo y SHA.** La misma página con un selector «Qué se
compila»: servicios y SHA por torre, urbanismo por manzana (la lista de manzanas la da el relevo, `compilado-manzanas`, y se
recuerda en el equipo). El relevo falso contesta la semana de cada tipo como el relevo r58: servicios por ente con listos, qué
falta y observación; urbanismo con partidas, cantidades y camiones; SHA con recaudos, frentes, incidencias y fotos generales.
La tanda prueba el selector, los tres pedidos, las tres tablas, las notas, que el envío lleve el tipo y el prefijo (SRV-, URB-,
SHA-), que el borrador de servicios no se mezcle con el de obra de la misma torre, y los 44 px.

**t84 (13-oct-2026, v162): el proceso de los compilados de servicios, urbanismo y SHA**, las mismas comprobaciones que t79 hizo
para obra: el borrador va por tipo y por semana (el de SHA no hereda el de servicios de la misma torre; el texto del miércoles
sigue el jueves), emojis y comillas intactos, el archivo con su prefijo y PRUEBA, el relevo caído al generar urbanismo (aviso,
botón libre, las manzanas recordadas siguen) y al enviar SHA (lo escrito se conserva), fechas al revés, y recargar con SHA en
pantalla repinta tipo, torre y semana. En el navegador a 375 px: sin desborde, la primera columna de la tabla del tipo queda
fija al deslizar (v162) y nada baja de 44 px. Contra el relevo real: servicios T-39, urbanismo M-6 y SHA T-07 de Simón Rodríguez
en 20 s cada uno; envíos de prueba de servicios y urbanismo con PDF y fila en Smartsheet, borrados después.

**`t85` (14-oct-2026, v163): camiones en las tres partidas de «Obras preliminares» y «Maquinaria que operó hoy».** Diez
comprobaciones sobre `urbanismo.html?prueba=1`: dónde están las listas y los cuadros (solo esas tres partidas); solo Bote calcula el
ejecutado y las otras dos lo dicen como registro, sin «Acumulado anterior» y sin tocar la cantidad escrita a mano; lo que viaja en el
informe; reabierto desde Informes conserva camiones y maquinaria; al traer la visita anterior pasa el acumulado pero no la maquinaria ni
los camiones; el envío al relevo falso lleva maquinaria y camiones; a 375 px nada se sale y ningún control baja de 44 px (el «Quitar» de
cada camión subió a 44 px). `t19` cambia su comprobación de camiones a las tres partidas. Sin ventana: `t19` 26/26, `t46` 13/13, `t85`
10/10 y `t49b` 6/6; en el navegador real `t85` 10/10 de punta a punta. **Límite nuevo del Chrome sin ventana:** con tiempo virtual
IndexedDB no resuelve (ni un `indexedDB.open` suelto), y el envío lee las fotos de ahí; `t85` lo detecta con una sonda y salta el envío
diciéndolo, para probarlo en un navegador de verdad.

**`t86` (14-oct-2026, v163): diez rondas alrededor de camiones y maquinaria, pedidas por Stephanie («UX y el recorrido
completo, desde que se pone el dato hasta que sale»).** Sobre `urbanismo.html?prueba=1`: la memoria de placas es una sola para las
tres partidas; la visita anterior con camiones en Desmalezamiento hereda la cantidad (sin maquinaria) y ofrece «Traer los 2 camiones»
sin tocar lo escrito a mano; un ítem con solo maquinaria o solo camiones cuenta como contenido (antes el informe se daba por vacío y
no se guardaba: corregido en la misma v163, cambios 14f/14g/14h); un borrador de antes de la v163 abre igual; cambiar la maquinaria
de un informe enviado lo marca para reenviar; quitar el único camión en registro deja la cantidad y la casilla editable; los viajes
no pisan la cantidad escrita; la maqueta con dos camiones y maquinaria en las tres partidas a 375 px; la vista previa imprime los
camiones bajo Desmalezamiento; y la memoria de la manzana para la visita siguiente lleva placa y m³ sin viajes ni maquinaria. 10/10.

**Hallazgo de la ronda 9, ajeno a la v163: la vista previa de servicios, SHA y urbanismo estaba rota desde la v146 (7-oct).** La
plantilla `vista-previa.js` se genera de `PDF.gs`, y desde el relevo r47/r50 el PDF imprime la fila «Versión» con
`_versionDelInforme`, que vive en `Oficina.gs`: al abrir la vista previa salía «No se pudo armar la vista previa de este informe»
(ReferenceError). `generar-vista-previa.py` (repositorio Garmel) ahora toma esa función de `Oficina.gs` y la huella la incluye;
`t86` ronda 9 y `t59` (pasos sin foto) la cubren. En el Chrome sin ventana de hoy IndexedDB no resuelve, así que los pasos con foto de
`t59` (9) y `t61` quedan para un navegador a la vista; no cambiaron con esto.

**Regresión de la v163 (14-oct-2026).** Sin ventana a 500 px, 44 tandas de los cinco formularios: 37 en verde y 7 que no
cierran ahí por el límite de IndexedDB de hoy (`t32`, `t36`, `t37`, `t38` envían; `t62` paso 6, `t61` y `t59` paso 9 leen fotos).
Esas siete se corrieron en el panel del navegador, con la pestaña oculta (los temporizadores van frenados, por eso se lanzan sin
esperar y se leen después): `t32` 5/5, `t37` 3/3, `t36` 5/5, `t62` 9/9, `t38` 2/2, `t61` servicios 11/11, `t59` 14/14 y `t61` SHA
11/11. Todo en verde: nada de lo anterior cambió con la v163.

**`t87` (14-oct-2026, v165): las filas agregadas en campo no pasan al informe siguiente ni se duplican (cambio 182).** Seis
comprobaciones sobre `inspeccion.html?prueba=1`: dos filas siguen siendo dos tras reabrir el borrador tres veces; «Nuevo» y «Siguiente
apartamento» arrancan sin filas agregadas en pantalla y en los datos (antes quedaban en memoria y viajaban como «(sin descripción)»);
un borrador contaminado como el de la T-09 (11 filas: 6 fantasmas y 2 duplicadas) abre con sus 3 filas reales y se guarda así; una fila
recién agregada y vacía se ve pero no viaja; con descripción, viaja. Sin ventana: `t87` 6/6 y la regresión de obra (`t21`–`t24`, `t26`,
`t39`, `t42`, `t43`, `t47`, `t49`, `t50`, `t52`, `t56`, `t64`, `t66`–`t69`, `t71`, `t72`, `t76`, `t82`) en verde.

**`t88` (14-oct-2026, v166): las hojas de minuta de campo viajan desde obra (cambio 183).** Tres comprobaciones en
`inspeccion.html?prueba=1`, en el navegador a la vista (la foto pasa por canvas): con una hoja cargada el sobre lleva «minutas-1» además
de la foto del hito; el envío al relevo falso la lleva con ese nombre; sin hojas no agrega nada. 3/3.

**`t90` y `t91` (14-oct-2026, v168): el envío espera al relevo y, si se corta, pregunta antes de darlo por pendiente (cambio 184).**
El relevo falso aprende dos mandos: `colgar: N` (archiva el envío y tarda N s en contestar, como el relevo real con muchas fotos) y
`perder: true` (lee el cuerpo, no archiva y cierra sin contestar), y contesta `accion: 'existe'` como el r62. El plazo de 5 min se
acorta en la tanda (`PLAZO_ENVIO_MS = 3000`, `_REINTENTO_EXISTE_MS = 800`). `t90`, seis comprobaciones en `inspeccion.html?prueba=1`:
relevo lento (7 s): se ve el contador en el botón, nunca dice «La señal no alcanzó», dice que ya estaba archivado, queda enviado y hay
un solo envío; Enviar otra vez avisa que ya se envió; cuerpo perdido: «todavía no aparece archivado», sigue pendiente y recuerda el
corte; con el relevo de vuelta pregunta una vez y lo manda una vez; si el envío cortado sí llegó, el siguiente Enviar lo reconoce y no
lo reenvía; «Enviar todos» con dos pendientes y el relevo lento: cartel con segundos, dos enviados, dos envíos. `t91`, cuatro
comprobaciones equivalentes en `servicios.html`, `sha.html` y `urbanismo.html` (en el motor el reconocimiento también casa por
`guardado`). En el navegador a la vista: `t90` 6/6, `t91` 4/4 en los tres, `t33` 5/5 (su comprobación 9 ahora usa `perder`) y `t24`
5/5. **Una trampa:** la primera corrida de `t91` justo después de cargar servicios o SHA tropezó una vez cada una (un envío falló
con «Failed to fetch» antes del plazo, sin rastro en el relevo falso); la segunda corrida pasó limpia las dos veces. Si pasa, repetir.

**`t92` (14-oct-2026, v169): al abrir un borrador se ofrece quitar de una vez las filas agregadas sin medición (cambio 185).**
Lo que la v165 no limpiaba: en los borradores viejos del teléfono quedan filas agregadas con descripción distinta y sin medición (once
marcos de puerta en `EZ-T09-P01AB1-261013-KC`) y la inspectora las reenvía cada vez que abre uno; y la ✕ no servía, porque quitaba la fila
de la pantalla pero no de la memoria, y al guardar viajaba igual con la descripción recordada. Seis comprobaciones en
`inspeccion.html?prueba=1` sobre `hito_puertas`: un borrador con 11 filas sin medición y 2 con medición, «Sí» → quedan 2 en pantalla, en
los datos y en el borrador guardado (se guarda en el acto); el mismo con «No» → quedan 13 y al guardar siguen 13; con 2 sin medición no
se pregunta; la ✕ quita la fila de la pantalla, de los datos y del borrador; el texto del confirm es el acordado y cuenta 11; al reabrir,
la quitada no vuelve y las dos con medición siguen intactas. Sin ventana: `t92` 6/6, `t87` 6/6 y la regresión de obra en verde.

**`t100` (19-oct-2026, v175, cambio 187): «Mandar la lista a la oficina» desde «Informes».** Diego Orta: a Leidy Villamizar le
salían 60 informes en el teléfono (52 sin enviar) con seis apartamentos cargados, y «Enviar» le pedía completar datos. Antes de tocar
nada se intentó reproducir en el banco a 375 px —salir de la app y volver (`visibilitychange`), con y sin cambios, en informe de
apartamento y de torre, con «Guardar y otra torre» y con recarga de la página— y en ningún caso aparecieron copias. Para ver qué hay
en su teléfono sin treinta capturas, el botón arma la lista en texto (número, lugar, hora, enviado o no, qué le falta para enviarse,
si tiene medición y fotos, y «IGUAL AL n» cuando el número y la huella de contenido coinciden) y la abre en el menú de compartir.
Siete comprobaciones con cinco informes de ejemplo (dos idénticos, uno sin estatus, uno en blanco sin número, uno enviado): botón de
44 px, resumen, la copia marcada, lo que falta, el blanco, el menú de compartir con el texto, y nada cambia en el teléfono. 7/7; `t92`
y `t87` siguen 6/6. Solo en obra: es donde está el problema; si sirve, pasa a los otros tres.

**Cambio 188 (20-oct-2026, v176): la copia «XX-T---…» al volver a la app.** Mariana Rojas mandó el 19-oct desde la T-52 un
`XX-T---P--A---261019---` con cero segundos de uso. Lo que la `t100` no probó era **volver a una pestaña descargada**: Chrome
repone solo lo escrito en las casillas (cantidades, textos, torre, piso, inspectora), no los botones ni el número, y la
recuperación del cambio 153 guardaba eso como borrador nuevo antes de abrir el de verdad. Se reproduce **a mano**, no en una
tanda, porque la navegación corta el guion: con el JSON real cargado como borrador sin enviar y `garmel_actual` apuntándolo,
`location.href = '/t52.json'` y luego `history.back()` (la entrada de navegación dice `back_forward`). En la v175 aparece un
segundo borrador `XX-…` que difiere del original en 5 evaluaciones, 16 proyectadas, 16 ejecutadas y 3 Sí/No, las mismas cifras de
la copia real. En la v176 los 391 controles nacen con `autocomplete="off"`, queda un solo borrador con todo (5 evaluaciones, 40
proyectadas), y con un informe ya enviado la pantalla vuelve vacía y «Enviar todos» no manda nada. Servicios no hacía copias
(su recuperación no guarda la pantalla), pero lleva el mismo freno en el motor, y con él SHA y urbanismo.
El recorrido completo a mano (menú → obra → cabecera → medida, conteo y estado → foto → salir y volver → «Enviar») encontró
además que, tras recuperar, la cabecera seguía diciendo «se arma al completar la cabecera» y «Torre: T--» con el número ya armado
(el ocultado de la v175 se quedaba con el cálculo del arranque): `_pintarNumero188` lo repinta sin recalcularlo. Regresión sobre
la v176: sin ventana `t21`–`t24`, `t26`, `t87`, `t88`, `t92`, `t100`, `t19`, `t46`, `t85`, `t86`, `t89`, `t79`, `t83`, `t84`,
`t95`–`t99` en verde; a la vista `t33` 5/5, `t90` 6/6, `t93` 5/5, `t59` 15/15, y `t91` 4/4 y `t94` 3/3 en servicios, SHA y
urbanismo (la `t94` de servicios corrida justo detrás de la `t91` dio 2/3 y sola 3/3: la trampa de arriba).

**`t101` (20-oct-2026, v177, cambio 189): «Quitar copias de informes ya enviados».** Stephanie: que envíen lo que tienen y que
puedan quitar las copias, «pero que les dé seguridad que ya se enviaron las que no son copias». Una copia es un informe sin número del
mismo lugar que otro con número guardado antes; se quita solo si ese original ya se envió y la copia no tiene nada que él no tenga, y el
aviso lista cada original con ✅. «Enviar todos» deja fuera las copias («es copia de …»). Trece comprobaciones armadas sobre la forma de
las dos copias reales (T-52: menos que el original, se quita; T-46: una «ejecutada 0» de más, no se quita y se nombra para revisar),
con el original sin enviar, una foto de más, otro apartamento, «Cancelar», tres copias de un original, las fotos que se borran, la copia
abierta en pantalla, y de punta a punta contra el relevo falso «Enviar todos» → «Quitar copias». A la vista 13/13; `t33` 5/5, `t90` 6/6,
`t93` 5/5, y sin ventana la regresión de obra en verde (la `t21` corrida a la par de una tanda a la vista dio 5/6 y sola 6/6: comparten
el contador de envíos del relevo falso, así que no se corren dos baterías a la vez).

**`t99` (16-oct-2026, v174, relevo r68): urbanismo y SHA también por «todo el urbanismo».** Planificación pidió el día del corte
el compilado de urbanismo de todo el sector, y Stephanie sumó SHA (sus láminas van por contratista) y a Miguel Ávila en «quién valida».
Ocho comprobaciones en `compilado.html?prueba=1` a 375 × 812: la opción sale primera en urbanismo («todas las manzanas y la zona») y en
SHA («todas las torres y la zona»), y no en obra; tabla por manzana con la manzana sin cantidades avisada; se envía con Diego Orta a
General › Urbanismo; nada se sale de la página; vuelve al recargar; una manzana sola sigue igual; SHA trae la contratista de cada torre y
avisa la torre sin frentes; se envía a General › SHA. 8/8. Toda la batería del compilado otra vez, desde una página limpia: `t78` 20/20,
`t79` 7/7, `t83` 11/11, `t84` 10/10, `t95` 6/6, `t96` 9/9, `t97` 6/6, `t98` 3/3 (ajustadas `t83`, `t84`, `t95` y `t96`, que suponían que
urbanismo y SHA no tenían esa opción). Contra el relevo real, desde el editor: urbanismo EZ 4 informes (M-1, M-6) en 48 s, SB 3 (toda la
zona, M-J, TORRE J 08), SR 1 (M-6 SR); SHA EZ 7 informes en 6 lugares con su contratista, SR 5 (T-04 y T-43); el PDF de urbanismo con la
columna Manzana. **Ojo al correr las tandas seguidas:** cada una deja la semana guardada y la página la repinta al abrir; limpiar
`localStorage` y `sessionStorage` antes de cada una.

**`t98` (16-oct-2026, v173): Diego Orta, de Planificación, valida compilados.** Stephanie lo pidió el día del corte para que Diego
envíe con su nombre los compilados de urbanismo, que todavía no tienen coordinación propia. Va al final de `COORDINADORES`
(`comun/maestros.py`) para no mover a los demás. Tres comprobaciones en `compilado.html?prueba=1` a 375 × 812: la lista trae a los
cuatro de siempre en su lugar y a Diego al final («Diego Orta · Planificación»); un compilado de urbanismo de la M-6 de Ezequiel
Zamora se genera y se envía con su nombre; al recargar la página lo recuerda. 3/3, y `t97` y `t95` siguen 6/6.

**`t97` (15-oct-2026, v172): el compilado ya archivado se carga en los cuadros** (relevo r65), para que la coordinación corrija sobre
el borrador que dejó Planificación. Seis comprobaciones en `compilado.html?prueba=1` contra el relevo falso, que ahora guarda los compilados
y los devuelve como `archivado`: sin nada archivado ni escrito, cuadros vacíos y sin aviso; con uno archivado, sus textos en los cuadros y
el aviso con quién lo dejó; al enviar va el nombre de quien valida con el texto corregido y el aviso se va; lo escrito en ese equipo sin
enviar manda sobre lo archivado y el aviso lo dice; obra (una torre) también lo carga; cambiar de torre no arrastra el aviso. 6/6.

**`t96` (15-oct-2026, v171): diez QC del compilado de servicios por urbanismo**, pedidas por Stephanie antes de avisar a Planificación.
Nueve en `compilado.html?prueba=1` a 320 × 568 contra el relevo falso (se corre dos veces: la primera prepara y recarga): borrador por
semana sin mezclarse con el de una torre; ida y vuelta entre todo el urbanismo y una torre sin restos; la opción no aparece en SHA ni obra;
relevo caído al generar y al enviar; semana sin informes; «Enviar de nuevo» actualiza el mismo número; nada se sale ni baja de 44 px y la
columna Torre queda fija al deslizar; al recargar vuelve todo. 9/9. La décima, contra el relevo real desde el editor: un compilado PRUEBA
de todo el urbanismo de Simón Bolívar entra a las cuatro láminas de servicios del borrador. **Encontró** que en Hidroven no entraba (la
validación iba al final del sector y la celda ya estaba llena); se movió al principio del sector (relevo, `BorradorSemana.gs`) y pasó 4/4.
Corrida completa con los datos reales de la semana, en la página publicada: los informes por sector coinciden con Drive (1, 8 y 12),
todas las fotos cargan (1, 4 y 6, ninguna rota) y coinciden con las que hay en las carpetas, y las observaciones de las 12 notas de Simón
Rodríguez son idénticas al texto de cada informe. Estrés: 60 días de Simón Rodríguez, 19 informes, 49 s, 34 KB, se guarda y repinta.

**`t95` (15-oct-2026, v171): el compilado de servicios por urbanismo.** Seis comprobaciones en `compilado.html?prueba=1`: «Todo el
urbanismo» es la primera opción de la lista solo con servicios (obra, SHA y urbanismo no la ofrecen); el resultado dice «Todo el urbanismo»
y la tabla trae columna Torre con una fila por lugar y su informe; enviar lo archiva como `SRV-…-URBANISMO-SEM-…` y el aviso dice «General ›
Servicios del sector»; nada por debajo de 44 px; una torre sola sigue como antes. El relevo falso contesta `porTorre` como el r64. Además,
a mano: el aviso de espera nombra el sector y queda a la vista, nada se sale a 375 ni a 320 px, y al recargar vuelve la semana de todo el
urbanismo con lo escrito («Se muestra la semana de todo el urbanismo generada el dd-mm-aaaa»). `t83` 11/11 (su comprobación 2 acepta el
rótulo nuevo «Torre o todo el urbanismo»). Corre en una página limpia: si la página abre recordando otro tipo, `t83` falla su paso 1.

**`t93` y `t94` (15-oct-2026, v170): las fotos HEIC se convierten en el teléfono (cambio 186).** `prueba.heic` es sintética
(3000×4000, hecha con `sips -s format heic`, no una foto de obra: el repositorio es público) y `basura.jpg` son 4 KB al azar.
`t93`, cinco comprobaciones en `inspeccion.html?prueba=1`: una HEIC con su tipo entra como JPEG de 1280 px con el cartel de conversión
mientras tanto y sin él al final; una HEIC disfrazada de «.jpg» se reconoce por sus bytes; un archivo que no es imagen avisa y NO entra
(antes entraba tal cual); una JPEG normal entra sin cartel; lo que viaja al relevo son JPEG de menos de 400 KB. `t94`, tres en
`servicios.html`, `sha.html` y `urbanismo.html`: dos HEIC de golpe entran como JPEG de 1280 px de una en una («en cola»), un archivo
que no es imagen avisa y no entra (antes desaparecía sin aviso), y el sobre lleva JPEG chicos. En el navegador a la vista: `t93` 5/5,
`t94` 3/3 en los tres, `t24` en verde. `preparar.py` copia ahora `heic2any.min.js` al banco.

**`t89` (14-oct-2026, v167): el residente de urbanismo se propone solo.** Seis comprobaciones en `urbanismo.html?prueba=1`: en
una manzana sin residente recordado, empresa y residente de su contratista; al quitar la manzana sigue el del sector; lo escrito a mano
se guarda y manda al reabrir; cambia con el sector (Procodima, Racar); una manzana nueva nace con el suyo. 6/6; `t19`, `t46`, `t85`
y `t86` en verde (`t37` envía y no cierra sin ventana).

**v178 (20-oct-2026): seis pedidos de Diego Orta, con el relevo r70.** 1 · urbanismo (y servicios y SHA) de «Toda la zona» que también
afecta a otras zonas es la visita anterior de esas zonas, y la memoria de «Toda la zona» va por zona (`_claveMem`; la vieja `ZONA` se
migra al leerla). 2 · SHA por manzana: cuarto botón «Manzana», las manzanas del padrón de urbanismo en `TORRES_DATA` con `m: 1`,
«＋ Otra manzana o lote», «También afecta a» con manzanas y «Sig. torre» que sigue en «Manzana». 3 · el buscador de SHA pide `abiertos` y
pinta «de antes» con cuántos siguen abiertos. 4 · la semana de SHA (relevo y `compilado/pagina.html`) junta toda la semana y lo abierto
de antes. 5 · el panel «Buscar los informes» va después del lugar en los cuatro (cambio 190 en obra). 6 · residentes con «▾» y lista
propia (`comun/residentes.js`, cambio 191 en obra); en «Varias torres» el que se toca se suma. Tandas nuevas: `t102` (SHA: manzana,
buscador, memoria por zona, 15), `t103` (urbanismo, servicios y obra: zona compartida y panel), `t104` (residentes en los cuatro),
`t105` a `t107` (QC 1 a 6 pedidas por Francisco: modos de SHA, zona de punta a punta y memoria vieja, residentes en varias torres y
en obra). Las 10 rondas de QC encontraron y se arreglaron dentro de la v178: el aviso de visita anterior no se recalculaba al cambiar de
zona; «Sig. torre» volvía a «Una torre»; «Toda la zona» aparecía en la lista de manzanas; la memoria vieja `ZONA` se habría perdido;
en «Varias torres» elegir un residente borraba a los demás; la flecha del residente se corría al abrir la lista; los campos con lista
del navegador (placas) quedaban con `autocomplete="off"`. Errores de prueba, no del formulario: el informe «de antes» tiene 2 abiertos
y no 3; en `t106` el relevo falso no distingue zonas; `t91` de urbanismo corrida después de `t106` en la misma página da 0/4 y sola
4/4. Regresión final: sin ventana 32 tandas en verde; a la vista `t33`, `t90`, `t93`, `t101` (obra), `t91`, `t94`, `t102`, `t105`
(SHA), `t91`, `t94` (servicios), `t106`, `t59`, `t91` (urbanismo), `t66` y `t74` en los cuatro, todas en verde; a 320 px sin desborde.


**v179 (20-oct-2026): 20 rondas más de QC, pedidas por Stephanie.** Tandas `t108` (obra: un día real de tres apartamentos con
foto y «Enviar todos»; el teléfono de Leidy simulado con 60 informes y «Quitar copias»; la lista para la oficina), `t109` (servicios y
SHA: dos torres con «Sig. torre» y una de varias, con foto y minuta; hallazgo, incidencia y rechazo; dos manzanas seguidas; «Copiar de
otra manzana»), `t110` (urbanismo: varias manzanas con camión, maquinaria y foto; la lista de placas; residentes con Escape),
`t111` (la página del compilado dibujando la semana de SHA del r70), y a mano: salir y volver con foto en obra, el menú con
pendientes en cada formulario, los anchos 320, 412, 768 y horizontal 812×375 en los cuatro (sin desborde, nada nuevo por debajo de
44 px, ningún botón cortado). Contra el relevo real, desde `Correr.gs`: un SHA de manzana PRUEBA- por `doPost` (archivado en
`Urbanismo › M-1 L4 › SHA`, PDF, Smartsheet `EZ-M-1 L4`), la visita anterior compartida de toda la zona en SB y SR, el buscador de SHA
y la semana de SHA de todo EZ (12 lugares, 4 sin informe en la semana, 10 hallazgos de antes; tarda 69 s, la página espera 240).
Arreglado en la v179: en «Manzana» los botones decían «Copiar de otra torre» y «Buscar los informes de esta torre» (`_OC_LUGAR`
ahora depende del modo); la lista de residentes no se cerraba con Escape; el menú decía que SHA es solo «Por torre». Errores de las
pruebas, no del formulario: `t108` reemplazaba la lista con un informe en pantalla (el «Enviar todos» lo guardaba, como debe); en
`t109` los campos del hallazgo iban con otro nombre y el botón de copiar aparece con demora; `t8` (21-sep) elegía M-101 sin su
sector desde que las manzanas se filtran por sector, y fallaba igual con la v177; `t8` necesita la clave puesta; `t108` corrida
detrás de `t101` en la misma página da 3/4 y sola 4/4. Regresión: 33 tandas sin ventana y a la vista `t33`, `t90`, `t93`, `t101`,
`t108`, `t66` (obra), `t102`, `t105`, `t109`, `t91`, `t94`, `t74` (SHA), `t109`, `t91`, `t94`, `t74` (servicios), `t106`, `t110`, `t59`,
`t74`, `t8` (urbanismo), todas en verde.


**v180 (20-oct-2026): lo que no debe salir en «Enviar todos» (cambio 192, `comun/antes_de_enviar.js`), el teléfono despierto
mientras envía (cambio 193, `comun/pantalla_encendida.js`) y dos pedidos de Diego Orta en el compilado.** El 20-oct una inspectora
vació el teléfono con «Enviar todos» y salieron borradores viejos de la T-16: hechos el 13-oct con fecha 5-oct (una sola fecha mal
elegida y arrastrada con «Siguiente apto.»), con el apartamento a medias («A», «B», «B-1») y uno sin nada medido. Tres frenos, en el
mismo archivo para los cuatro formularios:
1 · **la fecha que no es hoy** se pregunta una sola vez, al elegirla en el selector («La fecha que eligió es el 05-oct, no hoy
(13-oct). ¿Es correcta?»); con «no» vuelve la que había. No se repite al pasar de apartamento o de torre, ni al abrir un borrador, ni al
guardar o enviar (criterio de Stephanie del 20-oct, que reemplazó al primero, «más de dos días, al guardar y al enviar»). Al pasar al
siguiente con una fecha que no es hoy, un aviso la muestra. 2 · **el apartamento a medias** (solo obra, donde la torre tiene lista:
Ezequiel Zamora y J-09 a J-12 de Simón Bolívar) no sale y se marca en «Informes»; «B-1» y «b1» pasan solos a «B1»; uno con la forma de
la lista pero fuera de ella («C1») pasa, como decidió el 181. En servicios el «Apto / área» admite áreas y en SHA y urbanismo esas filas
son hallazgos y manzanas: no aplica. 3 · **sin nada medido** (en obra ninguna ejecutada, evaluación, Sí/No ni %; en los otros tres
ninguna respuesta, cantidad, camión, maquinaria, fila con algo, incidencia ni obstáculo; la proyectada no cuenta) no sale en «Enviar
todos», queda marcado «Vacío, no se envía» y se borra con 🗑️ Borrar; enviado de a uno se pregunta antes.
**Pantalla encendida** (Diego Orta): Android congela la página con el teléfono en reposo y una PWA no sube en segundo plano. Desde la
primera llamada al relevo de un envío (uno o todos, en los cuatro) se pide `navigator.wakeLock.request('screen')`, se vuelve a pedir si
la página vuelve a verse y se suelta al terminar o fallar; arriba queda «Mantenga la app abierta y el teléfono desbloqueado hasta que
termine». Sin Wake Lock solo sale el aviso. **Compilado**: Eduardo Rivero entra en «Quién valida» como coordinador de urbanismo (al
final de `COORDINADORES`), y la página dice «Semana del 08 al 14-oct · generado el 13-oct por Diego Orta» en vez de «Semana» y
«Generado» sueltos, también en el aviso al enviar y en el de lo ya archivado: el número `…-SEM-261008` lleva el lunes de la semana (r55)
y se leía como la fecha de generación; no se cambia. El PDF que archiva el relevo dice lo mismo desde el r71 (preparado, sin desplegar).
Tandas nuevas, todas en el navegador a 375 × 812: `t112` (obra: el teléfono del 20-oct con 8 borradores de la T-16 y uno de hoy, marcas,
«Guardar» y «Enviar» de uno, formas de apartamento, informe de torre, lista para la oficina; 11/11), `t113` (servicios, SHA y urbanismo:
lo mismo sin apartamentos; 7/7 en los tres), `t114` (obra: el caso de la fecha, «estando» en el 13-oct con `_hoy192`: elegir el 5-oct,
decir que sí y pasar tres apartamentos sin otra pregunta; el «no»; hoy no pregunta; a las 23:30 cuenta la hora del teléfono; 9/9),
`t115` (lo mismo con «Sig. torre» en los otros tres; 6/6 en los tres), `t116` (el Wake Lock sustituido por uno que cuenta: aviso y
bloqueo durante «Enviar todos» y de uno, se pide otra vez al volver a verse, nada si se cancela, sin Wake Lock solo el aviso, y un envío
cortado a la mitad queda enviado y no se repite; 7/7 en los cuatro) y `t117` (compilado: Eduardo al final y la línea de la semana, en la
página, al enviar, en lo archivado y entre dos meses; 6/6). Las tandas que eligen una fecha vieja con `change` ven ahora una pregunta más,
que `Q.aceptar` contesta. Expectativas vencidas corregidas sin quitar comprobaciones: `t26`, `t27`, `t34` y `t50` usaban en la T-07
apartamentos «A», «B», «C», «ED1» y «4», que ya no salen: pasaron a A1, B1, B2, y el «4» = «04» se prueba en la T-04 de Simón
Rodríguez, que no tiene lista; `t98` esperaba seis coordinadores. Regresión: sin ventana 31 tandas de obra en verde y `t33`-9, `t90`,
`t93` y `t108` fallan igual con la v179 (temporizadores), así que van a la vista; urbanismo `t19`, `t46`, servicios `t40`, `t53`, `t63`,
`t73`, `t80`, `t103`, `t104`, SHA `t41`, `t57`, `t105`, `t107` y compilado `t78`, `t79`, `t83`, `t84`, `t95`, `t97`, `t98`, `t111` en
verde. A la vista: obra `t32`, `t33`, `t34`+`t34b`, `t90`, `t93`, `t101`, `t108`; servicios `t36`, `t61`, `t74` (con `?oficina=1`),
`t75`, `t91`, `t94`, `t109`; SHA `t12`, `t38`, `t54`, `t74`, `t91`, `t102`, `t109`; urbanismo `t37`, `t55`, `t59`, `t74`, `t85`, `t89`,
`t91`, `t106`, `t110`: todas en verde. SHA `t6` da 28/30 (la pestaña «Obstáculos» que no esperaba y una reapertura de incidencias) y la
v179 en la misma corrida 14/30: no es de esta versión.

**v181 (21-oct-2026, construida y sin publicar; va con el relevo r72): el compilado de obra por contratista con el % de avance
físico** (ADR-0049 del repositorio Garmel, pedido de Diego Orta). En `compilado/pagina.html`: obra se elige por **contratista** (la
lista dice sus torres: «ALNAVIC, C.A. · T-05, T-06, T-07, T-08»); la página pide la semana de cada torre al relevo a la vez y las pinta
una debajo de otra (sección 3 en adelante), cada una con su **% de avance físico según la app** (lo medido del presupuesto, pesos
provisionales, último informe), **«¿De dónde sale?»** con la cuenta partida por partida, el cuadro **«% de avance físico validado»**
(vacío = el de la app; otro número abre «¿Por qué es distinto del de la app?», obligatorio), una **nota de la torre** opcional, y sus
áreas comunes, apartamentos y notas. Una sola validación para la contratista. Borrador por contratista y semana; lo archivado vuelve a
los cuadros; al recargar vuelve todo. Servicios, urbanismo y SHA siguen como estaban. El menú describe el compilado nuevo. El relevo
falso contesta `avanceApp` (la T-02 sin presupuesto) y archiva como `_compGuardarContratista`. **`t78` reescrita** para obra por
contratista (24/24: la lista, las cuatro secciones, la torre sin presupuesto, la cuenta, el % igual y distinto, el motivo que falta, el
% fuera de rango, el borrador, el envío con lo de cada torre, lo archivado al volver a generar, «Otra contratista», servicios sin
cambios, 375 px sin desbordes ni controles chicos). Expectativas vencidas corregidas: `t79` (obra con Río Limón; 7/7), `t97` (lo
archivado de Glajos con su % y su nota; otra contratista vacía; 6/6) y `t99` (en obra el rótulo es «Contratista»; 8/8). Regresión del
compilado a 375 × 812, cada tanda sola: `t83` 11/11, `t84` 10/10, `t95` 6/6, `t96` 9/9, `t98` 3/3, `t111` 4/4, `t117` 6/6; `t80`
en el menú 1/1. Corridas a la vez en la misma página se pisan (comparten el relevo falso): van de a una.
**Diez rondas más antes de publicar** (pedido de Stephanie, 21-oct), `t119` (rondas 1 a 5, 17/17) y `t120` (6 a 10, 16/16):
1 · semana sin informes en ninguna torre (el % de la app sale igual; se valida y se envía); 2 · BZS, siete torres, dos lentas y la T-17
con 60 apartamentos (dice «n de 7 listas», se leen a la vez —con 2 y 3 s tarda ~3 s—, siete secciones en orden, 15 pisos y 60 filas
que deslizan dentro de su caja); 3 · una torre que no se puede leer; 4 · los números raros del % («42,0», « 42 % », a menos de 0,05,
0, 100, negativo, «43,5»); 5 · textos de casi 2.000 caracteres, emojis, comillas y saltos (intactos); 6 · una contratista de una sola
torre («la T-07», sin desglose en el membrete); 7 · cambiar de contratista y de semana sin mezclar borradores; 8 · el relevo caído y
lento al enviar, y el doble toque; 9 · etiquetas e id únicos, aria del «¿De dónde sale?», el foco al motivo que falta; 10 · lo que sale
al imprimir. **Dos arreglos dentro de la v181**: (ronda 3) una torre que el relevo no puede leer ya no tumba el compilado: se ven las
demás, esa queda con «↻ Reintentar la T-07», el membrete dice «sin leer» y no deja enviar hasta leerla; lo escrito no se pierde al
reintentar. (Ronda 10) al imprimir los cuadros del % y de la nota no salían; cada torre lleva ahora un resumen para el papel («% de
avance físico validado: 70 % · Por qué es distinto: … · Nota de la T-08: …»). Mirado también a 320 × 568. El relevo falso suma
`fallarTorres`, `tardaTorre`, la T-17 con 60 apartamentos y la semana sin informes desde el 1-dic. Regresión después de los
arreglos: `t78` 24/24, `t79` 7/7, `t97` 6/6, `t99` 8/8, `t83` 11/11 (sola), `t111` 4/4, `t117` 6/6.

## El estatus de SHA desde el compilado (v182, 21-oct-2026, ADR-0050): `t121` y `t122`

Pedido de Diego Orta: la inspección de SHA actualiza el estatus de cada hallazgo en el compilado y la coordinación lo valida al
enviar; lo validado como «Corregido» ya no vuelve. Diez rondas en `compilado.html?prueba=1` a 375 × 812, con el relevo falso que
ahora contesta `sha-estatus-guardar`, anota cada frente con `propuesta` y `validado` y valida lo que llega en `estatus` al enviar
(la muestra de SHA suma un segundo frente, «Área de winches», que viene de antes). `t121` (13/13): 1 · en SHA «Quién» separa la
coordinación de la inspección de SHA (tres inspectores) y el inspector no ve validación ni «Enviar»; 2 · guardar sin cambios no
manda, lo que cambia se resalta y queda en el equipo, se guarda solo lo cambiado con quién, lugar y el estatus del informe; 3 · la
coordinación ve lo propuesto cargado, resaltado, con quién y cuándo; 4 · al enviar se valida, y al volver dice quién lo validó;
5 · volver a obra no arrastra el modo del inspector. `t122` (12/12): 6 · todo el urbanismo, cada cambio con su torre o «Toda la
zona», y lo guardado aparece en la torre sola; 7 · el relevo caído al guardar (lo dice, lo elegido sigue en el equipo y vuelve al
regenerar); 8 · aria-label por hallazgo, id únicos, 44 px, sin desborde; 9 · al imprimir sale el estatus como texto; 10 · el
inspector no envía el compilado ni abre otro tipo. **Un arreglo dentro de la v182**: la página no arrancaba (la lista de «Quién»
usaba una constante antes de que existiera). Regresión: `t78` 24/24, `t84` 10/10, `t99` 8/8, `t119` 17/17, `t120` 16/16.

## La fecha de un informe nuevo (v183, 21-oct-2026): `t123`

Diego Orta: «cuando cargan información de una inspección anterior la fecha que sale en el informe nuevo sigue siendo la anterior».
Era abrir en «Informes» uno guardado de otro día y tocar «Siguiente apto.» o «Sig. torre»: el nuevo heredaba esa fecha y solo un aviso
lo decía. Desde la v183 (`comun/antes_de_enviar.js`, los cuatro formularios) el nuevo arranca con la de hoy y lo dice; solo se arrastra
la fecha que el inspector eligió y confirmó en esta sesión (el caso de `t114`). `t123` 4/4; regresión `t114` 9/9.

## La misma base en los cuatro formularios (v184, 21-oct-2026)

Pedido de Diego Orta (el compilado de SHA lo hace la inspección de SHA, y en SHA el botón estaba escondido) y criterio de Stephanie:
«la base estructural de los formularios debería ser igual … que la experiencia de usuario sea buena para todos por igual». Servicios,
SHA y urbanismo pasan a la cabecera y la barra de obra: mismas clases, colores y sitio. Arriba, el título con «📋 Compilado» y «🏠»
(en el teléfono «Inicio» queda en el ícono); debajo, «➡️ Guardar y otro apto / otra torre / otra manzana», «📁 Informes (n)», «📤 Enviar
(n)» y «⋯ Más» (abajo en el teléfono, en una fila en la computadora); detrás de «Más», «🖨️ PDF», «💾 Guardar» y «🧹 Limpiar todo» (más
«📊 Proyectadas» en urbanismo), en cuadrícula de dos; «● en línea · vNNN» en la barra. En obra, «Compilado» sale de «Más» y sube al
lado de «Inicio». Desde servicios, SHA y urbanismo el compilado se abre ya en su tipo, con el sector, todo el urbanismo y quien firma
(`?de=` y `garmel_compilado_desde`). Arreglos de la misma base: «Entendido · ocultar» (42 px) y «Eliminar» foto del motor (32 px) a
44 px. Regresión a 375 × 812: obra `t10` 3/3, `t72` 3/3, `t80` 3/3, `t123` 4/4; servicios `t10` 4/4, `t59` 15/15, `t80` 1/1; SHA
`t10` 4/4, `t12` 4/4, `t59` 15/15; urbanismo `t10` 4/4, `t11` 27/27, `t59` 15/15; `t80` y `t59` puestas al día con el menú nuevo.
`t3` da 25/29, igual que con la v183 publicada (expectativas viejas de la tanda, no del menú). Mirado también en la computadora.

## Estrés de fin de día (21-oct-2026, sobre la v184): `t124` a `t127`

Pedido de Stephanie: «haz 10 QC para confirmar que no se haya roto nada … estresa la app lo más posible». 1 obra, 25 apartamentos
seguidos con «Guardar y otro apto», contadores de la barra, doble toque y relevo lento · 2 obra, tres rechazados, relevo caído y
reintento sin duplicar · 3 SHA, 15 torres seguidas, contadores, doble toque y relevo lento · 4 «⋯ Más» 30 veces, cuadrícula, «Limpiar
todo» con «no», «PDF» lo cierra · 5 SHA, la fecha de un informe viejo abierto · 6 el compilado desde un formulario con lo raro (iframes) ·
7 el estatus de SHA con 80 cambios, guardado lento con doble toque, caído, reintento y validación · 8 los cuatro en 320, 375, 812
apaisado, 768 y 1280 (iframes desde el menú) · 9 la misma base: barra, cabecera, «Más», funciones, versión, sin errores · 10 las tandas
de hoy otra vez. **Encontró cuatro cosas, arregladas (v185):** «Limpiar todo» en obra dejaba la fecha vacía (los otros tres ponen la de
hoy) y el informe no salía en «Enviar todos»; en el compilado, un recuerdo roto de `garmel_compilado_desde` no se borraba; al llegar
desde urbanismo con otra semana en pantalla quedaba elegido quien validó esa semana y la manzana se perdía porque la lista se repintaba
al llegar del relevo (ahora se conserva lo elegido); en la computadora los botones de obra medían 35 px y los de los otros tres 44.
Resultado final: `t124` 8/8, `t125` 11/11, `t126` 13/13, `t127` 7/7; regresión obra 30/30 (t10, t72, t80, t114, t123, t124),
compilado 103/103 (t78, t99, t119, t120, t121, t122, t126), SHA 34/34, servicios 20/20, urbanismo 46/46.

## Completar lo vacío con otro apartamento o torre (v186, 22-oct-2026, sin publicar): `t128` y `t129`

Pedido de Diego Orta por Mariana Rojas: al reabrir un informe ya enviado con un solo dato, el botón de copiar no salía (solo
salía con el formulario en blanco y nunca en un informe abierto desde «Informes»). Ahora sale también si hay **un cuarto de las
filas (o de los ítems) o menos** con dato, se llama **«Completar lo vacío con…»** y **solo llena lo vacío**: lo ya anotado queda
igual y sin marca. En servicios, SHA y urbanismo las filas de la lista (hallazgos, apartamentos) solo se traen si la lista está
vacía. Lo demás no cambia: las filas copiadas quedan «≈ Copiado de» y no se envía sin confirmarlas.

- `t128` (obra, 375 px) **9/9**: reabierto y ya enviado con una fila → «Completar lo vacío con otro apartamento…»; la fila propia
  (9 y 9) queda igual y sin marca, las dos vacías se llenan marcadas; el dato lleva `copiadoDe` solo en las copiadas; no se envía
  sin confirmar; confirmadas, sale; con la mitad medida no se ofrece; nada se sale.
- `t129` (servicios, SHA y urbanismo, 375 px) **6/6 en los tres**: lo mismo con respuestas Sí/No (o cantidades en urbanismo).
- `t69` y `t75` cambian la comprobación 10 a la regla nueva (con una fila: «Completar lo vacío»; con la mitad: nada):
  **13/13** en obra y **11/11** en servicios, SHA y urbanismo. Regresión de la visita anterior: `t26` 5/5 y `t29` 5/5.

## «📄 Ver PDF» en el buscador de informes (v187, cambio 194, 27-oct-2026; relevo r74, Versión 61): `t130`

Pedido de Diego Orta: en el panel de oficina, «Abrir» traía el informe archivado a «Informes» y lo dejaba como borrador
aunque solo se quisiera mirar. Cada fila lleva ahora **«📄 Ver PDF»**, que pide al relevo (**r74**, `oficina-pdf`) el PDF de
la última revisión y lo abre en otra pestaña, y **«Abrir para corregir»**, que hace lo de antes. El código es
`comun/ver_pdf.js`, el mismo en los cuatro formularios; el relevo falso contesta `oficina-pdf` con un PDF mínimo.

- `t130` en los cuatro, a 375 px: **11/11 en obra, servicios, SHA y urbanismo**. Pide con número, torre y tipo; abre la pestaña
  dentro del toque (si no, el navegador la bloquea) y deja en el panel «abrir el PDF» y «descargarlo»; no toca «Informes» ni la
  pantalla; la segunda vez no vuelve a pedirlo; un número sin PDF lo dice y cierra la pestaña; «Abrir para corregir» sigue igual.
- Regresión del modo oficina: `t66` (obra) **10/10** y `t74` (servicios) **10/10**.
- **Las copias de borradores al volver de WhatsApp no se reprodujeron** (Leidy Villamizar y las dos Génesis, v186): volver con la
  pestaña descargada, con la fecha de hoy o de ayer, deja un solo borrador y lo recupera. Se pide la lista de esos teléfonos con
  «📤 Mandar la lista a la oficina» (cambio 187) antes de tocar el guardado.

## Lo de la reunión de obra del 26-oct (v188, sin publicar; relevo r75): `t131` a `t137` y 20 rondas de estrés (`e1` a `e5`)

Pedidos de Diego Orta, Génesis Márquez y Gabriel Barrios (ADR-0052 a 0055 en Garmel). Nuevas: `t131` urbanismo, partidas de Gabriel y
Telecomunicaciones/Gas fijas (9/9, dos vueltas) · `t132` buscador por apartamento y 14/30/60 días (7/7 en los cuatro) · `t133` títulos de
los inspectores (6/6 en los cuatro) · `t134` matriz del compilado con «de antes» (7/7) · `t135` urbanismo con «Hoy», «Anterior» y
acumulado (10/10) · `t136` lo que llegó al 100 % queda cerrado (9/9) · `t137` el apartamento por capítulos (10/10). Ajustadas a lo nuevo
sin quitar comprobaciones: `t19` (11 secciones fijas) 26/26 y `t67` (capítulos en vez del orden de la ADR-0046) 7/7. **`t4` falla 12 de
23 igual antes y después del cambio** (tanda del 21-sep que quedó vieja; comparado contra la v187 armada aparte).

**Las 20 rondas de estrés** (pedido de Stephanie: «20 QC de todo lo que se construyó, proceso entero»):
- `e1` QC1 a QC6, obra, **16/16**: Ver PDF con el relevo lento, caído y tocado dos veces (encontró que dos toques hacían dos pedidos:
  ahora esperan el mismo); filtro con 120 informes, acentos y un nombre con HTML (encontró 460 ms por filtrar: ahora guarda el texto de
  cada fila, < 400 ms); títulos con «OTRO»; capítulos con 20 cambios de ámbito y hito 3 «no inspeccionado» (encontró que sus filas en
  los capítulos seguían activas: ahora se atenúan y lo dicen); cerrado al 100 % desde el ARCHIVO con 10 cambios rápidos de
  apartamento; el proceso entero. Encontró además botones de 40 px en el panel de oficina: ahora 44.
- `e2` QC7 a QC11, urbanismo, **8/8** (con recarga en medio): coma decimal, letras, números grandes, cambio de manzana, camiones de
  registro con el día, tres visitas encadenadas (10 → 15 → 17,5), «Gas» a mano con fotos (no se absorbe), Planificación con proyectado.
- `e3` QC12 a QC14 en servicios, SHA y urbanismo, **8/8 en cada uno**: buscador con el relevo caído y lento, 60 días, tres toques a
  Ver PDF, copiar de ocho torres de a dos con el relevo tardando 6 s, títulos.
- `e4` QC15 y QC17, obra, **6/6**: cerrado + capítulos + copiar + imprimir juntos; **300 acciones al azar sin un error de JavaScript**.
- `e5` QC16, compilado, **5/5**: 60 apartamentos (30 de antes) en < 300 ms, nombres raros como texto, todo de antes, siete torres.
- QC18 y QC19, el estrés de fin de día con todo lo nuevo: `t124` obra 8/8, `t125` SHA 11/11, `t126` compilado 13/13, `t127` los cuatro
  formularios en cinco tamaños 7/7.
- QC20, repaso final de `t130` a `t137` y `t67` en sus páginas con el código final: todo en verde.

Regresión de lo que tocaba: `t26` 5/5, `t128` 9/9, `t69` 13/13, `t75` 11/11, `t66` 10/10, `t74` 10/10, `t78` 24/24.
**Falta la prueba contra el relevo real (r75) después de desplegarlo.**

## «🔁 Repetir en otros apartamentos» (cambio 198, 27-oct-2026, sin publicar): `t138` y `e6`

Génesis Márquez juntó en T-04 de Simón Rodríguez un piso entero en un informe («A10B10C10…»). El botón, bajo el
apartamento y solo en ámbito apartamento, guarda el de pantalla y una copia por cada apartamento marcado (con lista) o
escrito (sin lista), con su número, sus fotos en IndexedDB y `repetidoDe`. Quedan en «Informes» para enviar.

- `t138` (10/10): el botón y su lugar; la lista sin el de pantalla; tres copias con número, apartamento y lo medido; fotos
  aparte; no repite lo que ya existe; lo escrito sin lista; abrir una copia; «Enviar todos» manda cada una con su foto;
  en blanco o sin apartamento lo dice; 375 px y 44 px.
- `e6` (6/6): treinta copias con tres fotos en 161 ms; treinta y uno no; repetir uno abierto desde la oficina deja
  borradores limpios; lo escrito raro se limpia como el campo (la «/» también separa) y no cuela HTML; editar el original
  no toca las copias; dos toques a «Guardar» no duplican.
- Regresión: `t137` 10/10 (capítulos) y `t108` 4/4 («Guardar y otro apto» y «Enviar todos»).

## La planilla de avance por torre (cambio 199) y las fotos generales de los apartamentos (cambio 200), 29-oct-2026, sin publicar: `t139` y `t140`

ADR-0056 (Garmel). La planilla pone la torre en una tabla con el último % de cada apartamento en gris; cada apartamento que
cambia sale como un informe normal en «Informes». Lo anterior lo da el relevo r79 (`planilla`); el relevo falso (v190) lo
contesta con lo sembrado (`/control {sembrarAvance}`) y lo actualiza con cada envío de obra, como `actualizarAvanceTorre`.

- `t139` (30/30 a 375 px, a la vista): sin cabecera (torre, inspector, estatus) no abre; abre con lo del archivo en gris, 12 pisos
  × 4, y «·» donde no hay dato; los 4 apartamentos se ven sin deslizar; teclado (105 no pasa, «lo mismo» no baja a nadie, ↶ deshace
  la fila, la baja se marca); lo cerrado al 100 % pide 🔓; guardar arma dos informes con el número del día y todas las subpartidas
  (pct, estado sobre 100, Sí/No, fuera de ámbito, la nota, el estatus); «Enviar todos» los manda y al reabrir lo gris es lo nuevo;
  abrir uno en el formulario muestra el % de una fila de conteo y no lo pierde; oficina (lo raro se rechaza, Enter baja, pegar de
  Excel, hoja impresa vieja con ⚠️ y «La pasa» obligatoria); sin señal usa lo guardado y recupera lo sin guardar; un informe sin
  enviar del mismo apartamento y día no se pisa; ninguna hoja se corta; la guía tiene las 50.
- `t140` (7/7 a 375 px): la tarjeta solo en torre; dos fotos y el texto en el borrador (IndexedDB) y al reabrir; «Enviar todos» las
  manda como «aptosgen-N» con `obsAptosGen`; en apartamento no viajan.
- La impresión, comprobada en PDF con Chrome desde la app: 10 hojas en carta horizontal y la guía en 2 verticales. Dos estilos del
  formulario se metían: toda tabla con 640 px de mínimo (la planilla salía sin los apartamentos a 375 px) y, al imprimir, el ancho
  de cada columna por su posición (44 % la segunda). Los dos se anulan dentro de `#planilla`.
- Regresión (Chrome sin ventana, comparada con la v189 en el mismo banco): iguales en `t112`, `t114`, `t116`, `t123`, `t128`, `t136`,
  `t137`, `t21`, `t23`, `t26`, `t31`, `t33`, `t35`, `t39`, `t42`, `t43`, `t47`, `t49`, `t50`, `t52`, `t56`, `t67`, `t69`, `t71`, `t82`,
  `t87`, `t90`, `t92` (las que fallan sin ventana fallan igual en la v189). `t47` encontró el botón de la planilla metido entre los
  del ámbito: va después de «Estructura». `t62` sin ventana pierde las minutas al reabrir solo con este cambio; en el navegador
  real da 9/9 (el reloj virtual corta la carga de IndexedDB). `t138` 10/10 en el navegador.

**Las 20 rondas de estrés de la planilla** (29-oct-2026, pedido de Stephanie: «20 QC de lo nuevo … como si fuera una inspectora en
campo y en oficina; que no se repita ningún error de antes»). En `inspeccion.html?prueba=1`, a la vista, con la v190 armada:
- `e7` QC1 a QC5 **25/25**: el primer uso de punta a punta (8 apartamentos con «lo mismo», «Enviar ahora», nada suelto en
  «Informes», ningún aviso de «falta»); abrirla desde torre, estructura, un apartamento copiado y un informe viejo reabierto; un
  apartamento ya enviado hoy; dos toques en todo; el «atrás» de Android.
- `e8` QC6 a QC10 **24/24**: relevo lento, colgado (corta a los 12 s), caído y con la respuesta perdida; lo sin guardar al día
  siguiente y la baja por otro informe que llegó entretanto; el teléfono sin espacio; los dos equipos en la misma torre; Simón
  Rodríguez sin lista (120 apartamentos de una vez); SB J-09 con 8 por piso.
- `e9` QC11 a QC15 **36/36**: el teclado a fondo (105 cambios, 100 deshacer); la oficina con 2.400 casillas (206 ms) y lo raro de
  Excel; la hoja impresa y «La pasa»; bajas y descartar; el informe abierto y corregido en el formulario.
- `e10` QC16, QC17 y QC19 **17/17**: el recorrido hasta el relevo (fotos generales, la séptima, quitar una); imprimir 15, 40 y 8 por
  piso; 300 toques al azar sin un error.
- `e11` QC18 **5/5 en 320×568, 360×740, 375×812, 414×896, 812×375, 768×1024 y 1280×800**.
- `pdf/t79planilla.js` (QC16 del lado del relevo, con el código real en Chrome, justo después de `e10`) **13/13**: el PDF del
  apartamento con cada % de la planilla, el avance y el compilado leen lo mismo, las fotos generales después de los hitos y
  escapadas, la consulta `planilla`, y el avance bajo candado.
- La impresión de verdad (Chrome a PDF desde la app): hojas en carta horizontal (10 cómodas, 5 «toda la torre», 15 compactas en
  J-09) y la guía en 2 verticales, sin cortes.
- QC20, la regresión con el código final: `t139` 30/30, `t140` 7/7, `t124` 8/8, `t128` 9/9, `t136` 9/9, `t137` 10/10, `t138` 10/10,
  `t26` 5/5, `t69` 13/13, `t62` 9/9 (en el navegador), `t108` 4/4. `t47` 8/11: las tres esperan la fecha «261001» de cuando se
  escribió; desde la v183 un informe nuevo trae la de hoy (ESTR, iniciales, ámbito y vista salen bien).

**Encontraron once cosas, arregladas:** (1) el número salía con «ESTR» si la planilla se abría desde Estructura, y con el de un
informe reabierto si no se recalculaba: ahora se arma con las piezas de la cabecera, como `updateNroInforme`; (2) abierta desde
Torre, el texto de las fotos generales y la marca «copiado de» se colaban en cada apartamento; (3) un apartamento enviado hoy por la
misma inspectora se reemplazaba sin avisar (el relevo lo guarda como -r2 y pasa a ser el último, sin las fotos del de la mañana):
ahora lo dice y pide confirmarlo; (4) el «atrás» de Android salía de la página: ahora cierra la hoja de abajo y después la
planilla, y su propio «atrás» al cerrar se cuenta para que, si llega tarde, no cierre la que se volvió a abrir; (5) en las torres
sin lista no se podían agregar apartamentos desde el teléfono, y de a uno: ahora «＋ Apartamentos» está en las dos vistas, con
varios nombres y un rango de pisos (la planta baja es el piso 0); (6) con lo guardado y el relevo lento se esperaba hasta 12 s:
ahora abre al instante con lo guardado y se pone al día al llegar; (7) «La pasa» solo se pedía guardando desde la pestaña de la
oficina, y el origen del informe dependía de la pestaña abierta: ahora los dos dependen de dónde se escribió; (8) lo escrito en una
casilla de la oficina sin salir de ella no contaba al guardar; (9) «0,5» y «1.000» pegados de Excel entraban como 1 %: ahora se
rechazan; (10) un informe de la planilla corregido en el formulario perdía la marca de la planilla (origen, quién la pasó, la
hoja impresa); (11) «toda la torre en una hoja» se cortaba con 60 apartamentos: ahora llega hasta 48. Además: la barra de arriba
deja de estar fija con el teléfono apaisado (le quedaban 177 px a la tabla), «← Formulario» cabe junto al título, y el % de una
fila con cantidades redondea como el relevo. En el relevo (r79), el avance de la torre se escribe bajo candado.

**Lo que se miró de los errores de antes:** borradores duplicados al volver de WhatsApp (QC7, QC4), dos toques que duplican (QC4),
botones de menos de 44 px y tablas que se salen a 375 (QC10, QC18), «falta: estatus» al enviar (QC1), el ancho de columnas al
imprimir (QC17 y el PDF), números a medias (QC2), filas copiadas o heredadas que viajan (QC2), lo cerrado al 100 % (QC11), acentos,
comillas y HTML (QC11, QC16), relevo lento o caído (QC6), teléfono sin espacio (QC7), y lo de torre que se cuela en apartamento (QC2).

## 2-nov-2026 · Diez rondas sobre lo de hoy (v192 a v195 publicadas, y el encabezado fijo sin publicar)

Lo que se cambió en el día: «Pasarelas» en SHA (v192); 3.02 «Puntos de desagüe», 4.01 «Friso interno» y la T-43 con A01 a A10
(v193, relevo r80); la planilla sin pisos ni apartamentos fuera en ninguna torre (v194); PB y del 1 al 15, capítulos Sanitarias /
Eléctricas / Gas en secuencia y 5.04 «Marcos metálicos de puertas» (v195, relevo r81); y el encabezado fijo en 📱 Obra (sin publicar).

1. Regresión de la planilla (e7 a e16, t139) y del formulario (t124, t128, t136, t137, t138 a la vista, t108, t26, t69, t66, t10,
   t72, t80, t123): en verde. e8 24/25 sin ventana por QC6c (a la vista 25/25); t47 8/11 como siempre (fecha de cuando se escribió).
2. a 5. `e17` con el historial REAL de Drive (avance-torre.json copiado a `<banco>/reales/`): EZ-T08, EZ-T58, SR-T04 y SB-D-08,
   20/20. Ningún apartamento con historial se pierde ni se repite, PB a 15, el gris es el último % y los pisos sin informe traen su
   juego (A1–B2; A7–J7; A07–F07).
6. Capítulos y relevo: `e15` 12/12 (nada se pierde entre pestañas, cada % en su hito); `e10` + `t79planilla` 13/13; `t80relevo` 5/5.
7. Lo que llegó al relevo real: 43 PDF de la T-58 con r80 y 6 con r81 traen los nombres nuevos; el que llegó en el minuto del
   despliegue, los de antes. Apareció un borrador de agosto (SR-T07-P01A11-260831-CF) que salió con «Enviar todos».
8. Formulario, SHA y T-43: `e12` 10/10, `t137` 10/10, `t53`, `t57`, `t63` en verde; `t54` (Pasarelas) 9/9 a la vista en la mañana.
9. Hojas impresas con PB y capítulos: `e10` 17/17 (64 apartamentos, hojas completas), `e15` rótulos de capítulo en la hoja.
10. Pantallas: `e11`, `e16` y `e15` en 500×812, 812×375, 768×1024, 1280×800 y 500×667; `e16` y `t140` a la vista a 375×812.

## 2-nov-2026 (tarde) · Veinte rondas «como un ingeniero en obra» (sobre la v196): `e18`, `e19`, `e20`

Pedido de Stephanie: «prueba UX, estresa la herramienta y prueba cosas que no se hayan probado antes». Rondas nuevas, con el
historial REAL de Drive donde hace falta (`<banco>/reales/`, como `e17`), y el relevo falso con un mando nuevo: `cortar: N`
(archiva y corta la conexión sin contestar, como un corte de señal a mitad de la respuesta).

- `e18` (R1–R6, envío): corte a mitad de la respuesta en «Enviar todos» y en el envío de uno; relevo caído y vuelta; la marca de
  corte sobrevive a cerrar la app; doble pulsación; un borrador olvidado (guardado en agosto) no sale y la hoja de la oficina de
  hace diez días sí. 10/10. **Contra la v196 publicada reproduce lo real: R3b da 2 envíos (el -r2) y R6 manda el de agosto.**
- `e19` (R7–R12, un día de obra): 16 niveles × 4 con «Lo mismo…» (64 informes, P00 a P15), el de PB abierto en el formulario,
  corregir uno en el formulario y verlo en la planilla, mandar 64 de una vez, otra pasada el mismo día («ya salió hoy») y la T-58
  real de Christian. 10/10.
- `e20` (R13–R20, uso): atrás de Android con la hoja abierta y la caja bajada, deshacer entre capítulos, nota con emoji / HTML /
  300 caracteres, la T-04 real (10 por piso) deslizada a los lados, pegar de Excel con un capítulo cerrado, la hoja impresa con PB
  y capítulos, dos torres la misma mañana, y 44 px a 320 px. 12/12 a 500 sin ventana, y a la vista a 375×812 y 320×568.

**Lo que encontraron, arreglado:** (1) **envíos dobles**: «Enviar todos» y el envío de uno solo preguntaban al relevo si ya había
llegado cuando se agotaba el tiempo, no cuando la señal se cortaba a mitad de la respuesta («Failed to fetch»): el siguiente envío lo
mandaba otra vez (el -r2 de la T-58 y de la T-13); ahora cualquier corte con señal pregunta, y la marca de corte se guarda en el
teléfono (los cuatro formularios, `comun/envio_paciente.js`); (2) **borrador olvidado**: el de agosto de la SR-T07 salió con
«Enviar todos»; ahora uno guardado hace más de 7 días y nunca enviado no sale en la tanda y lleva la marca 🕰️ (los cuatro,
`comun/antes_de_enviar.js`); cuenta cuándo se guardó (`guardado` o `draft_<ms>`), no la fecha de inspección ni el `timestamp`,
que sale en el idioma del teléfono; (3) en modo prueba lo guardado en el teléfono no entraba a la planilla («PRUEBA-» delante):
el banco no lo probaba; (4) con eso a la vista, un nombre suelto («C2» agregado en un piso) se repetía en los 16 niveles: un nombre
fijo se repite solo si se vio en dos pisos, y un patrón letra + piso solo si casi siempre lleva su piso; (5) deslizando a los lados
en torres de 10 por piso, la esquina «Piso» quedaba tapada y el rótulo «Accesorios» desaparecía; (6) en un teléfono de 568 de alto
la caja de la tabla quedaba debajo del encabezado fijo: ahora mide lo que se ve entre él y la barra.

Regresión con el código final: `e7` a `e20`, `t139`, `t124`, `t128`, `t136`, `t137`, `t69`, `t26`, SHA `t53` `t57` `t63` `t127` en
verde; `e8` 24/25 sin ventana (QC6c) y 25/25 a la vista; a la vista `t90` 6/6, `t91` 4/4 en servicios, SHA y urbanismo, `t108`
4/4, `t33` 5/5. Veintiséis tandas viejas que usan «Enviar todos» dan lo mismo que la v196 (`t112` vive el 20-oct, el día que
reproduce: sus borradores se guardaron el 13).

## 2-nov-2026 · La T-04 y la T-43 con letra + piso (A07 a J07 en el 7)

Matriz de la inspección de la T-04 (por Planificación; la acordó con la de la T-43): una letra por apartamento, A a J (A «Lateral 1»,
J «Lateral 2»), y el piso con dos cifras. Reemplaza la lista A01–A10 fija que tenía la T-43 desde la v193 (no tenía informes de
apartamento). `e12` 12/12 (también a la vista a 375): el desplegable cambia con el piso, en PB no hay lista, G03 pasa a G07 al cambiar
de piso; `e17` con el historial real de la T-04: de 100, 28 ya traían el nombre nuevo y 66 empalman solos («C7» → C07, en la planilla
y en «Enviar todos»); quedan 6 sueltos en su piso (P01: «1B», «1B tipo 2 centro», «1 lateral», «1 lateral A1»; P02: «C3», «F3»).
Las tandas que usaban la T-04 como torre sin lista (`e8`, `e14`, `t112`) pasan a la T-38 o la T-39.
- `e21` (diez rondas sobre lo anterior, «eso no rompe nada, no?»): formulario T-04 de punta a punta con «Guardar y otro apto»,
  «Repetir» con la lista del piso, un borrador viejo «C7» abierto (queda C07), «Enviar todos» con un «C7» (sale con apto C07) y un
  «C3» en el piso 2 (no sale; el aviso dice A02…J02), la planilla con el historial real, la PB sin lista, la T-43 entera (150, hojas,
  44 px), y EZ, SB J-09 y SR T-38 como antes. 10/10 sin ventana y a la vista a 375. **Encontró una:** un «C7» corregido a C07 por
  «Enviar todos» llega con apto C07 y el número viejo (clave P07AC7); la planilla lo habría mostrado dos veces: el empalme ahora
  decide por la clave. `e17` comprueba además que en la T-04 no quede ninguna clave con el nombre viejo.

## 2-nov-2026 (noche) · Treinta rondas «todas las rutas, cómodo para el usuario»: `e22`, `e23`, `e24`

Pedido de Stephanie: «piensa en todas las cosas que podría hacer una persona, distintas rutas … lo que ya han hecho, de lo que se
han quejado, lo que hemos arreglado». Con el historial real de la T-04 y la T-08.

- `e22` (O1–O10, la oficina y el papel): imprimir la T-04 con letra + piso en los tres tamaños; pasar a mano una hoja de hace tres
  días (sin «quién la pasa» no guarda; salen con la fecha de la visita, origen «oficina» y la hoja; «Enviar todos» los manda: se
  guardaron hoy); fechas de hoja imposibles; el ⚠️ si el archivo es más nuevo que la hoja; pegar una hoja de Excel con «—», vacíos
  y Sí / No; «Pisos de la torre» en la T-43; 4.000+ casillas en menos de 2 s; «Toda la torre» se apaga si no cabe; la guía; la vista
  previa y «Imprimir» una vez. 12/12 sin ventana y a la vista.
- `e23` (P1–P10, rutas raras en obra): sin estatus no abre; cambios de ayer sin guardar; cambiar de torre a mitad; bajar un %;
  Sí / No con «Lo mismo» sin tocar el cerrado; cien cambios y deshacer; abrirla desde «Torre completa»; el atrás sin perder nada; el
  camino de Liz en la T-08 real y reabrir. 12/12 sin ventana y a la vista.
- `e24` (I1–I10, «Informes» y los cuatro): 64 tarjetas, «Quitar copias» no se come los de la planilla, «Enviar todos» con un
  olvidado y un incompleto, la lista después; en servicios, SHA y urbanismo un corte a mitad de la respuesta (una vez, sin -r2),
  «Pasarelas» en SHA y el olvidado con 🕰️; ningún error en la consola en los cuatro. 5/5 en obra; 3/3 a la vista en los otros tres.

**Lo que encontraron, arreglado:** (1) **cambios sin guardar de otro día**: el borrador de la planilla no sabía de qué visita era;
el lunes sin guardar salía el jueves con la fecha del jueves. Ahora guarda la fecha de la visita y, si al abrir la cabecera dice
otra, pregunta «Seguir con ellos» o «Descartarlos»; (2) **«Informes» sin el piso**: con la planilla había dieciséis tarjetas
«Apto: B2» iguales; ahora dicen «Piso 07 · Apto: B2» (cambio 203).

Regresión con el código final: `e7` a `e24`, `t139`, `t112`, `t101`, `t124`, `t128`, `t136`, `t137`, `t69`, `t26`, `t29`, `t24` y SHA
`t53` `t57` `t63` `t127` en verde; `e8` 23/25 sin ventana (QC6a y QC6c, tiempos) y 25/25 a la vista.

## 2-nov-2026 · Lo de Leidy (T-16, «Torre completa») y una falla vieja de urbanismo: `e25`

Leidy quería «cargar los datos que ya tenía almacenados y agregar mediciones nuevas» en el informe de torre de la T-16. El relevo
real contestaba bien (`historial` y `planilla` de la T-16 en 1 a 2 s, probado desde `Correr.gs`); lo que la frenaba era la app:
«Completar lo vacío con otro informe de torre…» solo salía con un cuarto de las filas o menos, y con 35 de 58 medidas no salía
nada. Ahora sale con cualquier cantidad (solo llena lo vacío y lo copiado queda por confirmar), en los cuatro formularios, y en
«Torre completa» se piden 45 días al archivo (14 en apartamento). `e25` 5/5 (sin ventana y a la vista): con 35 de 58 se ofrece,
pide 45 días, llena solo las 23 vacías, no sale sin confirmar y sale una vez confirmado; y el informe de torre queda guardado al
salir de la app. Contra la v199: «sin botón». `t128`, `t69`, `t75` (los tres) y `t129` (los tres) cambian su regla («con la mitad
también se ofrece»): en verde.

**Falla vieja encontrada, arreglada:** en urbanismo, un ítem copiado de otra manzana que solo trae cantidades viajaba sin su marca
(la regla 14a' para la proyectada heredada) y «Enviar» no veía que estaba sin confirmar: se enviaba (`t129` 4, también en la v199).
Ahora lo copiado conserva la marca (construir-urbanismo.py, 18).

Ojo con el banco: la corrida A LA VISTA usa `auto-<página>.html`, que solo escribe `headless.py`; `preparar.py` no lo rehace. Después
de construir, correr algo sin ventana en esa página antes de mirarla a la vista, o se prueba código viejo.

## 2-nov-2026 · La planilla vuelve si el teléfono cierra la app: `e26`

Christian: «lo llamaron y perdió lo que estaba haciendo» (en la planilla). La planilla ya guardaba cada casilla en el teléfono, pero
mientras se usa el formulario solo tiene la cabecera, que no se guarda sola; si el sistema cerraba la app (una llamada, poca memoria),
al volver se veía el formulario en blanco y nada decía que la planilla seguía ahí. Ahora, al abrirla, queda una nota (torre,
cabecera, piso, pestaña) que se borra solo al cerrarla a propósito; al abrir la app, si la nota sigue y hay casillas sin guardar,
se rehace la cabecera y se reabre la planilla donde iba, con «↩️ Se recuperó la planilla…». Si mientras tanto se recuperó un informe
del formulario, no se le pisa: solo se avisa. Probado recargando la página a la vista (vuelve en el piso 6, «Eléctricas», con sus 3
casillas; cerrada a propósito no vuelve; con un informe de torre en curso, el formulario queda y avisa) y con `e26` 5/5 (sin ventana y
a la vista). Regresión `e7` a `e26` y `t139` en verde.

## 2-nov-2026 · El teléfono lleno no hace perder la planilla en silencio: `e27`

Christian perdió «todos los pisos» de la T-57 (nada llegó a Drive). La planilla guarda cada casilla en el teléfono, pero si el
almacenamiento estaba lleno el borrador no se escribía y el error se tragaba: al cerrarse la app por la llamada, no quedaba nada.
Ahora, si no cabe, primero se borra lo que se vuelve a bajar del archivo (los grises guardados de otras torres y las listas de
presupuesto; nunca los de la torre en uso) y se reintenta; si igual no cabe, un aviso fijo en rojo dice que no se está guardando y
qué hacer, y se quita solo cuando vuelve el lugar. `e27` 5/5 (sin ventana y a la vista), simulando el almacenamiento lleno.

## 2-nov-2026 · Torre completa trae sola lo acumulado: `e28`

Leidy, T-16 (por Diego): «¿no debería venir acumulado eso cuando se carga la información de la torre?». El informe del 21-oct
estaba bien archivado (paredes exteriores 89 %), pero solo se *ofrecía* con un aviso amarillo que se iba al escribir cualquier cosa.
Ahora, en «Torre completa» con el informe en blanco, lo del último informe de esa torre llega solo, fila por fila «↺ De la visita
anterior · Sigue igual», con un aviso «Se trajo lo acumulado de la torre: el informe del 21-oct» y «Empezar vacío». Mientras nadie
toque nada: cambiar la torre (o pasar a apartamento o a «Estructura») lo quita y trae lo de la nueva; y no se guarda como borrador,
ni a los 2 s ni al salir de la app. Tocado una vez («Sigue igual» o una medición), es de esta visita y se guarda como siempre.
Apartamento y «Estructura» siguen con la oferta. `e28` 9/9 (sin ventana y a la vista), con el informe real `EZ-T16-261021-LV`
sembrado en el relevo falso. `e25` (ahora empieza con «Empezar vacío») y `t26` 5 (otro texto del aviso) ajustadas; regresión `e18`
a `e28`, `t26`, `t29`, `t69`, `t128`, `t139` en verde.

## 2-nov-2026 · El compilado de la contratista con los nombres de verdad

Diego: «Thaisa es con una sola S» (membrete del compilado de la semana del 22 al 28-oct). Los cuatro formularios ya corregían el
nombre (`CORRECCIONES_EMPRESA`), pero `construir-compilado.py` no las aplicaba: el compilado mostraba THAISSA, y también Zerpa,
Vialpa, Aroa, Tsuru… con el nombre viejo. Ahora las aplica igual. `t120`, `t121`, `t126`, `t127`, `t134` en verde a la vista
(`t120` R6.1/R8.2 y `t126` R7.2 fallan sin ventana también con el compilado anterior: es el tiempo del relevo lento).

## 3-nov-2026 · Entra Claribel Pozo: `e30`

Ingeniera civil, ingreso el 3-nov, CIV 221.472 (Stephanie; el mismo de su CV). Va al padrón de inspección y urbanismo (entre
Christian Fricke y Cleidy Chacón) con título «Ing.»; servicios y SHA siguen con su lista propia pero le saben el título. Iniciales
CP, sin choque. El PDF del relevo (`PDF.gs`, r83) y `vista-previa.js` le ponen «Ing.». `e30` en los cuatro formularios (6/6
inspección y urbanismo, 5/5 servicios y SHA) y a la vista a 375; `t26` y `e28` en verde. `t1` de urbanismo da 34/39 antes y
después del cambio: es una tanda vieja.

## 3-nov-2026 · Un informe ya enviado no se muda de torre ni de convenio: `e31`

Diego, por Génesis Cordobés y Cleidy Chacón: «el sistema nos combina información de los dos sectores». No era el relevo: en un
informe ya enviado (abierto desde «Informes» o con «Abrir para corregir»), cambiar torre o convenio se tomaba como corrección y el
informe salía entero —mediciones, fotos, observaciones— al archivo de la otra torre. Así salieron `SR-T12-P03AA2-261028-CC`
(copia de `EZ-T04-P03AA2-261028-CC`), y `EZ-T04-261027-GC-r2` y `EZ-T04-261028-GC` (con lo de `SR-T38-261021-GC`). Ahora
pregunta: Aceptar empieza en la torre nueva un informe en blanco con la misma fecha; Cancelar lo deja igual. Un borrador sin enviar
se sigue corrigiendo como antes. `comun/lugar_enviado.js` (cambio 204), el mismo en los cuatro. `e31` 5/5 en los cuatro a 375.
Regresión `e7` a `e28`, `t139`, `t112`, `t101`, `t124`, `t128`, `t136`, `t137`, `t69`, `t26`, `t29`, `t24`, SHA `t53` `t57`
`t63` `t127` y servicios `e30` en verde (`e2` de urbanismo recarga la página: no corre sin ventana).

## 11-nov-2026 · El teléfono recuerda qué números ya envió: `e32`

Diego: `EZ-T01-261104-GC` y `EZ-T04-261110-GC` (Génesis Cordobés) traían actividades, observaciones, fotos y casi todas las
mediciones de `SR-T38-261104-GC`. No eran informes enviados abiertos para corregir (eso lo ataja el 204), sino borradores nuevos
con el contenido de la T-38: el de la T-01 nació 40 s después de enviar la T-38. «Borrar enviados», o borrar desde «Informes» el
que está en pantalla, lo quitaba de la lista pero dejaba su contenido, y el siguiente autoguardado lo volvía un borrador nuevo.
Ahora el teléfono anota 45 días cada número enviado (`garmel_enviados_lugar`) y cambiar la torre o el convenio de algo con ese
número pregunta como el 204; y borrar el informe en pantalla deja la pantalla en blanco. Cambio 206 en `comun/lugar_enviado.js`,
el mismo en los cuatro. `e32` 6/6 en los cuatro a 375 (navegador) y a 500 (`headless.py`). `e31` 5/5 en los cuatro: su W3 pasa
el borrador a otro día, porque con la misma fecha tendría el número del enviado de W1 y ahora preguntaría con razón. Regresión
`e7`, `e9` a `e16`, `e18`, `e24` a `e27`, `e30`, `t139`, `t112`, `t101`, `t124`, `t128`, `t136`, `t137`, `t69`, `t26`, `t29`,
`t24`, SHA `t53` `t57` `t63` `t127` y servicios `e30` en verde. `e17`, `e19` a `e23`, `e28` y `e29` fallan igual con el v205 sin
este cambio (el banco les devuelve una página donde esperan JSON), y `e8` es de tiempos (23/25 ahora, 24/25 con el v205).

## 11-nov-2026 · Veinte rondas antes de publicar la v206: `e33` a `e36`, y el banco con el historial real

Pedido de Stephanie: «lánzate 20 QC de todo… revisión de las quejas que han salido en las últimas semanas, de los errores que
nadie ha visto». Cuatro tandas de cinco sobre lo que pasó en obra desde el 3-nov.

- `e33` (G1–G5, «lo de Génesis», obra): enviar con «Enviar todos» y cambiarle la torre al que quedó en pantalla; «Copiar de…» en
  SR T-12 con un informe de EZ T-12 en el teléfono; la papelera del informe abierto; cambiarle la fecha a uno enviado; el registro a
  los 50 días y sin espacio. 6/6.
- `e34` (P1–P5, la planilla): lo de Manuel Madrid (un borrador del formulario del mismo apartamento y día choca, lo demás sale y
  lo chocado no se pierde; borrado el borrador, sale); dos inspectores, un ala cada uno (Gabriel y Carlos); «B02» y «B2» en una
  fila; la SR T-43 real con el gris en sus 78 filas y abriendo en menos de 3 s. 6/6.
- `e35` (S1–S5, servicios, SHA y urbanismo): lo de Ángel Sánchez («pide torre»): «Toda la zona» se guarda y se envía sin torre
  (no se reproduce: en SHA la calle de entrada va en «Toda la zona»); borrar el abierto; cambiar la fecha de uno enviado; «Nuevo»
  después de enviar; consola limpia. 6/6 en los tres, a la vista a 375 (sin ventana no termina: el envío espera más que el tiempo
  virtual).
- `e36` (N1–N5, lo que nadie ha visto, obra): 3.000 números anotados y 300 enviados en la lista; enviado y cambiado después; abierto
  desde el archivo y cambiar la fecha; el aviso cabe; lo que pesa el registro. 5/5.

**Lo que encontraron, arreglado:**
1. **La planilla sin el gris en 224 apartamentos de 6 torres** (SB D-08, J-07, J-08; SR T-04, T-13, T-43). El relevo r86 (9-nov)
   guarda la clave del archivo sin ceros (P09AC9) y la planilla armaba la fila con ceros (P09AC09). Desde la reconstrucción del
   11-nov afecta a todas las torres con nombres de dos cifras. Ahora la planilla toma la clave del número del informe.
   `e17` no lo veía: comprobaba el gris en `P.prev` y no en la fila; ahora sí lo comprueba.
2. **«Copiar de…» ofrecía informes del teléfono de otro sector** con el mismo nombre de torre: así salió `SR-T12-261016-LV`,
   copiado de `EZ-T16-P02AB2-261016-LV`. Ahora solo del mismo convenio (cambio 207, `comun/copiar_de.js`).
3. **Cambiar la fecha de un informe enviado no preguntaba**: lo mandaba entero como otro informe de otro día. Ahora pregunta, igual
   que la torre (cambio 207, `comun/lugar_enviado.js`, los cuatro). Un borrador que solo coincide por número sí puede cambiar de
   día. En servicios, SHA y urbanismo primero sale «¿La fecha es correcta?»; si se contesta que no, la fecha vuelve sola.
4. **El registro de enviados pesaba 381 KB con 3.300 números**, en el mismo espacio de los informes. Ahora se guarda compacto.
5. **El banco no traía el historial real**: `e17`, `e19` a `e23` y `e28` fallaban en cualquier banco nuevo. Ahora lo trae
   `qc/banco/reales.py`. `e29` es del compilado (`compilado:e29`), no de obra.

Falsa alarma, corregida en la tanda: `e17` daba por perdido el `C09` del piso 10 de la SB D-08 (un error de tipeo real en
`SB-D08-P10AC09-261027-EN`). Sí sale; era la comparación de claves con y sin cero.

**Y uno que encontró la regresión:** al aceptar «ya se envió», el informe nuevo empezaba sin inspector ni estatus, y la planilla
no abría hasta volver a elegirlos (`e7` QC2e, que abre un informe viejo enviado y le pone la fecha de hoy). Ahora se quedan, como
en «Siguiente apto.» y «Sig. torre»; el contenido no.

Regresión con el código final. Sin ventana: `e7` 25/25, `e9` a `e23`, `e25` a `e28`, `e30` a `e34`, `e36`, `t139`, `t112`,
`t101`, `t124`, `t128`, `t133`, `t136`, `t137`, `t69`, `t26`, `t29`, `t24`; servicios `e30` a `e32`; SHA `e31`, `e32`, `t53`, `t57`,
`t63`, `t127`, `t105`; urbanismo `e31`, `e32`; compilado `e29` y `t134`. A la vista a 375: `e33`, `e34`, `e36`, `t140`, `e35` en los
tres, y `e24`. En `e24` (I1, 64 tarjetas en menos de 1 s) dio 1.002 ms, pero pintar la lista tarda 10 ms: es la espera de 50 ms de
la tanda, que el navegador estira a 1 s con el panel oculto. Con la v205, en el mismo navegador y al mismo ancho, fallan igual:
`t138` (su pantalla cambió después del 27-oct), `t129`, `t130` y `t132` en obra (prueban a 375 sin ventana), `t106` de SHA y
las que envían y no terminan sin ventana (`e24` de servicios, SHA y urbanismo; `t130` de servicios; `t131` y `t135` de urbanismo).
`e8` es de tiempos (23/25; 24/25 con la v205).

## 17-nov-2026 · El banco completo de la v208, a 375 px reales

Corrido entero (213 corridas) para ver si las fallas de `t47` y `t59` escondían otras. Salieron seis errores de verdad, ya
arreglados: el aviso «1 partida… quedan cerradas» en obra; la carga de fotos que se cortaba al abrir un informe de urbanismo
con Gas o Telecomunicaciones agregada a mano (servicios, SHA y urbanismo); la tabla del buscador de oficina que corría la
página de lado (los cuatro); el compilado que no recordaba lo último elegido (desde la v160); «🗑️ Borrar» fuera de la tarjeta
de «Informes» a 375 px y la cabecera de un hito abierto a 320 px (obra). Unas treinta tandas eran viejas: esperaban cosas que
se cambiaron a propósito, y cada una dice ahora en su cabecera qué y desde cuándo. Lo que hace falta saber para no repetirlo:

- **Sin ventana, en tiempo real, no con `--virtual-time-budget`**: con tiempo virtual IndexedDB no termina de escribir
  (`t59` 9 salía «fotos 0»). Se corre a Chrome sin ventana, se espera el resultado por un POST y solo entonces se cierra.
- **375 px de verdad**: sin ventana Chrome no baja de 500. Se carga la página dentro de un `<iframe>` de 375 (o 320) con
  `--hide-scrollbars` (un teléfono no le resta la barra al ancho). A 500 se escapan cosas: la tabla del buscador y «Borrar».
- **Las cadenas con recarga (`t9a`→`t9b`, `t20`→`t20b`, `t34`→`t34b`, `t79`→`t79b`) en el mismo navegador**: cerrar Chrome
  entre una y otra pierde lo último de localStorage (no llega a disco) y parece que el borrador no se reabre. Se corre la
  primera, se recarga la página (`location.reload()`, o con `?rol=planificacion` para `t9b`) y se sigue con la segunda.
- **Cada tanda en su página**: `t43` y `t81` son de obra; `t83`, `t84`, `t98` y `t99` del compilado; `t6`, `t12` y `t18` de
  SHA; `t74` necesita `?oficina=1`; `t80` va en el menú, obra y servicios. Y `reales/` (con `reales.py`) para `e17`…`e34`.
- Queda: a 320 px las tablas de accesorios sanitarios y eléctricos del apartamento pasan 15 px su caja (`t25` 16), y la
  cadena «Inicio» `t7b`…`t7h` (navega al menú y sin `?prueba`) no se corrió así.

## 19-nov-2026 · Una torre que llega incompleta no tumba el compilado: `t141` (v210)

La noche del 18-nov el compilado de Drijecae (Ezequiel Zamora, 12 al 18-nov) se cayó entero con «can't access property
"filter", d.notas is undefined»: el relevo dio por buena una torre que llegó sin notas. Al día siguiente la misma semana llegó
completa (cuatro torres, 120 informes) y la causa no quedó a la vista. Desde la v210, una respuesta con «ok» pero sin `notas`,
`apartamentos` o `hitos` es una torre sin leer: sale con «Reintentar» como la que no contesta, y la consola dice qué faltó y
qué traía. En servicios, urbanismo y SHA, una semana sin `notas` avisa que vuelva a intentar.

El relevo falso la simula con `incompletaTorres: ['T-07']` (obra y los otros tres tipos). Sin el arreglo, `t141` da el error
de Edenil tal cual. Regresión a 375 px a la vista: `t141` 6/6, `t119` 17, `t78` 24, `t79` 7, `t83` 11, `t84` 8 + 10 (con la
recarga), `t95` 6, `t96` 9, `t98` 3, `t99` 8, `t111` 4, `t117` 6, `t120` 16, `t121` 13, `t122` 12, `t126` 13, `t134` 7,
`e5` 5, `e29` 3, `e37` 3. Todas en verde.

## 19-nov-2026 · Entra Rafael Mota: `e38` (v211)

Ingeniero civil, ingreso el 18-nov, CIV 213.794 (su carnet y el sello del título). Va al padrón de inspección y urbanismo
(entre Oriana Plaza y Selehidy Rivero) con título «Ing.»; servicios y SHA siguen con su lista propia pero le saben el título.
Iniciales RM, sin choque; el padrón queda en 31. `e38` en verde en los cuatro formularios (5/5 inspección y urbanismo, 4/4
servicios y SHA, sin ventana a 500 px) y 5/5 en inspección a 375×812 en un navegador de verdad; `e30` sigue en verde.
**El PDF del relevo todavía no le pone «Ing.»**: `PDF_TITULO_INSPECTOR` de `PDF.gs` se cambia con el próximo despliegue del
relevo, desde la computadora con la sesión de admin@. Hasta entonces su PDF dice «Rafael Mota» a secas.

## 19-nov-2026 · Entra Gehosmary Mendoza y sale Skarlet Gómez: `e39` (v212)

Gehosmary Alejandra Mendoza Mendoza, ingeniera industrial (título en trámite, sin CIV), administradora de contratos con
ingreso el 18-nov, entra como «Gehosmary A. Mendoza (CIV-NC)» con «Ing.»: GM ya es Génesis Márquez, así que sus informes
salen GA. Skarlet Gómez, que se fue a fines de septiembre, sale del desplegable (pidió Stephanie) y conserva su título para
lo viejo. El padrón sigue en 31. `e39` en verde en los cuatro formularios y 6/6 a 375×812 en un navegador de verdad; `e38`,
`e30` y `t26` siguen en verde. `e28` no corre en esta computadora: le falta `reales/EZ-T16-torre-261021.json`, que sale del
Drive con `reales.py` (no tiene que ver con el padrón). El PDF del relevo tampoco le pone «Ing.» a ella hasta su próximo
despliegue.

## 16-dic-2026 · J-07, J-08 y D-08 como la señalética: `t142` (v217)

La inspectora de esas torres de Simón Bolívar trabaja con la señalética del ministerio (1A a 1H en el piso 1) y la app no tenía
lista: la planilla arrancaba vacía. Ahora `{ letras: A–H, conPiso, pisoPrimero }` en `comun/maestros.py` (ADR-0061 de Garmel);
«A01», como dicen los informes de antes, es el mismo 1A en la revisión antes de enviar, en la planilla y en el relevo (r102).
`t142` 9/9 a 375×812. `e14` y `t82` usaban la J-07, la J-08 y la D-08 como «torre sin lista»: pasaron a la T-07, la T-12 y la
T-13; `e17` ahora comprueba con el historial real de la D-08 que los A07 caen en el 7A. En verde con la página recién cargada:
`e8`–`e9`, `e11`, `e12`, `e14`–`e20`, `e22`–`e24`, `e26`, `e27`, `e34`, `e40`, `t30`, `t82`, `t87`, `t92`, `t112`, `t123`,
`t124`, `t138`, `t139`. **Desactualizadas desde la v216, no por este cambio:** `e10` (QC17a), `e13` (E13-1) y `e21` (N8)
esperan 4 apartamentos en la PB de Ezequiel Zamora y son 2 (PB1 y PB2); `t114` (8) depende de la fecha simulada de octubre.
Corridas en tanda, una deja la página sucia para las siguientes: correr cada una con la página recién cargada.

## 23-dic-2026 · «Enviado», «guardado» y «borrar» dicen la verdad: `t143` y `t144` (v218)

De la auditoría de diciembre. Ocho casos en que la app decía algo que no era: (1) tras un corte de señal, la corrección
reenviada quedaba «enviada» sin viajar; (2) lo escrito mientras se enviaba, igual; (3) una foto agregada sola a un informe de
obra ya enviado se descartaba; (4) en servicios, SHA y urbanismo, si el relevo contestaba que no pudo, el informe se daba por
enviado con solo encontrar su archivo de datos, y las fotos que no se podían leer se omitían sin decirlo; (5) con la memoria
llena decía «guardado»; (6) «Borrar» iba por posición en la lista; (7) dos ventanas mandaban la misma tanda (64 repetidos el
2-dic, T-50 y T-51); (8) la planilla abría con la fecha de otro día sin avisar (20 informes de la T-19 del 22-dic con fecha 15-dic).

`t143` es de obra (13) y `t144` de los otros tres (8). La v217 falla 10 de 13 en la primera y 7 de 8 en la segunda (servicios).
`t91` (4) armaba lo archivado con una hora de guardado que no era la que viajó: ahora usa la del intento.
El foco del lote es el teléfono: si el relevo se cae a mitad de las fotos y la respuesta tampoco llega, el teléfono no puede
saber que faltan. Eso se arregla en el relevo y queda pendiente.

## 23-dic-2026 · Entrar directo a la planilla, la fecha en grande, la versión y los nombres: `t145` y `t146` (v219)

Tercer grupo de la auditoría de diciembre. De los 3.034 informes de apartamento, 3.024 salieron de la planilla, y para abrirla
había que bajar pantalla y media.

- **Planilla.** El menú lleva «📋 Planilla de la torre» (`inspeccion.html?planilla=1`): una hoja pide sector, torre, inspector y
  estatus, con la fecha en grande, y la abre. Propone el sector y el inspector de la última vez; la torre, a propósito, no. Si
  había un informe a medias no lo abre ni lo toca (sigue en Informes y se recupera al abrir el formulario); si había una planilla
  a medias, abre esa. En el formulario el mismo botón va arriba, y «Guardar y otro apto» deja de ser el destacado.
- **Fecha.** Escrita completa bajo la casilla en los cuatro, y en la cabecera de la planilla: «· hoy» o «⚠️ no es hoy».
- **Versión.** Viaja en `datos.app` y queda en el archivo de datos de Drive. No cuenta para saber si un informe cambió.
- **Nombres para lectores de pantalla.** `comun/experiencia.js` les pone nombre a los controles: «B, conforme · Tabiquería interior» y no «B». No
  se dice todavía cuál está marcado (`aria-pressed`).
- La descripción de una fila agregada en obra se cortaba en la primera comilla (tubo de 1/2") al redibujarla.

`t145` es de obra (15) y `t146` de los otros tres (5).
