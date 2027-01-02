"""Design system of THEMIS Research, the private research panel (058). Standard library only.

- Identity of THEMIS: the 8-bit logo (drawn here as SVG cells from the 93 x 16 grid of
  ``apps/web/public/brand/themis-logo-8bit.png``), Outfit (OFL), square corners, an 8 px grid and
  the blue of the scales; navy sidebar and top bar, content in dark or light.
- Server-rendered HTML under ``default-src 'none'``: stylesheet, fonts and one script from the
  panel itself, no inline style or script, no external resource. Charts are SVG with the same
  numbers as their text or table (the text is the accessible source; the SVG is ``aria-hidden``).
- Every value is escaped with ``e``.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from html import escape

from themis.research.monitor.results import percent

# --- Logo ------------------------------------------------------------------------------------

# Cells of the official 8-bit logo: B = blue scales, W = text (currentColor), . = empty.
LOGO_GRID = (
    "...BBBBBBBBBBBBBBBBB.........................................................................",
    "..BBBBBBBBBBBBBBBBBBB.....WWWWWWWWW..WWW....WWW..WWWWWWWWW..WWW......WWW..WWWWWW...WWWWWWWW..",
    "..BBB.....BBB......BB.....WWWWWWWWW..WWW....WWW..WWWWWWWWW..WWWW....WWWW..WWWWWW..WWWWWWWWWW.",
    "..B.......BBB.......B.....WWWWWWWWW..WWW....WWW..WWW........WWWWW..WWWWW....WWW...WWW....WWW.",
    "..B.......BBB.......B........WWW.....WWW....WWW..WWW........WWWWW.WWWWWW....WWW...WWW........",
    ".B.B......BBB......B.B.......WWW.....WWWWWWWWWW..WWWWWWWW...WWWWWWWWWWWW....WWW...WWWWWWWW...",
    ".B..B.....BBB.....B..B.......WWW.....WWWWWWWWWW..WWWWWWWW...WWWWWWWWWWWW....WWW....WWWWWWWW..",
    "B....B....BBB....B....B......WWW.....WWWWWWWWWW..WWWWWWWW...WWW.WWWW.WWW....WWW.....WWWWWWWW.",
    "BBBBBBB...BBB...BBBBBBB......WWW.....WWW....WWW..WWW........WWW..WW..WWW....WWW..........WWW.",
    "BBBBBBB...BBB...BBBBBBB......WWW.....WWW....WWW..WWW........WWW......WWW....WWW...WWW....WWW.",
    ".BBBBB....BBB....BBBBB.......WWW.....WWW....WWW..WWWWWWWWW..WWW......WWW..WWWWWW..WWWWWWWWWW.",
    "..........BBB................WWW.....WWW....WWW..WWWWWWWWW..WWW......WWW..WWWWWW...WWWWWWWW..",
    ".........BBBBB...............................................................................",
    "........BBBBBBB..............................................................................",
    ".......BBBBBBBBB.............................................................................",
    ".......BBBBBBBBB.............................................................................",
)


def _logo_paths() -> tuple[str, str]:
    """Two SVG path data strings (scales, text), one rectangle per horizontal run of cells."""
    parts: dict[str, list[str]] = {"B": [], "W": []}
    for y, row in enumerate(LOGO_GRID):
        x = 0
        while x < len(row):
            kind = row[x]
            start = x
            while x < len(row) and row[x] == kind:
                x += 1
            if kind in parts:
                parts[kind].append(f"M{start} {y}h{x - start}v1h-{x - start}z")
    return "".join(parts["B"]), "".join(parts["W"])


_SCALES, _TEXT = _logo_paths()


def logo(css_class: str = "logo", label: str = "THEMIS") -> str:
    return (
        f'<svg class="{css_class}" viewBox="0 0 93 16" role="img" aria-label="{e(label)}" '
        'shape-rendering="crispEdges">'
        f'<path class="logo-scales" d="{_SCALES}"></path>'
        f'<path class="logo-text" d="{_TEXT}"></path></svg>'
    )


# --- Icons (16 x 16, stroke in currentColor) ------------------------------------------------

_ICONS = {
    "overview": '<rect x="2" y="2" width="5" height="5"/><rect x="9" y="2" width="5" height="5"/>'
    '<rect x="2" y="9" width="5" height="5"/><rect x="9" y="9" width="5" height="5"/>',
    "funnel": '<path d="M2 3h12l-4.5 5.5V13l-3 1.5V8.5z"/>',
    "results": '<path d="M2 3h8M2 6.5h12M2 10h6M2 13.5h10"/>',
    "microdata": '<rect x="2" y="2" width="12" height="12"/><path d="M2 6h12M6 6v8"/>',
    "lab": '<path d="M6 2h4M7 2v4.5L3 13.5h10L9 6.5V2"/><path d="M5 10.5h6"/>',
    "quality": '<path d="M8 1.5 13.5 4v4c0 3.2-2.4 5.6-5.5 6.5C4.9 13.6 2.5 11.2 2.5 8V4z"/>'
    '<path d="m5.5 8 2 2 3-3.5"/>',
    "territory": '<path d="M8 14.5s-4.5-4.3-4.5-8a4.5 4.5 0 0 1 9 0c0 3.7-4.5 8-4.5 8z"/>'
    '<circle cx="8" cy="6.5" r="1.6"/>',
    "organisations": '<path d="M2.5 14V4.5L8 2v12M8 6h5.5v8M1.5 14h13"/>'
    '<path d="M4.5 6.5h1M4.5 9h1M4.5 11.5h1M10.5 8.5h1M10.5 11h1"/>',
    "exports": '<path d="M8 2v8M4.5 6.5 8 10l3.5-3.5M2.5 13.5h11"/>',
    "withdrawals": '<path d="M3 7h7a3.5 3.5 0 0 1 0 7H6M3 7l3-3M3 7l3 3"/>',
    "backups": '<rect x="2" y="3" width="12" height="4"/><rect x="2" y="9" width="12" height="4"/>'
    '<path d="M4.5 5h1M4.5 11h1"/>',
    "infrastructure": '<rect x="2" y="2.5" width="12" height="4.5"/><rect x="2" y="9" '
    'width="12" height="4.5"/><path d="M11 4.75h1M11 11.25h1"/>',
    "audit": '<path d="M4 2h6l3 3v9H4z"/><path d="M10 2v3h3M6 8h5M6 10.5h5"/>',
    "menu": '<path d="M2 4h12M2 8h12M2 12h12"/>',
    "theme": '<path d="M13 9.5A5.5 5.5 0 1 1 6.5 3 4.5 4.5 0 0 0 13 9.5z"/>',
    "logout": '<path d="M6 2.5H3v11h3M10 5l3 3-3 3M13 8H6"/>',
    "print": '<path d="M4 6V2h8v4M4 11H2V6h12v5h-2M4 9h8v5H4z"/>',
    "info": '<circle cx="8" cy="8" r="6"/><path d="M8 7.5v3.5M8 5v.5"/>',
}


def icon(name: str) -> str:
    return (
        '<svg class="icon" viewBox="0 0 16 16" aria-hidden="true" fill="none" '
        f'stroke="currentColor" stroke-width="1.5" stroke-linecap="square">{_ICONS[name]}</svg>'
    )


# --- Navigation -------------------------------------------------------------------------------


@dataclass(frozen=True)
class Section:
    key: str
    path: str
    title: str
    icon: str
    group: str


SECTIONS: tuple[Section, ...] = (
    Section("overview", "/admin", "Vista general", "overview", "Seguimiento"),
    Section("participation", "/admin/participacion", "Participación", "funnel", "Seguimiento"),
    Section("results", "/admin/resultados", "Resultados", "results", "Análisis"),
    Section("microdata", "/admin/microdatos", "Microdatos", "microdata", "Análisis"),
    Section("lab", "/admin/laboratorio", "Laboratorio neutrosófico", "lab", "Análisis"),
    Section("quality", "/admin/calidad", "Calidad de datos", "quality", "Análisis"),
    Section("territory", "/admin/territorio", "Territorio", "territory", "Análisis"),
    Section(
        "organisations",
        "/admin/organizaciones",
        "Organizaciones vinculadas",
        "organisations",
        "Análisis",
    ),
    Section("exports", "/admin/exportaciones", "Exportaciones", "exports", "Datos y operación"),
    Section(
        "withdrawals", "/admin/retiros", "Solicitudes de retiro", "withdrawals", "Datos y operación"
    ),
    Section("backups", "/admin/respaldos", "Respaldos", "backups", "Datos y operación"),
    Section(
        "infrastructure",
        "/admin/infraestructura",
        "Infraestructura",
        "infrastructure",
        "Datos y operación",
    ),
    Section("audit", "/admin/auditoria", "Auditoría", "audit", "Datos y operación"),
)
SECTION_BY_KEY = {s.key: s for s in SECTIONS}


@dataclass(frozen=True)
class Shell:
    """What every page of the panel shows around its content."""

    user: str
    csrf: str
    microdata: bool
    campaign: str  # short status text for the top bar
    campaign_tone: str  # ok | warn | bad | muted
    updated: str  # "2027-01-02 09:15" in America/Guayaquil


# --- Helpers ----------------------------------------------------------------------------------


def e(value: object) -> str:
    return escape(str(value), quote=True)


def number(value: int) -> str:
    """Spanish thousands separator (thin space) for counts."""
    return f"{value:,}".replace(",", " ")


def decimal(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def share(n: int, base: int) -> Fraction | None:
    return Fraction(n, base) if base else None


def tip(text: str) -> str:
    """Short explanation on hover and keyboard focus (CSS only; the text is also its label)."""
    return (
        f'<span class="tip" tabindex="0" role="note" aria-label="{e(text)}" data-tip="{e(text)}">'
        "?</span>"
    )


def badge(text: str, tone: str = "accent") -> str:
    return f'<span class="badge {e(tone)}">{e(text)}</span>'


def notice(html: str, tone: str = "info") -> str:
    """``html`` is markup built by the caller (escaped values only)."""
    return f'<div class="notice {e(tone)}" role="note">{html}</div>'


def empty(text: str) -> str:
    return f'<p class="empty">{e(text)}</p>'


def kpi(label: str, value: str, note: str = "", *, tone: str = "", hint: str = "") -> str:
    """``value`` and ``note`` are escaped here; ``hint`` becomes a tooltip."""
    extra = f'<p class="kpi-note">{e(note)}</p>' if note else ""
    return (
        f'<div class="kpi {e(tone)}"><p class="kpi-label">{e(label)}{tip(hint) if hint else ""}'
        f'</p><p class="kpi-value">{e(value)}</p>{extra}</div>'
    )


def card(
    title: str, body: str, *, eyebrow: str = "", extra: str = "", css: str = "", ident: str = ""
) -> str:
    """``body`` and ``extra`` are markup; ``title`` and ``eyebrow`` are escaped."""
    head = f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ""
    anchor = f' id="{e(ident)}"' if ident else ""
    return (
        f'<section class="card {e(css)}"{anchor}><header class="card-head">{head}'
        f"<h2>{e(title)}{extra}</h2></header>{body}</section>"
    )


def table(
    headers: Sequence[str],
    rows: Iterable[Sequence[object]],
    *,
    numeric: Iterable[int] = (),
    caption: str = "",
    empty_text: str = "Sin datos",
    raw: Iterable[int] = (),
) -> str:
    """A compact table. Columns in ``raw`` are markup built by the caller; the rest is escaped."""
    nums, marks = set(numeric), set(raw)
    head = "".join(
        f'<th scope="col"{' class="n"' if i in nums else ""}>{e(h)}</th>'
        for i, h in enumerate(headers)
    )
    body = "".join(
        "<tr>"
        + "".join(
            f"<td{' class="n"' if i in nums else ''}>{v if i in marks else e(v)}</td>"
            for i, v in enumerate(row)
        )
        + "</tr>"
        for row in rows
    )
    if not body:
        body = f'<tr><td colspan="{len(headers)}" class="muted">{e(empty_text)}</td></tr>'
    cap = f"<caption>{e(caption)}</caption>" if caption else ""
    return (
        f'<div class="table-wrap"><table>{cap}<thead><tr>{head}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


# --- Charts -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Bar:
    label: str
    n: int
    share: Fraction | None
    kind: str = "value"  # value | state | applicability | provenance
    note: str = ""


def bars(rows: Sequence[Bar], *, scale: int | None = None) -> str:
    """Horizontal bars with the count and the share in text next to each bar."""
    if not rows:
        return empty("Sin datos")
    top = scale or max((r.n for r in rows), default=0) or 1
    out = []
    for r in rows:
        width = min(100.0, r.n * 100 / top)
        note = f'<span class="hb-note">{e(r.note)}</span>' if r.note else ""
        out.append(
            f'<li class="hb {e(r.kind)}"><span class="hb-label">{e(r.label)}{note}</span>'
            '<svg class="hb-bar" viewBox="0 0 100 10" preserveAspectRatio="none" '
            'aria-hidden="true">'
            f'<rect class="track" width="100" height="10"></rect>'
            f'<rect class="fill" width="{width:.2f}" height="10"></rect></svg>'
            f'<span class="hb-n">{number(r.n)}</span>'
            f'<span class="hb-p">{e(percent(r.share)) if r.share is not None else "—"}</span></li>'
        )
    return f'<ul class="hbars">{"".join(out)}</ul>'


@dataclass(frozen=True)
class Segment:
    label: str
    n: int
    css: str


def stacked(segments: Sequence[Segment], *, label: str) -> str:
    """One stacked bar with its legend (label, count and share of the total in text)."""
    total = sum(s.n for s in segments)
    if total == 0:
        return empty("Sin respuestas todavía")
    x = 0.0
    rects = []
    for s in segments:
        if s.n == 0:
            continue
        w = s.n * 100 / total
        rects.append(
            f'<rect class="seg {e(s.css)}" x="{x:.3f}" width="{w:.3f}" height="12"></rect>'
        )
        x += w
    legend = "".join(
        f'<li><span class="swatch {e(s.css)}" aria-hidden="true"></span>{e(s.label)}'
        f'<span class="n">{number(s.n)} · {e(percent(share(s.n, total)))}</span></li>'
        for s in segments
    )
    return (
        f'<figure class="stack"><svg viewBox="0 0 100 12" preserveAspectRatio="none" '
        f'aria-hidden="true">{"".join(rects)}</svg>'
        f'<figcaption class="sr">{e(label)}</figcaption><ul class="legend">{legend}</ul></figure>'
    )


def _axis_day(day: str) -> str:
    return f"{day[8:10]}/{day[5:7]}"


def progress_chart(
    daily: Sequence[tuple[str, int, int]],
    *,
    opens_on: date | None,
    deadline: date | None,
    goal: int,
) -> str:
    """Cumulative received (line), the linear path to the goal (dashed) and the goal.

    The expected path is an operational reference (goal spread evenly over the campaign days),
    not a forecast or a scientific result.
    """
    if opens_on is None or deadline is None or deadline <= opens_on:
        return empty("Sin campaña con fechas: no hay progreso que dibujar.")
    if not daily:
        return empty("El panel registra el total acumulado una vez al día; aún no hay registros.")
    days = (deadline - opens_on).days + 1
    width, height, left, bottom, top_pad = 640, 220, 44, 28, 12
    plot_w, plot_h = width - left - 12, height - bottom - top_pad
    top = max(goal, max(c for _, _, c in daily), 1)

    def xy(day_index: float, value: float) -> tuple[float, float]:
        return (
            left + plot_w * day_index / max(days - 1, 1),
            top_pad + plot_h - plot_h * value / top,
        )

    points = []
    for day, _new, cumulative in daily:
        try:
            d = date.fromisoformat(day)
        except ValueError:
            continue
        if opens_on <= d <= deadline:
            points.append(xy((d - opens_on).days, cumulative))
    real = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    x0, y0 = xy(0, 0)
    x1, y1 = xy(days - 1, goal)
    gx0, gy = xy(0, goal)
    ticks = "".join(
        f'<line class="gridline" x1="{left}" x2="{width - 12}" y1="{xy(0, v)[1]:.1f}" '
        f'y2="{xy(0, v)[1]:.1f}"></line>'
        f'<text class="tick" x="{left - 6}" y="{xy(0, v)[1] + 3:.1f}" text-anchor="end">{v}</text>'
        for v in (0, top // 2, top)
    )
    dots = "".join(
        f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="2.5"></circle>' for x, y in points[-1:]
    )
    return (
        f'<svg class="chart" viewBox="0 0 {width} {height}" aria-hidden="true">{ticks}'
        f'<line class="goal" x1="{gx0:.1f}" x2="{x1:.1f}" y1="{gy:.1f}" y2="{gy:.1f}"></line>'
        f'<line class="expected" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"></line>'
        f'<polyline class="real" points="{real}"></polyline>{dots}'
        f'<text class="tick" x="{left}" y="{height - 8}">'
        f"{e(_axis_day(opens_on.isoformat()))}</text>"
        f'<text class="tick" x="{width - 12}" y="{height - 8}" text-anchor="end">'
        f"{e(_axis_day(deadline.isoformat()))}</text></svg>"
        '<ul class="legend inline"><li><span class="swatch real" aria-hidden="true"></span>'
        'Recibidas (acumulado)</li><li><span class="swatch expected" aria-hidden="true"></span>'
        'Ritmo uniforme hacia la meta (referencia operativa)</li><li><span class="swatch goal" '
        f'aria-hidden="true"></span>Meta de {number(goal)} válidas</li></ul>'
    )


def daily_columns(daily: Sequence[tuple[str, int, int]], *, last: int = 45) -> str:
    rows = list(daily)[-last:]
    if not rows:
        return empty("Aún no hay días registrados.")
    width, height, bottom = 640, 150, 22
    top = max((n for _, n, _ in rows), default=0) or 1
    # At least 14 slots: a few days stay narrow columns on the left instead of one wide block.
    step = (width - 20) / max(len(rows), 14)
    cols = []
    for i, (_day, n, _c) in enumerate(rows):
        h = (height - bottom - 10) * n / top
        x = 10 + i * step
        cols.append(
            f'<rect class="col" x="{x + step * 0.15:.1f}" y="{height - bottom - h:.1f}" '
            f'width="{step * 0.7:.1f}" height="{h:.1f}"></rect>'
        )
    end = 10 + len(rows) * step
    last_tick = (
        f'<text class="tick" x="{end:.1f}" y="{height - 6}" text-anchor="end">'
        f"{e(_axis_day(rows[-1][0]))}</text>"
        if len(rows) > 1
        else ""
    )
    return (
        f'<svg class="chart short" viewBox="0 0 {width} {height}" aria-hidden="true">'
        f'{"".join(cols)}<text class="tick" x="10" y="{height - 6}">'
        f"{e(_axis_day(rows[0][0]))}</text>{last_tick}"
        f'<text class="tick" x="10" y="12">máx. {top} en un día</text></svg>'
    )


def calendar(daily: Sequence[tuple[str, int, int]]) -> str:
    """Weeks (columns) by weekday (rows), shaded by the number received that day (4 levels)."""
    values: dict[date, int] = {}
    for day, n, _c in daily:
        try:
            values[date.fromisoformat(day)] = n
        except ValueError:
            continue
    if len(values) < 7:
        return empty("El calendario aparece con al menos siete días registrados.")
    first, last = min(values), max(values)
    start = first - timedelta(days=first.weekday())
    top = max(values.values()) or 1
    cells = []
    weeks = (last - start).days // 7 + 1
    for w in range(weeks):
        for d in range(7):
            when = start + timedelta(days=w * 7 + d)
            if when < first or when > last:
                continue
            n = values.get(when, 0)
            level = 0 if n == 0 else min(4, 1 + (n * 4 - 1) // top)
            cells.append(
                f'<rect class="cal l{level}" x="{w * 14 + 28}" y="{d * 14}" width="12" '
                f'height="12"><title>{when.isoformat()}: {n}</title></rect>'
            )
    labels = "".join(
        f'<text class="tick" x="0" y="{d * 14 + 10}">{name}</text>'
        for d, name in ((0, "lun"), (2, "mié"), (4, "vie"), (6, "dom"))
    )
    # Fixed cell size (about 24 px): the calendar never grows with the width of the card.
    view_w = weeks * 14 + 30
    return (
        f'<svg class="calendar" width="{view_w * 1.7:.0f}" height="{98 * 1.7:.0f}" '
        f'viewBox="0 0 {view_w} 98" role="img" '
        f'aria-label="Calendario de recepción por día">{labels}{"".join(cells)}</svg>'
    )


# --- Page shell ------------------------------------------------------------------------------


def _head(title: str) -> str:
    return (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow">'
        '<meta name="referrer" content="same-origin">'
        f"<title>{e(title)} · THEMIS Research</title>"
        '<link rel="stylesheet" href="/admin/estilo.css">'
        '<script src="/admin/static/panel.js"></script></head>'
    )


def page(
    shell: Shell, active: str, title: str, body: str, *, subtitle: str = "", actions: str = ""
) -> str:
    """A page of the panel: sidebar, top bar and content. ``body`` and ``actions`` are markup."""
    groups: dict[str, list[str]] = {}
    for s in SECTIONS:
        if s.key == "microdata" and not shell.microdata:
            continue
        current = ' aria-current="page"' if s.key == active else ""
        groups.setdefault(s.group, []).append(
            f'<li><a href="{s.path}"{current}>{icon(s.icon)}<span class="label">{e(s.title)}'
            "</span></a></li>"
        )
    nav = "".join(
        f'<p class="nav-group">{e(group)}</p><ul>{"".join(items)}</ul>'
        for group, items in groups.items()
    )
    sub = f'<p class="page-sub">{e(subtitle)}</p>' if subtitle else ""
    return (
        _head(title) + '<body class="app"><a class="skip" href="#contenido">Saltar al contenido</a>'
        '<input type="checkbox" id="nav-collapsed" class="nav-state" '
        'aria-label="Plegar o desplegar el menú">'
        '<div class="shell"><aside class="sidebar" aria-label="Secciones del panel">'
        f'<a class="brand" href="/admin">{logo()}<span class="brand-sub">Research</span></a>'
        f'<nav class="nav">{nav}</nav>'
        '<p class="sidebar-foot">Acceso privado por túnel SSH</p></aside>'
        '<div class="workspace"><header class="topbar">'
        f'<label class="icon-button menu" for="nav-collapsed" title="Menú">{icon("menu")}'
        '<span class="sr">Menú</span></label>'
        '<p class="topbar-title">THEMIS Research</p>'
        f'<p class="chip {e(shell.campaign_tone)}"><span class="dot" aria-hidden="true"></span>'
        f"{e(shell.campaign)}</p>"
        f'<p class="topbar-meta">Actualizado <time>{e(shell.updated)}</time></p>'
        '<button class="icon-button" type="button" data-action="theme" hidden '
        f'title="Tema claro u oscuro">{icon("theme")}<span class="sr">Cambiar tema</span></button>'
        f'<p class="user">{e(shell.user)}</p>'
        '<form class="inline" method="post" action="/admin/salir">'
        f'<input type="hidden" name="csrf" value="{e(shell.csrf)}">'
        f'<button class="ghost" type="submit">{icon("logout")}<span>Salir</span></button>'
        "</form></header>"
        f'<main id="contenido" tabindex="-1"><div class="page-head"><div><h1>{e(title)}</h1>'
        f'{sub}</div><div class="page-actions">{actions}</div></div>{body}</main>'
        "</div></div></body></html>"
    )


def bare(title: str, body: str, *, css: str = "bare") -> str:
    """A page without the shell (sign-in, errors, printable report). ``body`` is markup."""
    return _head(title) + f'<body class="{e(css)}">{body}</body></html>'


# --- Stylesheet ---------------------------------------------------------------------------------

_DARK = (
    "--bg:#0b1220;--panel:#111b2d;--raised:#172338;--line:#24344f;--line-soft:#1b2940;"
    "--text:#eef2f8;--muted:#9eb0c9;--faint:#6e809c;--accent:#679cfc;--accent-soft:#1c2f55;"
    "--on-accent:#07101f;--ok:#5fd3a1;--warn:#f2b453;--bad:#ff7d73;--track:#1d2a41;"
    "--v:#679cfc;--f:#f08a4b;--iu:#b48cf0;--io:#8b98ad;--nap:#34445f;color-scheme:dark;"
)
_LIGHT = (
    "--bg:#f3f5f9;--panel:#ffffff;--raised:#eef2f8;--line:#d6deea;--line-soft:#e6ebf3;"
    "--text:#12203a;--muted:#4f5f79;--faint:#7a879c;--accent:#1f5fd6;--accent-soft:#e3ecfd;"
    "--on-accent:#ffffff;--ok:#11774a;--warn:#925600;--bad:#b83227;--track:#e4e9f1;"
    "--v:#1f5fd6;--f:#c75a12;--iu:#7a4fc4;--io:#6f7b8f;--nap:#c9d2df;color-scheme:light;"
)

CSS = (
    "@font-face{font-family:Outfit;src:url(/admin/static/outfit-400.ttf) format('truetype');"
    "font-weight:400;font-display:swap}"
    "@font-face{font-family:Outfit;src:url(/admin/static/outfit-600.ttf) format('truetype');"
    "font-weight:600;font-display:swap}"
    ":root{" + _DARK + "--nav:#081022;--nav-2:#0e1a33;--nav-line:#1d2c4a;--nav-text:#dfe7f6;"
    "--nav-muted:#8fa1c2;--u:8px;--side:248px}"
    "@media (prefers-color-scheme:light){:root:not([data-theme=dark]){" + _LIGHT + "}}"
    ":root[data-theme=light]{" + _LIGHT + "}:root[data-theme=dark]{" + _DARK + "}"
    """
*,*::before,*::after{box-sizing:border-box;border-radius:0}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 Outfit,system-ui,-apple-system,
"Segoe UI",sans-serif;font-variant-numeric:tabular-nums}
a{color:var(--accent);text-underline-offset:.18em}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
h1,h2,h3,h4{font-weight:600;line-height:1.25;margin:0}
p{margin:0 0 var(--u)}code,kbd,pre{font-family:ui-monospace,"Cascadia Mono",Consolas,monospace;
font-size:.86em}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-999px;top:8px;z-index:50;background:var(--accent);
color:var(--on-accent);padding:8px 12px}.skip:focus{left:8px}
.icon{width:16px;height:16px;flex:none}
.logo{display:block;height:20px;width:auto}.logo-scales{fill:#679cfc}.logo-text{fill:#f4f7fc}
/* Shell */
.nav-state{position:fixed;opacity:0;pointer-events:none;width:1px;height:1px}
.shell{display:grid;grid-template-columns:var(--side) minmax(0,1fr);min-height:100vh}
.sidebar{position:sticky;top:0;height:100vh;overflow-y:auto;background:var(--nav);
color:var(--nav-text);border-right:1px solid var(--nav-line);display:flex;flex-direction:column;
padding:16px 12px}
.brand{display:flex;align-items:baseline;gap:8px;padding:4px 8px 16px;text-decoration:none;
color:var(--nav-text);border-bottom:1px solid var(--nav-line);margin-bottom:8px}
.brand-sub{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--nav-muted)}
.nav-group{margin:14px 8px 4px;font-size:11px;letter-spacing:.12em;text-transform:uppercase;
color:var(--nav-muted)}
.nav ul{list-style:none;margin:0;padding:0}
.nav a{display:flex;align-items:center;gap:10px;padding:7px 10px;color:var(--nav-text);
text-decoration:none;border-left:3px solid transparent;font-size:14px}
.nav a:hover{background:var(--nav-2)}
.nav a[aria-current=page]{background:var(--nav-2);border-left-color:#679cfc;color:#fff}
.sidebar-foot{margin-top:auto;padding:12px 8px 0;font-size:12px;color:var(--nav-muted)}
.workspace{min-width:0;display:flex;flex-direction:column}
.topbar{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:12px;
min-height:56px;padding:8px 20px;background:var(--nav);color:var(--nav-text);
border-bottom:1px solid var(--nav-line);flex-wrap:wrap}
.topbar p{margin:0}.topbar-title{font-weight:600;letter-spacing:.02em;margin-right:auto!important}
.topbar-meta,.user{font-size:13px;color:var(--nav-muted)}
.chip{display:inline-flex;align-items:center;gap:6px;font-size:13px;padding:3px 10px;
border:1px solid var(--nav-line);background:var(--nav-2)}
.chip .dot{width:8px;height:8px;background:var(--nav-muted)}
.chip.ok .dot{background:#5fd3a1}.chip.warn .dot{background:#f2b453}
.chip.bad .dot{background:#ff7d73}
.icon-button,.ghost{display:inline-flex;align-items:center;gap:6px;font:inherit;font-size:13px;
color:var(--nav-text);background:transparent;border:1px solid var(--nav-line);padding:6px 10px;
cursor:pointer;min-height:34px}
.icon-button:hover,.ghost:hover{background:var(--nav-2)}
.menu{display:inline-flex}
.nav-state:checked~.shell{grid-template-columns:64px minmax(0,1fr)}
.nav-state:checked~.shell .label,.nav-state:checked~.shell .nav-group,
.nav-state:checked~.shell .brand-sub,.nav-state:checked~.shell .sidebar-foot{display:none}
.nav-state:checked~.shell .brand .logo{height:14px;width:34px;overflow:hidden}
.nav-state:checked~.shell .nav a{justify-content:center;padding:9px 0}
.nav-state:focus-visible~.shell .menu{outline:2px solid #679cfc}
main{padding:24px clamp(16px,3vw,32px) 48px;max-width:1440px;width:100%}
main:focus{outline:none}
.page-head{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;
flex-wrap:wrap;margin-bottom:20px}
.page-head h1{font-size:24px}.page-sub{color:var(--muted);margin:4px 0 0;max-width:80ch}
.page-actions{display:flex;gap:8px;flex-wrap:wrap}
/* Components */
.grid{display:grid;gap:16px}
.g2{grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}
.g3{grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.kpis{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));
margin-bottom:16px}
.kpi{background:var(--panel);border:1px solid var(--line);padding:14px 16px;position:relative}
.kpi::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--line)}
.kpi.accent::before{background:var(--accent)}.kpi.ok::before{background:var(--ok)}
.kpi.warn::before{background:var(--warn)}.kpi.bad::before{background:var(--bad)}
.kpi-label{font-size:13px;color:var(--muted);margin:0 0 4px;display:flex;gap:6px;align-items:center}
.kpi-value{font-size:26px;font-weight:600;margin:0;line-height:1.15}
.kpi-note{font-size:12px;color:var(--faint);margin:6px 0 0}
.card{background:var(--panel);border:1px solid var(--line);padding:16px 18px;min-width:0}
.card+.card,.grid+.card,.card+.grid,.kpis+.card,.notice+.grid,.notice+.card{margin-top:16px}
.grid>.card{margin-top:0}.tabs+.grid{margin-top:0}
.card-head{margin-bottom:12px}.card-head h2{font-size:16px;display:flex;gap:8px;
align-items:center;flex-wrap:wrap}
.eyebrow{font-size:12px;color:var(--faint);letter-spacing:.06em;text-transform:uppercase;
margin:0 0 2px}
.badge{display:inline-block;font-size:11px;font-weight:600;letter-spacing:.04em;padding:1px 7px;
border:1px solid currentColor;text-transform:uppercase}
.badge.accent{color:var(--accent)}.badge.warn{color:var(--warn)}.badge.ok{color:var(--ok)}
.badge.bad{color:var(--bad)}.badge.muted{color:var(--muted)}
.notice{border:1px solid var(--line);border-left:3px solid var(--accent);background:var(--raised);
padding:10px 14px;font-size:14px;margin-bottom:16px}
.notice p:last-child{margin:0}.notice.warn{border-left-color:var(--warn)}
.notice.bad{border-left-color:var(--bad)}.notice.exp{border-left-color:var(--iu)}
.empty{border:1px dashed var(--line);color:var(--muted);padding:18px;text-align:center;margin:0}
.muted{color:var(--muted)}.small{font-size:13px}.ok{color:var(--ok)}.warn{color:var(--warn)}
.bad{color:var(--bad)}
.tip{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;
font-size:11px;font-weight:600;border:1px solid var(--faint);color:var(--muted);cursor:help;
position:relative;flex:none}
.tip:hover::after,.tip:focus::after{content:attr(data-tip);position:absolute;left:50%;top:22px;
transform:translateX(-50%);z-index:30;width:max-content;max-width:280px;padding:8px 10px;
background:var(--text);color:var(--bg);font-size:12px;font-weight:400;line-height:1.4;
text-transform:none;letter-spacing:0;text-align:left}
.table-wrap{overflow-x:auto;margin:0 0 8px}
table{border-collapse:collapse;width:100%;font-size:14px}
caption{text-align:left;color:var(--muted);font-size:13px;padding:0 0 6px}
th,td{text-align:left;padding:6px 10px;border-bottom:1px solid var(--line-soft);vertical-align:top}
thead th{color:var(--muted);font-weight:600;font-size:12px;letter-spacing:.03em;
border-bottom:1px solid var(--line);white-space:nowrap}
td.n,th.n{text-align:right;white-space:nowrap}tbody tr:hover{background:var(--raised)}
tr.state td{color:var(--muted)}
button,.button{font:inherit;display:inline-flex;align-items:center;gap:8px;padding:8px 14px;
border:1px solid var(--accent);background:var(--accent);color:var(--on-accent);cursor:pointer;
text-decoration:none;font-weight:600;font-size:14px;min-height:38px}
button.secondary,.button.secondary{background:transparent;color:var(--accent)}
form.inline{display:inline}
details{border-top:1px solid var(--line-soft);margin-top:8px;padding-top:6px}
summary{cursor:pointer;color:var(--muted);font-size:13px}
summary:hover{color:var(--text)}
.tabs{display:flex;gap:4px;flex-wrap:wrap;border-bottom:1px solid var(--line);margin-bottom:16px}
.tabs a{padding:8px 12px;color:var(--muted);text-decoration:none;border-bottom:2px solid
transparent;margin-bottom:-1px;font-size:14px}
.tabs a:hover{color:var(--text)}.tabs a[aria-current=page]{color:var(--text);
border-bottom-color:var(--accent)}
.segmented{display:inline-flex;border:1px solid var(--line)}
.segmented a{padding:6px 12px;font-size:13px;color:var(--muted);text-decoration:none}
.segmented a[aria-current=true]{background:var(--accent-soft);color:var(--text)}
.stat-line{display:flex;gap:14px;flex-wrap:wrap;font-size:13px;color:var(--muted);margin:0 0 10px}
.stat-line strong{color:var(--text);font-weight:600}
code.hash{word-break:break-all;font-size:12px}
pre.command{background:var(--raised);border:1px solid var(--line);padding:10px 12px;
overflow-x:auto;margin:0 0 8px;white-space:pre-wrap;word-break:break-all}
/* Horizontal bars */
.hbars{list-style:none;margin:0;padding:0;display:grid;gap:6px}
.hbars+p,.hbars+.hbars,.map-note+.hbars{margin-top:14px}
.hb{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(60px,1fr) 52px 64px;gap:10px;
align-items:center;font-size:14px}
.hb-label{min-width:0}.hb-note{display:block;font-size:12px;color:var(--faint)}
.hb-bar{width:100%;height:10px;display:block}.hb-bar .track{fill:var(--track)}
.hb-bar .fill{fill:var(--accent)}.hb.state .fill{fill:var(--io)}
.hb.applicability .fill{fill:var(--nap)}.hb.provenance .fill{fill:var(--iu)}
.hb.state,.hb.applicability{color:var(--muted)}
.hb-n,.hb-p{text-align:right;white-space:nowrap}.hb-p{color:var(--muted)}
/* Stacked bars */
.stack{margin:12px 0}.kv+.table-wrap{margin-top:14px}
.stack svg{width:100%;height:16px;display:block;background:var(--track)}
.seg.v{fill:var(--v)}.seg.f{fill:var(--f)}.seg.iu{fill:var(--iu)}.seg.io{fill:var(--io)}
.seg.nap{fill:var(--nap)}
.legend{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:4px;font-size:13px}
.legend li{display:flex;align-items:center;gap:8px}.legend .n{margin-left:auto;color:var(--muted)}
.legend.inline{display:flex;flex-wrap:wrap;gap:6px 18px}
.swatch{width:12px;height:12px;display:inline-block;flex:none;background:var(--line)}
.swatch.v{background:var(--v)}.swatch.f{background:var(--f)}.swatch.iu{background:var(--iu)}
.swatch.io{background:var(--io)}.swatch.nap{background:var(--nap)}
.swatch.real{background:var(--accent)}.swatch.expected{background:transparent;
border-top:2px dashed var(--warn);height:2px}.swatch.goal{background:var(--ok);height:2px}
/* Line and column charts */
.chart{width:100%;height:auto;display:block}
.chart .gridline{stroke:var(--line-soft);stroke-width:1}
.chart .tick{fill:var(--faint);font-size:11px;font-family:Outfit,system-ui,sans-serif}
.chart .real{fill:none;stroke:var(--accent);stroke-width:2.5}
.chart .dot{fill:var(--accent)}
.chart .expected{stroke:var(--warn);stroke-width:1.5;stroke-dasharray:5 5}
.chart .goal{stroke:var(--ok);stroke-width:1.5}
.chart .col{fill:var(--accent)}
.calendar{max-width:100%;height:auto;display:block}
.calendar .tick{fill:var(--faint);font-size:9px}
.cal.l0{fill:var(--track)}.cal.l1{fill:#2b4d8f}.cal.l2{fill:#3f6fc9}.cal.l3{fill:#5a8ef0}
.cal.l4{fill:#8db4ff}
/* Progress */
.meter{height:10px;background:var(--track);margin:8px 0 4px;display:block;width:100%}
.meter rect{fill:var(--accent)}
/* Funnel */
.funnel{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.funnel li{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(80px,2fr) 64px 92px;gap:12px;
align-items:center;font-size:14px}
.funnel svg{width:100%;height:22px;display:block}.funnel .track{fill:var(--track)}
.funnel .fill{fill:var(--accent)}.funnel li.neg .fill{fill:var(--f)}
.funnel li.out .fill{fill:var(--io)}
.funnel .n{text-align:right}.funnel .rate{text-align:right;color:var(--muted);font-size:13px}
/* Map */
.map{width:100%;max-width:520px;height:auto;display:block}
.map .c0{fill:var(--track)}.map .c1{fill:#2b4d8f}.map .c2{fill:#3f6fc9}.map .c3{fill:#5a8ef0}
.map .c4{fill:#8db4ff}.map-note{font-size:12px;color:var(--faint)}
.map .inset-frame{fill:none;stroke:var(--faint);stroke-width:.3}
.swatch.map-l0{background:var(--track)}.swatch.map-l1{background:#2b4d8f}
.swatch.map-l4{background:#8db4ff}
/* Microdata */
.split{display:grid;grid-template-columns:minmax(260px,340px) minmax(0,1fr);gap:16px;
align-items:start}
.records{list-style:none;margin:0;padding:0;border:1px solid var(--line);max-height:70vh;
overflow-y:auto;background:var(--panel)}
.records a{display:flex;justify-content:space-between;gap:8px;padding:8px 12px;
text-decoration:none;color:var(--text);border-bottom:1px solid var(--line-soft);font-size:14px}
.records a:hover{background:var(--raised)}
.records a[aria-current=page]{background:var(--accent-soft);
border-left:3px solid var(--accent)}
.records .meta{color:var(--muted);font-size:12px}
.search{display:flex;gap:8px;margin:0 0 10px}.search input{flex:1}
.pager{display:flex;justify-content:space-between;align-items:center;gap:8px;margin:10px 0 0;
font-size:13px}
.answer{table-layout:fixed}.answer th:first-child{width:64px}.answer th:nth-child(3){width:32%}
.answer th:nth-child(4){width:120px}.answer td{overflow-wrap:anywhere}
.record-head{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;
flex-wrap:wrap}.record-nav{display:flex;gap:8px;justify-content:flex-end;margin-top:8px}
.answer td:first-child{color:var(--faint)}
.answer .code{color:var(--faint);font-size:12px}
.answer tr.st td:nth-child(3){color:var(--muted);font-style:italic}
.answer tr.skip td:nth-child(3){color:var(--faint)}
.kv{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;font-size:14px;margin:0}
.kv dt{color:var(--muted)}.kv dd{margin:0}
.card.org{background:var(--raised);border-left:3px solid var(--accent);margin:14px 0}
.card.org .kv{margin-bottom:10px}.link-none{margin:0}
label{display:block;font-size:13px;color:var(--muted);margin:0 0 6px}
input[type=text],input[type=email],input[type=password],input[type=search],select{font:inherit;
width:100%;padding:9px 12px;border:1px solid var(--line);background:var(--bg);color:var(--text);
min-height:40px}
input:focus-visible,select:focus-visible{border-color:var(--accent);outline-offset:0}
/* Sign-in */
body.auth{min-height:100vh;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(360px,.9fr);
background:var(--bg)}
.auth-hero{background:radial-gradient(1200px 600px at 10% 0%,#13284f 0%,#081022 60%);
color:#e9effb;padding:48px clamp(24px,5vw,72px);display:flex;flex-direction:column;
border-right:1px solid #1d2c4a;
justify-content:space-between;gap:32px;position:relative;overflow:hidden}
.auth-hero .logo{height:34px}.auth-hero h1{font-size:clamp(28px,3.2vw,40px);margin:28px 0 8px}
.auth-hero .lead{color:#a9bbd9;max-width:46ch;font-size:16px}
.auth-hero ul{list-style:none;margin:24px 0 0;padding:0;display:grid;gap:10px;color:#c6d3ea;
font-size:14px}.auth-hero li{display:flex;gap:10px;align-items:flex-start}
.auth-hero li .icon{margin-top:3px;color:#679cfc}
.motto{font-size:14px;letter-spacing:.18em;text-transform:uppercase;color:#8fa6cf;margin:0}
.grid-art{position:absolute;right:-40px;bottom:-40px;width:340px;opacity:.16}
.grid-art rect{fill:#679cfc}
.auth-panel{display:flex;align-items:center;justify-content:center;padding:32px 20px}
.auth-card{width:100%;max-width:400px;background:var(--panel);border:1px solid var(--line);
padding:28px 28px 24px}
.auth-card h2{font-size:20px;margin:0 0 4px}.auth-card .muted{font-size:14px;margin-bottom:20px}
.field{margin-bottom:16px}.password{display:flex}
.password input{flex:1;border-right:0}
.password button{background:var(--raised);color:var(--text);border:1px solid var(--line);
font-weight:400;min-width:88px;justify-content:center}
.auth-card button[type=submit]{width:100%;justify-content:center;min-height:44px;margin-top:4px}
button.busy{opacity:.85;cursor:progress}
button.busy::before{content:"";width:14px;height:14px;border:2px solid currentColor;
border-right-color:transparent;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.alert{border:1px solid var(--bad);border-left-width:3px;color:var(--text);background:var(--raised);
padding:10px 12px;margin-bottom:16px;font-size:14px}
.alert.warn{border-color:var(--warn)}.alert strong{display:block;margin-bottom:2px}
.auth-foot{font-size:12px;color:var(--faint);margin:18px 0 0;text-align:center}
body.bare{display:grid;place-items:center;min-height:100vh;padding:24px}
body.bare .card{max-width:520px}
@media (prefers-reduced-motion:reduce){button.busy::before{animation:none}}
/* Printable report: one column of full width, no floating navigation */
body.print-report{background:var(--bg)}
.report{max-width:900px;margin:0 auto;padding:24px 20px 48px}
.report .no-print{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:20px}
.cover{border:1px solid var(--line);background:var(--panel);padding:32px;margin-bottom:24px}
.cover .logo{height:28px;color:var(--text)}.cover .logo-text{fill:currentColor}
.cover h1{font-size:28px;margin:24px 0 6px}.cover .lead{color:var(--muted);margin-bottom:20px}
.report-dim{margin:0 0 24px}.report-dim>h2{font-size:20px;border-bottom:2px solid var(--accent);
padding-bottom:4px;margin-bottom:12px}
.report-q{margin:0 0 16px}.report-q h3{font-size:15px;margin-bottom:2px}
.report-q table{width:100%;table-layout:auto}.report-q td:first-child{width:75%}
.report ul{padding-left:20px}
/* Responsive */
@media (max-width:960px){
.shell{grid-template-columns:minmax(0,1fr)}
.sidebar{position:fixed;left:0;top:0;z-index:40;width:min(86vw,300px);transform:translateX(-100%);
transition:transform .2s}
.nav-state:checked~.shell{grid-template-columns:minmax(0,1fr)}
.nav-state:checked~.shell .sidebar{transform:none;box-shadow:0 0 0 100vmax rgba(0,0,0,.45)}
.nav-state:checked~.shell .label,.nav-state:checked~.shell .nav-group,
.nav-state:checked~.shell .brand-sub,.nav-state:checked~.shell .sidebar-foot{display:revert}
.nav-state:checked~.shell .nav a{justify-content:flex-start;padding:7px 10px}
.nav-state:checked~.shell .brand .logo{height:20px;width:auto}
.topbar-meta,.user{display:none}.split{grid-template-columns:minmax(0,1fr)}
body.auth{grid-template-columns:minmax(0,1fr)}.auth-hero{padding:28px 24px}
.auth-hero ul,.grid-art{display:none}
}
@media (max-width:560px){main{padding:16px 12px 40px}
.hb{grid-template-columns:minmax(0,1fr) 44px 60px}.hb-bar{grid-column:1/-1;order:5}
.funnel li{grid-template-columns:minmax(0,1fr) 56px 76px}.funnel svg{grid-column:1/-1;order:5}
.chip{font-size:12px}}
/* Print: content only, full width, whole cards, no navigation */
@media print{
:root{"""
    + _LIGHT
    + """}
@page{size:A4;margin:16mm 14mm}
body{background:#fff;color:#000;font-size:11pt}
.sidebar,.topbar,.skip,.page-actions,.nav-state,.no-print,.tip{display:none!important}
.shell{display:block}main{padding:0;max-width:none}
.card,.kpi,figure,table,.hbars li,.funnel li{break-inside:avoid}
.card{border-color:#c9d2df}.grid{display:block}.grid>*{margin-bottom:10px}
.kpis{grid-template-columns:repeat(4,1fr)}
a{color:inherit;text-decoration:none}h1,h2,h3{break-after:avoid}
.report{max-width:none;padding:0}.cover{border:0;padding:0 0 12mm;break-after:page}
.report-q{break-inside:avoid}.report-dim>h2{break-after:avoid}
.logo-text{fill:#12203a}thead{display:table-header-group}tr{break-inside:avoid}
body.print-report,.cover{background:#fff}th,td{padding:2px 8px}table{font-size:10pt}
.report-q{margin-bottom:10px}.report-q h3{font-size:11pt}.report-dim{margin-bottom:12px}
}
"""
)
