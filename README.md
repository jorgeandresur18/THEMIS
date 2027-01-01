<p align="center">
  <img src="docs/assets/readme/themis-banner.png" alt="THEMIS — Labor Intelligence System para Ecuador" width="620">
</p>

<p align="center">
  <strong>Observatorio independiente de inteligencia y transparencia laboral del Ecuador.</strong><br>
  <a href="https://themis.jorgeandres.dev">themis.jorgeandres.dev</a> ·
  <a href="#estado-actual">Estado</a> ·
  <a href="#arquitectura">Arquitectura</a> ·
  <a href="#ejecución-local">Ejecución local</a> ·
  <a href="#hoja-de-ruta">Hoja de ruta</a>
</p>

---

THEMIS reúne datos oficiales abiertos sobre el mercado laboral y las organizaciones del Ecuador, y estudia las condiciones de trabajo a partir de lo que cuentan las propias personas trabajadoras. Combina un observatorio y un directorio públicos, un cuestionario con garantías de privacidad, reglas deterministas y explicables para revisar posibles discrepancias en pagos, afiliación a la seguridad social y condiciones contractuales, y una línea de investigación científica con control de divulgación.

Es un sistema de **apoyo a decisiones**, no una autoridad: no emite dictámenes jurídicos, no sanciona y no clasifica empresas como infractoras. **No es un sistema oficial** del IESS ni de ninguna institución.

## Sitio público

**https://themis.jorgeandres.dev**

El sitio tiene cinco secciones:

| Sección | Contenido |
|---|---|
| [Inicio](https://themis.jorgeandres.dev) | Presentación del proyecto |
| [Investigación](https://themis.jorgeandres.dev/research) | Cuestionario voluntario del estudio sobre condiciones de trabajo (recopilación R1 abierta desde el 29 de diciembre de 2026), con hoja de información, aviso de protección de datos y retiro de respuestas con código |
| [Directorio](https://themis.jorgeandres.dev/directorio) | Sociedades del catastro RUC del SRI, con búsqueda, filtros por territorio y actividad, ficha registral y comparador. Es información registral: no evalúa a las organizaciones |
| [Observatorio](https://themis.jorgeandres.dev/observatorio) | Mercado laboral, empleo y salario registrados, afiliación al IESS y tejido empresarial, por provincia y cantón, con las fuentes y sus versiones. Aparte, el seguimiento de R1: estado, fechas y participación redondeada a la decena, sin resultados |
| [Fuentes](https://themis.jorgeandres.dev/fuentes) | Origen, licencia y transformaciones de cada conjunto de datos oficiales |

<table>
  <tr>
    <td width="50%"><img src="docs/assets/readme/portada.png" alt="Portada de THEMIS"><br><sub>Portada</sub></td>
    <td width="50%"><img src="docs/assets/readme/observatorio.png" alt="Observatorio laboral: panorama del mercado laboral"><br><sub>Observatorio laboral</sub></td>
  </tr>
  <tr>
    <td><img src="docs/assets/readme/directorio.png" alt="Directorio de organizaciones con una búsqueda"><br><sub>Directorio de organizaciones</sub></td>
    <td><img src="docs/assets/readme/ficha.png" alt="Ficha registral de una sociedad del catastro RUC"><br><sub>Ficha registral</sub></td>
  </tr>
</table>

<p align="center">
  <img src="docs/assets/readme/cuestionario-movil.png" alt="Inicio del cuestionario en un teléfono" width="260"><br>
  <sub>Cuestionario en un teléfono (fase de prueba)</sub>
</p>

## Problema y objetivos

En Ecuador, buena parte de lo que ocurre en una relación de trabajo (afiliación al IESS, horario, pagos, beneficios, tipo de contrato) solo lo conoce la persona trabajadora. No hay una forma sencilla, segura y verificable de reunir esas experiencias y relacionarlas con la organización empleadora sin exponer a quien responde.

THEMIS persigue cuatro objetivos:

1. **Describir en conjunto** las condiciones de trabajo que reportan las personas sobre un empleo de los últimos 12 meses.
2. **Vincular las respuestas con organizaciones** del catastro público del SRI, sin guardar el RUC ni el nombre, mediante un código interno de un solo sentido.
3. **Ofrecer herramientas explicables** para revisar casos propios: periodos trabajados y de afiliación, obligaciones y cobertura, con una fecha de corte explícita.
4. **Preparar un observatorio laboral** con indicadores por organización. No se publicará ninguno sin una validación metodológica, ética, jurídica y de privacidad, ni con grupos tan pequeños que permitan reconocer a alguien.

## Arquitectura

Monolito modular: una web Next.js y una API FastAPI en un único proceso, con **dos bases PostgreSQL separadas**. La base A guarda los datos funcionales (cuentas, expedientes, directorio) y la base B, los datos científicos del cuestionario. Cada una tiene su propio clúster, roles y respaldos, y no hay enlaces entre ellas.

```mermaid
flowchart LR
  P([Persona]) -->|HTTPS| C[Caddy<br/>TLS · cabeceras · sin registros de acceso]
  C --> F[h11-forward<br/>reenvío de solo lectura]
  F --> W[Web · Next.js<br/>cuestionario y búsquedas locales]
  W -->|proxy same-origin| A[API · FastAPI]
  A --> DA[(PostgreSQL A<br/>dominio funcional)]
  A --> DB[(PostgreSQL B<br/>dominio científico)]
  W -. lectura .-> S[/Catálogos fijados por huella<br/>SRI · INEC/]
  W -. lectura .-> O[/Construcción pública del observatorio<br/>INEC · IESS · SRI/]
```

| Capa | Tecnología |
|---|---|
| Web | Next.js 16.5, React 19.3, TypeScript 5.9 estricto, Node 24.18 |
| API | Python 3.13, FastAPI 0.168, SQLAlchemy 2.1, Alembic 1.20 |
| Datos | PostgreSQL 17.12, un clúster por dominio |
| Entrega | Docker Compose; Caddy 2 con certificados de Let's Encrypt |
| Alojamiento | Una máquina virtual de Microsoft Azure (Standard_B2als_v2: 2 vCPU y 4 GiB, North Central US) con Ubuntu 24.04; solo los puertos 80 y 443 son públicos |

Las búsquedas de lugar, ocupación y organización se hacen **en el navegador**: lo que la persona escribe no sale de su dispositivo. El listado de organizaciones se descarga una sola vez, igual para todas las personas, al acercarse a esa pregunta.

```mermaid
sequenceDiagram
  participant N as Navegador
  participant T as THEMIS
  N->>T: Abre el cuestionario (sin cookies ni cuentas)
  T-->>N: Versión del instrumento y catálogos fijados
  Note over N: Búsquedas locales: nada de lo escrito se envía
  N->>T: Respuestas en categorías + RUC confirmado (opcional)
  Note over T: Verifica el RUC y lo convierte en un código HMAC.<br/>No guarda el RUC ni el nombre
  T-->>N: Código de retiro (se muestra una sola vez)
  N->>T: Retiro con el código, sin identificarse
```

## Fuentes de datos

| Uso | Fuente | Condiciones |
|---|---|---|
| Organizaciones | Catastro del Registro Único de Contribuyentes (RUC) del Servicio de Rentas Internas (SRI), Portal de Datos Abiertos del Ecuador. Solo sociedades | CC BY 4.0, según el metadato oficial del conjunto |
| Provincias y cantones | División Político-Administrativa 2026, INEC | Atribución pendiente de confirmación con el INEC |
| Actividades económicas | CIIU 4.1, INEC | Atribución pendiente de confirmación con el INEC |
| Ocupaciones | CIUO 08, INEC | Atribución pendiente de confirmación con el INEC |
| Observatorio: mercado laboral | ENEMDU mensual y anual, INEC | CC BY 4.0, según el pie de página de ecuadorencifras.gob.ec |
| Observatorio: empleo y salario registrados | Registro Estadístico de Empleo en la Seguridad Social (REESS), INEC | CC BY 4.0, según el pie de página de ecuadorencifras.gob.ec |
| Observatorio: afiliación | Afiliados activos del IESS, Portal de Datos Abiertos del Ecuador | CC BY, según el metadato oficial del conjunto |
| Directorio y observatorio: organizaciones | Catastro del RUC del SRI (el mismo conjunto de arriba) | CC BY 4.0 |

El observatorio y el directorio públicos se sirven desde una **construcción pública** separada, que solo contiene las fuentes con difusión autorizada y verificada. Las fuentes sin licencia formal o con datos de personas (como representantes legales o direcciones) se quedan fuera, y la web rechaza cualquier construcción que no esté marcada como pública.

El SRI, el INEC y el IESS no participan en THEMIS ni respaldan sus métodos o resultados. El detalle de las transformaciones está en la página [Fuentes de datos](https://themis.jorgeandres.dev/fuentes) del piloto. THEMIS no hace *scraping* ni consultas automatizadas a portales públicos.

## Módulos

| Módulo | Qué hace | Estado |
|---|---|---|
| **ATLAS** | Infraestructura: perfiles DEV, DEMO y de prueba, compuerta de esquema, ciclo de vida y respaldos | Verificado en local |
| **DIKE** | Núcleo funcional: identidad y roles, directorio de organizaciones, expedientes con periodos, obligaciones y comparación de cobertura a una fecha de corte, reglas versionadas | Operativo con datos sintéticos |
| **HERMES** | Ingeniería de datos: importaciones con procedencia, almacenamiento científico independiente, admisión del cuestionario, directorio UED, buscador de organizaciones y observatorio de datos abiertos | Operativo; piloto público |
| **MNEMOSYNE** | Investigación: instrumento S1, análisis de instantáneas congeladas con supresión de celdas pequeñas, control de divulgación entre publicaciones, retiro con código y panel privado con agregados | Verificado con datos sintéticos y fabricados |
| **APOLLO** | Computación neutrosófica experimental | Sin autorizar |
| **ARTEMIS**, **DIONYSUS**, **ZEUS** | Inteligencia documental, explicaciones e integración | Versiones posteriores |

## Privacidad y seguridad

- **Sin identidad:** el cuestionario no pide nombre, cédula, teléfono ni correo, no usa cookies ni rastreadores y no carga scripts externos.
- **Organización protegida:** el RUC confirmado se convierte de inmediato en un código HMAC con una clave secreta; no se guarda el RUC ni el nombre, y el código se almacena aparte de las respuestas.
- **Retiro sin identificarse:** cada envío recibe un código de retiro que solo se muestra una vez.
- **Registros mínimos:** Caddy no guarda registros de acceso; los registros del servidor no contienen direcciones IP ni respuestas y se borran a los 30 días.
- **Superficie reducida:** el perfil público responde 404 a los módulos internos, la documentación de la API y los archivos de configuración. Se aplican HSTS, CSP con *nonce*, `X-Frame-Options: DENY`, `nosniff` y `Referrer-Policy: no-referrer`.
- **Respaldos cifrados**, con restauración comprobada en una base desechable.
- **Datos sintéticos** en código, pruebas y documentación: los identificadores ficticios llevan el prefijo `SYN`. El repositorio no contiene secretos, datos reales ni archivos `.env`.

## Estado actual

| | Situación |
|---|---|
| **Operativo (local)** | ATLAS, DIKE, HERMES y MNEMOSYNE con datos exclusivamente sintéticos |
| **Datos abiertos (público)** | Directorio de organizaciones y observatorio laboral con fuentes del INEC, el IESS y el SRI. No incluyen respuestas del estudio ni indicadores por organización |
| **Recopilación real R1 (abierta)** | Cuestionario S1 con instrumento y hoja de información P-v1.0 congelados, abierto con el [acta R1-ACTA-2026-01](docs/R1-ACT-2026-01.md). Vinculación opcional a organizaciones del catastro del SRI, retiro con código y respaldos cifrados diarios copiados fuera del servidor. Ningún resultado se publica antes del cierre y del control de divulgación |
| **Panel privado de investigación** | Solo por túnel SSH: avance, embudo de eventos, distribución de cada pregunta cerrada con sus denominadores y componentes de evidencia exploratorios, con supresión por debajo de 10 y exportación agregada auditada |
| **Pruebas** | 457 pruebas de la API (más 7 del almacén UED en su perfil propio), 167 de la web, 23 de la canalización del observatorio, las baterías científicas desechables y el ensayo del perfil real con el panel privado, sin fallos |

Los requisitos están en la [ERS v0.8](docs/THEMIS-ERS-v0.8.md), las decisiones de arquitectura en [`docs/adr/`](docs/adr/) y el avance detallado en el [backlog](docs/BACKLOG.md).

## Ejecución local

Requisitos: Git, Docker Desktop (o Docker Engine con Compose), PowerShell y Python 3. La primera compilación descarga dependencias e imágenes fijadas; después, la aplicación funciona sin red externa.

```powershell
git clone https://github.com/jorgeandresur18/THEMIS.git
cd THEMIS
& .\scripts\init-local.ps1      # crea .env.dev y .env.demo con secretos locales (ignorados por Git)
docker compose --env-file .env.dev up --build --wait --wait-timeout 300
```

- Web: <http://127.0.0.1:3000>; estado de la API: <http://127.0.0.1:3000/api/v1/health>. El perfil DEMO usa el puerto 3010.
- El primer arranque crea la base vacía hasta la revisión declarada. Ningún arranque posterior migra una base existente: las migraciones siguen el [procedimiento de ATLAS](docs/ATLAS-ENVIRONMENTS.md).
- Detener sin borrar datos: `docker compose --env-file .env.dev down`.

Verificación:

```powershell
docker compose --env-file .env.dev exec -T api ruff check .
docker compose --env-file .env.dev exec -T api ruff format --check .
docker compose --env-file .env.dev exec -T api mypy src tests
cd apps/web; node --test        # pruebas de la web, sin dependencias externas
```

Las suites con PostgreSQL se ejecutan en proyectos desechables con [`scripts/test-dike.ps1`](scripts/test-dike.ps1) (`-Build` construye las imágenes de prueba). Las pruebas científicas necesitan además los catálogos de custodia; véase el [plan de pruebas](docs/TEST-PLAN.md).

El sitio público se despliega con [`deploy/pilot-s1/`](deploy/pilot-s1/README.md). Exige un dominio, los catálogos en una carpeta de custodia fuera del repositorio y un acta de publicación.

## Hoja de ruta

```mermaid
flowchart LR
  A[0.1 MVP<br/>núcleo y piloto] --> B[0.2 Evidencia<br/>documentos aportados]
  B --> C[0.3 Investigación<br/>estudios aprobados]
  C --> D[0.4 Comunidad<br/>con moderación]
  D --> E[0.5 Observatorio<br/>laboral]
```

1. **Recopilación real (R1):** abrir el cuestionario con la hoja de información P-v1.0, tras el acta del responsable y las consultas que decida ([R1-OPENING](docs/R1-OPENING.md)).
2. **0.2 Evidencia:** análisis de documentos aportados por las personas, después de la revisión jurídica y de privacidad.
3. **0.3 Investigación:** estudios con prerregistro y revisión ética.
4. **0.4 Comunidad:** participación con moderación y protección contra la identificación.
5. **0.5 Observatorio laboral:** indicadores por organización, con controles de sesgo, suficiencia de datos y divulgación.

Las fases no son compromisos de calendario: cada una requiere una autorización expresa. Detalle en la [hoja de ruta](docs/ROADMAP.md).

## Autor

**Ing. Jorge Andrés Urgilés**, investigador independiente.
Contacto: [themis@jorgeandres.dev](mailto:themis@jorgeandres.dev)

## Propiedad intelectual

© Ing. Jorge Andrés Urgilés. Todos los derechos reservados. El repositorio es público por [decisión del propietario](docs/ATLAS-PUBLIC-REPOSITORY-DECISION.md), pero no se concede licencia de uso, copia, modificación ni distribución.

Las instrucciones para agentes de programación están en [`AGENTS.md`](AGENTS.md).
