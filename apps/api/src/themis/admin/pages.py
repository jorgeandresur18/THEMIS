"""HTML of the private research panel (053, ADR-0035, Proposed).

Server-rendered, Spanish, without JavaScript, external resources or inline styles (CSP
``default-src 'none'``). Every value is escaped. Aggregates only: the page never receives a
response, a code, a key digest or an organisation reference.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from datetime import UTC, datetime
from html import escape

from themis.research.monitor.aggregates import (
    MARGINALS,
    Progress,
    Snapshot,
    counter_rows,
    progress,
    table,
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

CSS = """
:root{color-scheme:light;--ink:#14213d;--muted:#5c677d;--line:#d6dbe4;--accent:#1d4ed8;
--warn:#b45309;--bad:#b91c1c;--ok:#15803d;--bg:#f7f8fb}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,sans-serif;color:var(--ink);
background:var(--bg)}header{background:var(--ink);color:#fff;padding:12px 24px;display:flex;
justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}header h1{font-size:18px;
margin:0}main{max-width:1100px;margin:0 auto;padding:20px 24px 48px}section{background:#fff;
border:1px solid var(--line);border-radius:8px;padding:16px 20px;margin:0 0 16px}h2{font-size:16px;
margin:0 0 10px}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:4px 8px;
border-bottom:1px solid var(--line);vertical-align:top}td.n,th.n{text-align:right;
font-variant-numeric:tabular-nums}.grid{display:grid;grid-template-columns:repeat(auto-fit,
minmax(240px,1fr));gap:16px}.kpi{font-size:28px;font-weight:700}.muted{color:var(--muted)}
.ok{color:var(--ok)}.warn{color:var(--warn)}.bad{color:var(--bad)}progress{width:100%;height:18px}
button{font:inherit;padding:6px 14px;border-radius:6px;border:1px solid var(--accent);
background:var(--accent);color:#fff;cursor:pointer}button.secondary{background:#fff;
color:var(--accent)}form.inline{display:inline}label{display:block;margin:8px 0 4px}
input{font:inherit;padding:6px 8px;width:100%;max-width:360px;border:1px solid var(--line);
border-radius:6px}.notice{border-left:4px solid var(--warn);padding:8px 12px;background:#fffbeb}
code{font-size:13px}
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


def layout(title: str, body: str, user: str | None = None, csrf: str | None = None) -> str:
    logout = ""
    if user and csrf:
        logout = (
            f'<span>{_e(user)}</span> <form class="inline" method="post" action="/admin/salir">'
            f'<input type="hidden" name="csrf" value="{_e(csrf)}">'
            '<button class="secondary" type="submit">Cerrar sesión</button></form>'
        )
    return (
        '<!doctype html><html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="robots" content="noindex,nofollow">'
        f'<title>{_e(title)} · THEMIS</title><link rel="stylesheet" href="/admin/estilo.css">'
        f"</head><body><header><h1>THEMIS · Panel privado de investigación</h1><div>{logout}</div>"
        f"</header><main>{body}</main></body></html>"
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
) -> str:
    total: Progress = progress(snapshot)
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
    marginals = "".join(
        f'<div><h3>{_e(title)}</h3><table><tr><th>Categoría</th><th class="n">Respuestas'
        f"</th></tr>{_rows(table(variable, snapshot.marginals.get(variable, {}), names))}"
        "</table></div>"
        for variable, title in MARGINALS
    )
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
    body = f"""
<section><h2>Estado de la campaña</h2>
<p>Perfil del clúster: <strong>{_e(profile)}</strong>.</p>{warning}
<table><tr><th>Campaña</th><th>Estado</th><th>Apertura</th><th>Plazo</th><th>Versión</th></tr>
{campaigns}</table></section>

<section><h2>Progreso</h2><div class="grid">
<div><div class="muted">Respuestas recibidas</div><div class="kpi">{total.received}</div></div>
<div><div class="muted">Respuestas válidas (provisional)</div><div class="kpi">{total.valid}</div>
<div class="muted">Guardadas tras los retiros; el N válido definitivo se calcula en la instantánea
congelada.</div></div>
<div><div class="muted">Meta</div><div class="kpi">{total.percent} %</div>
<progress max="{total.goal}" value="{min(total.valid, total.goal)}">{total.percent} %</progress>
<div class="muted">{total.valid} de {total.goal} válidas · máximo {total.cap} guardadas</div></div>
<div><div class="muted">Organizaciones vinculadas</div><div class="kpi">{
        snapshot.organisations
    }</div>
<div class="muted">{
        snapshot.with_organisation
    } respuestas con la organización confirmada</div></div>
</div></section>

<section><h2>Recepción por día</h2>
<p class="muted">Total acumulado que el panel registra cada día (zona America/Guayaquil). Las
respuestas no guardan la hora: esta es la única serie temporal y es diaria.</p>
<table><tr><th>Día</th><th class="n">Recibidas ese día</th><th class="n">Acumulado</th></tr>
{daily_rows}</table></section>

<section><h2>Distribución agregada</h2>
<p class="muted">Una variable cada vez, nunca cruzadas. Recuentos exactos solo en este panel; la
exportación suprime las celdas con menos de 10 respuestas.</p><div class="grid">{marginals}</div>
</section>

<section><h2>Embudo del cuestionario</h2><table><tr><th>Recuento</th><th class="n">Valor</th></tr>
{_rows(counter_rows(snapshot.counters))}</table></section>

<section><h2>Solicitudes de retiro</h2>
<table><tr><th>Concepto</th><th class="n">Valor</th></tr>
{
        _rows(
            (
                ("Solicitadas y pendientes de aplicar", snapshot.withdrawals_pending),
                ("Aplicadas (CNT-10)", snapshot.counters.get("CNT-10", 0)),
            )
        )
    }</table>
<p>Diario de retiro: {_e(journal_text)}.</p>
<p class="muted">Los retiros se aplican en el servidor con
<code>sh deploy/pilot-s1/up.sh withdraw</code> (o con su temporizador diario, si está
configurado) y quedan en el diario, que se copia cifrado con los respaldos.
El panel no ve los códigos.</p></section>

<section><h2>Respaldos cifrados</h2>{backup_state}
<table><tr><th>Archivo</th><th class="n">Tamaño</th><th>Fecha</th></tr>{backup_rows}</table>
</section>

<section><h2>Salud del servidor</h2><div class="grid"><div><table>{health_rows}</table></div>
<div><table>
<tr><td>Disco</td><td class="n">{_bytes(host.disk_used)} de {_bytes(host.disk_total)}</td></tr>
<tr><td>Memoria disponible</td><td class="n">{_bytes(host.memory_available)} de
{_bytes(host.memory_total)}</td></tr>
<tr><td>Carga (1, 5, 15 min)</td><td class="n">{_e(load)}</td></tr>
<tr><td>Tiempo encendido</td><td class="n">{_e(uptime)}</td></tr></table></div></div>
<p class="muted">El crédito y el tráfico de salida se comprueban en el portal del proveedor.</p>
</section>

<section><h2>Exportación científica controlada</h2>
<p>Descarga un CSV con los totales y las distribuciones agregadas de una variable cada vez, con las
celdas menores de 10 suprimidas. Nunca contiene respuestas, códigos ni referencias de
organización. Cada exportación queda registrada en la auditoría con su huella SHA-256.</p>
<form method="post" action="/admin/exportar"><input type="hidden" name="csrf" value="{_e(csrf)}">
<button type="submit">Exportar agregados (CSV)</button></form>
<h3>Últimas exportaciones</h3>
<table><tr><th>Fecha (UTC)</th><th>Cuenta</th><th>SHA-256</th></tr>{export_rows}</table></section>
<p class="muted">Actualizado {_e(now.astimezone(UTC).strftime("%Y-%m-%d %H:%M UTC"))}.</p>
"""
    return layout("Panel", body, user, csrf)
