"""
Agente conversacional basado en reglas para orientación sobre la obtención
de la licencia de conducir por primera vez en el SEGIP de Bolivia.

Proyecto académico de Inteligencia Artificial (sin LLM externo).
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from dataclasses import dataclass
from typing import Optional


NOTA_VERIFICACION_OFICIAL = (
    "\n\n[Nota orientativa]: Esta información es referencial y no sustituye "
    "la normativa vigente. Confirma requisitos actualizados, aranceles, "
    "categorías y horarios de atención directamente en ventanillas o canales "
    "oficiales del SEGIP (Servicio General de Identificación Personal)."
)

RESPUESTA_RESPALDO = (
    "No encontré una regla específica para tu consulta sobre licencia de "
    "conducir por primera vez en el SEGIP. Puedes preguntarme sobre: "
    "requisitos generales, documentos necesarios, pasos del trámite, costos "
    "orientativos, horarios de atención, categorías/edad mínima o exámenes."
    + NOTA_VERIFICACION_OFICIAL
)


@dataclass(frozen=True)
class Regla:
    """Representa una regla de conocimiento del agente."""

    identificador: str
    prioridad: int
    palabras_clave: tuple[str, ...]
    respuesta: str


def normalizar_texto(texto: str) -> str:
    """
    Convierte el texto a minúsculas, elimina tildes/diacríticos y limpia
    espacios redundantes para facilitar la comparación de patrones.
    """
    if not texto:
        return ""
    sin_tildes = "".join(
        ch
        for ch in unicodedata.normalize("NFD", texto.lower())
        if unicodedata.category(ch) != "Mn"
    )
    limpio = re.sub(r"[^a-z0-9\s]+", " ", sin_tildes)
    return re.sub(r"\s+", " ", limpio).strip()


def _coincide_patron(texto_norm: str, patron_norm: str) -> bool:
    """Verifica si una palabra clave o frase normalizada aparece como palabra/frase completa."""
    if not texto_norm or not patron_norm:
        return False
    return bool(re.search(rf"\b{re.escape(patron_norm)}\b", texto_norm))


# Decisiones de diseño:
# - Mayor `prioridad` indica mayor precedencia al competir reglas.
# - Si empatan en puntaje (prioridad * 10 + coincidencias), gana la definida primero.
REGLAS: list[Regla] = [
    Regla(
        identificador="R01_SALUDO_AYUDA",
        prioridad=10,
        palabras_clave=("hola", "buenos dias", "buenas tardes", "buenas noches", "ayuda", "inicio"),
        respuesta=(
            "¡Hola! Soy un asistente orientador sobre cómo sacar tu licencia "
            "de conducir por primera vez en el SEGIP de Bolivia. Puedo orientarte "
            "sobre requisitos, documentos, pasos del trámite, costos "
            "orientativos, horarios, turnos, oficinas, vigencia y exámenes."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R02_DESPEDIDA",
        prioridad=15,
        palabras_clave=("gracias", "chau", "adios", "hasta luego", "nos vemos"),
        respuesta=(
            "¡De nada! Mucho éxito con tu trámite y tu examen de conducir. "
            "Recuerda revisar siempre los canales oficiales del SEGIP antes de ir."
        ),
    ),
    Regla(
        identificador="R03_REQUISITOS_GENERALES",
        prioridad=50,
        palabras_clave=(
            "requisito",
            "requisitos",
            "primera vez",
            "sacar licencia",
            "obtener licencia",
            "condiciones",
        ),
        respuesta=(
            "Para tramitar la licencia de conducir por primera vez en el SEGIP "
            "(enfoque orientativo), habitualmente se requiere contar con cédula "
            "de identidad vigente, cumplir la edad mínima según la categoría "
            "solicitada, aprobar las evaluaciones correspondientes y cancelar el "
            "arancel establecido."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R04_DOCUMENTOS",
        prioridad=60,
        palabras_clave=(
            "documento",
            "documentos",
            "papeles",
            "carnet",
            "cedula",
            "certificado",
            "fotocopia",
            "que llevar",
        ),
        respuesta=(
            "De manera orientativa, los documentos que suelen solicitarse para "
            "licencia por primera vez incluyen: cédula de identidad original y "
            "vigente (y fotocopia si el punto de atención lo requiere), "
            "comprobante de pago del arancel y los certificados o constancias "
            "de habilitación/evaluación exigidos para el tipo de licencia."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R05_PASOS_TRAMITE",
        prioridad=55,
        palabras_clave=(
            "paso",
            "pasos",
            "como es el tramite",
            "tramite",
            "procedimiento",
            "proceso",
            "como hago",
            "como se saca",
        ),
        respuesta=(
            "Como guía orientativa, el flujo general del trámite suele seguir "
            "estos pasos:\n"
            "1. Reunir la documentación y verificar los requisitos de la categoría.\n"
            "2. Realizar las evaluaciones/exámenes requeridos para primera vez.\n"
            "3. Efectuar el pago del arancel correspondiente.\n"
            "4. Acudir a la oficina o punto habilitado del SEGIP para registro "
            "biométrico, validación y emisión de la licencia."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R06_COSTOS_ARANCEL",
        prioridad=70,
        palabras_clave=(
            "costo",
            "costos",
            "precio",
            "precios",
            "cuanto cuesta",
            "cuanto sale",
            "tarifa",
            "tarifas",
            "arancel",
            "pago",
            "bs",
            "bolivianos",
        ),
        respuesta=(
            "No manejo montos exactos ni tarifas fijas porque los aranceles del "
            "SEGIP pueden actualizarse o variar según categoría y modalidad de "
            "trámite. Considera cualquier referencia económica como "
            "estrictamente orientativa y consulta el arancel oficial vigente "
            "antes de realizar cualquier pago."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R07_HORARIOS_ATENCION",
        prioridad=70,
        palabras_clave=(
            "horario",
            "horarios",
            "hora",
            "horas",
            "atienden",
            "abren",
            "cierran",
            "atencion",
            "dias",
            "sabado",
            "domingo",
        ),
        respuesta=(
            "Los horarios de atención del SEGIP pueden variar según el "
            "departamento, la oficina o punto de atención y las disposiciones "
            "vigentes. Toma cualquier horario como referencial y verifica el "
            "horario exacto de tu oficina local."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R08_CATEGORIAS_EDAD",
        prioridad=65,
        palabras_clave=(
            "categoria",
            "categorias",
            "edad",
            "anos",
            "mayor de edad",
            "moto",
            "motocicleta",
            "particular",
            "profesional",
        ),
        respuesta=(
            "Las licencias de conducir se clasifican por categorías (por "
            "ejemplo, particular o motocicleta, entre otras) y cada categoría "
            "tiene requisitos de edad mínima y condiciones específicas. Verifica "
            "qué categoría corresponde al vehículo que conducirás y su edad "
            "mínima vigente."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R09_EXAMENES_PRUEBAS",
        prioridad=65,
        palabras_clave=(
            "examen",
            "examenes",
            "prueba",
            "pruebas",
            "manejo",
            "conducir",
            "teorico",
            "practico",
            "psicometrico",
            "medico",
        ),
        respuesta=(
            "Para obtener la licencia por primera vez suelen contemplarse "
            "evaluaciones de aptitud psicofísica/médica y evaluaciones "
            "teóricas y/o prácticas de conducción según la normativa y "
            "categoría aplicables. Confirma qué pruebas se rinden en tu "
            "departamento y en qué orden se realizan."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R10_TURNO_CITA_FILAS",
        prioridad=65,
        palabras_clave=(
            "turno",
            "turnos",
            "cita",
            "citas",
            "ficha",
            "fichas",
            "fila",
            "filas",
            "cola",
            "reservar",
        ),
        respuesta=(
            "La modalidad de asignación de turnos, fichas o atención presencial "
            "puede variar según la oficina y la demanda del día. Revisa los "
            "canales oficiales del SEGIP o de tu oficina departamental para "
            "saber si se requiere turno previo o atención por orden de llegada."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R11_UBICACION_OFICINAS",
        prioridad=65,
        palabras_clave=(
            "donde",
            "ubicacion",
            "direccion",
            "oficina",
            "oficinas",
            "sucursal",
            "sucursales",
            "punto de atencion",
            "centro",
        ),
        respuesta=(
            "El SEGIP cuenta con oficinas y puntos de atención distribuidos por "
            "departamento y municipio, cuya ubicación exacta o habilitación "
            "puede actualizarse. Verifica la dirección de la oficina más cercana "
            "en los canales oficiales del SEGIP."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R12_TIEMPO_ENTREGA_VIGENCIA",
        prioridad=65,
        palabras_clave=(
            "tiempo",
            "tarda",
            "demora",
            "entrega",
            "entregan",
            "vigencia",
            "validez",
            "duracion",
            "renovar",
            "renovacion",
        ),
        respuesta=(
            "Los tiempos de entrega y la vigencia de una licencia de conducir "
            "dependen de la normativa vigente, la categoría y las condiciones "
            "operativas de cada punto de atención. Toma cualquier plazo como "
            "referencial y confírmalo al momento de iniciar tu trámite."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
    Regla(
        identificador="R13_EXTRANJEROS_OBSERVACIONES",
        prioridad=75,
        palabras_clave=(
            "extranjero",
            "extranjera",
            "extranjeros",
            "residencia",
            "observado",
            "observada",
            "rechazado",
            "excepcion",
            "caso especial",
        ),
        respuesta=(
            "Si eres ciudadano extranjero o tu trámite presenta alguna "
            "observación o condición particular, los requisitos documentales o "
            "de validación pueden tener particularidades. Consulta directamente "
            "con orientación o ventanilla oficial del SEGIP antes de acudir."
            + NOTA_VERIFICACION_OFICIAL
        ),
    ),
]

def evaluar_mensaje(mensaje: str, reglas: Optional[list[Regla]] = None) -> dict[str, object]:
    """Evalúa un mensaje contra las reglas y retorna respuesta y metadatos."""
    lista_reglas = reglas if reglas is not None else REGLAS
    texto_norm = normalizar_texto(mensaje)

    mejor_regla: Optional[Regla] = None
    mejor_puntaje: tuple[int, int] = (-1, -1)

    for indice, regla in enumerate(lista_reglas):
        coincidencias = sum(
            1 for kw in regla.palabras_clave if _coincide_patron(texto_norm, normalizar_texto(kw))
        )
        if coincidencias > 0:
            puntaje_principal = regla.prioridad * 10 + coincidencias
            candidato = (puntaje_principal, -indice)
            if candidato > mejor_puntaje:
                mejor_puntaje = candidato
                mejor_regla = regla

    if mejor_regla is not None:
        return {
            "respuesta": mejor_regla.respuesta,
            "regla_id": mejor_regla.identificador,
            "prioridad": mejor_regla.prioridad,
            "texto_normalizado": texto_norm,
            "es_respaldo": False,
        }

    return {
        "respuesta": RESPUESTA_RESPALDO,
        "regla_id": None,
        "prioridad": None,
        "texto_normalizado": texto_norm,
        "es_respaldo": True,
    }


def responder(mensaje: str, explicar: bool = False) -> str:
    """Devuelve la respuesta; si `explicar=True`, añade qué regla se activó."""
    resultado = evaluar_mensaje(mensaje)
    respuesta_texto = str(resultado["respuesta"])

    if not explicar:
        return respuesta_texto

    regla_id = resultado["regla_id"]
    if regla_id:
        etiqueta = (
            f"{regla_id} (prioridad={resultado['prioridad']}, "
            f"norm='{resultado['texto_normalizado']}')"
        )
    else:
        etiqueta = f"RESPALDO_SIN_COINCIDENCIA (norm='{resultado['texto_normalizado']}')"

    return f"{respuesta_texto}\n\n[Explicación de regla]: {etiqueta}"


CONVERSACIONES_DEMO: list[dict[str, object]] = [
    {
        "titulo": "Conversación 1: Requisitos, pasos y costos orientativos",
        "turnos": [
            "Hola, quiero sacar mi licencia de conducir por primera vez",
            "¿Cuáles son los pasos del trámite y qué documentos necesito?",
            "¿Cuánto cuesta en bolivianos?",
            "Gracias por la ayuda",
        ],
    },
    {
        "titulo": "Conversación 2: Horarios, exámenes y consulta fuera de alcance",
        "turnos": [
            "¿A qué hora atienden los sábados?",
            "¿Qué exámenes me toman para conducir?",
            "¿Pueden recargar crédito a mi celular?",
        ],
    },
]


def ejecutar_demo(explicar: bool = False) -> None:
    """Imprime dos conversaciones de ejemplo predefinidas."""
    for idx, conv in enumerate(CONVERSACIONES_DEMO, start=1):
        print("=" * 70)
        print(f"DEMO {idx}: {conv['titulo']}")
        print("=" * 70)
        for turno in conv["turnos"]:  # type: ignore[attr-defined]
            print(f"\nUsuario: {turno}")
            print(f"Agente: {responder(str(turno), explicar=explicar)}")
        print()


def ejecutar_chat_interactivo(explicar: bool = False) -> None:
    """Ejecuta un chat interactivo en consola."""
    print("=== Agente Orientador SEGIP (Licencia por Primera Vez - Bolivia) ===")
    print("Escribe tu consulta (o 'salir' para terminar).")
    if explicar:
        print("[Modo --explicar activado]")
    print("-" * 68)

    while True:
        try:
            entrada = input("\nTú: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAgente: ¡Hasta luego!")
            break

        if not entrada:
            print("Agente: Escribe una consulta o 'salir' para terminar.")
            continue

        if normalizar_texto(entrada) in {"salir", "exit", "quit"}:
            print("Agente: ¡Hasta luego! Verifica siempre en fuentes oficiales del SEGIP.")
            break

        print(f"\nAgente: {responder(entrada, explicar=explicar)}")


def construir_parser() -> argparse.ArgumentParser:
    """Configura los argumentos de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Agente basado en reglas para orientación sobre licencia SEGIP (Bolivia)."
    )
    parser.add_argument(
        "--explicar",
        action="store_true",
        help="Muestra qué regla se activó junto a cada respuesta.",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Ejecuta dos conversaciones de ejemplo y las imprime.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """Punto de entrada de la CLI."""
    parser = construir_parser()
    args = parser.parse_args(argv)

    if args.demo:
        ejecutar_demo(explicar=args.explicar)
    else:
        ejecutar_chat_interactivo(explicar=args.explicar)
    return 0


if __name__ == "__main__":
    sys.exit(main())