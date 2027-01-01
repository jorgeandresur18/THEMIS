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
# 039-A: amplía la excepción solo a los datos oficiales del SUIOS y a los conjuntos relacionados de
# instituciones gubernamentales ecuatorianas (registro en docs/HERMES-OPEN-DATA-SUIOS.md).
AUTHORIZATION_SUIOS = "PROMPT-039-A"

# 051: fuentes que el responsable autorizó publicar en el sitio público, todas con licencia CC BY
# verificada. No se publican la SCVS ni el MDT (sin licencia formal), el SUIOS (excluido por el
# responsable) ni la SDH 2022 y la SGDPN, que dependen del SUIOS y contienen direcciones y
# representantes legales. La construcción pública (publish.py) solo lee estas fuentes.
AUTHORIZATION_PUBLICATION = "PROMPT-051"
PUBLISHED = frozenset({"ENEMDU-M", "ENEMDU-A", "REESS", "IESS", "SRI"})

ALLOWED_HOSTS = frozenset(
    {
        "appscvsmovil.supercias.gob.ec",
        "www.ecuadorencifras.gob.ec",
        "www.datosabiertos.gob.ec",
        "datosabiertos.gob.ec",
        "descargas.sri.gob.ec",
        "www.sri.gob.ec",
        "sociedadcivil.gob.ec",  # 039-A: SUIOS (Ministerio de Gobierno)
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
    name: str | None = None  # nombre local si la URL no lo da (exportaciones generadas)
    head: bool = True  # False: no se envía HEAD (evita generar dos veces una exportación)


@dataclass(frozen=True)
class CkanSpec:
    """Recursos resueltos en tiempo de ejecución desde la API CKAN del portal oficial."""

    package: str | None = None
    search_fq: str | None = None
    name_prefix: str | None = None
    months: int | None = None  # solo para series mensuales: últimos N meses
    subdir: str = ""
    large: bool = False
    # 039-A: series mensuales acumuladas del año (sin año en el nombre): solo el recurso de datos
    # más reciente del paquete (por fecha de modificación declarada en CKAN).
    latest_only: bool = False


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
    authorization: str = AUTHORIZATION
    # 039-A: exportación oficial del directorio SUIOS, una por institución que otorga la
    # personalidad jurídica (botón «Descargar» del directorio público, sin autenticación).
    suios_directory: bool = False
    # Copia del manifiesto dentro de la carpeta de la fuente (custodia organizada por fuente).
    mirror: str | None = None


INEC = "https://www.ecuadorencifras.gob.ec/documentos/web-inec/"
NOV = INEC + "EMPLEO/2026/Noviembre_2026/"
ANUAL = INEC + "EMPLEO/2025/anual/"
REESS = INEC + "Estadisticas_Economicas/Estadistica_empleo_seguridad_social/2026/"
SCVS = "https://appscvsmovil.supercias.gob.ec/ranking/"
INEC_CC = "CC BY 4.0 (pie de página de ecuadorencifras.gob.ec, observado el 2026-12-26)"
SUIOS_PORTAL = "https://sociedadcivil.gob.ec/"
DATOS = "https://www.datosabiertos.gob.ec/dataset/"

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
            FileSpec(
                "https://www.ecuadorencifras.gob.ec/empleo-noviembre-2026/",
                "ENEMDU/2026-11",
                "html",
                "condiciones",
            ),
            FileSpec(NOV + "202611_Tabulados_Mercado_Laboral_CSV.zip", "ENEMDU/2026-11", "zip", "tabulados"),
            FileSpec(
                NOV + "202611_Tabulados_Mercado_Laboral_EXCEL.XLSX", "ENEMDU/2026-11", "xlsx", "tabulados"
            ),
            FileSpec(
                NOV + "2_BDD_DATOS_ABIERTOS_ENEMDU_2026_11_CSV_FINAL.zip", "ENEMDU/2026-11", "zip", "datos"
            ),
            FileSpec(
                NOV + "202611_Diccionario_de_variables_ENEMDU.zip", "ENEMDU/2026-11", "zip", "diccionario"
            ),
            FileSpec(NOV + "202611_Guia_de_usuario_BDD_ENEMDU.pdf", "ENEMDU/2026-11", "pdf", "documentacion"),
            FileSpec(NOV + "202611_Metodologia_ENEMDU.pdf", "ENEMDU/2026-11", "pdf", "metodologia"),
            FileSpec(NOV + "202611_Diseno_Muestral_ENEMDU.pdf", "ENEMDU/2026-11", "pdf", "metodologia"),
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
            FileSpec(
                "https://www.ecuadorencifras.gob.ec/enemdu-anual/", "ENEMDU/2025-ANUAL", "html", "condiciones"
            ),
            FileSpec(ANUAL + "ENEMDU_Tabulados_anual_2025-CSV.zip", "ENEMDU/2025-ANUAL", "zip", "tabulados"),
            FileSpec(
                ANUAL + "ENEMDU_Tabulados_anual_2025-EXCEL.zip", "ENEMDU/2025-ANUAL", "zip", "tabulados"
            ),
            FileSpec(ANUAL + "2_BDD_DATOS_ABIERTOS_ENEMDU_2025_CSV.zip", "ENEMDU/2025-ANUAL", "zip", "datos"),
            FileSpec(ANUAL + "Diccionario_de_variables.zip", "ENEMDU/2025-ANUAL", "zip", "diccionario"),
            FileSpec(
                ANUAL + "Guia_de_usuario_BDD_ENEMDU_anual_2025.pdf",
                "ENEMDU/2025-ANUAL",
                "pdf",
                "documentacion",
            ),
            FileSpec(
                ANUAL + "Disenio_Muestral_ENEMDU_Anual_enero-diciembre_2025.pdf",
                "ENEMDU/2025-ANUAL",
                "pdf",
                "metodologia",
            ),
            FileSpec(
                ANUAL + "Boletin_tecnico_anual_enero-diciembre_2025.pdf",
                "ENEMDU/2025-ANUAL",
                "pdf",
                "documentacion",
            ),
            FileSpec(ANUAL + "Sintaxis_anual_2025.zip", "ENEMDU/2025-ANUAL", "zip", "metodologia"),
            FileSpec(
                ANUAL + "Principales_resultados_de_Mercado_Laboral_y_Pobreza_Anual_2025.pdf",
                "ENEMDU/2025-ANUAL",
                "pdf",
                "documentacion",
            ),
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
            FileSpec(
                "https://www.ecuadorencifras.gob.ec/registro-empleo-seguridad-social/",
                "REESS/2026-05",
                "html",
                "condiciones",
            ),
            FileSpec(REESS + "mayo/05_2026_REESS_Tabulados_CSV.zip", "REESS/2026-05", "zip", "tabulados"),
            FileSpec(REESS + "mayo/05_2026_REESS_Tabulados_Excel.zip", "REESS/2026-05", "zip", "tabulados"),
            FileSpec(
                REESS + "mayo/05_2026_REESS_Diccionario_Variable.xlsx", "REESS/2026-05", "xlsx", "diccionario"
            ),
            FileSpec(REESS + "mayo/05_2026_REESS_Guia_uso_BDD.pdf", "REESS/2026-05", "pdf", "documentacion"),
            FileSpec(REESS + "mayo/05_2026_Boletin_REESS.pdf", "REESS/2026-05", "pdf", "documentacion"),
            FileSpec(REESS + "abril/04_2026_REESS_Metodologia.zip", "REESS/2026-05", "zip", "metodologia"),
            FileSpec(
                REESS + "abril/04_2026_REESS_Fichas_Indicadores.zip", "REESS/2026-05", "zip", "metodologia"
            ),
            FileSpec(
                REESS + "mayo/202507_202605_REESS_MENSUAL_BDD_PROVISIONALES.zip",
                "REESS/2026-05",
                "zip",
                "datos",
                large=True,
            ),
        ),
    ),
    Source(
        code="IESS",
        institution="Instituto Ecuatoriano de Seguridad Social (IESS)",
        title="Afiliados activos del Seguro General Obligatorio y Régimen Especial Voluntario",
        portal=(
            "https://www.datosabiertos.gob.ec/dataset/afiliados-activos-del-seguro-general-"
            "obligatorio-y-regimen-especial-voluntario"
        ),
        license=(
            "Creative Commons Attribution, según el metadato del conjunto en el Portal de Datos "
            "Abiertos del Ecuador"
        ),
        license_status="verified",
        exposure="local",
        restrictions="Atribución al IESS obligatoria.",
        coverage="Nacional y provincial según las variables publicadas en cada mes.",
        limitations=(
            "Estadística agregada de afiliados; no contiene datos por empleador.",
            "Afiliados activos no equivale a empleados declarados ante la Superintendencia.",
            "El esquema del archivo cambia entre meses; se registra cada cambio.",
        ),
        ckan=(
            CkanSpec(
                package="afiliados-activos-del-seguro-general-obligatorio-y-regimen-especial-voluntario",
                months=25,
                subdir="IESS",
            ),
        ),
    ),
    Source(
        code="MDT",
        institution="Ministerio del Trabajo",
        title="Contratos vigentes en el Sistema Único de Trabajo",
        portal="https://www.datosabiertos.gob.ec/dataset/contratos-en-el-sistema-unico-de-trabajo",
        license=(
            "No declarada en el metadato del conjunto en el Portal de Datos Abiertos del Ecuador "
            "(2026-12-26)."
        ),
        license_status="pending",
        exposure="custody",
        restrictions="Licencia pendiente de verificación: solo custodia; no se expone en la web.",
        coverage="Nacional; variables según el archivo publicado.",
        limitations=("Contratos registrados en el SUT; no equivale a personas ni a afiliados.",),
        files=(
            FileSpec(
                "https://datosabiertos.gob.ec/dataset/c1a8d7cc-6104-40ca-bc9e-9df605b593a9/"
                "resource/4caf5350-7c5b-4b4b-bc6f-b2b884752a8b/download/"
                "ficha-metodologica-contratos.pdf",
                "MDT",
                "pdf",
                "metodologia",
                fallback=(
                    "https://www.datosabiertos.gob.ec/dataset/c1a8d7cc-6104-40ca-bc9e-"
                    "9df605b593a9/resource/4caf5350-7c5b-4b4b-bc6f-b2b884752a8b/"
                    "download/ficha-metodologica_-contratos.pdf",
                ),
            ),
        ),
        ckan=(CkanSpec(package="contratos-en-el-sistema-unico-de-trabajo", subdir="MDT"),),
    ),
    Source(
        code="SRI",
        institution="Servicio de Rentas Internas (SRI)",
        title="Catastro del Registro Único de Contribuyentes (RUC) por provincia",
        portal=(
            "https://www.datosabiertos.gob.ec/dataset/?organization=sri-servicio-de-rentas-"
            "internas&tags=Catastro&tags=RUC"
        ),
        license=(
            "Creative Commons Attribution, según el metadato del conjunto en el Portal de Datos "
            "Abiertos del Ecuador"
        ),
        license_status="verified",
        exposure="local",
        restrictions=(
            "Contiene personas naturales: THEMIS solo procesa sociedades y descarta el resto. "
            "La versión que usa el buscador del cuestionario se conserva sin cambios."
        ),
        coverage="Nacional, por provincia del establecimiento.",
        limitations=(
            "Registro tributario; el estado del contribuyente no implica actividad laboral.",
            "Una versión nueva se conserva separada y no sustituye la anclada al piloto.",
        ),
        ckan=(
            CkanSpec(
                search_fq="organization:sri-servicio-de-rentas-internas",
                name_prefix="registro-unico-de-contribuyentes-ruc",
                subdir="SRI/{lm}",
                large=True,
            ),
        ),
    ),
    # ---------------------------------------------------------------------------------------------
    # 039-A: organizaciones sociales sin fines de lucro. Custodia en SUIOS/{original,processed,manifests}.
    Source(
        code="SUIOS",
        institution=(
            "Ministerio de Gobierno (Sistema Unificado de Información de las Organizaciones Sociales)"
        ),
        title="Directorio de organizaciones sociales: exportación oficial por institución competente",
        portal=SUIOS_PORTAL + "directorio",
        license=(
            "No declarada en el portal (sin licencia ni términos de uso publicados, observado el "
            "2026-12-26). El directorio es de consulta pública y ofrece, sin autenticación, un botón "
            "oficial «Descargar» por institución; robots.txt solo excluye /img/, /js/, /css/ y /ajax/."
        ),
        license_status="public_export",
        exposure="local",
        restrictions=(
            "Exportación pública oficial sin licencia declarada: solo prototipo local con atribución "
            "al Ministerio de Gobierno; publicación no autorizada. Se descartan la dirección y la "
            "referencia del domicilio; la exportación no contiene datos de personas."
        ),
        coverage=(
            "Nacional; organizaciones sociales con personalidad jurídica otorgada por "
            "cualquier institución del Estado registradas en el SUIOS, por provincia y cantón."
        ),
        limitations=(
            "Registro administrativo declarado; THEMIS no valida su contenido sustantivo.",
            "La exportación no incluye el objeto social ni la fecha de actualización de cada registro.",
            "La columna de fecha combina «fecha del acuerdo» y «fecha de constitución».",
            "Muchas organizaciones no tienen RUC registrado en el SUIOS.",
            "El estado registral (SUIOS) no equivale al estado tributario (SRI) ni al societario (SCVS).",
        ),
        files=(
            FileSpec(
                SUIOS_PORTAL + "directorio",
                "SUIOS/original/directorio",
                "html",
                "condiciones",
                name="directorio.html",
            ),
        ),
        authorization=AUTHORIZATION_SUIOS,
        suios_directory=True,
        mirror="SUIOS/manifests",
    ),
    Source(
        code="SDH-OS",
        institution="Secretaría de Derechos Humanos",
        title="Registros de organizaciones sociales (extracto del SUIOS de agosto de 2022)",
        portal=DATOS + "registros-de-organizaciones-sociales",
        license=(
            "Creative Commons Attribution, según el metadato del conjunto en el Portal de Datos "
            "Abiertos del Ecuador"
        ),
        license_status="verified",
        exposure="local",
        restrictions=(
            "Atribución a la Secretaría de Derechos Humanos. Registro histórico de 2022: la columna "
            "«Representante Legal» (nombres de personas) y la dirección nunca se leen ni se guardan."
        ),
        coverage="Nacional; organizaciones sociales registradas hasta agosto de 2022.",
        limitations=(
            "Corte de agosto de 2022: no describe la situación vigente.",
            "Parte de los RUC están publicados en notación científica (p. ej. 1,79E+12) y no son "
            "utilizables.",
            "Se usa solo como complemento histórico por código SUIOS exacto (objeto o fines, fecha de "
            "actualización y estado de 2022).",
        ),
        ckan=(CkanSpec(package="registros-de-organizaciones-sociales", subdir="SUIOS/original/SDH-2022"),),
        authorization=AUTHORIZATION_SUIOS,
        mirror="SUIOS/manifests",
    ),
    Source(
        code="SGDPN",
        institution="Secretaría de Gestión y Desarrollo de Pueblos y Nacionalidades",
        title=(
            "Personería jurídica de organizaciones sin fines de lucro y certificaciones de "
            "existencia legal (2025 y 2026)"
        ),
        portal=DATOS
        + "pepersonalidad-juridica-de-las-organizaciones-sin-fines-de-lucro-de-los-pueblos-y-nacionalidades",
        license=(
            "Creative Commons Attribution, según el metadato del conjunto en el Portal de Datos "
            "Abiertos del Ecuador"
        ),
        license_status="verified",
        exposure="local",
        restrictions=(
            "Atribución a la SGDPN. La columna «Asunto» (puede mencionar a personas socias) nunca se "
            "guarda: solo número y fecha del acto, organización, tipo de servicio y territorio."
        ),
        coverage=(
            "Parcial: solo actos de la SGDPN (organizaciones de pueblos y nacionalidades); "
            "2025 completo y 2026 hasta el último mes publicado."
        ),
        limitations=(
            "Son actos administrativos (resoluciones u oficios), no un catastro: un acto puede ser una "
            "subsanación o una respuesta, no necesariamente un otorgamiento.",
            "Sin RUC ni código SUIOS: solo se proponen coincidencias candidatas por denominación "
            "normalizada idéntica, nunca se fusionan.",
            "La fecha de corte declarada en 2026 («31-02-2026») no es una fecha válida.",
        ),
        ckan=(
            CkanSpec(
                package="pepersonalidad-juridica-de-las-organizaciones-sin-fines-de-lucro-de-los-pueblos-y-nacionalidades",
                subdir="SUIOS/original/SGDPN/personeria-2026",
                latest_only=True,
            ),
            CkanSpec(
                package="personeria-juridica-de-las-organizaciones-sin-fines-de-lucro-de-los-pueblos-y-nacionalidades",
                subdir="SUIOS/original/SGDPN/personeria-2025",
                latest_only=True,
            ),
            CkanSpec(
                package="emision-de-certificacion-de-existencia-legal-de-organizaciones-sociales",
                subdir="SUIOS/original/SGDPN/certificacion-2026",
                latest_only=True,
            ),
            CkanSpec(
                package="emision-de-certificacion-de-existencia-legal-de-las-organizaciones-sociales",
                subdir="SUIOS/original/SGDPN/certificacion-2025",
                latest_only=True,
            ),
        ),
        authorization=AUTHORIZATION_SUIOS,
        mirror="SUIOS/manifests",
    ),
)

# Fuentes de organizaciones sociales (039-A): su custodia está en SUIOS/.
SUIOS_FAMILY = ("SUIOS", "SDH-OS", "SGDPN")


def source(code: str) -> Source:
    for s in SOURCES:
        if s.code == code:
            return s
    raise KeyError(code)
