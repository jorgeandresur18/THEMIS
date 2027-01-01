"""Pruebas del procesamiento del observatorio (039). Solo datos SINTÉTICOS construidos aquí: las
pruebas no leen la custodia ni descargan nada."""

from __future__ import annotations

import zipfile
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from hermes_obs import dpa as dpa_mod
from hermes_obs import iess, reess, sri
from hermes_obs.common import Context, dec
from hermes_obs.parse import fold, month_label, number
from hermes_obs.validate import decode_text, validate


def test_numbers_keep_absence_and_local_separators() -> None:
    assert number("1.234,5", "es") == Decimal("1234.5")
    assert number("1,234.5", "en") == Decimal("1234.5")
    assert number("41,3%", "es") == Decimal("41.3")  # puntos porcentuales, no 0,413
    assert number("1.540", "es") == Decimal("1540")
    assert number("12,5", "auto") == Decimal("12.5")
    assert number("12.5", "auto") == Decimal("12.5")
    assert number("3,409,283", "auto") == Decimal("3409283")
    for empty in ("", "-", " ", "n/d", "*"):
        assert number(empty, "es") is None
    assert dec(None) is None
    assert dec(Decimal("0")) == "0"
    assert dec(Decimal("12.50")) == "12.5"


def test_month_labels() -> None:
    assert month_label("nov-26") == "2026-11"
    assert month_label("ene.-09") == "2009-01"
    assert month_label("sept-2025") == "2025-09"
    assert month_label("Total") is None


def test_decode_utf8_or_windows_1252() -> None:
    assert decode_text("Doméstico".encode()) == "Doméstico"
    assert decode_text("Doméstico".encode("cp1252")) == "Doméstico"
    assert fold("  Santo  Domingo de los Tsáchilas ") == "santo domingo de los tsachilas"


def test_validate_rejects_html_and_truncated_files(tmp_path: Path) -> None:
    html = tmp_path / "x.csv"
    html.write_bytes(b"<!DOCTYPE html><html><body>error</body></html>")
    assert validate(html, "csv")[0] is False
    pdf = tmp_path / "x.pdf"
    pdf.write_bytes(b"%PDF-1.7\n" + b"0" * 4000)
    ok, detail = validate(pdf, "pdf")
    assert ok is False and "truncado" in detail
    pdf.write_bytes(b"%PDF-1.7\n" + b"0" * 4000 + b"\n%%EOF\n")
    assert validate(pdf, "pdf")[0] is True
    z = tmp_path / "x.zip"
    with zipfile.ZipFile(z, "w") as zf:
        zf.writestr("a.csv", "a;b\n1;2\n")
    assert validate(z, "zip")[0] is True
    assert validate(z, "zip", expected_size=z.stat().st_size + 1)[0] is False
    csv = tmp_path / "ok.csv"
    csv.write_text("a;b\n1;2\n", encoding="utf-8")
    assert validate(csv, "csv")[0] is True


def test_canton_matching_is_exact_after_normalisation() -> None:
    d = dpa_mod.Dpa(
        provinces={"09": "GUAYAS", "08": "ESMERALDAS"},
        cantons={
            "0902": ("ALFREDO BAQUERIZO MORENO (JUJÁN)", "09"),
            "0807": ("RIOVERDE", "08"),
            "0920": ("SAN JACINTO DE YAGUACHI", "09"),
        },
        by_province_name={"guayas": "09", "esmeraldas": "08"},
        by_canton_name={
            ("09", dpa_mod.compact("ALFREDO BAQUERIZO MORENO (JUJÁN)")): "0902",
            ("08", dpa_mod.compact("RIOVERDE")): "0807",
            ("09", dpa_mod.compact("SAN JACINTO DE YAGUACHI")): "0920",
        },
    )
    assert d.canton_code("09", "Alfredo Baquerizo Moreno") == "0902"
    assert d.canton_code("08", "RIO VERDE") == "0807"
    assert d.canton_code("09", "YAGUACHI") == "0920"
    assert d.canton_code("08", "BORBON") is None  # parroquia: no se infiere el cantón
    assert d.canton_code(None, "RIOVERDE") is None


def test_reess_month_status() -> None:
    assert reess.month_status("2024-12") == "definitiva"
    assert reess.month_status("2025-03") == "semidefinitiva"
    assert reess.month_status("2026-05") == "provisional"
    assert reess.month_status("2026-06") is None


IESS_CSV = """Afiliados activos;;;;;;;;
SEXO;RANGO ETARIO;SEGURO GENERAL OBLIGATORIO;;;;Regimen ESPECIAL VOLUNTARIO;;TOTAL
;;PUBLICA;PRIVADA;INDEPENDIENTES;SEMI CONTRIBUTIVO;VOLUNTARIOS EN EL ECUADOR;VOLUNTARIOS EN EL EXTERIOR;
Femenino;De 15 a 20 anos;1;2;3;4;5;6;21
;Rango Edad;1;2;3;4;5;6;21
Masculino;De 15 a 20 anos;10;20;30;40;50;60;210
;Rango Edad;10;20;30;40;50;60;210
TOTAL;De 15 a 20 anos;11;22;33;44;55;66;231
;Total General;11;22;33;44;55;66;231
"""


def test_iess_parses_older_layout_and_sums(tmp_path: Path) -> None:
    p = tmp_path / "SYN-iess.csv"
    p.write_text(IESS_CSV, encoding="utf-8")
    m = iess.parse_month(p)
    assert m["total"]["total"] == Decimal(231)
    assert m["women"]["total"] + m["men"]["total"] == m["total"]["total"]
    assert sum(m["total"]["regimes"].values()) == m["total"]["total"]
    assert m["ages"] == {"De 15 a 20 anos": Decimal(231)}


SRI_HEAD = (
    "NUMERO_RUC|RAZON_SOCIAL|CODIGO_JURISDICCION|ESTADO_CONTRIBUYENTE|CLASE_CONTRIBUYENTE|"
    "FECHA_INICIO_ACTIVIDADES|FECHA_ACTUALIZACION|FECHA_SUSPENSION_DEFINITIVA|"
    "FECHA_REINICIO_ACTIVIDADES|OBLIGADO|TIPO_CONTRIBUYENTE|NUMERO_ESTABLECIMIENTO|"
    "NOMBRE_FANTASIA_COMERCIAL|ESTADO_ESTABLECIMIENTO|DESCRIPCION_PROVINCIA_EST|"
    "DESCRIPCION_CANTON_EST|DESCRIPCION_PARROQUIA_EST|CODIGO_CIIU|ACTIVIDAD_ECONOMICA|"
    "AGENTE_RETENCION|ESPECIAL"
)


def _sri_row(ruc: str, name: str, tipo: str, num: str, status: str = "ACTIVO") -> str:
    return "|".join(
        [
            ruc,
            name,
            "",
            status,
            "GEN",
            "2001-01-01 00:00:00",
            "",
            "",
            "",
            "S",
            tipo,
            num,
            "",
            "ABI",
            "GUAYAS",
            "GUAYAQUIL",
            "TARQUI",
            "G469000",
            "VENTA",
            "",
            "",
        ]
    )


def test_sri_keeps_only_societies_and_never_natural_persons(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    files: list[dict[str, Any]] = []
    for i in range(24):
        rows = [SRI_HEAD]
        if i == 0:
            rows += [
                _sri_row("0990000001001", "SYN SOCIEDAD SINTÉTICA UNO", "SOCIEDAD", "001"),
                _sri_row("0990000001001", "SYN SOCIEDAD SINTÉTICA UNO", "SOCIEDAD", "002"),
                _sri_row("0912345678001", "SYN PERSONA SINTÉTICA", "PERSONA NATURAL", "001"),
                _sri_row("0912345679001", "SYN MAL CLASIFICADA SINTÉTICA", "SOCIEDAD", "001"),
            ]
        path = tmp_path / f"SYN_RUC_{i:02d}.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(f"SYN_RUC_{i:02d}.csv", "\n".join(rows) + "\n")
        files.append(
            {
                "name": path.name,
                "path": path.name,
                "kind": "zip",
                "status": "new",
                "server_last_modified": "2026-12-01T00:00:00+00:00",
            }
        )
    fake = dpa_mod.Dpa(
        provinces={"09": "GUAYAS"},
        cantons={"0901": ("GUAYAQUIL", "09")},
        by_province_name={"guayas": "09"},
        by_canton_name={("09", "guayaquil"): "0901"},
    )
    monkeypatch.setattr(dpa_mod, "load", lambda _p: fake)
    ctx = Context(tmp_path, {"SRI": {"acquisition": {"files": files}}}, tmp_path / "dpa.json", None)
    part = sri.build(ctx)
    orgs = part.files["orgs"]
    assert [o["ruc"] for o in orgs] == ["0990000001001"]
    assert orgs[0]["establishments"] == 2 and orgs[0]["canton"] == "0901"
    assert part.processing["validation"]["natural_person_rows_discarded"] == 1
    assert part.processing["validation"]["rejected_rows"] == 1  # RUC de sociedad sin 6 o 9
    blob = repr(part.data) + repr(part.files)
    assert "PERSONA" not in blob and "0912345678001" not in blob
    assert part.data["diff_with_anchored"] == {"available": False}


def test_sri_split_line_handles_csv_quotes_per_line() -> None:
    assert sri.split_line("1|A|B") == ["1", "A", "B"]
    assert sri.split_line('1|" SYN ""SIGLA"" SINTÉTICA"|B') == ["1", ' SYN "SIGLA" SINTÉTICA', "B"]
    assert sri.split_line('1|"SYN A|B SINTÉTICA"|C') == ["1", "SYN A|B SINTÉTICA", "C"]
    assert len(sri.split_line('1|"SYN SIN CIERRE|C')) == 2  # no absorbe otras líneas
