# -*- coding: utf-8 -*-
"""Qué se inspecciona en el formulario de Urbanismo.

FUENTE: el borrador `informe_urbanismo (1).html` que Stephanie González recibió
el 21-sep-2026, y las respuestas de Skarlet Gómez del mismo día (Garmel,
implementacion/propuestas/formulario-urbanismo.md). El contenido —secciones,
partidas y unidades— es de Ingeniería; la forma se rehace sobre el motor de
servicios, como SHA.

Este archivo es SOLO EL CONTENIDO.

Las manzanas de Simón Rodríguez y Simón Bolívar salen de los planos de manzanas
que mandó Diego Orta (Planificación) el 26-nov-2026; la lista la aprobó Stephanie
González ese día (Garmel, implementacion/propuestas/manzanas-de-urbanismo.md). El
formulario sigue dejando agregar manzanas, secciones y partidas desde el teléfono.
"""

# ── Manzanas y lotes por sector ────────────────────────────────────────────
#
# El «torre» del motor es aquí la manzana o el lote. La empresa de urbanismo es
# una por sector (Skarlet y Stephanie, 21-sep): ADDISON en Ezequiel Zamora,
# PROCODIMA en Simón Rodríguez, RACAR en Simón Bolívar. Residente: lo propone el
# maestro de la empresa (RESIDENTE_POR_EMPRESA, v167) y manda él; lo escrito a mano
# vale para ese informe y no se recuerda por manzana (decidido el 17-nov-2026).
EMPRESA_POR_SECTOR = {
    "Convenio Bielorusos": "ADDISON",
    "Convenio Rusos":      "PROCODIMA, C.A.",
    "Convenio Chinos":     "RACAR INGENIEROS, C.A.",
}
# v167 (14-oct-2026): el residente de cada contratista de urbanismo, según Planificación (lista del 14-oct). Se propone al
# elegir el sector o una manzana sin residente recordado; lo escrito a mano por manzana manda.
RESIDENTE_POR_EMPRESA = {
    "ADDISON": "Ing. Paola Saa",
    "PROCODIMA, C.A.": "Ing. Gustavo Guillén",
    "RACAR INGENIEROS, C.A.": "Ing. Nelson Socorro",
}
NOMBRE_SECTOR = {
    "Convenio Bielorusos": "Ezequiel Zamora",
    "Convenio Rusos":      "Simón Rodríguez",
    "Convenio Chinos":     "Simón Bolívar",
}
MANZANAS = [
    ("M-1 L1", "Convenio Bielorusos"),
    ("M-1 L2", "Convenio Bielorusos"),
    ("M-1 L3", "Convenio Bielorusos"),
    ("M-1 L4", "Convenio Bielorusos"),
    ("M-2",    "Convenio Bielorusos"),
    ("M-3",    "Convenio Bielorusos"),
    ("M-4",    "Convenio Bielorusos"),
    ("M-5",    "Convenio Bielorusos"),
    ("M-6",    "Convenio Bielorusos"),
    # Simón Rodríguez (planos del 26-nov-2026). «SR» al final porque el nombre es único en todo el sitio y Ezequiel
    # Zamora ya tiene M-1 a M-6; «M-6 SR» es como la escribió el primer inspector (15-oct). Las T-41 a T-43 (CVG) no
    # tienen manzana.
    ("M-1 SR", "Convenio Rusos"),     # T-01 a T-10
    ("M-2 SR", "Convenio Rusos"),     # T-11 a T-18
    ("M-3 SR", "Convenio Rusos"),     # T-19 a T-26
    ("M-4 SR", "Convenio Rusos"),     # T-27 a T-33
    ("M-5 SR", "Convenio Rusos"),     # T-34 a T-36
    ("M-6 SR", "Convenio Rusos"),     # T-37 a T-40
    # Simón Bolívar (planos del 26-nov-2026).
    ("M-J",    "Convenio Chinos"),    # J-01 a J-12
    ("M-D",    "Convenio Chinos"),    # D-01 a D-12
]

# ── Secciones y partidas ───────────────────────────────────────────────────
#
# Las ocho del borrador, en su orden, detrás de Obras Preliminares (24-sep). Cada partida lleva su UNIDAD FIJA
# (respuesta 3 de Skarlet): el inspector escribe la cantidad ejecutada
# acumulada a la fecha (respuesta 2). Las unidades son las del borrador,
# asignadas por el sentido de cada partida; Ingeniería las confirma.
UNIDADES = ["m", "m²", "m³", "und", "kg", "glb", "ha", "ton"]

def _sec(id_, nombre, partidas):
    return {"id": id_, "nombre": nombre,
            "items": [p for p, _ in partidas],
            "unidades": {p: u for p, u in partidas}}

GENERAL = [
    # Skarlet (24-sep): Obras Preliminares es la PRIMERA partida y las demás
    # corren un número. Los id no cambian: los informes guardados siguen
    # encontrando sus secciones. En «Bote de material» se anotan los camiones
    # de la visita (ver CAMIONES).
    # v188 (27-oct-2026, Gabriel Barrios por Diego Orta): «Demolición de pavimento» en m³ (la unidad la confirmó Diego) y el
    # «Colchón de arena» en cada tendido de servicio: drenaje, acueductos, aguas servidas, telecomunicaciones y gas.
    _sec("urb_preliminares", "1. OBRAS PRELIMINARES", [
        ("Desmalezamiento", "m²"), ("Movimiento de tierra", "m³"), ("Bote de material", "m³"), ("Demolición de pavimento", "m³")]),
    _sec("urb_drenaje", "2. DRENAJE", [
        ("Topografía", "m"), ("Excavación", "m³"), ("Canalización", "m"), ("Tanquilla", "und"), ("Colchón de arena", "m³")]),
    _sec("urb_estructura", "3. ESTRUCTURA", [
        ("Excavación / Movimiento de tierra", "m³"), ("Acero de refuerzo", "kg"),
        ("Concreto", "m³"), ("Encofrado", "m²")]),
    _sec("urb_acueductos", "4. ACUEDUCTOS", [
        ("Topografía", "m"), ("Excavación", "m³"), ("Canalizaciones", "m"), ("Captación", "und"), ("Colchón de arena", "m³")]),
    _sec("urb_electricidad", "5. ELECTRICIDAD", [
        ("Puntos cableados", "und"), ("Canalización", "m"), ("Tuberías", "m"),
        ("Tanquillas", "und"), ("Postes de luminaria", "und")]),
    _sec("urb_aguas_servidas", "6. AGUAS SERVIDAS", [
        ("Topografía", "m"), ("Excavación", "m³"), ("Canalización", "m"),
        ("Tanquillas", "und"), ("Colectores", "m"), ("Colchón de arena", "m³")]),
    _sec("urb_vialidad", "7. VIALIDAD", [
        ("Topografía", "m"), ("Escarificación", "m²"), ("Suministro y colocación", "m³"),
        ("Carpeta de rodamiento", "m²"), ("Brocales", "m"), ("Aceras", "m²"),
        ("Demarcación", "m"), ("Transporte y maquinaria", "glb")]),
    _sec("urb_camineria", "8. CAMINERÍA", [
        ("Topografía / Trazo", "m"), ("Excavación y conformación", "m³"), ("Pavimento / Acabado", "m²")]),
    _sec("urb_paisajismo", "9. PAISAJISMO", [
        ("Topografía", "m"), ("Jardinería", "m²"), ("Sistema de riego", "m"),
        ("Iluminación", "und"), ("Mobiliario urbano", "und"), ("Caminerías", "m²")]),
    # v188: dos secciones que los inspectores venían agregando a mano en el teléfono («Gas», «Telecomunicaciones»).
    _sec("urb_telecomunicaciones", "10. TELECOMUNICACIONES", [
        ("Topografía", "m"), ("Excavación", "m³"), ("Canalización", "m"), ("Tanquillas", "und"), ("Colchón de arena", "m³")]),
    _sec("urb_gas", "11. GAS", [
        ("Topografía", "m"), ("Excavación", "m³"), ("Canalización", "m"), ("Casetas", "und"), ("Colchón de arena", "m³")]),
]

RENOMBRADOS = {}

# Partidas que llevan la lista de camiones (Skarlet, 24-sep): cada camión con
# su placa, los m³ que carga y los viajes de la visita. La suma de hoy se añade
# al acumulado anterior y eso es el ejecutado.
# v163 (14-oct-2026, Planificación): la lista de camiones va en las tres partidas de «Obras preliminares». Solo en
# «Bote de material» los camiones calculan el ejecutado; en las otras dos son registro y evidencia del día, y la
# cantidad ejecutada se sigue escribiendo a mano (la tierra la mueve la máquina; el camión la acarrea).
CAMIONES = {"urb_preliminares": ["Desmalezamiento", "Movimiento de tierra", "Bote de material"]}
CAMIONES_CALCULAN = {"urb_preliminares": ["Bote de material"]}
# «Maquinaria que operó hoy», texto libre, en las mismas tres partidas, mientras Urbanismo pasa la lista de máquinas
# (con contratista y residente) para el maestro. Cada máquina se paga aparte: por eso va por partida.
MAQUINARIA = {"urb_preliminares": ["Desmalezamiento", "Movimiento de tierra", "Bote de material"]}

# Secciones que un teléfono agregó a mano y que ya son fijas: Gabriel creó
# «Obras preliminares» y «Desmalezamiento» en el suyo antes de que existiera la
# sección 1 (24-sep). Se olvidan al abrir, y lo que traigan pasa a la sección 1.
# El patrón es el nombre ENTERO, con sus variantes de escritura: con «contiene
# malez» se iban también «Control de malezas» u «Obras preliminares de
# vialidad», que son secciones legítimas (QC de estrés del 24-sep).
RETIRADAS = r"^urb_x_(obras)?preliminar(es)?$|^urb_x_de?s?malez(amiento|ado)s?$"
# v188: las agregadas a mano que ahora son fijas pero NO van a Obras Preliminares: lo suyo pasa a su sección fija.
# Hay informes archivados con `urb_x_gas` y `urb_x_telecomunicaciones` (27-oct-2026).
ABSORBIDAS = {r"^urb_x_gas(es)?$": "urb_gas",
              r"^urb_x_telecomunicaci(o|ó)n(es)?$|^urb_x_telecom$": "urb_telecomunicaciones"}

# Calidad de cada partida, como en inspección de obra: B / R / M y N-A.
CALIDADES = [("B", "Bueno"), ("R", "Regular"), ("M", "Malo"), ("NA", "No aplica")]

# El motor de servicios exige estas dos; urbanismo no usa la pestaña de
# apartamentos (queda oculta) pero el motor la construye.
APARTAMENTOS = [{"id": "apto", "nombre": "APARTAMENTO", "columnas": []}]
UNIDAD_CANTIDAD = "und"

def total_items():
    return sum(len(s["items"]) for s in GENERAL)
