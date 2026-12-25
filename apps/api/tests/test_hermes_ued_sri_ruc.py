"""HER-11 preparation: minimal SRI RUC contract (ADR-0029 *Proposed*), synthetic data only.

The deliveries imitate only the shape of the official dictionary DD-08-2022-V01: identifiers
carry ``SYN``, names «SINTÉTICA» and the type and status values are invented (ADR-0010).
No real file, no network, no database.
"""

from __future__ import annotations

import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from themis.hermes.ued.canonical import OrganizationClass, RegistryStatus
from themis.hermes.ued.pipeline import ImportRejected, SourceInput, ingest
from themis.hermes.ued.provider import Descriptor, FileRequest, LicenseStatus, Mode
from themis.hermes.ued.sources import MAPPERS, PROVIDERS
from themis.hermes.ued.sri_ruc import (
    DELIVERY_CONTRACT,
    DISCARDED_COLUMNS,
    KEPT_COLUMNS,
    OFFICIAL_VOCABULARY,
    RAW_COLUMNS,
    SYN_DELIVERY_CONTRACT,
    Vocabulary,
    mapper,
    synthetic_provider,
)

ON = date(2026, 12, 25)
# The trade name (025-G) is admitted but not required: these rows omit it.
HEADER = ",".join(KEPT_COLUMNS[:5])
SOC = "SOCIEDAD SINTETICA"
PNA = "PERSONA NATURAL SINTETICA"
ROWS = (
    f"SYN0000000101001,EMPRESA ANDINA SINTÉTICA S.A.,{SOC},ACTIVO SINTETICO,G4711.01",
    # Same organisation, second establishment row: identical data, merged.
    f"SYN0000000101001,EMPRESA ANDINA SINTÉTICA S.A.,{SOC},ACTIVO SINTETICO,G4711.01",
    f"SYN0000000102001,COOPERATIVA RÍO SINTÉTICA,{SOC},SUSPENDIDO SINTETICO,",
    f"SYN0000000103001,FUNDACIÓN BOSQUE SINTÉTICA,{SOC},CERRADO SINTETICO,NO-CIIU",
)


class SriRucContractTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="ued-sri-ruc-"))

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ingest(self, *lines: str, header: str = HEADER) -> object:
        path = self.tmp / "delivery.csv"
        path.write_text("\n".join((header, *lines)) + "\n", encoding="utf-8")
        request = FileRequest(path, "SYN-SRIRUC-1", ON)
        return ingest(SourceInput(synthetic_provider(), request))

    def rejected(self, *lines: str, header: str = HEADER) -> str:
        with self.assertRaises(ImportRejected) as caught:
            self.ingest(*lines, header=header)
        message = str(caught.exception)
        self.assertNotIn("SYN00", message)  # never a value in the error
        self.assertNotIn("SINTÉTICA", message)
        return caught.exception.code

    # --- shape taken from the dictionary --------------------------------------------------

    def test_raw_columns_are_split_without_overlap(self) -> None:
        self.assertEqual(len(RAW_COLUMNS), 21)
        self.assertEqual(len(set(RAW_COLUMNS)), 21)
        self.assertEqual(set(KEPT_COLUMNS) | set(DISCARDED_COLUMNS), set(RAW_COLUMNS))
        self.assertFalse(set(KEPT_COLUMNS) & set(DISCARDED_COLUMNS))
        # Dates, places, establishment data and tax marks never reach THEMIS. The trade name is
        # kept for the search (025-G, SRI-RUC-CONTRACT-2) and is optional.
        self.assertIn("NOMBRE_FANTASIA_COMERCIAL", KEPT_COLUMNS)
        self.assertNotIn("NOMBRE_FANTASIA_COMERCIAL", DELIVERY_CONTRACT.required)
        for column in (
            "NUMERO_ESTABLECIMIENTO",
            "PROVINCIA_JURISDICCION",
            "DESCRIPCION_PARROQUIA_EST",
            "FECHA_INICIO_ACTIVIDADES",
            "CLASE_CONTRIBUYENTE",
            "ACTIVIDAD_ECONOMICA",
        ):
            self.assertIn(column, DISCARDED_COLUMNS)

    def test_delivery_contract_is_minimised(self) -> None:
        self.assertTrue(DELIVERY_CONTRACT.minimized)
        self.assertEqual(DELIVERY_CONTRACT.discarded, ())
        self.assertEqual(DELIVERY_CONTRACT.admitted, KEPT_COLUMNS)
        # The synthetic form differs only in its code and version.
        self.assertEqual(DELIVERY_CONTRACT.meaning()[2:], SYN_DELIVERY_CONTRACT.meaning()[2:])

    # --- fail closed while the official values are not documented --------------------------

    def test_official_vocabulary_is_not_set_and_is_refused(self) -> None:
        self.assertIsNone(OFFICIAL_VOCABULARY)
        with self.assertRaises(ValueError):
            mapper(OFFICIAL_VOCABULARY)

    def test_vocabulary_cannot_overlap_or_be_empty(self) -> None:
        status = {"A": RegistryStatus.ACTIVE}
        with self.assertRaises(ValueError):
            Vocabulary({PNA: OrganizationClass.COMPANY}, frozenset({PNA}), status, "x")
        with self.assertRaises(ValueError):
            Vocabulary({}, frozenset({PNA}), status, "x")

    def test_ordinary_environment_is_unchanged(self) -> None:
        self.assertNotIn("SYN-SRIRUC", PROVIDERS)
        self.assertNotIn("SYN-SRIRUC", MAPPERS)
        self.assertFalse(any(code.startswith("SRI") for code in PROVIDERS))
        # A real descriptor is still refused by the ordinary checks.
        real = Descriptor(
            source_code="SRI-RUC",
            institution="Servicio de Rentas Internas",
            dataset="Catastro RUC",
            mode=Mode.FILE,
            license_status=LicenseStatus.PERMITTED,
            terms_reference="CC-BY-4.0",
            contract=DELIVERY_CONTRACT,
        )
        self.assertIn("source_code", real.violations())
        self.assertIn("license", real.violations())

    # --- mapping of a minimised synthetic delivery -----------------------------------------

    def test_valid_delivery_is_admitted(self) -> None:
        result = self.ingest(*ROWS)
        admitted = result.admitted  # type: ignore[attr-defined]
        self.assertEqual(sorted(admitted), ["SYN0000000101", "SYN0000000102", "SYN0000000103"])
        self.assertEqual(result.rows, 4)  # type: ignore[attr-defined]
        first = admitted["SYN0000000101"]
        self.assertIs(first.organization_class, OrganizationClass.OTHER_NON_NATURAL)
        self.assertEqual((first.activity_code, first.registry_status), ("G4711.01", "active"))
        self.assertIsNone(first.trade_name)
        self.assertIsNone(first.registry_province)
        # Empty or unrecognised CIIU: V20 stays underived, the organisation stays searchable.
        self.assertIsNone(admitted["SYN0000000102"].activity_code)
        self.assertIsNone(admitted["SYN0000000103"].activity_code)
        self.assertEqual(admitted["SYN0000000103"].registry_status, "closed")

    def test_compact_ciiu_of_the_current_file_is_recognised(self) -> None:
        # 025-H: the 2026-08 file writes «G471101»; it means the same code as «G4711.01».
        row = f"SYN0000000101001,EMPRESA ANDINA SINTÉTICA S.A.,{SOC},ACTIVO SINTETICO,G471101"
        admitted = self.ingest(row).admitted  # type: ignore[attr-defined]
        self.assertEqual(admitted["SYN0000000101"].activity_code, "G4711.01")
        odd = f"SYN0000000101001,EMPRESA ANDINA SINTÉTICA S.A.,{SOC},ACTIVO SINTETICO,G47110"
        self.assertIsNone(self.ingest(odd).admitted["SYN0000000101"].activity_code)  # type: ignore[attr-defined]

    def test_a_raw_header_is_refused(self) -> None:
        # Any column of the published file beyond the six kept ones: not minimised.
        for extra in ("NUMERO_ESTABLECIMIENTO", "FECHA_INICIO_ACTIVIDADES", "COLUMNA_NUEVA"):
            self.assertEqual(self.rejected(ROWS[0] + ",X", header=f"{HEADER},{extra}"), "header")

    def test_a_natural_person_rejects_the_whole_delivery(self) -> None:
        person = f"SYN0000000201001,PERSONA SINTÉTICA,{PNA},ACTIVO SINTETICO,G4711.01"
        self.assertEqual(self.rejected(ROWS[0], person), "natural_person_present")

    def test_an_unknown_type_rejects_the_whole_delivery(self) -> None:
        other = "SYN0000000301001,OTRA SINTÉTICA,TIPO DESCONOCIDO,ACTIVO SINTETICO,"
        self.assertEqual(self.rejected(ROWS[0], other), "unknown_class_present")

    def test_rows_with_invalid_values_are_only_counted(self) -> None:
        result = self.ingest(
            ROWS[0],
            f"SYN0000000401,CORTA SINTÉTICA,{SOC},ACTIVO SINTETICO,",  # 10 digits, not 13
            f",SIN RUC SINTÉTICA,{SOC},ACTIVO SINTETICO,",
            f"SYN0000000402001,ESTADO SINTÉTICA,{SOC},OTRO ESTADO,",
            f"SYN0000000403001,{'X' * 301} SINTÉTICA,{SOC},ACTIVO SINTETICO,",
        )
        self.assertEqual(sorted(result.admitted), ["SYN0000000101"])  # type: ignore[attr-defined]
        self.assertEqual(
            dict(result.rejections),  # type: ignore[attr-defined]
            {"invalid_identifier": 1, "missing_identifier": 1, "invalid_value": 2},
        )

    def test_conflicting_rows_of_one_organisation_are_not_merged(self) -> None:
        renamed = ROWS[0].replace("ANDINA", "ANDINA DOS")
        result = self.ingest(ROWS[0], renamed, ROWS[2])
        self.assertEqual(sorted(result.admitted), ["SYN0000000102"])  # type: ignore[attr-defined]
        self.assertEqual(result.rejections["conflicting_duplicate"], 2)  # type: ignore[attr-defined]


if __name__ == "__main__":
    unittest.main()
