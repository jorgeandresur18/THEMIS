"""HTML of the private research panel (053, ADR-0035; 056).

Server-rendered, Spanish, without JavaScript, external resources or inline styles (CSP
``default-src 'none'``). Every value is escaped. Aggregates only: the page never receives a
response, a code, a key digest or an organisation reference.

056: sections with their own navigation (anchors, no script), every closed question of S1 with
the denominators of the protocol (§13.2), the participation funnel as registered events, and the
exploratory evidence components (E1 to E4, CD-3 to CD-5). Charts are inline SVG drawn from the
same numbers as their table (decorative, ``aria-hidden``): the table is the accessible source.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from datetime import UTC, date, datetime
from fractions import Fraction
from html import escape

from themis.research.microdata.dataset import Answer, Record
from themis.research.microdata.postgres import Export
from themis.research.monitor.aggregates import (
    CAP,
    Progress,
    Snapshot,
    distributions,
    open_campaign,
    progress,
)
from themis.research.monitor.questions import PROVENANCE_VARIABLES, QUESTION_BY_VAR, SECTIONS
from themis.research.monitor.results import (
    INSUFFICIENT,
    NOT_REVIEWED,
    THRESHOLD,
    Distribution,
    Indicator,
    indicators,
    percent,
)

from .system import Backup, Host, JournalState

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
NAV = (
    ("general", "Vista general"),
    ("embudo", "Embudo"),
    ("resultados", "Resultados del cuestionario"),
    ("evidencia", "Evidencia (exploratoria)"),
    ("operacion", "Retiros, respaldos y salud"),
    ("exportar", "Exportación"),
)

# THEMIS identity (apps/web themis-theme): graphite surfaces, one blue, square corners, 8 px grid.
CSS = """
:root{color-scheme:dark;--canvas:#141414;--surface:#1d1d1d;--raised:#262626;--line:#353535;
--control:#747474;--text:#f2f2f2;--muted:#b5b5b5;--accent:#679cfc;--on-accent:#101010;
--warn:#f5b34a;--bad:#ff7b72;--ok:#7ee2a8;--u:8px}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--canvas);
color:var(--text);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}a:focus-visible,button:focus-visible,input:focus-visible,
summary:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.skip{position:absolute;left:-999px}.skip:focus{left:8px;top:8px;background:var(--accent);
color:var(--on-accent);padding:8px;z-index:9}
header{background:var(--surface);border-bottom:4px solid var(--accent);padding:12px 24px;
display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
header h1{font-size:18px;margin:0;letter-spacing:.02em}header .who{display:flex;gap:8px;
align-items:center;flex-wrap:wrap}
nav.sections{position:sticky;top:0;z-index:5;background:var(--raised);border-bottom:1px solid
var(--line);overflow-x:auto}nav.sections ul{display:flex;gap:4px;margin:0 auto;padding:6px 24px;
list-style:none;max-width:1200px}nav.sections a{display:block;padding:6px 10px;color:var(--text);
text-decoration:none;white-space:nowrap;border:1px solid transparent}nav.sections a:hover{
border-color:var(--control)}
main{max-width:1200px;margin:0 auto;padding:20px 24px 48px}
section{background:var(--surface);border:1px solid var(--line);padding:16px 20px;
margin:0 0 20px;scroll-margin-top:56px}h2{font-size:18px;margin:0 0 12px}
h3{font-size:16px;margin:16px 0 8px}h4{font-size:14px;margin:12px 0 6px;color:var(--muted)}
table{border-collapse:collapse;width:100%;margin:0 0 8px}caption{text-align:left;
color:var(--muted);font-size:13px;padding:0 0 4px}th,td{text-align:left;padding:4px 8px;
border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-weight:600}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td.bar{width:28%;min-width:90px}svg.bar{width:100%;height:12px;display:block}
svg.bar rect{fill:var(--accent)}svg.bar rect.track{fill:var(--raised)}
tr.state td{color:var(--muted)}tr.sub td{font-style:italic}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(460px,1fr));gap:16px}
.card{background:var(--canvas);border:1px solid var(--line);padding:12px 14px}
.kpi{background:var(--canvas);border:1px solid var(--line);padding:12px}
.kpi .v{font-size:28px;font-weight:700;font-variant-numeric:tabular-nums}
.muted{color:var(--muted)}.small{font-size:13px}.ok{color:var(--ok)}.warn{color:var(--warn)}
.bad{color:var(--bad)}progress{width:100%;height:14px;accent-color:var(--accent)}
.badge{display:inline-block;font-size:12px;padding:1px 8px;border:1px solid var(--warn);
color:var(--warn);margin-left:6px;vertical-align:middle}.badge.exp{border-color:var(--accent);
color:var(--accent)}.notice{border-left:4px solid var(--warn);padding:8px 12px;
background:var(--raised);margin:0 0 12px}.notice.exp{border-left-color:var(--accent)}
.empty{padding:16px;border:1px dashed var(--control);color:var(--muted);text-align:center}
svg.line{width:100%;height:160px;display:block;background:var(--canvas);
border:1px solid var(--line)}svg.line polyline{fill:none;stroke:var(--accent);stroke-width:2}
svg.line line{stroke:var(--warn);stroke-dasharray:4 4}svg.line text{fill:var(--muted);
font-size:10px}
button{font:inherit;padding:6px 14px;border:1px solid var(--accent);background:var(--accent);
color:var(--on-accent);cursor:pointer}button.secondary{background:transparent;
color:var(--accent)}form.inline{display:inline}label{display:block;margin:8px 0 4px}
input{font:inherit;padding:6px 8px;width:100%;max-width:360px;border:1px solid var(--control);
background:var(--canvas);color:var(--text)}code{font-size:13px}
details{margin:4px 0}summary{cursor:pointer;color:var(--muted)}
@media (max-width:640px){main{padding:12px}section{padding:12px}.cards{grid-template-columns:1fr}
td.bar{display:none}th.barh{display:none}}
"""


def _e(value: object) -> str:
    return escape(str(value), quote=True)


def _rows(rows: Iterable[tuple[object, ...]], numeric: Collection[int] = (1,)) -> str:
    out = []
    for row in rows:
        cells = "".join(
            f'<td class="n">{_e(v)}</td>' if i in numeric else f"<td>{_e(v)}</td>"
            for i, v in enumerate(row)
        )
        out.append(f"<tr>{cells}</tr>")
    return "".join(out) or '<tr><td colspan="3" class="muted">Sin datos</td></tr>'


def _bytes(value: int | None) -> str:
    if value is None:
        return "no disponible"
    gib = value / 1024**3
    return f"{gib:.1f} GiB"


def _bar(share: Fraction | None) -> str:
    """Decorative bar of a share (the number is in the same row)."""
    width = f"{float(share) * 100:.1f}" if share is not None else "0"
    return (
        '<svg class="bar" viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true">'
        f'<rect class="track" width="100" height="12"></rect><rect width="{width}" height="12">'
        "</rect></svg>"
    )


def layout(
    title: str,
    body: str,
    user: str | None = None,
    csrf: str | None = None,
    *,
    base: str = "",
    microdata: bool = False,
) -> str:
    logout = ""
    nav = ""
    if user and csrf:
        logout = (
            f'<span>{_e(user)}</span> <form class="inline" method="post" action="/admin/salir">'
            f'<input type="hidden" name="csrf" value="{_e(csrf)}">'
            '<button class="secondary" type="submit">Cerrar sesión</button></form>'
        )
        links = "".join(f'<li><a href="{base}#{key}">{_e(name)}</a></li>' for key, name in NAV)
        if microdata:  # 057: only for the accounts allowed to see each response
            links += '<li><a href="/admin/microdatos">Microdatos</a></li>'
        nav = f'<nav class="sections" aria-label="Secciones del panel"><ul>{links}</ul></nav>'
    return (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow">'
        f'<title>{_e(title)} · THEMIS</title><link rel="stylesheet" href="/admin/estilo.css">'
        '</head><body><a class="skip" href="#contenido">Saltar al contenido</a>'
        "<header><h1>THEMIS · Panel privado de investigación</h1>"
        f'<div class="who">{logout}</div></header>{nav}'
        f'<main id="contenido" tabindex="-1">{body}</main></body></html>'
    )


def login(error: str | None = None) -> str:
    message = f'<p class="bad" role="alert">{_e(error)}</p>' if error else ""
    return layout(
        "Acceso",
        "<section><h2>Acceso del investigador responsable</h2>"
        '<p class="muted">Solo a través del túnel SSH del servidor. Cuenta con el rol '
        "<code>research_admin</code>.</p>"
        f"{message}"
        '<form method="post" action="/admin/acceso">'
        '<label for="email">Cuenta</label><input id="email" name="email" autocomplete="username"'
        ' required maxlength="254">'
        '<label for="password">Contraseña</label><input id="password" name="password"'
        ' type="password" autocomplete="current-password" required maxlength="128">'
        '<p><button type="submit">Entrar</button></p></form></section>',
    )


def forbidden() -> str:
    return layout(
        "Sin permiso",
        "<section><h2>Sin permiso</h2><p>Esta cuenta no tiene el rol del panel de investigación."
        '</p><p><a href="/admin/acceso">Volver al acceso</a></p></section>',
    )


def unavailable() -> str:
    return layout(
        "No disponible",
        "<section><h2>Base científica no disponible</h2><p>No se pudo leer el estado de la "
        "campaña. Compruebe <code>up.sh status</code> en el servidor.</p></section>",
    )


# --- Overview -----------------------------------------------------------------------------


def _pace(snapshot: Snapshot, total: Progress, today: date) -> dict[str, str]:
    """Days left, daily average and daily need, from the campaign dates (business zone)."""
    campaign = next((c for c in snapshot.campaigns if c.status in ("open", "paused")), None)
    if campaign is None:
        return {"left": "—", "average": "—", "needed": "—"}
    elapsed = max(1, (min(today, campaign.deadline) - campaign.opens_on).days + 1)
    left = max(0, (campaign.deadline - today).days + 1)
    average = total.received / elapsed
    missing = max(0, total.goal - total.valid)
    needed = f"{missing / left:.1f}".replace(".", ",") if left else "—"
    return {
        "left": f"{left}",
        "average": f"{average:.1f}".replace(".", ","),
        "needed": needed if missing else "Meta alcanzada",
    }


def _evolution(daily: list[tuple[str, int, int]], goal: int) -> str:
    """Cumulative line of the daily totals sampled by the panel, with the goal as a dashed line."""
    if len(daily) < 2:
        return '<p class="empty">La evolución se dibuja a partir del segundo día registrado.</p>'
    points = daily[-90:]
    top = max(goal, max(c for _, _, c in points), 1)
    width, height = 600, 160
    step = width / (len(points) - 1)
    coords = " ".join(
        f"{i * step:.1f},{height - 10 - (c / top) * (height - 20):.1f}"
        for i, (_, _, c) in enumerate(points)
    )
    goal_y = height - 10 - (goal / top) * (height - 20)
    return (
        f'<svg class="line" viewBox="0 0 {width} {height}" preserveAspectRatio="none" '
        'aria-hidden="true">'
        f'<line x1="0" x2="{width}" y1="{goal_y:.1f}" y2="{goal_y:.1f}"></line>'
        f'<text x="4" y="{max(10, goal_y - 4):.1f}">Meta {goal}</text>'
        f'<polyline points="{coords}"></polyline></svg>'
        f'<p class="small muted">Del {_e(points[0][0])} al {_e(points[-1][0])}. La tabla '
        "siguiente tiene las mismas cifras.</p>"
    )


def _kpi(label: str, value: object, note: str = "") -> str:
    extra = f'<div class="small muted">{note}</div>' if note else ""
    return (
        f'<div class="kpi"><div class="muted">{_e(label)}</div>'
        f'<div class="v">{_e(value)}</div>{extra}</div>'
    )


# --- Results ------------------------------------------------------------------------------


def _distribution(dist: Distribution) -> str:
    q = dist.question
    badge = '<span class="badge">Provisional</span>'
    head = (
        f'<div class="card" id="q-{_e(q.variable)}"><h4>{_e(q.item)} · {_e(q.variable)}</h4>'
        f"<h3>{_e(q.title)}{badge}</h3>"
        f'<p class="small">«{_e(q.prompt)}»</p>'
    )
    notes = "".join(
        f'<p class="small muted">{_e(text)}</p>' for text in (q.condition, q.note) if text
    )
    if dist.total == 0:
        return head + notes + '<p class="empty">Aún no hay respuestas.</p></div>'
    secondary = "Entre sustantivas" if not q.multi else "Entre quienes marcaron"
    rows = "".join(
        f'<tr><td>{_e(r.label)}</td><td class="n">{r.n}</td>'
        f'<td class="n">{_e(percent(r.share))}</td><td class="n">{_e(percent(r.secondary))}</td>'
        f'<td class="bar">{_bar(r.share)}</td></tr>'
        for r in dist.values
    )
    rows += "".join(
        f'<tr class="state"><td>{_e(r.label)}</td><td class="n">{r.n}</td>'
        f'<td class="n">{_e(percent(r.share))}</td><td class="n">—</td>'
        f'<td class="bar">{_bar(r.share)}</td></tr>'
        for r in dist.missing
    )
    table = (
        f"<table><caption>Base principal N_apl = {dist.n_apl}; respuestas sustantivas "
        f"N_sus = {dist.n_sus}; N = {dist.total}</caption>"
        '<tr><th scope="col">Opción</th><th scope="col" class="n">Respuestas</th>'
        '<th scope="col" class="n">% sobre N_apl</th>'
        f'<th scope="col" class="n">{secondary}</th><th scope="col" class="barh">'
        '<span class="skip">Gráfico</span></th></tr>'
        f"{rows}</table>"
    )
    extra = ""
    if dist.applicability:
        extra += (
            "<table><caption>Aplicabilidad (sobre N; no son datos faltantes)</caption>"
            + "".join(
                f'<tr class="state"><td>{_e(r.label)}</td><td class="n">{r.n}</td>'
                f'<td class="n">{_e(percent(r.share))}</td></tr>'
                for r in dist.applicability
            )
            + "</table>"
        )
    if dist.provenance:
        extra += (
            "<table><caption>Procedencia (sobre N)</caption>"
            + "".join(
                f'<tr class="sub"><td>{_e(r.label)}</td><td class="n">{r.n}</td>'
                f'<td class="n">{_e(percent(r.share))}</td></tr>'
                for r in dist.provenance
            )
            + "</table>"
        )
    small = (
        f'<p class="small warn">Base menor que {THRESHOLD}: porcentajes inestables, solo para '
        "seguimiento interno.</p>"
        if dist.small
        else ""
    )
    return head + notes + table + extra + small + "</div>"


def _results(dists: Mapping[str, Distribution]) -> str:
    parts = []
    for key, title, variables in SECTIONS:
        cards = "".join(_distribution(dists[v]) for v in variables if v in dists)
        parts.append(f'<h3 id="r-{key}">{_e(title)}</h3><div class="cards">{cards}</div>')
    index = " · ".join(f'<a href="#r-{key}">{_e(title)}</a>' for key, title, _ in SECTIONS)
    return f'<p class="small">{index}</p>' + "".join(parts)


# --- Evidence components -------------------------------------------------------------------


def _share_or_insufficient(value: Fraction | None) -> str:
    return percent(value) if value is not None else INSUFFICIENT


def _indicator(ind: Indicator) -> str:
    d = ind.definition
    classes = (
        ("V: se cumple según lo declarado", ind.v),
        ("F: no se cumple según lo declarado", ind.f),
        ("I: no sé o prefiero no responder", ind.unknown),
        ("I: con alguna omisión (en blanco o no alcanzada)", ind.omitted),
        ("NAp: no aplica (fuera de la base)", ind.nap),
    )
    counts = "".join(f'<tr><td>{_e(name)}</td><td class="n">{n}</td></tr>' for name, n in classes)
    measures: tuple[tuple[str, str], ...]
    neutro: tuple[tuple[str, str], ...]
    if ind.sufficient:
        low, high = ind.limits or (None, None)
        limits = (
            f"{percent(low)} – {percent(high)}" if ind.limits is not None else "No se aplica (T-15)"
        )
        measures = (
            ("Proporción principal (V sobre N_apl)", percent(ind.over_apl(ind.v))),
            (
                "Porcentaje convencional (V entre respuestas determinadas)",
                _share_or_insufficient(ind.conventional),
            ),
            ("Cobertura de información (V + F sobre N_apl)", percent(ind.over_apl(ind.n_det))),
            ("No sé o prefiero no responder (sobre N_apl)", percent(ind.over_apl(ind.unknown))),
            ("Datos faltantes: omisiones (sobre N_apl)", percent(ind.over_apl(ind.omitted))),
            ("Incertidumbre: límites SA-03 bajo supuestos extremos", limits),
        )
        neutro = (
            ("T · evidencia favorable", percent(ind.over_apl(ind.v))),
            ("I · indeterminación", percent(ind.over_apl(ind.indeterminate))),
            ("F · evidencia desfavorable", percent(ind.over_apl(ind.f))),
        )
    else:
        measures = ((f"Base N_apl = {ind.n_apl} (menor que {THRESHOLD})", INSUFFICIENT),)
        neutro = (("T, I y F", INSUFFICIENT),)
    measure_rows = "".join(
        f'<tr><td>{_e(name)}</td><td class="n">{_e(value)}</td></tr>' for name, value in measures
    )
    neutro_rows = "".join(
        f'<tr><td>{_e(name)}</td><td class="n">{_e(value)}</td></tr>' for name, value in neutro
    )
    note = f'<p class="small muted">{_e(d.note)}</p>' if d.note else ""
    return (
        f'<div class="card"><h4>{_e(d.code)}</h4><h3>{_e(d.title)}'
        '<span class="badge">Provisional</span></h3>'
        f'<p class="small muted">Regla: <code>{_e(d.rule)}</code>. V = {_e(d.reading)}.</p>{note}'
        f"<table><caption>Clases por respuesta (N = {ind.total}; N_apl = {ind.n_apl}; "
        f"N_det = {ind.n_det})</caption>{counts}</table>"
        f"<table><caption>Medidas descriptivas</caption>{measure_rows}</table>"
        "<details><summary>Lectura neutrosófica experimental (no es una probabilidad)</summary>"
        f"<table><caption>Componentes sobre N_apl</caption>{neutro_rows}</table></details></div>"
    )


def _evidence(inds: Iterable[Indicator]) -> str:
    cards = "".join(_indicator(i) for i in inds)
    pending = "".join(
        f"<li><strong>{_e(code)}</strong> {_e(title)}: no revisada para S1 v0.4 (el código "
        "«servicios sin factura acordada» no está en su derivación).</li>"
        for code, title in NOT_REVIEWED
    )
    return (
        '<p class="notice exp"><strong>Exploratorio y provisional.</strong> Clases de las '
        "derivaciones del protocolo (§7.3) contadas sobre todas las respuestas guardadas. Son "
        "declaraciones de participantes, no hechos comprobados ni infracciones. Sin intervalos "
        "de confianza ni inferencia poblacional (§13.7): la muestra es voluntaria y no "
        "probabilística. La lectura neutrosófica T, I y F (§14) es experimental y está pendiente "
        "de APO-07 y APO-08: no es una probabilidad ni mide la veracidad de nadie. Nada de esta "
        "sección se publica.</p>"
        f'<div class="cards">{cards}</div>'
        f'<h3>No disponibles</h3><ul class="small">{pending}</ul>'
    )


# --- Funnel -------------------------------------------------------------------------------


def _funnel(counters: Mapping[str, int]) -> str:
    c = {k: int(v) for k, v in counters.items()}
    opened, consents = c.get("CNT-01", 0), c.get("CNT-02", 0)
    f1, f2 = c.get("CNT-04", 0), c.get("CNT-05", 0)
    eligible = max(0, consents - f1 - f2)
    received = c.get("CNT-06", 0)

    def ratio(n: int, base: int) -> str:
        return percent(Fraction(n, base)) if base else "n.c."

    steps = (
        ("Aperturas de la hoja de información", opened, "—"),
        ("Consentimientos", consents, ratio(consents, opened)),
        ("Rechazos del consentimiento", c.get("CNT-03", 0), ratio(c.get("CNT-03", 0), opened)),
        ("Terminadas por la edad (F1)", f1, ratio(f1, consents)),
        ("Terminadas por el requisito de trabajo (F2)", f2, ratio(f2, consents)),
        (
            "Pasaron los requisitos (aprox.: consentimientos − F1 − F2)",
            eligible,
            ratio(eligible, consents),
        ),
        ("Respuestas recibidas", received, ratio(received, eligible)),
        ("Duplicados rechazados", c.get("CNT-07", 0), "—"),
        ("Envíos rechazados por validación", c.get("CNT-09", 0), "—"),
        ("Rechazadas tras el límite", c.get("CNT-11", 0), "—"),
        ("Rechazadas tras el plazo", c.get("CNT-12", 0), "—"),
        ("Retiros aplicados", c.get("CNT-10", 0), ratio(c.get("CNT-10", 0), received)),
    )
    top = max(opened, 1)
    rows = "".join(
        f'<tr><td>{_e(name)}</td><td class="n">{n}</td><td class="n">{_e(rate)}</td>'
        f'<td class="bar">{_bar(Fraction(min(n, top), top))}</td></tr>'
        for name, n, rate in steps
    )
    return (
        '<p class="notice">Son <strong>eventos registrados</strong>, no personas: una misma '
        "persona puede abrir la hoja varias veces o volver a empezar, y el sitio no usa cookies "
        "de seguimiento ni identificadores para distinguirlas. La proporción de cada paso se "
        "calcula sobre el paso indicado, solo como orientación.</p>"
        "<table><caption>Embudo del cuestionario (contadores agregados)</caption>"
        '<tr><th scope="col">Paso</th><th scope="col" class="n">Eventos</th>'
        '<th scope="col" class="n">Proporción</th><th scope="col" class="barh">'
        '<span class="skip">Gráfico</span></th></tr>'
        f"{rows}</table>"
        '<p class="small muted">Proporciones: consentimientos y rechazos sobre aperturas; F1, F2 '
        "y quienes pasaron los requisitos sobre consentimientos; respuestas sobre quienes pasaron "
        "los requisitos; retiros sobre respuestas recibidas. Las respuestas parciales no se "
        "guardan (se envía todo al final).</p>"
    )


def dashboard(
    *,
    user: str,
    csrf: str,
    snapshot: Snapshot,
    names: Mapping[str, str],
    daily: list[tuple[str, int, int]],
    backups: list[Backup],
    backups_stale: bool,
    journal: JournalState,
    host: Host,
    health: Mapping[str, bool],
    exports: list[tuple[str, str, str]],
    now: datetime,
    today: date | None = None,
    occupations: Mapping[str, str] | None = None,
    microdata: bool = False,
) -> str:
    total: Progress = progress(snapshot)
    today = today or now.date()
    profile = PROFILES.get(snapshot.profile, snapshot.profile)
    campaigns = (
        "".join(
            "<tr>"
            f"<td><code>{_e(c.code)}</code></td>"
            f"<td>{_e(STATUS.get(c.status, c.status))}"
            f"{' (' + _e(REASONS.get(c.reason, c.reason)) + ')' if c.reason else ''}</td>"
            f"<td>{_e(c.opens_on.isoformat())}</td><td>{_e(c.deadline.isoformat())}</td>"
            f"<td>{_e(', '.join(c.instruments))}</td></tr>"
            for c in snapshot.campaigns
        )
        or '<tr><td colspan="5" class="muted">Ninguna campaña configurada</td></tr>'
    )
    warning = ""
    if snapshot.profile != "real/production":
        warning = (
            '<p class="notice">Este clúster no es el de la recopilación real: sus respuestas son '
            "ficticias o fabricadas y no forman parte del estudio.</p>"
        )
    state_note = (
        '<p class="notice"><strong>Datos provisionales.</strong> La campaña sigue abierta: las '
        "cifras cambian con cada respuesta y con los retiros. El N válido definitivo se calcula "
        "sobre la instantánea congelada tras el cierre y el plazo de retiro (RB-17); este panel "
        "nunca muestra resultados definitivos.</p>"
        if open_campaign(snapshot)
        else '<p class="notice"><strong>Campaña sin recopilación en curso.</strong> Las cifras '
        "siguen siendo provisionales hasta la instantánea congelada (RB-17).</p>"
    )
    pace = _pace(snapshot, total, today)
    withdrawn = int(snapshot.counters.get("CNT-10", 0))
    dists = distributions(snapshot, names, occupations)
    territorial = _distribution(dists["V02"]) if "V02" in dists else ""
    daily_rows = _rows(
        ((day, new, cumulative) for day, new, cumulative in reversed(daily[-60:])),
        numeric=(1, 2),
    )
    backup_rows = _rows(
        (
            (b.name, f"{b.size / 1024:.0f} KiB", b.modified.strftime("%Y-%m-%d %H:%M UTC"))
            for b in backups
        ),
        numeric=(1,),
    )
    backup_state = (
        '<p class="bad">No hay un respaldo de la base en las últimas 26 horas.</p>'
        if backups_stale
        else '<p class="ok">Respaldo reciente disponible.</p>'
    )
    health_rows = "".join(
        f'<tr><td>{_e(name)}</td><td class="{"ok" if ok else "bad"}">'
        f"{'disponible' if ok else 'NO disponible'}</td></tr>"
        for name, ok in health.items()
    )
    load = ", ".join(f"{v:.2f}" for v in host.load) if host.load else "no disponible"
    uptime = f"{host.uptime_hours:.1f} h" if host.uptime_hours is not None else "no disponible"
    export_rows = _rows(((when, who, sha[:16] + "…") for when, who, sha in exports), numeric=())
    journal_text = (
        f"{journal.entries} entradas; {journal.open_intents} intenciones sin aplicar"
        if journal.present
        else "no montado en el panel"
    )
    empty = (
        '<p class="empty">Aún no hay respuestas guardadas en este clúster.</p>'
        if snapshot.stored == 0
        else ""
    )
    kpis = "".join(
        (
            _kpi("Respuestas recibidas", total.received, "Admitidas desde la apertura (CNT-06)."),
            _kpi(
                "Válidas provisionales",
                total.valid,
                "Guardadas tras los retiros; el N válido definitivo se fija al congelar.",
            ),
            _kpi("Retiradas", withdrawn, "Retiros aplicados (CNT-10)."),
            _kpi(
                "Progreso hacia la meta",
                f"{total.percent} %",
                f'<progress max="{total.goal}" value="{min(total.valid, total.goal)}">'
                f"{total.percent} %</progress>{total.valid} de {total.goal} · máximo "
                f"{CAP} guardadas",
            ),
            _kpi("Días restantes", pace["left"], "Incluido hoy, hasta el plazo de la campaña."),
            _kpi("Promedio diario", pace["average"], "Recibidas por día desde la apertura."),
            _kpi("Necesarias por día", pace["needed"], "Para llegar a la meta en el plazo."),
            _kpi(
                "Organizaciones vinculadas",
                snapshot.organisations,
                f"{snapshot.with_organisation} respuestas con la organización confirmada.",
            ),
        )
    )
    # The progress element is markup built here from integers, not a user value.
    body = f"""
<section id="general"><h2>Vista general</h2>
<p>Perfil del clúster: <strong>{_e(profile)}</strong>.</p>{warning}{state_note}{empty}
<table><caption>Campañas</caption><tr><th scope="col">Campaña</th><th scope="col">Estado</th>
<th scope="col">Apertura</th><th scope="col">Plazo</th><th scope="col">Versión</th></tr>
{campaigns}</table>
<div class="grid">{kpis}</div>
<h3>Evolución acumulada</h3>{_evolution(daily, total.goal)}
<details><summary>Recepción por día (tabla)</summary>
<p class="small muted">Total acumulado que el panel registra cada día (zona America/Guayaquil).
Las respuestas no guardan la hora: esta es la única serie temporal y es diaria.</p>
<table><caption>Recepción por día</caption><tr><th scope="col">Día</th>
<th scope="col" class="n">Recibidas ese día</th><th scope="col" class="n">Acumulado</th></tr>
{daily_rows}</table></details>
<h3>Distribución territorial</h3><div class="cards">{territorial}</div>
</section>

<section id="embudo"><h2>Embudo de participación</h2>{_funnel(snapshot.counters)}</section>

<section id="resultados"><h2>Resultados del cuestionario
<span class="badge">Provisional</span></h2>
<p class="small muted">Una variable cada vez, nunca cruzadas; recuentos exactos solo en este
panel. Denominadores del protocolo (§13.2): las opciones sobre N_apl (N menos «no aplica» y
saltos), con «no sé», «prefiero no responder», en blanco y no alcanzada en filas propias; la
columna siguiente, entre respuestas sustantivas. Una pregunta en blanco o saltada no se cuenta
como respuesta negativa.</p>
{_results(dists)}</section>

<section id="evidencia"><h2>Componentes de evidencia
<span class="badge exp">Exploratorio</span></h2>
{_evidence(indicators(snapshot.marginals, snapshot.classes, snapshot.stored))}</section>

<section id="operacion"><h2>Retiros, respaldos y salud</h2>
<h3>Solicitudes de retiro</h3>
<table><tr><th scope="col">Concepto</th><th scope="col" class="n">Valor</th></tr>
{
        _rows(
            (
                ("Solicitadas y pendientes de aplicar", snapshot.withdrawals_pending),
                ("Aplicadas (CNT-10)", withdrawn),
            )
        )
    }</table>
<p>Diario de retiro: {_e(journal_text)}.</p>
<p class="muted small">Los retiros se aplican en el servidor con
<code>sh deploy/pilot-s1/up.sh withdraw</code> (o con su tarea diaria) y quedan en el diario, que
se copia cifrado con los respaldos. El panel no ve los códigos.</p>
<h3>Respaldos cifrados</h3>{backup_state}
<table><tr><th scope="col">Archivo</th><th scope="col" class="n">Tamaño</th>
<th scope="col">Fecha</th></tr>{backup_rows}</table>
<h3>Salud del servidor</h3><div class="grid"><div><table>{health_rows}</table></div>
<div><table>
<tr><td>Disco</td><td class="n">{_bytes(host.disk_used)} de {_bytes(host.disk_total)}</td></tr>
<tr><td>Memoria disponible</td><td class="n">{_bytes(host.memory_available)} de
{_bytes(host.memory_total)}</td></tr>
<tr><td>Carga (1, 5, 15 min)</td><td class="n">{_e(load)}</td></tr>
<tr><td>Tiempo encendido</td><td class="n">{_e(uptime)}</td></tr></table></div></div>
<p class="muted small">El crédito y el tráfico de salida se comprueban en el portal del
proveedor.</p>
</section>

<section id="exportar"><h2>Exportación científica controlada</h2>
<p>Descarga un CSV con los totales, todas las distribuciones de una variable cada vez (con sus
estados y la procedencia) y las clases de los componentes de evidencia, con las celdas menores de
10 suprimidas y una supresión complementaria por tabla. Identifica el instrumento y el
diccionario. Nunca contiene respuestas, códigos ni referencias de organización. Cada exportación
queda registrada en la auditoría con su huella SHA-256.</p>
<form method="post" action="/admin/exportar"><input type="hidden" name="csrf" value="{_e(csrf)}">
<button type="submit">Exportar agregados (CSV)</button></form>
<h3>Últimas exportaciones</h3>
<table><tr><th scope="col">Fecha (UTC)</th><th scope="col">Cuenta</th>
<th scope="col">SHA-256</th></tr>{export_rows}</table></section>
<p class="muted small">Actualizado {_e(now.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC"))}.
Preguntas: {len(QUESTION_BY_VAR)} cerradas de S1.</p>
"""
    return layout("Panel", body, user, csrf, microdata=microdata)


# --- 057: microdata (ADR-0036) ------------------------------------------------------------

MICRODATA_NOTICE = (
    '<p class="notice"><strong>Vista individual reservada al investigador responsable</strong> '
    "(hoja de información P-v1.0: «Solo el investigador responsable puede ver las respuestas "
    "individuales»). Cada cuestionario aparece con un seudónimo, sin la referencia de la "
    "organización, el código de retiro, la campaña, la hora ni el orden de llegada. Cada consulta "
    "queda registrada. No copie ni difunda respuestas individuales: los resultados se publican "
    "solo agregados y con control de divulgación.</p>"
)


def _substantive(record: Record) -> int:
    states = {"NS", "PNR", "OM", "AB", "NA", "SE"}
    return sum(
        1
        for key, value in record.answers.items()
        if key not in PROVENANCE_VARIABLES
        and value is not None
        and not (isinstance(value, str) and value in states)
    )


def microdata_list(
    *, user: str, csrf: str, records: list[Record], exports: list[Export], now: datetime
) -> str:
    rows = (
        "".join(
            f'<tr><td><a href="/admin/microdatos/{_e(r.pseudonym)}"><code>{_e(r.pseudonym)}</code>'
            f'</a></td><td>{_e(r.instrument)}</td><td class="n">{_substantive(r)}</td></tr>'
            for r in records
        )
        or '<tr><td colspan="3" class="muted">Aún no hay respuestas en este clúster.</td></tr>'
    )
    export_rows = (
        "".join(
            f"<tr><td>{_e(e.id)}</td><td>{_e(e.occurred_at.strftime('%Y-%m-%d %H:%M UTC'))}</td>"
            f'<td>{_e(e.account)}</td><td class="n">{_e(e.rows)}</td>'
            f"<td><code>{_e(e.digest[:16])}…</code></td>"
            f'<td class="{"bad" if e.obsolete else "ok"}">'
            f"{'Obsoleta: destruya todas sus copias' if e.obsolete else 'Vigente'}</td></tr>"
            for e in exports
        )
        or '<tr><td colspan="6" class="muted">Ninguna exportación.</td></tr>'
    )
    body = f"""
<section id="microdatos"><h2>Microdatos <span class="badge">Individual</span></h2>
{MICRODATA_NOTICE}
<table><caption>{len(records)} cuestionarios, ordenados por seudónimo</caption>
<tr><th scope="col">Seudónimo</th><th scope="col">Instrumento</th>
<th scope="col" class="n">Preguntas con respuesta sustantiva</th></tr>{rows}</table>
<p class="small muted">Una respuesta retirada desaparece de esta vista al aplicarse el retiro
(<code>up.sh withdraw</code>). Las preguntas en blanco, no alcanzadas o saltadas se muestran como
estados, nunca como respuestas.</p></section>
<section id="exportar-microdatos"><h2>Exportación cifrada</h2>
<p>Se genera en el servidor, por SSH, con <code>sh deploy/pilot-s1/up.sh microdata-export</code>:
CSV y diccionario de variables cifrados con gpg (AES-256) con una frase que usted escribe y que no
se guarda. El CSV en claro nunca toca el disco. Cada exportación queda sellada con el SHA-256 del
CSV. Si después se aplica un retiro, la exportación queda obsoleta: destruya todas sus copias y
genere otra (<code>up.sh microdata-status</code>).</p>
<table><caption>Exportaciones selladas</caption><tr><th scope="col">N.º</th>
<th scope="col">Fecha</th><th scope="col">Cuenta</th><th scope="col" class="n">Respuestas</th>
<th scope="col">SHA-256 del CSV</th><th scope="col">Estado</th></tr>{export_rows}</table>
</section>
<p class="muted small">Consultado {_e(now.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC"))}.</p>
"""
    return layout("Microdatos", body, user, csrf, base="/admin", microdata=True)


def _prompt(text: str) -> str:
    return f'<br><span class="small muted">{_e(text)}</span>' if text else ""


def microdata_response(
    *, user: str, csrf: str, record: Record, sections: list[tuple[str, list[Answer]]]
) -> str:
    parts = []
    for title, answers in sections:
        rows = "".join(
            f"<tr><td>{_e(a.item)}</td><td>{_e(a.title)}{_prompt(a.prompt)}</td>"
            f"<td>{_e(a.label)}</td><td><code>{_e(a.code)}</code></td></tr>"
            for a in answers
        )
        parts.append(
            f'<table><caption>{_e(title)}</caption><tr><th scope="col">Ítem</th>'
            '<th scope="col">Pregunta</th><th scope="col">Respuesta</th>'
            f'<th scope="col">Código</th></tr>{rows}</table>'
        )
    body = f"""
<section id="cuestionario"><h2>Cuestionario <code>{_e(record.pseudonym)}</code></h2>
{MICRODATA_NOTICE}
<p>Instrumento <code>{_e(record.instrument)}</code>; hoja de información
<code>{_e(record.consent)}</code>.</p>
{"".join(parts)}
<p><a href="/admin/microdatos">Volver a la lista</a></p></section>
"""
    return layout("Cuestionario", body, user, csrf, base="/admin", microdata=True)
