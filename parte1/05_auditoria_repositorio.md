# 2.5 Auditoría del repositorio de datos de SIATA

## Pregunta 1.9. Informe

**Alcance y método.** Se revisó (17 y 18 de diciembre de 2026, sin iniciar sesión) cómo se descubren, describen, descargan y documentan los datos de SIATA desde tres perfiles: ciudadano (geoportal), investigador (repositorio en Dataverse, https://datos.siata.gov.co) y desarrollador (servicios y API). Cada hallazgo trae una captura de [`img/`](img/), con la fecha en el nombre, un enlace o una consulta repetible.

**Lo que ya funciona.** Cada conjunto tiene DOI con versión y huella UNF, cada archivo muestra su MD5, los metadatos se exportan en 9 formatos ([captura 15](img/15_pm25_exportar_metadatos_formatos_2026-12-17.jpg)) y la API de búsqueda responde sin registro ([captura 19](img/19_api_search_dataverse_anonima_2026-12-17.jpg)); hay un documento con la "ruta del dato" ([captura 17](img/17_info_red_calidad_aire_documentacion_2026-12-17.jpg)) y una demanda real: 830.581 descargas ([captura 07](img/07_repositorio_datos_inicio_2026-12-17.png)).

### (a) ¿Qué cambiaría?

| # | Hallazgo y evidencia | Recomendación | Respaldo |
|---|---|---|---|
| C1 | Los términos de uso se enlazan a una versión borrador de otro conjunto, hay que pulsar "Aceptar" para poder leerlos y el texto cambia entre conjuntos ([capturas 09](img/09_dataset_pm25_condiciones_enlace_borrador_2026-12-17.png), [10](img/10_terminos_y_condiciones_en_redaccion_2026-12-17.jpg) y [11](img/11_terminos_pdf_requiere_aceptar_para_previsualizar_2026-12-17.jpg)). | Un solo texto de términos, enlazado por su DOI y legible antes de aceptar. | FAIR R1.1 |
| C2 | `robots.txt` bloquea a todos los buscadores (`Disallow: /`), así que ni Google Dataset Search encuentra los datos ([captura 18](img/18_robots_txt_bloquea_buscadores_2026-12-17.jpg); https://datos.siata.gov.co/robots.txt). | Permitir el rastreo y publicar un mapa del sitio. | FAIR F4 |
| C3 | Los datos de las estaciones no coinciden entre canales: nombres mal codificados ("ItagÃ¼Ã"), una estación de Itagüí con municipio Medellín, coordenadas con precisión falsa (−75.59720609999999) y, para el sitio de la 35 y la 367, 30 m de diferencia entre la ficha del geoportal y su JSON interno ([capturas 04](img/04_estacion28_serie_png_mojibake_2026-12-17.jpg) y [05](img/05_estacion28_descripcion_metadatos_2026-12-17.png); https://siata.gov.co/data/siata_app/Pluviometrica.json). | Una sola fuente de datos de estaciones, en UTF-8, para el geoportal, el repositorio y los servicios. | ISO 19157; DAMA (datos maestros) |
| C4 | En el geoportal, el PM2.5 aparece como "20.0 Moderada", sin unidades, sin periodo de promedio y con una categoría que no es la de la norma nacional (en 24 horas, de 13 a 37 µg/m³ es "Aceptable"); la hora de actualización no tiene zona horaria ni dice si el dato es preliminar ([captura 05](img/05_estacion28_descripcion_metadatos_2026-12-17.png)). | Rotular unidades, periodo, hora con zona (UTC−5), estado preliminar y las categorías del ICA nacional. | ISO/IEC 25012 (comprensibilidad); Res. 2254 de 2017 |
| C5 | El conjunto de PM2.5 tuvo seis versiones mayores en siete meses, todas sin nota; en la 4.0, siete archivos "reemplazados" tienen el mismo MD5 antes y después ([capturas 12](img/12_dataset_pm25_versiones_sin_notas_2026-12-17.jpg) y [13](img/13_pm25_v4_reemplazos_md5_identicos_2026-12-17.jpg)). | Nota de versión obligatoria; versión menor al agregar un mes; no publicar versiones sin cambios. | FAIR R1.2; ISO 19115 (linaje) |
| C6 | Archivos en formato ancho, una columna por estación (de 6 a 7 columnas desde 2014), sin unidades ni banderas ([captura 16](img/16_pm25_ddi_metodologia_vacia_html_crudo_2026-12-17.jpg)). | Formato largo y estable: estación, fecha y hora ISO 8601 con −05:00, variable, valor, unidad y bandera. | FAIR I1 y R1.3 |

### (b) ¿Qué falta?

| # | Hallazgo y evidencia | Recomendación | Respaldo |
|---|---|---|---|
| F1 | Los metadatos del PM2.5 son solo los de la cita: sin cobertura espacial ni temporal, unidades, método, resolución ni linaje ([captura 14](img/14_pm25_metadatos_solo_cita_2026-12-17.jpg)). | Metadatos mínimos en todos los conjuntos. | ISO 19115; OMM No. 1192 (WIGOS); FAIR R1 |
| F2 | Las preguntas frecuentes dicen que los datos tardan uno a dos meses por el control de calidad, pero ese control no se describe ni se marca dato por dato ([captura 21](img/21_faq_repositorio_tiempo_real_y_control_calidad_2026-12-17.jpg)). | Estado de validación (preliminar o validado) y bandera de calidad por dato, con el diccionario de banderas. | ISO 19157; OMM No. 1131 |
| F3 | No hay API de series de tiempo: el histórico se baja archivo por archivo, y 32 archivos de repositorios públicos de terceros consumen los JSON internos del geoportal, sin documentación ni contrato estable (consulta: `gh search code '"siata.gov.co/data"'`). | API documentada (OpenAPI), con tiempo real preliminar e histórico validado por separado. | FAIR A1; DAMA (interoperabilidad) |
| F4 | El catálogo de estaciones cambia según el canal: la ficha de la estación de nivel 803 no trae coordenadas, aunque el repositorio las publica en DataCite (https://doi.org/10.83041/sxhwbw); la red de piranómetros está en el repositorio pero no tiene capa en el geoportal; y no hay búsqueda por código o nombre: hay que barrer el mapa con el cursor. | Catálogo único con identificador estable, las mismas estaciones en todos los canales y búsqueda por código, nombre o municipio. | OMM No. 1192; DAMA (datos maestros); FAIR F4 |
| F5 | Ni el geoportal ni el sitio institucional enlazan el repositorio, y "Descargar información" dice "Página deshabilitada" ([captura 06](img/06_descargar_informacion_deshabilitada_2026-12-17.png)). | Una entrada "Datos" en el geoportal que lleve al repositorio. | FAIR F4 |
| F6 | En los niveles de quebradas, la leyenda tiene dos estados "SN" (sin comunicación en los últimos minutos o en las últimas horas) que no dicen cuántos minutos ni cuántas horas (capa de niveles en https://geoportal.siata.gov.co). | Definir esos umbrales y mostrar, junto al estado N1 a N4, la hora del dato en que se basa. | ISO/IEC 25012 (actualidad) |

### (c) ¿Qué sobra?

| # | Hallazgo y evidencia | Recomendación | Respaldo |
|---|---|---|---|
| S1 | Demasiadas puertas de entrada: un sitio institucional actualizado por última vez en 2022, un portal marcado "1.0.0-alpha", dos visores ciudadanos (siata.gov.co no lleva al geoportal renovado), el repositorio y el portal de datos abiertos del Área Metropolitana ([capturas 02](img/02_sitio_web_inicio_2026-12-17.jpg) y [20](img/20_portalweb_guia_repositorio_alpha_2026-12-17.jpg)). | Una sola entrada para datos, con el resto redirigido o archivado. | FAIR F4; ISO/IEC 25012 (comprensibilidad) |
| S2 | La capa de radar viene activada aunque el radar está "en proceso de transformación", y el mapa dice "LEYENDA NO DISPONIBLE" ([capturas 01](img/01_siata_nuevo_inicio_2026-12-17.jpg) y [03](img/03_geoportal_mapa_sin_leyenda_2026-12-17.jpg)). | Apagar por defecto las capas de servicios caídos. | ISO/IEC 25012 (comprensibilidad) |
| S3 | Mensajes de derechos superpuestos: copyright, acceso abierto, condiciones personalizadas y términos "en proceso de redacción" con un PDF ya publicado ([capturas 08](img/08_dataset_pm25_ficha_licencia_2026-12-17.png) y [10](img/10_terminos_y_condiciones_en_redaccion_2026-12-17.jpg)). | Una licencia abierta estándar (CC BY 4.0), declarada también en DataCite. | FAIR R1.1 |

### (d) Plan priorizado

Impacto: cuántos usuarios se benefician y qué tan grave es el problema. Esfuerzo: trabajo técnico más trámite institucional.

| | Esfuerzo bajo | Esfuerzo medio | Esfuerzo alto |
|---|---|---|---|
| **Impacto alto** | **30 días:** abrir `robots.txt` (C2); arreglar y mostrar los términos (C1); rotular el geoportal (C4); entrada "Datos" (F5); umbrales de "SN" y hora del dato (F6). | **90 días:** metadatos mínimos (F1); catálogo único de estaciones y búsqueda (C3, F4); licencia CC BY 4.0, que necesita aprobación jurídica (S3). | **180 días:** bandera y estado de validación por dato (F2); API de series de tiempo y formato largo (F3, C6). |
| **Impacto medio** | **30 días:** apagar las capas caídas (S2); notas de versión obligatorias (C5). | **90 días:** consolidar las puertas de entrada (S1). | |

A 30 días van cambios de configuración o de texto; a 90, ordenar información que ya existe; a 180, cambiar cómo se producen y entregan los datos, en línea con la arquitectura de la Pregunta 1.7.
