"""Pruebas de 039-A (organizaciones sociales: SUIOS, SDH 2022 y SGDPN). Solo datos SINTÉTICOS
construidos aquí (identificadores SYN y nombres «SINTÉTICA»): no se lee la custodia ni se descarga
nada."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import pytest

from hermes_obs import acquire, assemble, suios
from hermes_obs import dpa as dpa_mod
from hermes_obs.common import Context

FAKE_DPA = dpa_mod.Dpa(
    provinces={"09": "GUAYAS", "17": "PICHINCHA", "23": "SANTO DOMINGO DE LOS TSÁCHILAS"},
    cantons={
        "0901": ("GUAYAQUIL", "09"),
        "1701": ("DISTRITO METROPOLITANO DE QUITO", "17"),
        "2301": ("SANTO DOMINGO", "23"),
    },
    by_province_name={"guayas": "09", "pichincha": "17", "santo domingo de los tsachilas": "23"},
    by_canton_name={
        ("09", "guayaquil"): "0901",
        ("17", "distritometropolitanodequito"): "1701",
        ("23", "santodomingo"): "2301",
    },
)


def _xlsx(path: Path, rows: list[list[str]]) -> None:
    """Libro XLSX mínimo con cadenas en línea (como las exportaciones del directorio)."""

    def col(i: int) -> str:
        s = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            s = chr(65 + r) + s
        return s

    body = "".join(
        f'<row r="{n + 1}">'
        + "".join(
            f'<c r="{col(i)}{n + 1}" t="inlineStr"><is><t>{escape(v)}</t></is></c>' for i, v in enumerate(r)
        )
        + "</row>"
        for n, r in enumerate(rows)
    )
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rel = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr(
            "xl/workbook.xml",
            f'<workbook {ns} {rel}><sheets><sheet name="Lista" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        z.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>',
        )
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{body}</sheetData></worksheet>")


HEAD = [
    "No",
    "Código",
    "No de Acuerdo\n Ministerial",
    "Fecha Acuerdo/\nFecha Constitución",
    "RUC",
    "Razón Social",
    "Clasificación",
    "Estado",
    "Provincia",
    "Cantón",
    "Parroquia",
    "Calle Principal",
    "Referencia",
    "Ambito de Acción",
]


def _row(
    code: str,
    name: str,
    ruc: str = "",
    cls: str = "Fundaciones",
    status: str = "Registrada",
    prov: str = "GUAYAS",
    canton: str = "GUAYAQUIL",
    when: str = "03-02-2001",
) -> list[str]:
    return [
        "1",
        code,
        "SYN-ACUERDO",
        when,
        ruc,
        name,
        cls,
        status,
        prov,
        canton,
        "SYN PARROQUIA",
        "SYN CALLE PRIVADA 123",
        "SYN CASA DEL SOCIO",
        "SYN ÁMBITO SINTÉTICO",
    ]


def test_ruc_validation_discards_natural_person_numbers() -> None:
    assert suios.ruc_of("0990000001001") == ("0990000001001", "juridical")
    assert suios.ruc_of("1760000001001") == ("1760000001001", "juridical")  # entidad pública
    assert suios.ruc_of("0912345678001") == (None, "natural_form")  # nunca se guarda
    assert suios.ruc_of("1,79186E+12") == (None, "scientific")
    assert suios.ruc_of("0190265") == (None, "malformed")
    assert suios.ruc_of("9990000001001") == (None, "malformed")  # provincia inexistente
    assert suios.ruc_of("SIN INFORMACIÓN") == (None, "absent")
    assert suios.ruc_of("") == (None, "absent")


def test_dates_and_name_keys() -> None:
    assert suios.parse_date("28-08-2025") == "2025-08-28"
    assert suios.parse_date("8/1/2025") == "2025-01-08"
    assert suios.parse_date("07 de enero de 2026") == "2026-01-07"
    assert suios.parse_date("31-02-2026") is None  # fecha inexistente: no se corrige
    assert suios.parse_date("04-12-0031") is None
    # La forma jurídica forma parte de la clave: nunca se igualan una fundación y una S.A.
    assert suios.name_key("SYN Fundación «Uno» SINTÉTICA") == "syn fundacion uno sintetica"
    assert suios.name_key("SYN UNO SINTÉTICA S.A.") != suios.name_key("SYN FUNDACIÓN UNO SINTÉTICA")


def _ctx(tmp_path: Path, files: list[dict[str, Any]], total: int | None) -> Context:
    acq = {"files": files, "directory": {"total": {"total": total}}}
    return Context(tmp_path, {"SUIOS": {"acquisition": acq}}, tmp_path / "dpa.json", None)


def test_suios_normalises_without_addresses_or_personal_numbers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(dpa_mod, "load", lambda _p: FAKE_DPA)
    a = tmp_path / "a.xlsx"
    _xlsx(
        a,
        [
            ["Listado de Organizaciones - SYN MINISTERIO SINTÉTICO A"],
            HEAD,
            _row("0000000001", "SYN FUNDACIÓN UNO SINTÉTICA"),
            _row("0000000002", "SYN CORPORACIÓN DOS SINTÉTICA", "0990000002001", "Corporación Nivel 1"),
            _row("0000000003", "SYN ASOCIACIÓN TRES SINTÉTICA", "0912345678001", ""),
            _row(
                "0000000004",
                "SYN CUATRO SINTÉTICA",
                prov="-- NO DEFINIDO --",
                canton="-- NO DEFINIDO --",
                when="04-12-0031",
            ),
            _row(
                "0000000005",
                "SYN CINCO SINTÉTICA",
                prov="SANTO DOMINGO DE LOS TSÁCHILAS",
                canton="SANTO DOMINGO DE LOS TSACHILAS",
                status="Disuelta",
            ),
            ["", "", "", "", "", "", "", "", "", "", "", "", "", ""],
        ],
    )
    b = tmp_path / "b.xlsx"
    _xlsx(
        b,
        [
            ["Listado de Organizaciones - SYN MINISTERIO SINTÉTICO B"],
            HEAD,
            _row("0000000001", "SYN FUNDACIÓN UNO SINTÉTICA"),
        ],
    )  # duplicado idéntico entre exportaciones
    files = [
        {
            "name": "a.xlsx",
            "path": "a.xlsx",
            "kind": "xlsx",
            "role": "datos",
            "status": "new",
            "institution": "SYN MINISTERIO SINTÉTICO A",
            "downloaded_at": "2026-12-26T00:00:00+00:00",
        },
        {
            "name": "b.xlsx",
            "path": "b.xlsx",
            "kind": "xlsx",
            "role": "datos",
            "status": "new",
            "institution": "SYN MINISTERIO SINTÉTICO B",
            "downloaded_at": "2026-12-26T00:00:00+00:00",
        },
        {
            "name": "c.xlsx",
            "kind": "xlsx",
            "role": "datos",
            "status": "no_records",
            "institution": "SYN MINISTERIO SINTÉTICO C",
        },
    ]
    part = suios.build_suios(_ctx(tmp_path, files, total=7))
    orgs = {o["code"]: o for o in part.files["orgs"]}
    assert sorted(orgs) == ["0000000001", "0000000002", "0000000003", "0000000004", "0000000005"]
    assert orgs["0000000002"]["ruc"] == "0990000002001" and orgs["0000000002"]["type"] == "corporacion_1"
    assert orgs["0000000003"]["ruc"] is None and orgs["0000000003"]["ruc_note"] == "natural_form"
    assert orgs["0000000003"]["type"] == "no_determinado"  # sin clasificación: no se deduce del nombre
    assert orgs["0000000004"]["province"] is None and orgs["0000000004"]["date"] is None
    assert orgs["0000000004"]["date_raw"] == "04-12-0031"
    assert orgs["0000000005"]["canton"] == "2301" and orgs["0000000005"]["status"] == "dissolved"
    blob = json.dumps(part.files, ensure_ascii=False) + json.dumps(part.data, ensure_ascii=False)
    for private in ("0912345678001", "SYN CALLE PRIVADA", "SYN CASA DEL SOCIO", "SYN PARROQUIA"):
        assert private not in blob
    v = part.processing["validation"]
    # Mismo código en dos exportaciones con distinta institución: se conserva el primero y se marca.
    assert v["duplicate_conflicting"] == 1 and orgs["0000000001"]["conflict"] is True
    assert v["exported_rows"] == 6 and v["gap"] == 1 and v["status"] == "review"  # no se completa
    assert part.data["institutions_without_records"] == ["SYN MINISTERIO SINTÉTICO C"]
    assert part.data["by_province"]["09"]["all"] == 3
    assert "99" not in part.data["by_province"]  # sin provincia: no se reparte ni se cuenta como cero


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def _org(code: str, name: str, ruc: str | None = None, province: str | None = "09") -> dict[str, Any]:
    return {
        "code": code,
        "name": name,
        "ruc": ruc,
        "ruc_note": "juridical" if ruc else "absent",
        "type": "fundacion",
        "classification": "Fundaciones",
        "status": "registered",
        "status_label": "Registrada",
        "agreement": None,
        "date": None,
        "date_raw": None,
        "institution": "SYN MINISTERIO SINTÉTICO",
        "province": province,
        "canton": None,
        "location_note": None,
        "scope": None,
        "shared_ruc": False,
    }


def _sri(ruc: str, name: str) -> dict[str, Any]:
    return {
        "ruc": ruc,
        "name": name,
        "status": "active",
        "province": "09",
        "canton": "0901",
        "ciiu": "Q869000",
        "since": "2001-01-01",
        "open_establishments": 1,
        "establishments": 1,
    }


def _detail(web: Path, ident: str) -> dict[str, Any]:
    shard = hashlib.sha256(ident.encode()).hexdigest()[:2]
    items: dict[str, Any] = json.loads((web / "companies" / "detail" / f"{shard}.json").read_text("utf-8"))[
        "items"
    ]
    return items[ident]  # type: ignore[no-any-return]


def test_linking_only_by_exact_ruc_and_never_by_similar_names(tmp_path: Path) -> None:
    build = tmp_path / "20261226T000000Z"
    sri_rows = {
        r["ruc"]: r
        for r in [
            _sri("0990000001001", "SYN FUNDACIÓN ENLAZADA SINTÉTICA"),
            _sri("0990000002001", "SYN FUNDACIÓN HOMÓNIMA SINTÉTICA"),
            _sri("0990000003001", "SYN INSTITUTO HOMÓNIMA SINTÉTICA S.A."),
            _sri("0990000004001", "SYN COMPARTIDA SINTÉTICA"),
        ]
    }
    _write_jsonl(
        build / "src" / "SUIOS" / "orgs.jsonl",
        [
            _org("0000000001", "SYN FUNDACIÓN ENLAZADA SINTÉTICA", "0990000001001"),  # RUC exacto
            _org("0000000002", "SYN FUNDACIÓN HOMÓNIMA SINTÉTICA"),  # sin RUC: candidata
            _org("0000000003", "SYN FUNDACIÓN HOMÓNIMA SINTÉTICA", "0990000009001"),  # RUC distinto: nunca
            _org("0000000004", "SYN COMPARTIDA SINTÉTICA", "0990000004001"),  # RUC compartido
            _org("0000000005", "SYN OTRA COMPARTIDA SINTÉTICA", "0990000004001"),
            _org("0000000006", "SYN SIN RUC HISTÓRICO SINTÉTICA"),  # RUC del SDH 2022
        ],
    )
    _write_jsonl(
        build / "src" / "SDH-OS" / "orgs.jsonl",
        [{"code": "0000000006", "ruc": "0990000006001", "ruc_note": "juridical", "purpose": "SYN FINES"}],
    )
    sri_rows["0990000006001"] = _sri("0990000006001", "SYN SIN RUC HISTÓRICO SINTÉTICA")
    part: dict[str, Any] = {"SUIOS": {"data": {"version": "2026-12-26"}}, "SDH-OS": {"data": {}}}
    links = assemble.link_social_orgs(build, part, sri_rows, [])
    assert set(links.by_ruc) == {"0990000001001", "0990000006001"}
    assert links.by_ruc["0990000006001"][1] == "ruc_sdh2022"
    assert links.summary["ruc_shared_in_suios"] == 2
    web = build / "web"
    exposed: list[str] = []
    assemble._organizations(
        build, web, None, {"data": {"version": "2026-12-01"}}, exposed, sri_rows, [], links, part
    )
    index = json.loads((web / "companies" / "index.json").read_text("utf-8"))
    rows = {r[0]: r for r in index["rows"]}
    # Enlazada por RUC: una sola entidad con SRI y SUIOS.
    assert rows["R0990000001001"][10] == "RO" and rows["R0990000001001"][15] == "ruc_suios"
    assert "O0000000001" not in rows
    # Homónima sin RUC: registros separados; solo una coincidencia pendiente.
    assert rows["O0000000002"][10] == "O" and rows["O0000000002"][15] == "candidate"
    assert rows["R0990000002001"][10] == "R" and rows["R0990000002001"][15] == "candidate"
    cands = _detail(web, "O0000000002")["entity_candidates"]
    assert [c["id"] for c in cands] == ["R0990000002001"]  # la S.A. homóloga nunca es candidata
    assert _detail(web, "O0000000002")["homonyms_in_suios"] == 1
    # Con RUC distinto no se propone ninguna coincidencia aunque el nombre sea idéntico.
    assert rows["O0000000003"][15] is None and "entity_candidates" not in _detail(web, "O0000000003")
    # RUC compartido en el SUIOS: no se enlaza.
    assert rows["R0990000004001"][10] == "R"
    assert _detail(web, "O0000000004")["suios_ruc_status"] == "shared_in_suios"
    # La sociedad anónima con nombre parecido sigue sola.
    assert rows["R0990000003001"][10] == "R" and rows["R0990000003001"][15] is None
    assert rows["R0990000006001"][15] == "ruc_sdh2022"


def test_changes_between_versions() -> None:
    old = [_org("0000000001", "SYN A SINTÉTICA"), _org("0000000002", "SYN B SINTÉTICA")]
    new = [_org("0000000002", "SYN B SINTÉTICA"), _org("0000000003", "SYN C SINTÉTICA")]
    new[0] = {**new[0], "status": "dissolved"}
    ch = suios.changes_between(old, new)
    assert ch["added"] == 1 and ch["removed"] == 1
    assert ch["changed"] == {"status": 1}
    assert ch["added_examples"] == ["0000000003"]


def test_sgdpn_reads_cp850_and_never_keeps_the_subject(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(dpa_mod, "load", lambda _p: FAKE_DPA)
    text = (
        ";SYN TÍTULO;;\n;FECHA DE CORTE: 31-02-2026;;\n"
        "Nro. RESOLUCIÓN;FECHA DE EMISIÓN ;PROVINCIA;CANTÓN;PARROQUIA;ASUNTO;"
        "NOMBRE DE LA ORGANIZACIÓN;TIPO DE SERVICIO ESPECIFÍCO\n"
        "SYN-2026-0001-R;07 de enero de 2026;Guayas;Guayaquil;SYN;CERTIFICACIÓN DE SER SOCIO DE SYN PERSONA;"
        "SYN FUNDACIÓN ÑANDÚ SINTÉTICA;Personería jurídica de fundaciones\n"
        "SYN-2026-0001-R;07 de enero de 2026;Guayas;Guayaquil;SYN;DUPLICADO;SYN FUNDACIÓN ÑANDÚ SINTÉTICA;x\n"
    )
    p = tmp_path / "SYN.csv"
    p.write_bytes(text.encode("cp850"))
    ctx = Context(
        tmp_path,
        {
            "SGDPN": {
                "acquisition": {
                    "files": [
                        {
                            "name": "SYN.csv",
                            "path": "SYN.csv",
                            "kind": "csv",
                            "role": "datos",
                            "status": "new",
                            "package": "pepersonalidad-juridica-syn",
                        }
                    ]
                }
            }
        },
        tmp_path / "dpa.json",
        None,
    )
    part = suios.build_sgdpn(ctx)
    acts = part.files["acts"]
    assert len(acts) == 1 and part.processing["validation"]["duplicate_acts"] == 1
    assert acts[0]["name"] == "SYN FUNDACIÓN ÑANDÚ SINTÉTICA"  # CP850 bien decodificado
    assert acts[0]["kind"] == "personeria" and acts[0]["date"] == "2026-01-07" and acts[0]["province"] == "09"
    assert "SYN PERSONA" not in json.dumps(part.files, ensure_ascii=False)


def test_sgdpn_row_shorter_than_the_number_column_is_kept_without_number(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # 057: the number column comes last; a row that ends before it used to raise IndexError.
    monkeypatch.setattr(dpa_mod, "load", lambda _p: FAKE_DPA)
    text = (
        "NOMBRE DE LA ORGANIZACIÓN;FECHA DE EMISIÓN;PROVINCIA;Nro. RESOLUCIÓN\n"
        "SYN ASOCIACIÓN CORTA SINTÉTICA;07 de enero de 2026\n"
        "SYN ASOCIACIÓN COMPLETA SINTÉTICA;08 de enero de 2026;Guayas;SYN-2026-0002-R\n"
    )
    (tmp_path / "SYN.csv").write_bytes(text.encode("utf-8"))
    file = {"name": "SYN.csv", "path": "SYN.csv", "kind": "csv", "role": "datos"}
    ctx = Context(
        tmp_path,
        {"SGDPN": {"acquisition": {"files": [{**file, "status": "new", "package": "syn"}]}}},
        tmp_path / "dpa.json",
        None,
    )
    acts = {a["name"]: a for a in suios.build_sgdpn(ctx).files["acts"]}
    assert acts["SYN ASOCIACIÓN CORTA SINTÉTICA"]["number"] is None
    assert acts["SYN ASOCIACIÓN COMPLETA SINTÉTICA"]["number"] == "SYN-2026-0002-R"


def test_empty_suios_export_is_recorded_as_no_records(tmp_path: Path) -> None:
    p = tmp_path / "x.part"
    p.write_text('{"error":"No se encontraron organizaciones con los filtros aplicados."}', encoding="utf-8")
    assert acquire._empty_export(p) is not None
    p.write_text('{"error":"otro"}', encoding="utf-8")
    assert acquire._empty_export(p) is None
    assert acquire.resource_role("1. SGDPN_MD_SYN.csv", "x") == "metodologia"
    assert acquire.resource_role("1. SGDPN_DD_SYN.csv", "x") == "diccionario"
    assert acquire.resource_role("SYN_junio.csv", "x") == "datos"


def test_source_text_is_kept_whole_and_only_anomalies_are_marked() -> None:
    text = "SYN FINES SINTÉTICOS " * 100  # 2100 caracteres: antes se recortaba a 600
    assert suios._clip(text) == text
    huge = "S" * (suios.TEXT_LIMIT + 50)
    clipped = suios._clip(huge)
    assert clipped is not None and clipped.endswith(suios.TRUNCATION_MARK)
    assert suios._clip(None) is None
