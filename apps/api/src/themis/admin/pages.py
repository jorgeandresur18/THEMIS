"""Pages of THEMIS Research, the private research panel (053, ADR-0035; 056; 057, ADR-0036;
058, ADR-0037).

Server-rendered, in Spanish, with the design system of ``design.py``. Every value is escaped.
The pages receive aggregates (``themis.research.monitor``), the metadata of backups and of the
server, the panel's own audit and, only for the listed accounts, pseudonymised microdata
(``themis.research.microdata``). They never receive an organisation reference, a withdrawal
code, a key digest or a time finer than the day.

058: one page per section with a permanent sidebar, instead of one long page. The statistical
rules are those of 056 (protocol §13.2) and the derivations those of ``monitor.results``; nothing
here computes a new rule, a score or a ranking.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any

from themis.research.microdata.dataset import Answer, Record
from themis.research.microdata.postgres import Export
from themis.research.monitor.aggregates import (
    CAP,
    Campaign,
    Progress,
    Snapshot,
    distributions,
    open_campaign,
    progress,
    suppress,
)
from themis.research.monitor.questions import (
    DICTIONARY,
    PROVENANCE_VARIABLES,
    QUESTION_BY_VAR,
    QUESTIONS,
    SECTIONS,
    V18_PARTICULAR,
    activity_label,
)
from themis.research.monitor.results import (
    INSUFFICIENT,
    NOT_REVIEWED,
    THRESHOLD,
    Distribution,
    Indicator,
    indicators,
    percent,
)

from . import design
from .design import (
    Bar,
    Segment,
    Shell,
    badge,
    bars,
    card,
    e,
    empty,
    icon,
    kpi,
    notice,
    number,
    page,
    share,
    table,
    tip,
)
from .system import Backup, Host, JournalState

CSS = design.CSS

STATUS = {"draft": "Borrador", "open": "Abierta", "paused": "Pausada", "closed": "Cerrada"}
REASONS = {
    "pause": "pausa",
    "immediate_stop": "parada inmediata",
    "limit": "límite alcanzado",
    "deadline": "plazo cumplido",
    "early_termination": "cierre anticipado",
}
PROFILES = {
    "synthetic/test": "Sintético (piloto de prueba: respuestas ficticias)",
    "real/verification": "Verificación del perfil real (respuestas fabricadas)",
    "real/production": "Real (R1)",
}
# The six states of S1, named apart and never merged with an answer (protocol §13.2).
STATE_NAMES = {
    "NS": ("No sabe", "La persona declaró no saberlo."),
    "PNR": ("Prefiere no responder", "La persona eligió no responder."),
    "OM": ("Omisión", "Presentada sin respuesta: en blanco."),
    "AB": ("No alcanzada", "Se envió antes de llegar a la pregunta."),
    "NA": ("No aplica", "Declarado por la persona: la pregunta no aplica a su caso."),
    "SE": (
        "Salto del instrumento",
        "No se preguntó por la respuesta anterior (regla del instrumento).",
    ),
}
ZONE_NOTE = "America/Guayaquil"
DIMENSION_KEYS = tuple(key for key, _title, _vars in SECTIONS)


# --- Shared pieces ------------------------------------------------------------------------------


def current_campaign(snapshot: Snapshot) -> Campaign | None:
    """The campaign being collected (open or paused), else the latest one configured."""
    live = [c for c in snapshot.campaigns if c.status in ("open", "paused")]
    if live:
        return live[0]
    return max(snapshot.campaigns, key=lambda c: c.opens_on, default=None)


def campaign_chip(snapshot: Snapshot | None) -> tuple[str, str]:
    if snapshot is None:
        return "Base científica no disponible", "bad"
    c = current_campaign(snapshot)
    if c is None:
        return "Sin campaña configurada", "muted"
    tone = {"open": "ok", "paused": "warn", "closed": "muted", "draft": "muted"}.get(
        c.status, "muted"
    )
    # 058: no campaign code in the shell, so the microdata pages carry no campaign identifier
    # (057); the code stays in the overview and the infrastructure page.
    return f"Campaña {STATUS.get(c.status, c.status).lower()} hasta el {c.deadline:%d/%m/%Y}", tone


def _profile_notice(snapshot: Snapshot) -> str:
    if snapshot.profile == "real/production":
        return ""
    return notice(
        f"<p><strong>{e(PROFILES.get(snapshot.profile, snapshot.profile))}.</strong> Este "
        "clúster no es el de la recopilación real: sus respuestas son ficticias o fabricadas y "
        "no forman parte del estudio.</p>",
        "warn",
    )


def _provisional(snapshot: Snapshot) -> str:
    if open_campaign(snapshot):
        text = (
            "<p><strong>Datos provisionales.</strong> La campaña sigue abierta: las cifras cambian "
            "con cada respuesta y con los retiros. El N válido definitivo se calcula sobre la "
            "instantánea congelada tras el cierre y el plazo de retiro (RB-17).</p>"
        )
    else:
        text = (
            "<p><strong>Campaña sin recopilación en curso.</strong> Las cifras siguen siendo "
            "provisionales hasta la instantánea congelada (RB-17).</p>"
        )
    return notice(text)


def _pct(n: int, base: int) -> str:
    return percent(share(n, base))


# --- Sign-in and errors -------------------------------------------------------------------------

LOGIN_ERRORS = {
    "credentials": (
        "No se pudo iniciar sesión",
        "Credenciales no válidas. Compruebe la cuenta y la contraseña.",
    ),
    "origin": (
        "Solicitud no válida",
        "El formulario no llegó desde esta página del panel. Recárguela e inténtelo de nuevo.",
    ),
    "throttled": (
        "Acceso bloqueado temporalmente",
        "Demasiados intentos. Espere 15 minutos antes de volver a intentarlo.",
    ),
}


def login(error: str | None = None) -> str:
    """``error`` is a key of LOGIN_ERRORS; the message never says whether an account exists."""
    alert = ""
    if error in LOGIN_ERRORS:
        title, text = LOGIN_ERRORS[error]
        tone = "warn" if error == "throttled" else ""
        alert = f'<div class="alert {tone}" role="alert"><strong>{e(title)}</strong>{e(text)}</div>'
    art = "".join(
        f'<rect x="{x * 22}" y="{y * 22}" width="18" height="18"></rect>'
        for y in range(8)
        for x in range(8)
        if (x * 7 + y * 3) % 5 in (0, 1)
    )
    body = (
        '<a class="skip" href="#cuenta">Saltar al formulario</a>'
        '<section class="auth-hero" aria-label="THEMIS Research"><div>'
        f"{design.logo('logo', 'THEMIS')}"
        "<h1>THEMIS Research</h1>"
        '<p class="lead">Panel privado de investigación. Seguimiento de la campaña, resultados '
        "provisionales y control de los datos del estudio sobre condiciones laborales en Ecuador."
        "</p><ul>"
        f"<li>{icon('quality')}<span>Acceso solo por túnel SSH, con el rol de investigación y "
        "sesiones que caducan.</span></li>"
        f"<li>{icon('results')}<span>Agregados con los denominadores del protocolo; nada se "
        "publica desde aquí.</span></li>"
        f"<li>{icon('audit')}<span>Cada acceso y cada exportación quedan registrados.</span></li>"
        "</ul></div>"
        '<p class="motto">..And justice for all</p>'
        f'<svg class="grid-art" viewBox="0 0 176 176" aria-hidden="true">{art}</svg></section>'
        '<main class="auth-panel" id="contenido"><div class="auth-card">'
        "<h2>Iniciar sesión</h2>"
        '<p class="muted">Panel privado de investigación</p>'
        f"{alert}"
        '<form method="post" action="/admin/acceso" data-form="login" novalidate>'
        '<div class="field"><label for="cuenta">Cuenta</label>'
        '<input id="cuenta" name="email" type="email" autocomplete="username" required '
        'maxlength="254" autocapitalize="none" spellcheck="false" inputmode="email"></div>'
        '<div class="field"><label for="password">Contraseña</label><div class="password">'
        '<input id="password" name="password" type="password" autocomplete="current-password" '
        'required maxlength="128">'
        '<button type="button" data-action="reveal" aria-controls="password" aria-pressed="false" '
        "hidden>Mostrar</button></div></div>"
        '<button type="submit">Iniciar sesión</button></form>'
        '<p class="auth-foot">Sesión privada: cierre la sesión al terminar.</p>'
        "</div></main>"
    )
    return design.bare("Acceso", body, css="auth")


def forbidden() -> str:
    return design.bare(
        "Sin permiso",
        card(
            "Sin permiso",
            "<p>Esta cuenta no tiene el rol del panel de investigación. La sesión se cerró.</p>"
            '<p><a href="/admin/acceso">Volver al acceso</a></p>',
        ),
    )


def unavailable() -> str:
    return design.bare(
        "No disponible",
        card(
            "Base científica no disponible",
            "<p>No se pudo leer el estado de la campaña. Compruebe <code>up.sh status</code> en el "
            'servidor.</p><p><a href="/admin">Reintentar</a></p>',
        ),
    )


def section_unavailable(shell: Shell, active: str, title: str) -> str:
    return page(
        shell,
        active,
        title,
        notice(
            "<p><strong>Base científica no disponible.</strong> No se pudo leer el estado de la "
            "campaña. Compruebe <code>up.sh status</code> en el servidor.</p>",
            "bad",
        ),
    )


# --- 1. Overview --------------------------------------------------------------------------------


@dataclass(frozen=True)
class Pace:
    elapsed: int | None
    left: int | None
    average: float | None
    needed: float | None
    expected: float | None  # valid expected today on an even pace to the goal
    projected: float | None  # received at the deadline at the current average (operational)


def pace(snapshot: Snapshot, total: Progress, today: date) -> Pace:
    c = current_campaign(snapshot)
    if c is None or c.deadline < c.opens_on:
        return Pace(None, None, None, None, None, None)
    days = (c.deadline - c.opens_on).days + 1
    elapsed = max(1, min((today - c.opens_on).days + 1, days)) if today >= c.opens_on else 0
    left = max(0, (c.deadline - today).days + 1)
    average = total.received / elapsed if elapsed else None
    missing = max(0, total.goal - total.valid)
    needed = missing / left if left and missing else (0.0 if not missing else None)
    expected = total.goal * elapsed / days
    projected = total.received + average * left if average is not None else None
    return Pace(elapsed, left, average, needed, expected, projected)


def overview(
    shell: Shell, snapshot: Snapshot, daily: Sequence[tuple[str, int, int]], today: date
) -> str:
    total = progress(snapshot)
    p = pace(snapshot, total, today)
    c = current_campaign(snapshot)
    withdrawn = int(snapshot.counters.get("CNT-10", 0))
    missing = max(0, total.goal - total.valid)
    status = STATUS.get(c.status, c.status) if c else "Sin campaña"
    if c and c.reason:
        status += f" ({REASONS.get(c.reason, c.reason)})"
    goal_share = share(total.valid, total.goal)
    cards = "".join(
        (
            kpi(
                "Respuestas recibidas",
                number(total.received),
                "Admitidas desde la apertura.",
                tone="accent",
                hint="Contador CNT-06: toda respuesta admitida, aunque después se retire.",
            ),
            kpi(
                "Válidas provisionales",
                number(total.valid),
                "Guardadas tras los retiros.",
                tone="accent",
                hint="El N válido definitivo se fija al congelar la instantánea "
                "tras el cierre (RB-17).",
            ),
            kpi("Retiradas", number(withdrawn), "Retiros aplicados (CNT-10)."),
            kpi(
                "Meta alcanzada",
                percent(goal_share),
                f"{number(total.valid)} de {number(total.goal)} válidas · máximo {CAP} guardadas.",
                tone="ok" if missing == 0 else "",
            ),
            kpi("Faltan para la meta", number(missing), "Válidas provisionales pendientes."),
            kpi(
                "Días restantes",
                "—" if p.left is None else number(p.left),
                "Incluido hoy, hasta el plazo.",
            ),
            kpi(
                "Promedio diario",
                "—" if p.average is None else design.decimal(p.average),
                "Recibidas por día desde la apertura.",
            ),
            kpi(
                "Necesarias por día",
                "—"
                if p.needed is None
                else ("Meta alcanzada" if missing == 0 else design.decimal(p.needed)),
                "Para llegar a la meta en el plazo.",
            ),
            kpi(
                "Con organización confirmada",
                number(snapshot.with_organisation),
                f"{_pct(snapshot.with_organisation, snapshot.stored)} de las guardadas · "
                f"{number(snapshot.organisations)} organizaciones distintas.",
                hint="Respuestas que eligieron su organización en la lista del directorio.",
            ),
            kpi(
                "Estado de la campaña",
                status,
                f"{c.code} · {c.opens_on:%d/%m/%Y} – {c.deadline:%d/%m/%Y}" if c else "",
                tone="ok" if c and c.status == "open" else "warn",
            ),
        )
    )
    comparison = ""
    if p.expected is not None:
        gap = total.valid - p.expected
        comparison = (
            '<p class="stat-line">'
            f"<span>Real: <strong>{number(total.valid)}</strong> válidas</span>"
            f"<span>Esperado hoy con ritmo uniforme: <strong>{design.decimal(p.expected)}"
            "</strong></span>"
            f'<span>Diferencia: <strong class="{"ok" if gap >= 0 else "warn"}">'
            f"{'+' if gap >= 0 else ''}{design.decimal(gap)}</strong></span></p>"
        )
    projection = (
        notice(
            f"<p><strong>Estimación operativa, no un resultado científico:</strong> al promedio "
            f"actual de {design.decimal(p.average or 0)} por día se llegaría a unas "
            f"{number(round(p.projected))} recibidas al cierre (sin descontar retiros ni el límite "
            f"de {CAP}). Sirve solo para planificar la difusión.</p>",
            "warn",
        )
        if p.projected is not None and total.received > 0
        else ""
    )
    chart = design.progress_chart(
        daily,
        opens_on=c.opens_on if c else None,
        deadline=c.deadline if c else None,
        goal=total.goal,
    )
    daily_table = table(
        ("Día", "Recibidas ese día", "Acumulado"),
        ((day, number(new), number(cum)) for day, new, cum in reversed(list(daily)[-60:])),
        numeric=(1, 2),
        caption="Recepción por día (zona America/Guayaquil)",
    )
    body = (
        _profile_notice(snapshot)
        + _provisional(snapshot)
        + f'<div class="kpis">{cards}</div>'
        + '<div class="grid g2">'
        + card(
            "Progreso hacia la meta",
            comparison
            + chart
            + '<p class="small muted">Serie diaria que el panel registra (total acumulado por '
            "día). Las respuestas no guardan la hora: esta es la única serie temporal.</p>",
            eyebrow="Evolución acumulada",
        )
        + card(
            "Respuestas recibidas por día",
            design.daily_columns(daily)
            + f"<details><summary>Ver la tabla</summary>{daily_table}</details>",
            eyebrow="Ritmo diario",
        )
        + "</div>"
        + card(
            "Calendario de participación",
            design.calendar(daily)
            + '<p class="small muted">Intensidad por día (cuatro niveles); al pasar el cursor se '
            "ve el número de ese día.</p>",
            eyebrow="Agregado diario",
        )
        + projection
    )
    return page(
        shell,
        "overview",
        "Vista general",
        body,
        subtitle="Seguimiento ejecutivo de la campaña con cifras del sistema.",
    )


# --- 2. Participation -------------------------------------------------------------------------


def participation(shell: Shell, snapshot: Snapshot) -> str:
    c = {k: int(v) for k, v in snapshot.counters.items()}
    opened, consents, declined = c.get("CNT-01", 0), c.get("CNT-02", 0), c.get("CNT-03", 0)
    f1, f2 = c.get("CNT-04", 0), c.get("CNT-05", 0)
    eligible = max(0, consents - f1 - f2)
    received = c.get("CNT-06", 0)
    steps: tuple[tuple[str, int, int, str, str, str], ...] = (
        ("Aperturas de la hoja informativa", opened, opened, "", "", ""),
        ("Consentimientos", consents, opened, "de las aperturas", "", ""),
        ("Rechazos del consentimiento", declined, opened, "de las aperturas", "neg", ""),
        ("Exclusiones por edad (F1)", f1, consents, "de los consentimientos", "out", ""),
        (
            "Exclusiones por requisito laboral (F2)",
            f2,
            consents,
            "de los consentimientos",
            "out",
            "",
        ),
        (
            "Pasaron los requisitos",
            eligible,
            consents,
            "de los consentimientos",
            "",
            "Aproximado: consentimientos − F1 − F2.",
        ),
        ("Respuestas recibidas", received, eligible, "de quienes pasaron los requisitos", "", ""),
        ("Envíos rechazados por validación", c.get("CNT-09", 0), 0, "", "neg", ""),
        (
            "Duplicados rechazados",
            c.get("CNT-07", 0),
            0,
            "",
            "neg",
            "Reintentos del mismo envío; no son personas distintas.",
        ),
        ("Rechazadas tras el límite", c.get("CNT-11", 0), 0, "", "neg", ""),
        ("Rechazadas tras el plazo", c.get("CNT-12", 0), 0, "", "neg", ""),
        ("Retiros aplicados", c.get("CNT-10", 0), received, "de las recibidas", "out", ""),
    )
    top = max(opened, max((n for _, n, *_ in steps), default=0), 1)
    items = []
    for name, n, base, of, css, note in steps:
        rate = f"{_pct(n, base)} {of}" if of else ("—" if base == 0 and of == "" and n >= 0 else "")
        if name.startswith("Aperturas"):
            rate = "base"
        extra = f'<span class="hb-note">{e(note)}</span>' if note else ""
        items.append(
            f'<li class="{css}"><span>{e(name)}{extra}</span>'
            '<svg viewBox="0 0 100 22" preserveAspectRatio="none" aria-hidden="true">'
            f'<rect class="track" width="100" height="22"></rect>'
            f'<rect class="fill" width="{min(100.0, n * 100 / top):.2f}" height="22"></rect></svg>'
            f'<span class="n">{number(n)}</span><span class="rate">{e(rate)}</span></li>'
        )
    body = (
        notice(
            "<p>Son <strong>eventos registrados</strong>, no personas únicas: una misma persona "
            "puede abrir la hoja varias veces o volver a empezar, y el sitio no usa cookies de "
            "seguimiento, identificadores persistentes ni servicios externos para distinguirlas. "
            "La diferencia entre dos pasos no es un abandono individual comprobado.</p>"
        )
        + card(
            "Embudo de participación",
            f'<ul class="funnel">{"".join(items)}</ul>'
            '<p class="small muted">Cada proporción indica su denominador. Las respuestas '
            "parciales no se guardan (todo se envía al final). Las barras están a escala de las "
            "aperturas.</p>",
            eyebrow="Contadores agregados",
        )
        + card(
            "Denominadores",
            table(
                ("Proporción", "Numerador", "Denominador", "Valor"),
                (
                    ("Consentimiento", "Consentimientos", "Aperturas", _pct(consents, opened)),
                    ("Rechazo", "Rechazos", "Aperturas", _pct(declined, opened)),
                    ("Exclusión por edad", "F1", "Consentimientos", _pct(f1, consents)),
                    ("Exclusión laboral", "F2", "Consentimientos", _pct(f2, consents)),
                    ("Envío", "Recibidas", "Pasaron los requisitos", _pct(received, eligible)),
                    (
                        "Retiro",
                        "Retiros aplicados",
                        "Recibidas",
                        _pct(c.get("CNT-10", 0), received),
                    ),
                ),
                numeric=(3,),
            ),
            eyebrow="Cómo se calcula",
        )
    )
    return page(
        shell,
        "participation",
        "Participación",
        body,
        subtitle="Embudo del cuestionario a partir de contadores, sin rastrear personas.",
    )


# --- 3. Questionnaire results --------------------------------------------------------------------


TIP_APL = "N menos «no aplica» y los saltos del instrumento: base de los porcentajes."
TIP_SUS = "Respuestas con una opción: sin no sabe, prefiere no responder, omisión ni no alcanzada."


def _state_rows(dist: Distribution) -> list[Bar]:
    out = [
        Bar(STATE_NAMES.get(r.code, (r.label, ""))[0], r.n, r.share, "state") for r in dist.missing
    ]
    out += [
        Bar(STATE_NAMES.get(r.code, (r.label, ""))[0] + " (sobre N)", r.n, r.share, "applicability")
        for r in dist.applicability
    ]
    return out


def question_card(dist: Distribution, view: str) -> str:
    q = dist.question
    head = (
        f'<p class="eyebrow">{e(q.item)} · {e(q.variable)}</p>'
        f"<h3>{e(q.title)} {badge('Provisional', 'warn')}</h3>"
        f'<p class="small">«{e(q.prompt)}»</p>'
    )
    stats = (
        '<p class="stat-line">'
        f"<span>N <strong>{number(dist.total)}</strong>{tip('Todas las respuestas guardadas.')}"
        "</span>"
        f"<span>N aplicable <strong>{number(dist.n_apl)}</strong>"
        f"{tip(TIP_APL)}</span>"
        f"<span>N sustantivo <strong>{number(dist.n_sus)}</strong>{tip(TIP_SUS)}</span></p>"
    )
    if dist.total == 0:
        none = empty("Aún no hay respuestas.")
        return f'<article class="card" id="q-{e(q.variable)}">{head}{stats}{none}</article>'
    secondary = "Entre sustantivas" if not q.multi else "Entre quienes marcaron"
    if view == "tabla":
        rows = [(r.label, number(r.n), percent(r.share), percent(r.secondary)) for r in dist.values]
        rows += [
            (STATE_NAMES.get(r.code, (r.label, ""))[0], number(r.n), percent(r.share), "—")
            for r in dist.missing
        ]
        rows += [
            (
                STATE_NAMES.get(r.code, (r.label, ""))[0] + " (sobre N)",
                number(r.n),
                percent(r.share),
                "—",
            )
            for r in dist.applicability
        ]
        content = table(
            ("Opción", "Respuestas", "% sobre N aplicable", secondary), rows, numeric=(1, 2, 3)
        )
    else:
        content = bars(
            [Bar(r.label, r.n, r.share) for r in dist.values] + _state_rows(dist),
            scale=max(dist.n_apl, dist.total, 1),
        )
    provenance = ""
    if dist.provenance:
        provenance = '<p class="small muted">Procedencia (sobre N)</p>' + bars(
            [Bar(r.label, r.n, r.share, "provenance") for r in dist.provenance],
            scale=max(dist.total, 1),
        )
    small = (
        f'<p class="small warn">Base menor que {THRESHOLD}: porcentajes inestables, solo para '
        "seguimiento interno.</p>"
        if dist.small
        else ""
    )
    method = "".join(f"<p>{e(t)}</p>" for t in (q.condition, q.note) if t)
    states = "".join(
        f"<li><strong>{e(name)}</strong>: {e(text)}</li>" for name, text in STATE_NAMES.values()
    )
    details = (
        '<details><summary>Información metodológica</summary><div class="small">'
        f"{method}<p>Porcentajes de las opciones sobre N aplicable; la columna secundaria, entre "
        "respuestas sustantivas. «No aplica» y los saltos se cuentan sobre N. Una omisión nunca "
        f"se cuenta como respuesta negativa.</p><ul>{states}</ul>"
        f"<p>Diccionario {e(DICTIONARY)}.</p></div></details>"
    )
    return (
        f'<article class="card" id="q-{e(q.variable)}">{head}{stats}{content}{provenance}{small}'
        f"{details}</article>"
    )


def results(
    shell: Shell,
    snapshot: Snapshot,
    names: Mapping[str, str],
    occupations: Mapping[str, str] | None,
    dimension: str,
    view: str,
) -> str:
    dists = distributions(snapshot, names, occupations)
    dimension = dimension if dimension in DIMENSION_KEYS else DIMENSION_KEYS[0]
    view = "tabla" if view == "tabla" else "grafico"
    tabs = "".join(
        f'<a href="/admin/resultados?dimension={key}&amp;vista={view}"'
        f"{' aria-current="page"' if key == dimension else ''}>{e(title)}</a>"
        for key, title, _vars in SECTIONS
    )
    toggle = (
        '<div class="segmented" role="group" aria-label="Representación">'
        + "".join(
            f'<a href="/admin/resultados?dimension={dimension}&amp;vista={key}"'
            f"{' aria-current="true"' if key == view else ''}>{label}</a>"
            for key, label in (("grafico", "Gráfico"), ("tabla", "Tabla"))
        )
        + "</div>"
    )
    variables = next(v for key, _t, v in SECTIONS if key == dimension)
    cards = "".join(question_card(dists[v], view) for v in variables if v in dists)
    body = (
        _profile_notice(snapshot)
        + notice(
            "<p>Una variable cada vez, nunca cruzadas; recuentos exactos solo en este panel. Los "
            "estados (no sabe, prefiere no responder, omisión, no alcanzada, no aplica y salto) se "
            "muestran aparte y nunca como respuestas.</p>"
        )
        + f'<nav class="tabs" aria-label="Dimensiones">{tabs}</nav>'
        + f'<div class="grid g2">{cards}</div>'
    )
    return page(
        shell,
        "results",
        "Resultados del cuestionario",
        body,
        subtitle=f"{len(QUESTIONS)} preguntas cerradas de S1, por dimensión.",
        actions=toggle,
    )


# --- 5. Neutrosophic laboratory -----------------------------------------------------------------


def _indicator(ind: Indicator) -> str:
    d = ind.definition
    segments = (
        Segment("V · se cumple según lo declarado", ind.v, "v"),
        Segment("F · no se cumple según lo declarado", ind.f, "f"),
        Segment("I · no sabe o prefiere no responder", ind.unknown, "iu"),
        Segment("I · omisión (en blanco o no alcanzada)", ind.omitted, "io"),
        Segment("NAp · no aplica (fuera de la base)", ind.nap, "nap"),
    )
    measures: tuple[tuple[str, str], ...]
    neutro: tuple[tuple[str, str], ...]
    if ind.sufficient:
        low, high = ind.limits or (None, None)
        limits = (
            f"{percent(low)} – {percent(high)}" if ind.limits is not None else "No se aplica (T-15)"
        )
        conventional = percent(ind.conventional) if ind.conventional is not None else INSUFFICIENT
        measures = (
            ("Proporción principal (V sobre N aplicable)", percent(ind.over_apl(ind.v))),
            ("Comparación convencional (V entre respuestas determinadas)", conventional),
            ("Cobertura (V + F sobre N aplicable)", percent(ind.over_apl(ind.n_det))),
            ("Indeterminación declarada (sobre N aplicable)", percent(ind.over_apl(ind.unknown))),
            ("Omisiones (sobre N aplicable)", percent(ind.over_apl(ind.omitted))),
            ("Límites de sensibilidad SA-03 (supuestos extremos)", limits),
        )
        neutro = (
            ("T · evidencia favorable", percent(ind.over_apl(ind.v))),
            ("I · indeterminación", percent(ind.over_apl(ind.indeterminate))),
            ("F · evidencia desfavorable", percent(ind.over_apl(ind.f))),
        )
    else:
        measures = ((f"Base N aplicable = {ind.n_apl} (menor que {THRESHOLD})", INSUFFICIENT),)
        neutro = (("T, I y F", INSUFFICIENT),)
    facts = (
        f'<dl class="kv"><dt>Definición operacional</dt><dd>{e(d.title)}: {e(d.reading)}.</dd>'
        f"<dt>Regla de derivación</dt><dd><code>{e(d.rule)}</code></dd>"
        f"<dt>Denominador</dt><dd>N aplicable = {number(ind.n_apl)} (N = {number(ind.total)} "
        f"menos {number(ind.nap)} no aplicables)</dd>"
        f"<dt>Respuestas sustantivas</dt><dd>{number(ind.n_det)} (V + F)</dd>"
        f"<dt>Indeterminación declarada</dt><dd>{number(ind.unknown)}</dd>"
        f"<dt>Omisiones</dt><dd>{number(ind.omitted)}</dd>"
        f"<dt>No aplicabilidad</dt><dd>{number(ind.nap)}</dd></dl>"
    )
    note = f'<p class="small muted">{e(d.note)}</p>' if d.note else ""
    measure_table = table(
        ("Medida descriptiva", "Valor"), measures, numeric=(1,), caption="Medidas descriptivas"
    )
    neutro_table = table(("Componente", "Sobre N aplicable"), neutro, numeric=(1,))
    return (
        f'<article class="card" id="ind-{e(d.code)}"><p class="eyebrow">{e(d.code)}</p>'
        f"<h3>{e(d.title)} {badge('Exploratorio', 'muted')}</h3>{note}"
        + design.stacked(segments, label=f"Clases de {d.code}")
        + facts
        + measure_table
        + "<details><summary>Lectura neutrosófica experimental (no es una probabilidad ni una "
        f"medida validada)</summary>{neutro_table}</details></article>"
    )


def laboratory(shell: Shell, snapshot: Snapshot) -> str:
    inds = indicators(snapshot.marginals, snapshot.classes, snapshot.stored)
    pending = "".join(
        f'<article class="card"><p class="eyebrow">{e(code)}</p><h3>{e(title)} '
        f'{badge("No disponible", "bad")}</h3><p class="small muted">Derivación no revisada '
        "para S1 v0.4: el código «servicios sin factura acordada» no está en su regla. Queda sin "
        "calcular hasta su revisión y aprobación.</p></article>"
        for code, title in NOT_REVIEWED
    )
    body = (
        _profile_notice(snapshot)
        + notice(
            "<p><strong>Exploratorio y provisional.</strong> Clases de las derivaciones aprobadas "
            "del protocolo (§7.3), contadas sobre las respuestas guardadas. Son declaraciones de "
            "participantes, no hechos comprobados ni infracciones. Sin intervalos de confianza ni "
            "inferencia poblacional (§13.7). La lectura T, I y F (§14) es experimental: la función "
            "formal está pendiente (RF-39, ADR-0034, APO-07 y APO-08) y no se sustituye aquí. Sin "
            "puntuaciones, sin clasificaciones de organizaciones y sin publicación.</p>",
            "exp",
        )
        + '<div class="grid g2">'
        + "".join(_indicator(i) for i in inds)
        + pending
        + "</div>"
    )
    return page(
        shell,
        "lab",
        "Laboratorio neutrosófico",
        body,
        subtitle="Componentes de evidencia E1 a E4 y configuraciones CD-3 a CD-5.",
    )


# --- 6. Data quality ---------------------------------------------------------------------------


def _count(rows: Sequence[Any], codes: Sequence[str]) -> int:
    return sum(r.n for r in rows if r.code in codes)


def quality(
    shell: Shell,
    snapshot: Snapshot,
    names: Mapping[str, str],
    occupations: Mapping[str, str] | None,
) -> str:
    dists = distributions(snapshot, names, occupations)
    rows = []
    coverage = []
    for q in QUESTIONS:
        d = dists[q.variable]
        unknown = _count(d.missing, ("NS", "PNR"))
        omitted = _count(d.missing, ("OM", "AB"))
        na = _count(d.applicability, ("NA", "SE"))
        rows.append(
            (
                f"{q.item} · {q.variable}",
                q.title,
                number(d.total),
                number(d.n_apl),
                number(d.n_sus),
                _pct(d.n_sus, d.n_apl),
                _pct(unknown, d.n_apl),
                _pct(omitted, d.n_apl),
                _pct(na, d.total),
            )
        )
        coverage.append(Bar(f"{q.variable} · {q.title}", d.n_sus, share(d.n_sus, d.n_apl)))
    c = snapshot.counters
    territorial = dists["V02"]
    organisation = snapshot.with_organisation
    cards = "".join(
        (
            kpi("Respuestas guardadas", number(snapshot.stored), "Base de la calidad."),
            kpi(
                "Rechazadas por validación",
                number(int(c.get("CNT-09", 0))),
                "Envíos que no cumplían el instrumento.",
                hint="Nunca se guardan.",
            ),
            kpi(
                "Duplicados rechazados",
                number(int(c.get("CNT-07", 0))),
                "Reenvíos del mismo envío.",
            ),
            kpi(
                "Provincia disponible",
                _pct(territorial.n_sus, territorial.total),
                f"{number(territorial.n_sus)} con provincia declarada.",
            ),
            kpi(
                "Organización vinculada",
                _pct(organisation, snapshot.stored),
                f"{number(organisation)} eligieron su organización en el directorio.",
            ),
        )
    )
    body = (
        _profile_notice(snapshot)
        + notice(
            "<p>Indicadores <strong>agregados</strong> de completitud. No hay indicadores "
            "individuales de fraude, credibilidad ni veracidad, y ninguna respuesta válida se "
            "descarta por criterios nuevos.</p>"
        )
        + f'<div class="kpis">{cards}</div>'
        + card(
            "Respuesta sustantiva por pregunta",
            bars(coverage, scale=max(snapshot.stored, 1))
            + '<p class="small muted">Porcentaje de respuestas sustantivas sobre N aplicable.</p>',
            eyebrow="Cobertura del instrumento",
        )
        + card(
            "Completitud por pregunta",
            table(
                (
                    "Pregunta",
                    "Título",
                    "N",
                    "N aplicable",
                    "N sustantivo",
                    "% sustantivo",
                    "% no sabe o no responde",
                    "% omisión o no alcanzada",
                    "% no aplica o salto",
                ),
                rows,
                numeric=(2, 3, 4, 5, 6, 7, 8),
            )
            + '<p class="small muted">Omisión y no alcanzada sobre N aplicable; no aplica y '
            "saltos sobre N.</p>",
            eyebrow="Tabla",
        )
    )
    return page(
        shell,
        "quality",
        "Calidad de datos",
        body,
        subtitle="Completitud y cobertura del instrumento, siempre en agregado.",
    )


# --- 7. Territory and organisations ----------------------------------------------------------


def pixel_map(
    pixmap: Mapping[str, Any] | None,
    counts: Mapping[str, int],
    names: Mapping[str, str] | None = None,
) -> str:
    """Provinces of the DPA 2026 pixel map (custody file, INEC cartography) shaded by count."""
    if not pixmap or pixmap.get("format") != "THEMIS-PIXMAP v1":
        return empty("Mapa no montado en el panel: se muestra la tabla.")
    national = pixmap.get("national") or {}
    legend = national.get("legend") or []
    grid = national.get("rows") or []
    if not legend or not grid:
        return empty("Mapa no disponible.")
    names = names or {}
    inset = pixmap.get("inset") or {}
    inset_rows = [str(r) for r in inset.get("rows") or []]
    inset_legend = inset.get("legend") or []
    if isinstance(inset_legend, str):
        inset_legend = [inset_legend]
    codes = [str(c) for c in (*legend, *inset_legend)]
    top = max((counts.get(code, 0) for code in codes), default=0) or 1

    def level(code: str) -> int:
        n = counts.get(code, 0)
        return 0 if n == 0 else min(4, 1 + (n * 4 - 1) // top)

    def runs(rows: Sequence[str], legend_: Sequence[str], dx: int, dy: int) -> str:
        out = []
        for y, row in enumerate(rows):
            x = 0
            while x < len(row):
                ch = row[x]
                start = x
                while x < len(row) and row[x] == ch:
                    x += 1
                index = ord(ch) - ord("A")
                if 0 <= index < len(legend_):
                    code = str(legend_[index])
                    label = f"{names.get(code, code)}: {counts.get(code, 0)}"
                    out.append(
                        f'<rect class="c{level(code)}" x="{start + dx}" y="{y + dy}" '
                        f'width="{x - start}" height="1"><title>{e(label)}</title></rect>'
                    )
        return "".join(out)

    # Galápagos goes in its own framed box to the left, never over the mainland grid.
    inset_w = max((len(r) for r in inset_rows), default=0)
    dx = inset_w + 3 if inset_rows else 0
    width = dx + max(len(str(r)) for r in grid)
    height = max(len(grid), len(inset_rows))
    frame = (
        f'<rect class="inset-frame" x="-0.5" y="-0.5" width="{inset_w + 1}" '
        f'height="{len(inset_rows) + 1}"></rect>'
        if inset_rows
        else ""
    )
    inset_svg = runs(inset_rows, inset_legend, 0, 0) if inset_rows else ""
    legend_html = "".join(
        f'<li><span class="swatch map-l{i}" aria-hidden="true"></span>{e(text)}</li>'
        for i, text in ((0, "Sin respuestas"), (1, "Menos"), (4, f"Más (máximo {top})"))
    )
    return (
        f'<svg class="map" viewBox="-1 -1 {width + 2} {height + 2}" role="img" '
        'aria-label="Mapa de respuestas por provincia (la tabla da las cifras)" '
        f'shape-rendering="crispEdges">{frame}{inset_svg}{runs(grid, legend, dx, 0)}</svg>'
        f'<ul class="legend inline">{legend_html}</ul>'
        f'<p class="map-note">{e(str(pixmap.get("attribution", ""))[:600])}</p>'
    )


def territory(
    shell: Shell,
    snapshot: Snapshot,
    names: Mapping[str, str],
    occupations: Mapping[str, str] | None,
    pixmap: Mapping[str, Any] | None,
) -> str:
    dists = distributions(snapshot, names, occupations)
    provinces = dict(snapshot.marginals.get("V02", {}))
    body = (
        _profile_notice(snapshot)
        + notice(
            "<p>Solo agregados de una variable cada vez, sin cruces. La vinculación con el "
            'directorio está en <a href="/admin/organizaciones">Organizaciones vinculadas</a>.</p>'
        )
        + '<div class="grid g2">'
        + card(
            "Respuestas por provincia",
            pixel_map(pixmap, provinces, names) + _dist_bars(dists["V02"]),
            eyebrow="V02 · lugar de trabajo",
        )
        + card(
            "Actividad económica del trabajo", _dist_bars(dists["V03"]), eyebrow="V03 · grupo CIIU"
        )
        + "</div>"
    )
    return page(
        shell,
        "territory",
        "Territorio",
        body,
        subtitle="Distribución territorial y actividad del trabajo, en agregado.",
    )


def _dist_bars(d: Distribution) -> str:
    if d.total == 0:
        return empty("Aún no hay respuestas.")
    return bars(
        [Bar(r.label, r.n, r.share) for r in d.values] + _state_rows(d), scale=max(d.total, 1)
    )


def _provenance_bars(d: Distribution) -> str:
    if not d.provenance:
        return ""
    return '<p class="small muted">Procedencia (sobre N)</p>' + bars(
        [Bar(r.label, r.n, r.share, "provenance") for r in d.provenance], scale=max(d.total, 1)
    )


# 059: what the module may show and what the accepted protocol keeps closed. Each reason names
# the rule; the page never offers a control for a closed element.
BLOCKED_REASON_KEY = (
    "Necesita la clave de la referencia y leer organisation_ref: ninguna cuenta la lee "
    "(ADR-0031 D31-05, ADR-0036) y la clave se custodia sin conexión (R-14). La hoja P-v1.0 "
    "dice que THEMIS no guarda el nombre ni el RUC."
)
ORGANISATION_SCOPE: tuple[tuple[str, bool, str], ...] = (
    (
        "Respuestas vinculadas y organizaciones distintas",
        True,
        "Recuentos agregados de r0012, sin referencias ni nombres.",
    ),
    (
        "Tipo de organización y actividad registrada",
        True,
        "Distribuciones de V18 y V20 con su procedencia, una variable cada vez.",
    ),
    (
        "Estado de vinculación de cada cuestionario",
        True,
        "En Microdatos, a partir de V18 y P18, que la persona ya envió (ADR-0036).",
    ),
    ("Nombre o razón social", False, BLOCKED_REASON_KEY),
    ("RUC de la organización", False, BLOCKED_REASON_KEY),
    ("Provincia de la organización", False, BLOCKED_REASON_KEY),
    ("Enlace a la ficha del directorio", False, BLOCKED_REASON_KEY),
    (
        "Buscador y paginación de organizaciones vinculadas",
        False,
        "No hay lista de organizaciones vinculadas que buscar sin la clave (ADR-0031 D31-05).",
    ),
    (
        "Participaciones por organización",
        False,
        "Agrupar por referencia exige una función nueva sobre organisation_ref (ADR-0031 "
        "D31-05) y los criterios de divulgación por organización (PIL-13), sin aprobar.",
    ),
    (
        "Indicadores laborales por organización",
        False,
        "Requieren una autorización de fase, una revisión de la ERS (RB-08, RB-13, RB-19) y un "
        "ADR (AGENTS.md §4.8), además de PIL-13.",
    ),
)


def organisations(
    shell: Shell,
    snapshot: Snapshot,
    names: Mapping[str, str],
    occupations: Mapping[str, str] | None,
) -> str:
    """059: linkage with the directory, in aggregate only; never a name, RUC or reference."""
    dists = distributions(snapshot, names, occupations)
    linked, distinct = snapshot.with_organisation, snapshot.organisations
    # The most responses one organisation can hold, from the two totals alone: if it stays
    # below the threshold, no organisation can reach it (no function over the reference needed).
    ceiling = linked - distinct + 1 if distinct else 0
    if distinct == 0:
        reach = "Aún no hay respuestas vinculadas."
    elif ceiling < THRESHOLD:
        reach = f"Ninguna organización puede tener {THRESHOLD} o más participaciones."
    else:
        reach = (
            f"Alguna organización podría tener {THRESHOLD} o más participaciones; saber cuál "
            "exige una función que el protocolo no autoriza."
        )
    scope_rows = [
        (
            item,
            badge("Disponible", "ok") if allowed else badge("Bloqueado", "bad"),
            reason,
        )
        for item, allowed, reason in ORGANISATION_SCOPE
    ]
    body = (
        _profile_notice(snapshot)
        + notice(
            "<p><strong>Solo agregados.</strong> La base guarda de cada organización un código "
            "protegido (HMAC de un solo sentido) aparte de las respuestas, nunca su nombre ni su "
            "RUC. Este módulo no lee ese código ni muestra qué persona respondió sobre qué "
            "organización, y no publica nada: los resultados por organización necesitan "
            "controles de privacidad aprobados (hoja P-v1.0).</p>"
        )
        + '<div class="kpis">'
        + kpi(
            "Respuestas vinculadas",
            number(linked),
            f"{_pct(linked, snapshot.stored)} de las guardadas.",
            tone="accent",
            hint="Respuestas que eligieron su organización en el listado del directorio.",
        )
        + kpi("Organizaciones distintas", number(distinct), "Vinculadas al directorio.")
        + kpi(
            "Máximo posible en una organización",
            number(ceiling) if distinct else "—",
            reach,
            tone="ok" if distinct and ceiling < THRESHOLD else "",
            hint="Respuestas vinculadas menos organizaciones distintas, más una.",
        )
        + "</div>"
        + '<div class="grid g2">'
        + card(
            "Tipo de organización",
            _dist_bars(dists["V18"]) + _provenance_bars(dists["V18"]),
            eyebrow="V18 · Q16 · todas las respuestas",
        )
        + card(
            "Actividad registrada de la organización",
            _dist_bars(dists["V20"]) + _provenance_bars(dists["V20"]),
            eyebrow="V20 · grupo CIIU · todas las respuestas",
        )
        + "</div>"
        + '<p class="small muted">Tipo y actividad se cuentan sobre todas las respuestas, una '
        "variable cada vez: limitarlos a las vinculadas sería un cruce con P18.</p>"
        + card(
            "Qué muestra este módulo y qué queda bloqueado",
            table(("Elemento", "Estado", "Motivo"), scope_rows, raw=(1,))
            + '<p class="small muted">Desbloquear un elemento exige una decisión nueva del '
            "responsable, un ADR que sustituya la regla citada y, si la hoja P-v1.0 no lo "
            "cubre, una versión nueva de la hoja para quienes participen después. Nunca se "
            "aplica de forma retroactiva a las respuestas ya recibidas.</p>",
            eyebrow="Alcance (059)",
        )
    )
    return page(
        shell,
        "organisations",
        "Organizaciones vinculadas",
        body,
        subtitle="Vinculación con el directorio, en agregado y sin identificar organizaciones.",
    )


# --- 8. Scientific exports -------------------------------------------------------------------


MICRODATA_COMMANDS = (
    (
        "cmd-tunnel",
        "Túnel al panel (desde su computadora)",
        "ssh -L 13270:127.0.0.1:13270 <servidor>",
    ),
    (
        "cmd-export",
        "Exportación cifrada (en el servidor, por SSH)",
        "cd ~/themis && set -a && . ~/themis-pilot.env && set +a && "
        "sh deploy/pilot-s1/up.sh microdata-export",
    ),
    ("cmd-status", "Vigencia de las exportaciones", "sh deploy/pilot-s1/up.sh microdata-status"),
    (
        "cmd-decrypt",
        "Descifrar en Windows (Git para Windows)",
        "& 'C:\\Program Files\\Git\\usr\\bin\\gpg.exe' --decrypt --output microdatos.csv "
        "<archivo>.csv.gpg",
    ),
)


def _command(ident: str, title: str, command: str) -> str:
    return (
        f'<p class="small muted">{e(title)}</p><pre class="command" id="{e(ident)}">{e(command)}'
        '</pre><p><button class="secondary" type="button" data-action="copy" '
        f'data-target="{e(ident)}" hidden>Copiar el comando</button></p>'
    )


def exports(
    shell: Shell,
    snapshot: Snapshot,
    panel_exports: Sequence[tuple[str, str, str]],
    microdata_exports: Sequence[Export] | None,
) -> str:
    aggregate = (
        "<p>CSV con los totales, todas las distribuciones de una variable cada vez (con sus "
        "estados y la procedencia) y las clases de los componentes de evidencia. Celdas menores "
        f"de {THRESHOLD} suprimidas, con supresión complementaria por tabla. Identifica el "
        f"instrumento y el diccionario ({e(DICTIONARY)}). Nunca contiene respuestas, códigos ni "
        "referencias de organización. Cada exportación queda auditada con su SHA-256.</p>"
        '<form method="post" action="/admin/exportar">'
        f'<input type="hidden" name="csrf" value="{e(shell.csrf)}">'
        f'<button type="submit">{icon("exports")}Exportar agregados (CSV)</button></form>'
    )
    documents = (
        '<ul class="small">'
        '<li><a href="/admin/exportaciones/diccionario.csv">Diccionario de variables (CSV)</a>: '
        "columnas, preguntas, códigos, etiquetas y estados. Sin ninguna respuesta.</li>"
        '<li><a href="/admin/informe">Informe exploratorio imprimible</a>: portada, alcance, '
        "progreso y resultados descriptivos con supresión; se guarda como PDF desde el navegador, "
        "sin servicios externos.</li></ul>"
        '<p class="small muted">Denominadores, versiones del instrumento y procedencia van dentro '
        "del CSV agregado y del informe.</p>"
    )
    history = table(
        ("Fecha (UTC)", "Cuenta", "SHA-256"),
        ((when, who, sha[:16] + "…") for when, who, sha in panel_exports),
        caption="Últimas exportaciones agregadas",
        empty_text="Ninguna exportación agregada todavía.",
    )
    if microdata_exports is None:
        micro = notice(
            "<p>La exportación de microdatos está reservada al investigador responsable "
            "(hoja P-v1.0) y no está habilitada para esta cuenta.</p>"
        )
    else:
        micro_rows = [
            (
                x.id,
                x.occurred_at.strftime("%Y-%m-%d %H:%M UTC"),
                x.account,
                number(x.rows),
                f'<code class="hash">{e(x.digest)}</code>',
                badge("Obsoleta: destruya sus copias", "bad")
                if x.obsolete
                else badge("Vigente", "ok"),
            )
            for x in microdata_exports
        ]
        micro = (
            notice(
                "<p>Solo por SSH, nunca desde el navegador: CSV y diccionario cifrados con gpg "
                "(AES-256) con una frase que usted escribe y que no se guarda. El CSV en claro no "
                "toca el disco. <strong>Un retiro aplicado después deja obsoleta la exportación:"
                "</strong> destruya todas sus copias y genere otra.</p>",
                "warn",
            )
            + table(
                ("N.º", "Generada", "Cuenta", "Respuestas", "SHA-256 del CSV", "Vigencia"),
                micro_rows,
                numeric=(3,),
                raw=(4, 5),
                caption="Exportaciones selladas",
                empty_text="Ninguna exportación de microdatos todavía.",
            )
            + "".join(_command(*c) for c in MICRODATA_COMMANDS)
        )
    body = (
        '<div class="grid g2">'
        + card("Agregados", aggregate, eyebrow="Tablas descriptivas")
        + card("Documentación e informes", documents, eyebrow="Para el análisis y los artículos")
        + "</div>"
        + card("Historial", history, eyebrow="Auditoría de exportaciones")
        + card("Microdatos cifrados", micro, eyebrow="Procedimiento autorizado")
    )
    return page(
        shell,
        "exports",
        "Exportaciones científicas",
        body,
        subtitle="Agregados con supresión, documentación y el procedimiento de microdatos.",
    )


# --- Printable report ------------------------------------------------------------------------


def report(
    snapshot: Snapshot,
    names: Mapping[str, str],
    occupations: Mapping[str, str] | None,
    now: datetime,
    today: date,
) -> str:
    """Exploratory report from suppressed aggregates only, laid out for A4 (print to PDF)."""
    total = progress(snapshot)
    c = current_campaign(snapshot)
    p = pace(snapshot, total, today)
    dists = distributions(snapshot, names, occupations)
    instruments = ", ".join(sorted({v for x in snapshot.campaigns for v in x.instruments})) or "—"
    sections = []
    for _key, title, variables in SECTIONS:
        blocks = []
        for v in variables:
            d = dists.get(v)
            if d is None:
                continue
            rows = [(r.label, r.n) for r in (*d.values, *d.missing, *d.applicability)]
            cells = suppress(rows)
            blocks.append(
                f'<section class="report-q"><h3>{e(d.question.item)} · {e(d.question.title)}</h3>'
                f'<p class="small">«{e(d.question.prompt)}»</p>'
                + table(("Categoría", "Respuestas"), cells, numeric=(1,))
                + "</section>"
            )
        sections.append(
            f'<section class="report-dim"><h2>{e(title)}</h2>{"".join(blocks)}</section>'
        )
    progress_rows = suppress(
        [("Recibidas", total.received), ("Válidas provisionales", total.valid)]
    )
    body = (
        '<div class="report">'
        f'<p class="no-print"><button type="button" data-action="print" hidden>{icon("print")}'
        'Imprimir o guardar como PDF</button> <a href="/admin/exportaciones">Volver al panel</a> '
        '<span class="small muted">Use también Ctrl+P: el diseño se ajusta a A4.</span></p>'
        f'<section class="cover">{design.logo("logo", "THEMIS")}'
        "<h1>Informe exploratorio de la campaña</h1>"
        '<p class="lead">Estudio sobre condiciones de trabajo en Ecuador</p>'
        f'<dl class="kv"><dt>Campaña</dt><dd>{e(c.code if c else "—")} '
        f"({e(STATUS.get(c.status, c.status) if c else '—')})</dd>"
        f"<dt>Periodo</dt><dd>{e(f'{c.opens_on:%d/%m/%Y} – {c.deadline:%d/%m/%Y}' if c else '—')}"
        f"</dd><dt>Instrumento</dt><dd>{e(instruments)}</dd>"
        f"<dt>Diccionario</dt><dd>{e(DICTIONARY)}</dd>"
        f"<dt>Perfil</dt><dd>{e(PROFILES.get(snapshot.profile, snapshot.profile))}</dd>"
        f"<dt>Generado</dt><dd>{e(now.astimezone(UTC).strftime('%Y-%m-%d %H:%M UTC'))}</dd></dl>"
        "</section>"
        '<section class="report-dim"><h2>Alcance y limitaciones</h2>'
        "<ul><li>Resultados <strong>provisionales y descriptivos</strong> de una muestra "
        "voluntaria y no probabilística: sin inferencia poblacional ni intervalos de "
        "confianza.</li>"
        f"<li>Celdas menores de {THRESHOLD} suprimidas («&lt;{THRESHOLD}») con supresión "
        "complementaria por tabla; sin porcentajes para no revelar celdas suprimidas.</li>"
        "<li>Una variable cada vez, nunca cruzadas. Las omisiones y los saltos no son respuestas "
        "negativas.</li><li>El N válido definitivo se fija sobre la instantánea congelada tras el "
        "cierre (RB-17). Los componentes neutrosóficos no se incluyen: son exploratorios y "
        "privados.</li></ul></section>"
        '<section class="report-dim"><h2>Progreso</h2>'
        + table(("Concepto", "Valor"), progress_rows, numeric=(1,))
        + f'<p class="small">Meta: {number(total.goal)} válidas. Días restantes: '
        f"{'—' if p.left is None else number(p.left)}.</p></section>" + "".join(sections) + "</div>"
    )
    return design.bare("Informe exploratorio", body, css="print-report")


# --- 9. Withdrawals ----------------------------------------------------------------------------


def withdrawals(shell: Shell, snapshot: Snapshot, journal: JournalState) -> str:
    applied = int(snapshot.counters.get("CNT-10", 0))
    cards = "".join(
        (
            kpi(
                "Pendientes de aplicar",
                number(snapshot.withdrawals_pending),
                "Solicitudes recibidas aún sin aplicar.",
                tone="warn" if snapshot.withdrawals_pending else "ok",
            ),
            kpi("Retiros aplicados", number(applied), "Respuestas eliminadas (CNT-10)."),
            kpi(
                "Diario de retiro",
                f"{number(journal.entries)} entradas" if journal.present else "No montado",
                f"{number(journal.open_intents)} intenciones sin aplicar."
                if journal.present
                else "El panel no ve el diario.",
                tone="bad" if journal.present and journal.open_intents else "",
            ),
        )
    )
    body = f'<div class="kpis">{cards}</div>' + card(
        "Cómo se aplican",
        "<p>Los retiros se aplican en el servidor con <code>sh deploy/pilot-s1/up.sh "
        "withdraw</code>, por la tarea diaria configurada (03:00 UTC, 22:00 en "
        f"{ZONE_NOTE}) o a mano. Cada aplicación queda en el diario, que se copia cifrado con "
        "los respaldos. El panel no ve ni guarda códigos de retiro y no puede aplicar, borrar "
        'ni reprogramar nada.</p><p class="small muted">La hora de la tarea es la de la '
        "configuración desplegada; el panel no puede comprobar el cron.</p>",
        eyebrow="Procedimiento",
    )
    return page(
        shell,
        "withdrawals",
        "Solicitudes de retiro",
        body,
        subtitle="Estado de las solicitudes y del diario de retiro.",
    )


# --- 10. Backups -------------------------------------------------------------------------------


@dataclass(frozen=True)
class BackupState:
    backup: Backup
    digest: bool  # a .sha256 file was written next to it
    restore_checked: str | None  # time of the last successful `up.sh restore-check`, if recorded


def _age(now: datetime, then: datetime) -> str:
    hours = (now - then).total_seconds() / 3600
    if hours < 48:
        return f"hace {design.decimal(hours)} h"
    return f"hace {int(hours // 24)} días"


def backups_page(shell: Shell, states: Sequence[BackupState], stale: bool, now: datetime) -> str:
    dumps = [s for s in states if ".dump." in s.backup.name]
    latest = dumps[0] if dumps else None
    checked = next((s for s in dumps if s.restore_checked), None)
    cards = "".join(
        (
            kpi(
                "Último respaldo cifrado",
                latest.backup.modified.strftime("%Y-%m-%d %H:%M UTC") if latest else "Ninguno",
                _age(now, latest.backup.modified) if latest else "",
                tone="bad" if stale else "ok",
            ),
            kpi(
                "Tamaño",
                f"{latest.backup.size / 1024:.0f} KiB" if latest else "—",
                "Volcado cifrado de la base científica.",
            ),
            kpi(
                "Huella registrada",
                "Sí" if latest and latest.digest else "No",
                "SHA-256 del archivo cifrado, escrito al generarlo.",
            ),
            kpi(
                "Última restauración comprobada",
                checked.restore_checked or "—" if checked else "Sin constancia",
                f"Respaldo {checked.backup.name}"
                if checked
                else "Se registra al ejecutar up.sh restore-check.",
                tone="ok" if checked else "warn",
            ),
            kpi(
                "Copia fuera del servidor",
                "Desconocido",
                "El panel no puede comprobar la tarea de su computadora.",
                tone="warn",
            ),
        )
    )

    def state_badges(s: BackupState) -> str:
        parts = [badge("Generado", "ok")]
        parts.append(badge("Huella registrada", "ok") if s.digest else badge("Sin huella", "warn"))
        parts.append(
            badge("Restauración comprobada", "ok")
            if s.restore_checked
            else badge("Restauración sin comprobar", "muted")
        )
        parts.append(badge("Descarga desconocida", "muted"))
        return " ".join(parts)

    rows = [
        (
            s.backup.name,
            s.backup.modified.strftime("%Y-%m-%d %H:%M UTC"),
            f"{s.backup.size / 1024:.0f} KiB",
            state_badges(s),
        )
        for s in states
    ]
    body = (
        (
            notice(
                "<p><strong>No hay un respaldo de la base en las últimas 26 horas.</strong></p>",
                "bad",
            )
            if stale
            else ""
        )
        + f'<div class="kpis">{cards}</div>'
        + card(
            "Historial",
            table(
                ("Archivo", "Fecha", "Tamaño", "Estado"),
                rows,
                numeric=(2,),
                raw=(3,),
                empty_text="No hay respaldos en la carpeta.",
            )
            + '<p class="small muted">«Generado» solo indica que el archivo existe. La '
            "restauración se comprueba en el servidor con <code>up.sh restore-check "
            "&lt;archivo&gt;</code>, que verifica la huella, la integridad de gpg y restaura en "
            "una base aislada; deja constancia junto al respaldo. El panel no abre los respaldos "
            "ni ejecuta restauraciones ni borrados.</p>",
            eyebrow="Respaldos cifrados y diarios",
        )
    )
    return page(
        shell,
        "backups",
        "Respaldos",
        body,
        subtitle="Distingue generado, huella registrada, restauración comprobada y copia externa.",
    )


# --- 11. Infrastructure ------------------------------------------------------------------------


@dataclass(frozen=True)
class Infrastructure:
    health: Mapping[str, bool]
    host: Host
    revision: str | None
    booted: datetime | None  # host boot time (from uptime)
    last_start: datetime | None  # last `up.sh start` (themis-pilot.service at boot)
    backups_stale: bool


def _meter(used: int | None, total: int | None) -> str:
    if not used or not total:
        return ""
    w = min(100.0, used * 100 / total)
    return (
        '<svg class="meter" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">'
        f'<rect width="{w:.1f}" height="10"></rect></svg>'
    )


def _gib(value: int | None) -> str:
    return "no disponible" if value is None else f"{design.decimal(value / 1024**3)} GiB"


def infrastructure(shell: Shell, info: Infrastructure, zone: Any) -> str:
    h = info.host
    memory_used = (
        (h.memory_total - h.memory_available)
        if h.memory_total and h.memory_available is not None
        else None
    )
    load = " · ".join(design.decimal(v, 2) for v in h.load) if h.load else "no disponible"
    health = table(
        ("Servicio", "Estado"),
        (
            (name, badge("Disponible", "ok") if ok else badge("No disponible", "bad"))
            for name, ok in info.health.items()
        ),
        raw=(1,),
    )
    booted_local = info.booted.astimezone(zone) if info.booted else None
    start_local = info.last_start.astimezone(zone) if info.last_start else None
    on_schedule = ""
    if booted_local is not None:
        minutes = booted_local.hour * 60 + booted_local.minute
        on_schedule = (
            "coincide con el encendido previsto"
            if 7 * 60 + 45 <= minutes <= 8 * 60 + 30
            else "fuera del horario previsto de encendido"
        )
    cards = "".join(
        (
            kpi(
                "Disco",
                f"{_gib(h.disk_used)} de {_gib(h.disk_total)}",
                percent(share(h.disk_used, h.disk_total)) if h.disk_used and h.disk_total else "",
            ),
            kpi(
                "Memoria en uso",
                f"{_gib(memory_used)} de {_gib(h.memory_total)}",
                percent(share(memory_used, h.memory_total))
                if memory_used is not None and h.memory_total
                else "",
            ),
            kpi("Carga (1, 5, 15 min)", load, "Promedio de procesos en ejecución."),
            kpi(
                "Tiempo encendido",
                f"{design.decimal(h.uptime_hours)} h" if h.uptime_hours is not None else "—",
                f"Desde {booted_local:%d/%m %H:%M}" if booted_local else "",
            ),
            kpi("Versión desplegada", info.revision or "desconocida", "Commit del servidor."),
        )
    )
    schedule = (
        '<dl class="kv">'
        f"<dt>Encendido previsto</dt><dd>08:00 ({ZONE_NOTE})</dd>"
        f"<dt>Apagado previsto</dt><dd>23:00 ({ZONE_NOTE})</dd>"
        f"<dt>Último encendido del servidor</dt><dd>"
        f"{e(f'{booted_local:%Y-%m-%d %H:%M}') if booted_local else 'no disponible'}"
        f"{' · ' + e(on_schedule) if on_schedule else ''}</dd>"
        "<dt>Arranque automático de THEMIS</dt><dd>"
        + (
            f"<code>themis-pilot.service</code> ejecutó <code>up.sh start</code> el "
            f"{e(f'{start_local:%Y-%m-%d %H:%M}')}"
            if start_local
            else "sin constancia de <code>up.sh start</code> desde esta versión"
        )
        + "</dd>"
        "<dt>Respaldo diario</dt><dd>"
        f"{'sin respaldo en 26 horas' if info.backups_stale else 'al día'}</dd></dl>"
        '<p class="small muted">El encendido y el apagado dependen de la automatización de Azure '
        "(Logic Apps y apagado automático), que el panel <strong>no puede verificar</strong>: solo "
        "ve la hora de arranque del servidor. El crédito y el tráfico se revisan en el portal.</p>"
    )
    body = (
        f'<div class="kpis">{cards}</div><div class="grid g2">'
        + card(
            "Servicios",
            health
            + _meter(h.disk_used, h.disk_total)
            + '<p class="small muted">Barra: ocupación del disco.</p>',
            eyebrow="Salud",
        )
        + card("Disponibilidad y automatización", schedule, eyebrow="Horario")
        + "</div>"
    )
    return page(
        shell,
        "infrastructure",
        "Infraestructura",
        body,
        subtitle="Estado operativo del servidor del piloto, visto desde el panel.",
    )


# --- 12. Audit ----------------------------------------------------------------------------------

AUDIT_ACTIONS = {
    "auth.login": "Inicio de sesión",
    "auth.logout": "Cierre de sesión",
    "research.panel_read": "Consulta del panel o de microdatos",
    "research.export": "Exportación",
}
OUTCOMES = {
    "success": ("Correcto", "ok"),
    "denied": ("Denegado", "bad"),
    "failure": ("Fallo", "warn"),
}


@dataclass(frozen=True)
class AuditEvent:
    occurred_at: datetime
    account: str
    action: str
    outcome: str


def audit(
    shell: Shell,
    events: Sequence[AuditEvent],
    total: int,
    page_number: int,
    size: int,
    action: str | None,
    zone: Any,
) -> str:
    options = [("", "Todos")] + list(AUDIT_ACTIONS.items())
    tabs = "".join(
        f'<a href="/admin/auditoria{("?accion=" + key) if key else ""}"'
        f"{' aria-current="page"' if (key or None) == action else ''}>{e(label)}</a>"
        for key, label in options
    )
    rows = [
        (
            ev.occurred_at.astimezone(zone).strftime("%Y-%m-%d %H:%M:%S"),
            ev.account,
            AUDIT_ACTIONS.get(ev.action, ev.action),
            badge(*OUTCOMES.get(ev.outcome, (ev.outcome, "muted"))),
        )
        for ev in events
    ]
    pages_total = max(1, -(-total // size))
    query = f"accion={action}&amp;" if action else ""
    pager = (
        '<nav class="pager" aria-label="Páginas">'
        + (
            f'<a href="/admin/auditoria?{query}pagina={page_number - 1}">Anterior</a>'
            if page_number > 1
            else "<span></span>"
        )
        + f"<span>Página {page_number} de {pages_total} · {number(total)} eventos</span>"
        + (
            f'<a href="/admin/auditoria?{query}pagina={page_number + 1}">Siguiente</a>'
            if page_number < pages_total
            else "<span></span>"
        )
        + "</nav>"
    )
    body = (
        notice(
            "<p>Eventos del registro de solo inserción del panel (dominio A), en hora de "
            f"{ZONE_NOTE}. No contiene contraseñas, secretos, códigos de retiro ni respuestas. "
            "Las lecturas de cada cuestionario quedan además, con su seudónimo, en "
            "<code>microdata.access_log</code> del clúster científico.</p>"
        )
        + f'<nav class="tabs" aria-label="Tipo de evento">{tabs}</nav>'
        + card(
            "Eventos",
            table(
                ("Fecha", "Cuenta", "Evento", "Resultado"),
                rows,
                raw=(3,),
                empty_text="Sin eventos.",
            )
            + pager,
            eyebrow="Auditoría",
        )
    )
    return page(
        shell,
        "audit",
        "Auditoría",
        body,
        subtitle="Accesos, cierres de sesión, consultas y exportaciones.",
    )


# --- 4. Microdata (057, ADR-0036) ------------------------------------------------------------

MICRODATA_NOTICE = notice(
    "<p><strong>Vista individual reservada al investigador responsable</strong> (hoja de "
    "información P-v1.0: «Solo el investigador responsable puede ver las respuestas "
    "individuales»). Cada cuestionario aparece con un seudónimo, sin la referencia de la "
    "organización, el código de retiro, la campaña, la hora ni el orden de llegada. Cada consulta "
    "queda registrada. Solo lectura: no copie ni difunda respuestas individuales.</p>",
    "warn",
)
PAGE_SIZE = 25


def _substantive(record: Record) -> int:
    return sum(
        1
        for key, value in record.answers.items()
        if key not in PROVENANCE_VARIABLES
        and value is not None
        and not (isinstance(value, str) and value in STATE_NAMES)
    )


def _answer_kind(a: Answer) -> str:
    if a.code in ("SE", "NA"):
        return "skip"
    if a.code in ("NS", "PNR", "OM", "AB") or a.label == "Sin valor":
        return "st"
    return ""


LINKED = "linked"
# Values of V18 that are states, not a type of organisation.
V18_STATES = {
    "NS": "No sabe quién le contrató.",
    "PNR": "Prefirió no decir cuál es.",
    "OM": "No respondió la pregunta.",
    "AB": "No llegó a la pregunta.",
}


def link_state(answers: Mapping[str, object]) -> tuple[str, str]:
    """059: (state, text) of the organisation item from V18 and P18 only.

    With the H11 snapshot pinned, P18 = derived is admitted only with a valid organisation of the
    list, whose protected reference is stored apart (ADR-0031); every other route stores none.
    """
    v18, p18 = answers.get("V18"), answers.get("P18")
    if p18 == "derived" and isinstance(v18, str) and v18 not in V18_STATES:
        return LINKED, "Organización elegida en el listado del directorio."
    if v18 == V18_PARTICULAR:
        return "none", "Trabaja para una persona particular."
    if p18 == "declared":
        return "none", "No la identificó en el listado; declaró el tipo de organización."
    if isinstance(v18, str) and v18 in V18_STATES:
        return "none", V18_STATES[v18]
    return "none", "No respondió la pregunta."


def linked_organisation(record: Record) -> str:
    """059: «Organización vinculada» of one questionnaire, inside the responsable's view only."""
    state, text = link_state(record.answers)
    v18, v20 = record.answers.get("V18"), record.answers.get("V20")
    question = QUESTION_BY_VAR["V18"]
    closed = "Bloqueado (ADR-0031 D31-05, ADR-0036, hoja P-v1.0)"
    if state == LINKED:
        kind = question.labels.get(str(v18), str(v18))
        activity = (
            activity_label(v20) if isinstance(v20, str) and v20 not in V18_STATES else "Sin valor"
        )
        rows = (
            ("Estado de vinculación", badge("Vinculada", "ok") + f" {e(text)}"),
            ("Tipo de organización", e(kind) + " <span class='small muted'>(del listado)</span>"),
            (
                "Actividad registrada",
                e(activity) + " <span class='small muted'>(del listado)</span>",
            ),
            ("Nombre o razón social", e(closed)),
            ("RUC", e(closed)),
            ("Provincia de la organización", e(closed)),
            ("Ficha en el directorio", e(closed)),
        )
        body = (
            '<dl class="kv">' + "".join(f"<dt>{e(k)}</dt><dd>{v}</dd>" for k, v in rows) + "</dl>"
            '<p class="small muted">THEMIS guarda de la organización solo un código protegido, '
            "aparte de las respuestas, y este visor no lo lee: el nombre, el RUC, la provincia y "
            "la ficha no se pueden mostrar sin la clave, que se custodia sin conexión.</p>"
        )
    else:
        body = f'<p class="link-none"><strong>Sin organización vinculada.</strong> {e(text)}</p>'
    return card("Organización vinculada", body, eyebrow="Q16 · V18, P18, V20 y PAR", css="org")


def microdata(
    shell: Shell,
    *,
    records: Sequence[Record],
    query: str,
    page_number: int,
    selected: Record | None = None,
    sections: Sequence[tuple[str, Sequence[Answer]]] = (),
) -> str:
    """Two panes: the pseudonymised list (left) and one questionnaire (right)."""
    ordered = sorted(records, key=lambda r: r.pseudonym)  # never the order of arrival
    found = [r for r in ordered if r.pseudonym.startswith(query)] if query else ordered
    pages_total = max(1, -(-len(found) // PAGE_SIZE))
    page_number = min(max(1, page_number), pages_total)
    if selected is not None and selected in found:
        page_number = found.index(selected) // PAGE_SIZE + 1
    shown = found[(page_number - 1) * PAGE_SIZE : page_number * PAGE_SIZE]
    q = f"q={query}&amp;" if query else ""
    keep = f"?q={query}" if query else ""  # the page follows from the selected record
    items = "".join(
        f'<li><a href="/admin/microdatos/{e(r.pseudonym)}{keep}"'
        f"{' aria-current="page"' if selected is not None and r == selected else ''}>"
        f'<code>{e(r.pseudonym)}</code><span class="meta">{_substantive(r)} sustantivas</span>'
        "</a></li>"
        for r in shown
    )
    if not items:
        items = (
            '<li class="empty">Ninguna respuesta coincide con el seudónimo.</li>'
            if query
            else '<li class="empty">Aún no hay respuestas en este clúster.</li>'
        )
    pager = (
        '<nav class="pager" aria-label="Páginas">'
        + (
            f'<a href="/admin/microdatos?{q}pagina={page_number - 1}">Anterior</a>'
            if page_number > 1
            else "<span></span>"
        )
        + f"<span>{page_number} / {pages_total} · {number(len(found))}</span>"
        + (
            f'<a href="/admin/microdatos?{q}pagina={page_number + 1}">Siguiente</a>'
            if page_number < pages_total
            else "<span></span>"
        )
        + "</nav>"
    )
    search = (
        '<form class="search" method="get" action="/admin/microdatos" role="search">'
        '<label class="sr" for="q">Buscar por seudónimo</label>'
        f'<input id="q" name="q" type="search" value="{e(query)}" maxlength="16" '
        'pattern="[0-9a-f]{1,16}" placeholder="Seudónimo (hexadecimal)" autocomplete="off" '
        'spellcheck="false"><button type="submit" class="secondary">Buscar</button></form>'
    )
    left = f'<div>{search}<ul class="records">{items}</ul>{pager}</div>'
    if selected is None:
        right = card(
            "Seleccione un cuestionario",
            '<p class="muted">Elija un seudónimo de la lista. La lista está ordenada por '
            "seudónimo, nunca por orden de llegada. No hay filtros por características: solo se "
            "busca por seudónimo.</p>",
        )
    else:
        index = found.index(selected) if selected in found else -1
        prev_link = (
            f'<a class="button secondary" href="/admin/microdatos/{e(found[index - 1].pseudonym)}'
            f'{keep}">Anterior</a>'
            if index > 0
            else ""
        )
        next_link = (
            f'<a class="button secondary" href="/admin/microdatos/{e(found[index + 1].pseudonym)}'
            f'{keep}">Siguiente</a>'
            if 0 <= index < len(found) - 1
            else ""
        )
        parts = []
        for title, answers in sections:
            rows = "".join(
                f'<tr class="{_answer_kind(a)}"><td>{e(a.item)}</td><td>{e(a.title)}'
                f"{f'<br><span class="small muted">{e(a.prompt)}</span>' if a.prompt else ''}"
                f'</td><td>{e(a.label)}</td><td class="code">{e(a.code)}</td></tr>'
                for a in answers
            )
            parts.append(
                f'<div class="table-wrap"><table class="answer"><caption>{e(title)}</caption>'
                '<thead><tr><th scope="col">Ítem</th><th scope="col">Pregunta</th>'
                '<th scope="col">Respuesta</th><th scope="col">Código</th></tr></thead>'
                f"<tbody>{rows}</tbody></table></div>"
            )
        steps = (
            f'<nav class="record-nav" aria-label="Cuestionario anterior o siguiente">'
            f"{prev_link}{next_link}</nav>"
        )
        right = (
            f'<section class="card" aria-label="Cuestionario {e(selected.pseudonym)}">'
            f'<header class="card-head record-head"><div><p class="eyebrow">Cuestionario</p>'
            f"<h2><code>{e(selected.pseudonym)}</code></h2></div>{steps}</header>"
            f'<p class="stat-line"><span>Instrumento <strong>{e(selected.instrument)}</strong>'
            f"</span><span>Hoja de información <strong>{e(selected.consent)}</strong></span>"
            f"<span>{_substantive(selected)} respuestas sustantivas</span></p>"
            f"{linked_organisation(selected)}"
            '<p class="small muted">En cursiva: no sabe, prefiere no responder, omisión o no '
            "alcanzada. En gris claro: no aplica o salto del instrumento.</p>"
            f"{''.join(parts)}{steps}</section>"
        )
    body = MICRODATA_NOTICE + f'<div class="split">{left}{right}</div>'
    return page(
        shell,
        "microdata",
        "Microdatos",
        body,
        subtitle="Cuestionarios seudonimizados, solo lectura.",
    )
