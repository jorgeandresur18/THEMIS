"""Catálogo de fuentes oficiales autorizadas en el PROMPT 039 (excepción limitada a AGENTS.md §4.6).

Solo se admiten los portales institucionales enumerados en el encargo. Ninguna otra URL se
descarga: `acquire.py` rechaza cualquier anfitrión que no figure en `ALLOWED_HOSTS`.

La licencia de cada fuente se registra tal como se observó el 2026-12-26 y decide si sus agregados
pueden mostrarse en el observatorio local (`exposure`):
- ``local``: visible solo en el prototipo local (127.0.0.1), con atribución. No es publicación.
- ``custody``: solo custodia y procesamiento; la web nunca lo expone (licencia pendiente).
"""

from __future__ import annotations

from dataclasses import dataclass, field

AUTHORIZATION = "PROMPT-039"

ALLOWED_HOSTS = frozenset(
    {
        "appscvsmovil.supercias.gob.ec",
        "www.ecuadorencifras.gob.ec",
        "www.datosabiertos.gob.ec",
        "datosabiertos.gob.ec",
        "descargas.sri.gob.ec",
        "www.sri.gob.ec",
    }
)


@dataclass(frozen=True)
class FileSpec:
    url: str
    subdir: str
    kind: str  # csv | zip | xlsx | ods | pdf | html
    role: str  # datos | tabulados | diccionario | metodologia | documentacion | condiciones
    large: bool = False  # solo con --include-large
    fallback: tuple[str, ...] = ()


@dataclass(frozen=True)
class CkanSpec:
    """Recursos resueltos en tiempo de ejecución desde la API CKAN del portal oficial."""

    package: str | None = None
    search_fq: str | None = None
    name_prefix: str | None = None
    months: int | None = None  # solo para series mensuales: últimos N meses
    subdir: str = ""
    large: bool = False


@dataclass(frozen=True)
class Source:
    code: str
    institution: str
    title: str
    portal: str
    license: str
    license_status: str  # verified | reuse_declared | pending
    exposure: str  # local | custody
    restrictions: str
    coverage: str
    limitations: tuple[str, ...]
    files: tuple[FileSpec, ...] = ()
    ckan: tuple[CkanSpec, ...] = field(default=())


INEC = "https://www.ecuadorencifras.gob.ec/documentos/web-inec/"
NOV = INEC + "EMPLEO/2026/Noviembre_2026/"
ANUAL = INEC + "EMPLEO/2025/anual/"
REESS = INEC + "Estadisticas_Economicas/Estadistica_empleo_seguridad_social/2026/"
SCVS = "https://appscvsmovil.supercias.gob.ec/ranking/"
INEC_CC = "CC BY 4.0 (pie de página de ecuadorencifras.gob.ec, observado el 2026-12-26)"

SOURCES: tuple[Source, ...] = (
    Source(
        code="SCVS",
        institution="Superintendencia de Compañías, Valores y Seguros",
        title="Ranking empresarial: compañías, estados financieros, CIIU y segmentos",
        portal=SCVS + "reporte.html",
        license=(
            "Sin licencia formal publicada. La página de recursos declara que los CSV se comparten "
            "«para la descarga a todos los usuarios que deseen crear reportes personalizados» y "
            "que se actualizan cada 24 horas."
        ),
        license_status="reuse_declared",
        exposure="local",
        restrictions=(
            "Reutilización declarada por la fuente; licencia formal pendiente de verificación. "
            "Solo prototipo local con atribución; publicación no autorizada."
        ),
        coverage="Nacional; compañías bajo control de la SCVS; provincia del domicilio.",
        limitations=(
            "Cifras declaradas por las compañías en sus estados financieros; no auditadas por THEMIS.",
            "n_empleados es lo declarado en el estado financiero; no equivale a afiliados al IESS.",
            "Sin cantón en los archivos publicados.",
            "Compañías sin estado financiero en un año no tienen cifras para ese año (no son cero).",
        ),
        files=(
            FileSpec(SCVS + "reporte.html", "SCVS", "html", "condiciones"),
            FileSpec(SCVS + "recursos/bi_compania.csv", "SCVS", "csv", "datos"),
            FileSpec(SCVS + "recursos/bi_segmento.csv", "SCVS", "csv", "diccionario"),
            FileSpec(SCVS + "recursos/bi_ciiu.csv", "SCVS", "csv", "diccionario"),
            FileSpec(SCVS + "recursos/bi_ranking.csv", "SCVS", "csv", "datos"),
            FileSpec(SCVS + "recursos/archivos/ranking_2025.xlsx", "SCVS", "xlsx", "datos"),
            FileSpec(SCVS + "recursos/referencia_indicadores.pdf", "SCVS", "pdf", "metodologia"),
            FileSpec(SCVS + "recursos/indicadores_sector.csv", "SCVS", "csv", "datos"),
        ),
    ),
    Source(
        code="ENEMDU-M",
        institution="Instituto Nacional de Estadística y Censos (INEC)",
        title="ENEMDU mensual, noviembre de 2026",
        portal="https://www.ecuadorencifras.gob.ec/empleo-noviembre-2026/",
        license=INEC_CC,
        license_status="verified",
        exposure="local",
        restrictions="Atribución al INEC obligatoria.",
        coverage="Nacional, urbano y rural; cinco ciudades auto-representadas.",
        limitations=(
            "La muestra mensual no es representativa por provincia.",
            "Indicadores tomados de los tabulados oficiales; no se recalculan desde microdatos.",
        ),
        files=(
            FileSpec("https://www.ecuadorencifras.gob.ec/empleo-noviembre-2026/",
                     "ENEMDU/2026-11", "html", "condiciones"),
            FileSpec(NOV + "202611_Tabulados_Mercado_Laboral_CSV.zip", "ENEMDU/2026-11", "zip",
                     "tabulados"),
            FileSpec(NOV + "202611_Tabulados_Mercado_Laboral_EXCEL.XLSX", "ENEMDU/2026-11", "xlsx",
                     "tabulados"),
            FileSpec(NOV + "2_BDD_DATOS_ABIERTOS_ENEMDU_2026_11_CSV_FINAL.zip", "ENEMDU/2026-11",
                     "zip", "datos"),
            FileSpec(NOV + "202611_Diccionario_de_variables_ENEMDU.zip", "ENEMDU/2026-11", "zip",
                     "diccionario"),
            FileSpec(NOV + "202611_Guia_de_usuario_BDD_ENEMDU.pdf", "ENEMDU/2026-11", "pdf",
                     "documentacion"),
            FileSpec(NOV + "202611_Metodologia_ENEMDU.pdf", "ENEMDU/2026-11", "pdf",
                     "metodologia"),
            FileSpec(NOV + "202611_Diseno_Muestral_ENEMDU.pdf", "ENEMDU/2026-11", "pdf",
                     "metodologia"),
            FileSpec(NOV + "202611_Boletin_empleo.pdf", "ENEMDU/2026-11", "pdf", "documentacion"),
        ),
    ),
    Source(
        code="ENEMDU-A",
        institution="Instituto Nacional de Estadística y Censos (INEC)",
        title="ENEMDU anual, enero a diciembre de 2025",
        portal="https://www.ecuadorencifras.gob.ec/enemdu-anual/",
        license=INEC_CC,
        license_status="verified",
        exposure="local",
        restrictions="Atribución al INEC obligatoria.",
        coverage="Nacional y provincial (24 provincias) según el diseño muestral anual.",
        limitations=(
            "Estimaciones con error muestral; los tabulados no se tratan como censos.",
            "Indicadores tomados de los tabulados oficiales; no se recalculan desde microdatos.",
        ),
        files=(
            FileSpec("https://www.ecuadorencifras.gob.ec/enemdu-anual/", "ENEMDU/2025-ANUAL",
                     "html", "condiciones"),
            FileSpec(ANUAL + "ENEMDU_Tabulados_anual_2025-CSV.zip", "ENEMDU/2025-ANUAL", "zip",
                     "tabulados"),
            FileSpec(ANUAL + "ENEMDU_Tabulados_anual_2025-EXCEL.zip", "ENEMDU/2025-ANUAL", "zip",
                     "tabulados"),
            FileSpec(ANUAL + "2_BDD_DATOS_ABIERTOS_ENEMDU_2025_CSV.zip", "ENEMDU/2025-ANUAL", "zip",
                     "datos"),
            FileSpec(ANUAL + "Diccionario_de_variables.zip", "ENEMDU/2025-ANUAL", "zip",
                     "diccionario"),
            FileSpec(ANUAL + "Guia_de_usuario_BDD_ENEMDU_anual_2025.pdf", "ENEMDU/2025-ANUAL",
                     "pdf", "documentacion"),
            FileSpec(ANUAL + "Disenio_Muestral_ENEMDU_Anual_enero-diciembre_2025.pdf",
                     "ENEMDU/2025-ANUAL", "pdf", "metodologia"),
            FileSpec(ANUAL + "Boletin_tecnico_anual_enero-diciembre_2025.pdf", "ENEMDU/2025-ANUAL",
                     "pdf", "documentacion"),
            FileSpec(ANUAL + "Sintaxis_anual_2025.zip", "ENEMDU/2025-ANUAL", "zip", "metodologia"),
            FileSpec(ANUAL + "Principales_resultados_de_Mercado_Laboral_y_Pobreza_Anual_2025.pdf",
                     "ENEMDU/2025-ANUAL", "pdf", "documentacion"),
        ),
    ),
    Source(
        code="REESS",
        institution="Instituto Nacional de Estadística y Censos (INEC)",
        title="Registro Estadístico de Empleo en la Seguridad Social, edición de mayo de 2026",
        portal="https://www.ecuadorencifras.gob.ec/registro-empleo-seguridad-social/",
        license=INEC_CC,
        license_status="verified",
        exposure="local",
        restrictions="Atribución al INEC obligatoria.",
        coverage="Nacional y provincial; empleo registrado en el IESS (sector formal registrado).",
        limitations=(
            "Solo empleo registrado en la seguridad social; no mide el empleo informal.",
            "Los meses recientes son provisionales y pueden revisarse.",
            "Personas (empleo registrado) y plazas (puestos) son unidades distintas.",
        ),
        files=(
            FileSpec("https://www.ecuadorencifras.gob.ec/registro-empleo-seguridad-social/",
                     "REESS/2026-05", "html", "condiciones"),
            FileSpec(REESS + "mayo/05_2026_REESS_Tabulados_CSV.zip", "REESS/2026-05", "zip",
                     "tabulados"),
            FileSpec(REESS + "mayo/05_2026_REESS_Tabulados_Excel.zip", "REESS/2026-05", "zip",
                     "tabulados"),
            FileSpec(REESS + "mayo/05_2026_REESS_Diccionario_Variable.xlsx", "REESS/2026-05",
                     "xlsx", "diccionario"),
            FileSpec(REESS + "mayo/05_2026_REESS_Guia_uso_BDD.pdf", "REESS/2026-05", "pdf",
                     "documentacion"),
            FileSpec(REESS + "mayo/05_2026_Boletin_REESS.pdf", "REESS/2026-05", "pdf",
                     "documentacion"),
            FileSpec(REESS + "abril/04_2026_REESS_Metodologia.zip", "REESS/2026-05", "zip",
                     "metodologia"),
            FileSpec(REESS + "abril/04_2026_REESS_Fichas_Indicadores.zip", "REESS/2026-05", "zip",
                     "metodologia"),
            FileSpec(REESS + "mayo/202507_202605_REESS_MENSUAL_BDD_PROVISIONALES.zip",
                     "REESS/2026-05", "zip", "datos", large=True),
        ),
    ),
    Source(
        code="IESS",
        institution="Instituto Ecuatoriano de Seguridad Social (IESS)",
        title="Afiliados activos del Seguro General Obligatorio y Régimen Especial Voluntario",
        portal=("https://www.datosabiertos.gob.ec/dataset/afiliados-activos-del-seguro-general-"
                "obligatorio-y-regimen-especial-voluntario"),
        license="Creative Commons Attribution (license_id cc-by en la API CKAN del portal)",
        license_status="verified",
        exposure="local",
        restrictions="Atribución al IESS obligatoria.",
        coverage="Nacional y provincial según las variables publicadas en cada mes.",
        limitations=(
            "Estadística agregada de afiliados; no contiene datos por empleador.",
            "Afiliados activos no equivale a empleados declarados ante la Superintendencia.",
            "El esquema del archivo cambia entre meses; se registra cada cambio.",
        ),
        ckan=(CkanSpec(package="afiliados-activos-del-seguro-general-obligatorio-y-regimen-especial-voluntario",
                       months=25, subdir="IESS"),),
    ),
    Source(
        code="MDT",
        institution="Ministerio del Trabajo",
        title="Contratos vigentes en el Sistema Único de Trabajo",
        portal="https://www.datosabiertos.gob.ec/dataset/contratos-en-el-sistema-unico-de-trabajo",
        license="No declarada (license_id vacío en la API CKAN del portal, 2026-12-26).",
        license_status="pending",
        exposure="custody",
        restrictions="Licencia pendiente de verificación: solo custodia; no se expone en la web.",
        coverage="Nacional; variables según el archivo publicado.",
        limitations=("Contratos registrados en el SUT; no equivale a personas ni a afiliados.",),
        files=(
            FileSpec("https://datosabiertos.gob.ec/dataset/c1a8d7cc-6104-40ca-bc9e-9df605b593a9/"
                     "resource/4caf5350-7c5b-4b4b-bc6f-b2b884752a8b/download/"
                     "ficha-metodologica-contratos.pdf", "MDT", "pdf", "metodologia",
                     fallback=("https://www.datosabiertos.gob.ec/dataset/c1a8d7cc-6104-40ca-bc9e-"
                               "9df605b593a9/resource/4caf5350-7c5b-4b4b-bc6f-b2b884752a8b/"
                               "download/ficha-metodologica_-contratos.pdf",)),
        ),
        ckan=(CkanSpec(package="contratos-en-el-sistema-unico-de-trabajo", subdir="MDT"),),
    ),
    Source(
        code="SRI",
        institution="Servicio de Rentas Internas (SRI)",
        title="Catastro del Registro Único de Contribuyentes (RUC) por provincia",
        portal=("https://www.datosabiertos.gob.ec/dataset/?organization=sri-servicio-de-rentas-"
                "internas&tags=Catastro&tags=RUC"),
        license="Creative Commons Attribution (license_id cc-by en la API CKAN del portal)",
        license_status="verified",
        exposure="local",
        restrictions=(
            "Contiene personas naturales: THEMIS solo procesa sociedades y descarta el resto. "
            "La versión anclada a RC1 (D:/H11-CUSTODIA/release-nacional) no se modifica."
        ),
        coverage="Nacional, por provincia del establecimiento.",
        limitations=(
            "Registro tributario; el estado del contribuyente no implica actividad laboral.",
            "Una versión nueva se conserva separada y no sustituye la anclada al piloto.",
        ),
        ckan=(CkanSpec(search_fq="organization:sri-servicio-de-rentas-internas",
                       name_prefix="registro-unico-de-contribuyentes-ruc", subdir="SRI/{lm}",
                       large=True),),
    ),
)


def source(code: str) -> Source:
    for s in SOURCES:
        if s.code == code:
            return s
    raise KeyError(code)
