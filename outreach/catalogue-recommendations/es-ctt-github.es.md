<!-- DRAFT - NOT SENT. Machine-drafted translation of es-ctt-github.en.md (en-draft: 2026-12-13), needs native review. Sending waits for the decisions in docs/OUTREACH-PLAN.md. -->
# Borrador de contacto: ctt-gob-es en GitHub
> Borrador traducido automáticamente; requiere revisión por un hablante nativo. / Machine-drafted, needs native review.

| | |
|---|---|
| Estado | borrador, no enviado |
| Destinatario | Secretaría General de Administración Digital (CTT) (organización) |
| Página de contacto pública | https://administracionelectronica.gob.es/contacto |
| Catálogo | https://github.com/ctt-gob-es |
| Ficha de auditoría | https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-es-ctt-github |
| Idioma | es (borrador traducido automáticamente, requiere revisión por un hablante nativo) |
| Fecha de la auditoría | 2026-12-13 |

**Asunto:** ctt-gob-es en GitHub: algunos cambios que facilitarían su reutilización y su actualización

Muy señores nuestros:

Somos el Hermes Center for Transparency and Digital Human Rights (Centro Hermes para la Transparencia y los Derechos Humanos Digitales), una asociación italiana sin ánimo de lucro. Llevamos a cabo *Open Source First* (https://hermescenter.github.io/opensource1st/), un proyecto de investigación abierto sobre cómo las administraciones públicas de Europa evalúan y reutilizan el software de código abierto. En este marco, cartografiamos los catálogos y las forjas en los que los organismos públicos publican software para su reutilización, de modo que las administraciones, el EU Open Source Solutions Catalogue y los investigadores puedan encontrarlo.

El 2026-12-13 leímos los 46 repositorios públicos de la organización a través de la API de GitHub (organización de GitHub: https://github.com/ctt-gob-es). A continuación comprobamos, mediante solicitudes automatizadas respetuosas (solo lectura, con al menos 5 segundos de intervalo), los aspectos que dependen de la propia organización: si los repositorios incluyen metadatos estándar (publiccode.yml), licencias reconocibles y enlaces operativos, y si llegan a un catálogo federado con el EU OSS Catalogue. La propia plataforma GitHub (API, límites) no se evalúa. Esto es lo que observamos:

- Lo que funciona bien: el 100 % de las 46 entradas enlaza a un repositorio; de los 46 repositorios distintos comprobados, el 100 % es accesible públicamente.
- La búsqueda de código de GitHub no encontró ningún publiccode.yml en los 46 repositorios.
- La forja detecta una licencia en el 11 % de los repositorios (5 de 46 comprobados); 7 tienen un archivo de licencia que la forja no reconoce.
- No figura entre los catálogos de origen del EU OSS Catalogue (faceta del 2026-12-12); el 0 % de sus entradas figura también en un catálogo federado.

En conjunto, la puntuación es de 43/100 en los 7 de nuestros 18 criterios que le son aplicables. No se trata de una clasificación del valor de su trabajo ni del software que ustedes publican: solo describe la facilidad con la que las máquinas pueden reutilizar hoy los datos, y muchas de las carencias pueden subsanarse rápidamente.

Nuestras sugerencias, por orden de prioridad:

1. **Añadir publiccode.yml a los repositorios reutilizables** (prioridad alta). Añadan un archivo publiccode.yml a cada repositorio destinado a ser reutilizado (descripción, licencia, responsable del mantenimiento, categorías de publiccode.yml, idiomas).
   *Por qué:* La búsqueda de código de GitHub no encontró ningún publiccode.yml en los 46 repositorios.
   *Beneficio:* Su software pasa a ser localizable automáticamente en los catálogos nacionales y en el EU OSS Catalogue.
2. **Añadir un archivo LICENSE reconocido a cada repositorio** (prioridad alta). Añadan un archivo LICENSE estándar (licencia SPDX) a los repositorios que no lo tengan, para que la forja lo detecte.
   *Por qué:* La forja detecta una licencia en el 11 % de los repositorios (5 de 46 comprobados); 7 tienen un archivo de licencia que la forja no reconoce.
   *Beneficio:* El código sin una licencia detectable no puede ser reutilizado con seguridad por otras administraciones.
3. **Incorporar sus repositorios a un catálogo federado** (prioridad media). Incluyan los repositorios reutilizables en el catálogo nacional que alimenta el EU OSS Catalogue (normalmente añadiendo publiccode.yml).
   *Por qué:* No figura entre los catálogos de origen del EU OSS Catalogue (faceta del 2026-12-12); el 0 % de sus entradas figura también en un catálogo federado.
   *Beneficio:* Su software llega a las administraciones de toda la UE sin trabajo adicional.

Todas las pruebas (fechas, fuentes, la solicitud que realizamos y la respuesta obtenida) son públicas: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-es-ctt-github. Datos: https://hermescenter.github.io/eu-reuse-software-catalogue/api/catalogue-audit.json. Método: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/catalogue-audit/README.md.

Estaremos encantados de ayudarles si les resulta útil: podemos compartir nuestro código de recolección (EUPL-1.2), probar una nueva exportación o un nuevo canal de datos antes de que lo publiquen, o revisar una plantilla de publiccode.yml. Si algo de lo que hemos escrito es incorrecto o está desactualizado, les rogamos que nos lo indiquen y lo corregiremos públicamente.

Les agradecemos que publiquen esta organización de GitHub: ya facilita encontrar software público.

Atentamente,
El equipo de Open Source First, Hermes Center for Transparency and Digital Human Rights
https://hermescenter.github.io/opensource1st/ · https://github.com/hermescenter/opensource1st

*Si prefieren no recibir más mensajes nuestros sobre este proyecto, respondan "no further contact" («no deseo más contactos»): lo registraremos y no volveremos a escribirles.*
