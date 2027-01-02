"""Closed questions of S1 shown by the private panel (056). Standard library only.

The codes, states and skips are those of ``THM-INSTR-S1-v1.0``, which reproduces S1 v0.4
(``S1_V04_ITEMS``); the texts are the neutral wording of the web form (P-v1.0,
``apps/web/app/research-prototype/instrument.ts``). Nothing here changes the frozen instrument:
it only names what the panel counts. ``tests/test_research_panel.py`` checks the codes against
the instrument and, when the web sources are present, the texts against the form.

V16 (canton) stays out of the panel: too fine for a monitoring view (protocol §13.3, T-13).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from ..domain.instrument import MULTI_PROVINCE, SPECIAL_OR_UNDETERMINED, V03_SECTIONS, V18_PNAT

ACTIVITY_GROUPS_NOTE = (
    "Grupos propios de THEMIS sobre las secciones CIIU 4.1 (tabla V03-G del diccionario)."
)

DICTIONARY = "THM-DICT-S1-v1.0"

STATE_LABELS: Mapping[str, str] = MappingProxyType(
    {
        "NS": "No sé",
        "PNR": "Prefiero no responder",
        "OM": "En blanco (presentada sin respuesta)",
        "AB": "No alcanzada (se envió antes de llegar a ella)",
        "NA": "No aplica (declarado)",
        "SE": "No se preguntó (salto del instrumento)",
    }
)

YES_NO: Mapping[str, str] = MappingProxyType({"yes": "Sí", "no": "No"})

ACTIVITY: Mapping[str, str] = MappingProxyType(
    {
        "act_g01": "Agricultura, cría de animales, actividades forestales o pesca",
        "act_g02": (
            "Minas y canteras; fábricas; electricidad, gas, agua, saneamiento o manejo de residuos"
        ),
        "act_g03": "Construcción",
        "act_g04": "Comercio o reparación de vehículos",
        "act_g05": "Transporte, almacenamiento, información o comunicaciones",
        "act_g06": "Alojamiento o servicio de comidas",
        "act_g07": (
            "Finanzas, seguros, bienes raíces, servicios profesionales o técnicos, investigación "
            "o servicios de oficina y apoyo"
        ),
        "act_g08": "Administración pública, defensa o administración de la seguridad social",
        "act_g09": "Enseñanza",
        "act_g10": "Salud o asistencia social",
        "act_g11": (
            "Un hogar que contrata a alguien para trabajar allí o un hogar que produce para su "
            "propio uso sin una actividad principal diferenciada"
        ),
        "act_g12": (
            "Arte, entretenimiento, recreación, otros servicios u organismos internacionales"
        ),
    }
)

BENEFIT: Mapping[str, str] = MappingProxyType(
    {
        "received": "Sí, lo recibí",
        "not_received": "No lo recibí",
        "not_due_yet": "Todavía no me correspondía",
    }
)

PROVENANCE: Mapping[str, str] = MappingProxyType(
    {
        "derived": "Derivada (de la lista o de una respuesta anterior)",
        "declared": "Declarada por la persona",
        "unknown": "Desconocida",
    }
)


@dataclass(frozen=True)
class Question:
    variable: str
    item: str
    title: str
    prompt: str
    # Substantive codes in the order of the form. Empty for V02 and V21 (catalogue codes).
    labels: Mapping[str, str]
    states: frozenset[str]
    multi: bool = False
    # When the instrument skips the item (SE) or derives it: shown next to the table.
    condition: str | None = None
    # Provenance variable shown with the item (V06a_P, P18, PAR).
    provenance: str | None = None
    note: str | None = None
    na_label: str | None = None
    codes: tuple[str, ...] = field(default=())

    @property
    def order(self) -> tuple[str, ...]:
        return self.codes or tuple(self.labels)


def _q(
    variable: str,
    item: str,
    title: str,
    prompt: str,
    labels: Mapping[str, str],
    states: str,
    **extra: object,
) -> Question:
    return Question(
        variable,
        item,
        title,
        prompt,
        MappingProxyType(dict(labels)),
        frozenset(states.split()),
        **extra,  # type: ignore[arg-type]
    )


QUESTIONS: tuple[Question, ...] = (
    _q(
        "V17",
        "Q1",
        "Lugar donde se hace el trabajo",
        "¿Dónde ha hecho ese trabajo la mayor parte del tiempo?",
        {
            "fixed_site": "En persona, en un mismo lugar",
            "remote": "A distancia o en teletrabajo",
            "itinerant": "En persona, moviéndome entre lugares como parte del trabajo",
            "no_fixed_site": "En persona, sin un lugar habitual (moverme no es parte del trabajo)",
        },
        "PNR OM AB",
    ),
    _q(
        "V02",
        "Q2",
        "Provincia del lugar de trabajo",
        "¿En qué provincia ha hecho ese trabajo la mayor parte del tiempo? (Opcional)",
        {
            MULTI_PROVINCE: "Varias provincias",
            SPECIAL_OR_UNDETERMINED: "Zona especial o sin provincia definida",
        },
        "NS PNR OM AB SE",
        condition="No se pregunta si la persona prefirió no decir dónde trabaja (Q1 = PNR).",
    ),
    _q(
        "V03",
        "Q4",
        "Actividad económica del lugar de trabajo",
        "¿A qué se dedica o se dedicaba principalmente su lugar de trabajo?",
        ACTIVITY,
        "NS PNR OM AB",
        note=ACTIVITY_GROUPS_NOTE,
    ),
    _q(
        "V21",
        "Q4b",
        "Ocupación principal (subgrupo CIUO 08)",
        "¿Qué trabajo realiza o realizaba principalmente? (Opcional)",
        {},
        "NS PNR OM AB",
        note="Solo se guarda el subgrupo principal CIUO 08 del título elegido.",
    ),
    _q(
        "V04",
        "Q5",
        "Modalidad de contratación (acuerdo declarado)",
        "¿Qué acuerdo ha tenido en ese trabajo la mayor parte del tiempo? Elija la primera "
        "opción que lo describa.",
        {
            "paid_internship": "Práctica o pasantía pagada",
            "dependent_contract": "Me contrataron como empleado o empleada",
            "invoiced_services": "Servicios prestados, acordando entregar factura",
            "uninvoiced_services": (
                "Servicios prestados, sin acordar factura o sin que eso se definiera"
            ),
            "verbal_agreement": "Solo un acuerdo de palabra, sin ninguna de las formas anteriores",
            "other": "Otro tipo de acuerdo",
        },
        "NS PNR OM AB",
        note="Describe cómo se acordó el trabajo; no decide qué tipo de relación laboral es.",
    ),
    _q(
        "V10",
        "Q6",
        "Facturación en la práctica",
        "¿Ha entregado facturas a quien le contrató por ese trabajo?",
        YES_NO,
        "NS PNR OM AB",
    ),
    _q(
        "V11",
        "Q7",
        "Horario decidido por quien contrató",
        "¿Quien le contrató decide o decidía su horario?",
        {
            "yes": "Sí, quien me contrató lo decide",
            "partial": "En parte: me fija algunos horarios y los demás los decido yo",
            "no": "No, lo decido yo",
        },
        "NS PNR OM AB",
    ),
    _q(
        "V07",
        "Q8",
        "Antigüedad en ese trabajo",
        "En total, ¿cuánto ha durado ese trabajo? Si ya terminó, cuente hasta que terminó.",
        {
            "b1": "Menos de 6 meses",
            "b2": "De 6 meses a 1 año (incluido 1 año)",
            "b3": "Más de 1 año y hasta 3 años",
            "b4": "Más de 3 años y hasta 5 años",
            "b5": "Más de 5 años",
        },
        "NS PNR OM AB",
    ),
    _q(
        "V08",
        "Q9",
        "Jornada semanal",
        "¿Cuántas horas trabaja o trabajaba en una semana normal?",
        {
            "h_lt20": "Menos de 20",
            "h20_39": "De 20 a menos de 40",
            "h40": "Exactamente 40",
            "h41_48": "Más de 40 y hasta 48",
            "h_gt48": "Más de 48",
            "variable": "Varía tanto que no hay una semana normal",
        },
        "NS PNR OM AB",
        note=(
            "El instrumento no pregunta por horas extraordinarias: las jornadas de más de 40 horas "
            "se ven en estas categorías, sin calificarlas."
        ),
    ),
    _q(
        "V05",
        "Q10",
        "Afiliación al IESS por ese trabajo (ahora o al terminar)",
        "¿Está afiliado al IESS por ese trabajo?",
        YES_NO,
        "NS PNR OM AB",
    ),
    _q(
        "V06a",
        "Q11a",
        "Afiliación al IESS alguna vez durante ese trabajo",
        "¿Ha estado afiliado al IESS alguna vez durante ese trabajo?",
        YES_NO,
        "NS PNR OM AB",
        condition=(
            "No se pregunta si Q10 = Sí: se guarda «Sí» con procedencia derivada (ver procedencia)."
        ),
        provenance="V06a_P",
    ),
    _q(
        "V06b",
        "Q11b",
        "Inicio de la afiliación",
        "¿Su primera afiliación al IESS por ese trabajo empezó desde el inicio o después?",
        {
            "from_start": "Desde que empecé ese trabajo",
            "after_start": "Después de empezar ese trabajo",
        },
        "NS PNR OM AB SE",
        condition="Solo se pregunta si Q11a = Sí; si no, salto (SE).",
    ),
    _q(
        "V06c",
        "Q11c",
        "Tiempo sin afiliación después de la primera afiliación",
        "Después de su primera afiliación por ese trabajo, ¿ha habido algún tiempo en que ha "
        "seguido trabajando allí sin estar afiliado o afiliada?",
        YES_NO,
        "NS PNR OM AB SE",
        condition="Solo se pregunta si Q11a = Sí; si no, salto (SE).",
    ),
    _q(
        "V09",
        "Q12",
        "Remuneración mensual (rangos)",
        "En un mes normal, ¿cuánto gana o ganaba en ese trabajo antes de descuentos?",
        {
            "p1": "Menos de USD 482",
            "p2": "De USD 482 a menos de 723",
            "p3": "De USD 723 a menos de 964",
            "p4": "De USD 964 a menos de 1 446",
            "p5": "USD 1 446 o más",
        },
        "NS PNR OM AB",
    ),
    _q(
        "V12",
        "Q13",
        "Regularidad de los pagos",
        "En los últimos 12 meses, ¿con qué frecuencia no le pagaron a tiempo en ese trabajo? "
        "Cuente solo los pagos cuya fecha acordada ya había llegado.",
        {
            "never": "Nunca",
            "occasional": "Algunas veces (menos de la mitad)",
            "frequent": "La mitad de las veces o más, pero no todas",
            "always": "Todas las veces",
        },
        "NS PNR OM AB NA",
        na_label="No aplica: en esos 12 meses no venció ningún pago de ese trabajo",
    ),
    _q(
        "V13",
        "Q14",
        "Descuentos vistos en los pagos",
        "¿Qué descuentos ha visto en sus pagos de ese trabajo? Puede marcar varios.",
        {
            "ss_contribution": "Aporte al IESS o a la seguridad social",
            "other_explained": "Otros descuentos que me explicaron",
            "other_unexplained": "Otros descuentos que no me explicaron",
            "none": "Ningún descuento",
        },
        "NS PNR OM AB",
        multi=True,
        note="Selección múltiple: los porcentajes pueden sumar más de 100 %.",
    ),
    _q(
        "V14_01",
        "Q15.01",
        "Vacaciones pagadas",
        "Según lo que le dijeron o acordaron, ¿ese trabajo incluye o incluía vacaciones pagadas?",
        {"included": "Sí, con vacaciones pagadas", "not_included": "No, sin vacaciones pagadas"},
        "NS PNR OM AB NA",
        na_label="No aplica a mi situación",
    ),
    _q(
        "V14_02",
        "Q15.02",
        "Décimo tercer sueldo",
        "En los últimos 12 meses, ¿ha recibido el décimo tercer sueldo de ese trabajo?",
        BENEFIT,
        "NS PNR OM AB NA",
        na_label="No aplica a mi situación",
    ),
    _q(
        "V14_03",
        "Q15.03",
        "Décimo cuarto sueldo",
        "En los últimos 12 meses, ¿ha recibido el décimo cuarto sueldo de ese trabajo?",
        BENEFIT,
        "NS PNR OM AB NA",
        na_label="No aplica a mi situación",
    ),
    _q(
        "V14_04",
        "Q15.04",
        "Utilidades",
        "En los últimos 12 meses, ¿ha recibido utilidades de ese trabajo?",
        {
            "received": "Sí, las recibí",
            "not_received": "No las recibí",
            "not_due_yet": "Todavía no me correspondía",
        },
        "NS PNR OM AB NA",
        na_label="No aplica a mi situación",
        note="No todas las organizaciones reparten utilidades: «No» no indica una irregularidad.",
    ),
    _q(
        "V18",
        "Q16",
        "Tipo de organización que contrató",
        "¿Qué empresa, institución u organización le contrató para ese trabajo? (Opcional)",
        {
            "SYN-V18-PRIV": "Empresa o sociedad privada",
            "SYN-V18-PUB": "Entidad del sector público",
            "SYN-V18-EPS": "Cooperativa u organización de la economía popular y solidaria",
            "SYN-V18-NFL": "Fundación, corporación u otra organización sin fines de lucro",
            "SYN-V18-OTR": "Otro tipo de organización",
            "SYN-V18-INT": "Organismo internacional",
            "SYN-V18-PNAT": "Persona particular",
        },
        "NS PNR OM AB",
        provenance="P18",
        note=(
            "Derivado de la lista del SRI si la persona eligió una organización; si no, declarado."
        ),
    ),
    _q(
        "V20",
        "Q16",
        "Actividad registrada de la organización",
        "Actividad registrada de la organización elegida en la lista (no se pregunta).",
        ACTIVITY,
        "NS PNR OM AB",
        provenance="PAR",
        note="Solo se deriva de la lista; nunca se declara ni se copia de Q4.",
    ),
)

QUESTION_BY_VAR: Mapping[str, Question] = MappingProxyType({q.variable: q for q in QUESTIONS})
# 059: the V18 code of «Persona particular», for the panel (which reads the monitor only).
V18_PARTICULAR: str = V18_PNAT
PROVENANCE_VARIABLES: tuple[str, ...] = ("V06a_P", "P18", "PAR")
# Every variable the panel asks monitor.marginal for (r0012 closed list, same order).
PANEL_VARIABLES: tuple[str, ...] = (
    *(q.variable for q in QUESTIONS),
    *PROVENANCE_VARIABLES,
)

SECTIONS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("trabajo", "Trabajo y organización", ("V17", "V02", "V03", "V21", "V18", "V20")),
    ("contrato", "Contratación, horario y jornada", ("V04", "V10", "V11", "V07", "V08")),
    ("afiliacion", "Seguridad social", ("V05", "V06a", "V06b", "V06c", "V13")),
    ("pagos", "Remuneración y pagos", ("V09", "V12")),
    ("beneficios", "Vacaciones, décimos y utilidades", ("V14_01", "V14_02", "V14_03", "V14_04")),
)


def activity_label(code: str) -> str:
    sections = V03_SECTIONS.get(code)
    name = ACTIVITY.get(code)
    if name is None:
        return code
    return f"{name} (CIIU {', '.join(sections)})" if sections else name
