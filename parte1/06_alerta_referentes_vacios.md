# 2.6 Alerta temprana, referentes y vacíos

## Pregunta 1.10. Early Warnings for All

### (a) Objetivo y pilares

Early Warnings for All (EW4All) es la iniciativa que el secretario general de la ONU, António Guterres, propuso en el Día Meteorológico Mundial de 2022 (23 de marzo). Su objetivo es que todas las personas del planeta estén protegidas por sistemas de alerta temprana a finales de 2027. La lideran la OMM y la UNDRR, con la UIT y la IFRC, y se organiza en cuatro pilares:

| Pilar | Qué busca | Agencia líder |
|---|---|---|
| 1. Conocimiento del riesgo de desastres | Saber qué amenazas hay, quién está expuesto y qué tan vulnerable es, para definir umbrales y prioridades. | UNDRR |
| 2. Detección, observación, monitoreo, análisis y pronóstico de amenazas | Medir y pronosticar las amenazas a tiempo. Es el pilar de las estaciones de SIATA. | OMM |
| 3. Difusión y comunicación de alertas | Que la alerta llegue a tiempo a todas las personas en riesgo y que se entienda. | UIT |
| 4. Preparación y capacidad de respuesta | Que la gente y las instituciones sepan qué hacer cuando reciben la alerta. | IFRC |

La meta sigue lejos: según el informe de 2026 de la UNDRR y la OMM, 136 países reportan sistemas de alerta multiamenaza, pero solo 64 tienen capacidades en los cuatro pilares.

### (b) Pilares en los que incide la calidad de los datos

- **Pilar 2, de forma directa e inmediata.** Los datos de SIATA son la observación misma y la entrada de los pronósticos: un dato errado produce una detección o un pronóstico errados.
- **Pilar 1, a través del histórico.** Los umbrales de alerta, los periodos de retorno y los mapas de amenaza se calculan con las series de años anteriores. Si una serie está sesgada, el riesgo queda mal medido: con la lluvia de la estación 367, que registra un tercio de la de la 35 y aún menos en los aguaceros, la amenaza parecería mucho menor de lo que es.
- **Pilar 3, por lo que se comunica y cuándo.** La alerta y el estado de cada quebrada en el geoportal salen de los datos: si el dato llega tarde, la alerta también, y si no se sabe qué tan confiable es, no se puede comunicar su incertidumbre.

El pilar 4 depende de la calidad de forma indirecta, a través de la confianza: cada falsa alarma o alerta omitida hace que la gente responda menos la vez siguiente.

### (c) Qué pasa en la cadena de alerta cuando el dato falla

La cadena va de la medición a la respuesta: medición, transmisión, control de calidad, comparación con umbrales, decisión, aviso y respuesta. Un dato malo entra en el primer eslabón y, si nada lo detiene, llega hasta el último.

| El dato crítico… | Qué pasa en la cadena | Resultado | Caso de la Parte 2 |
|---|---|---|---|
| Es erróneo por exceso | Supera el umbral sin que haya evento. | Falsa alarma: movilización y evacuaciones innecesarias. | Nivel de la 803: días enteros en unos 165 cm (del 2 al 8 de diciembre) en una quebrada que suele marcar unos 3 cm, y un salto de −0,8 a 330,6 cm en un minuto el 14 de marzo. |
| Es erróneo por defecto | No alcanza el umbral aunque el evento ocurra. | Alerta omitida. | Lluvia de la 367: un tercio de la que registra la 35 en el mismo sitio, y la diferencia crece en los aguaceros (de 2,1 a 4,0 veces). |
| Falta | No hay con qué decidir; si "sin dato" se lee como "sin riesgo", nadie alerta. | Alerta omitida o decisión a ciegas. | Piranómetro: un corte de 29 horas el 8 y el 9 de abril; 113 de sus 214 cortes empiezan entre las 14:00 y las 16:59, las horas de más lluvia. |
| Llega tarde | La alerta sale cuando la creciente ya pasó. | Se pierde el tiempo de anticipación, que en quebradas pequeñas y de pendiente alta se mide en minutos. | No se puede medir: los archivos no traen la hora de llegada de cada dato (Pregunta 1.1). |

Las cuatro fallas terminan en lo mismo: **pérdida de confianza**. Después de varias falsas alarmas la gente deja de responder, y una alerta omitida hace dudar del sistema completo.

**Ejemplo con el nivel de la 803.** Si el umbral se aplicara al dato crudo, cualquier umbral por debajo de 1,65 m habría mantenido la alerta días enteros entre el 2 y el 8 de diciembre, y el salto a 330,6 cm del 14 de marzo habría disparado la alerta máxima en un minuto. El control de calidad de la Tarea C marca esos valores (nivel mayor de 100 cm y saltos de más de 20 cm en un minuto), pero el mismo filtro puede causar el error contrario, porque una creciente real también supera los 100 cm y sube rápido. Por eso esas reglas dan la bandera 3 (sospechoso o de alto interés) y no la 4: el dato no se descarta, se confirma con otra fuente, como la lluvia de la 35 y la 367, que están a 242 m (Tarea D). Un nivel de 165 cm sin lluvia en la zona es casi con seguridad una falla del sensor; con lluvia intensa, justifica la alerta aunque falte confirmarlo en campo.

### (d) Dos indicadores y cómo comunicar la incertidumbre

| Indicador | Qué responde | Cálculo | Meta inicial |
|---|---|---|---|
| **Oportunidad del dato crítico** | ¿El dato llega a tiempo para alertar? | Porcentaje de los registros esperados de nivel y lluvia de las estaciones de alerta que llegan al sistema en L minutos o menos desde su medición, por estación y día; los que no llegan cuentan como tardíos. L depende del tiempo de respuesta de cada cuenca (por ejemplo, 5 minutos). | Verde con 99 % o más; crítico por debajo de 95 %. |
| **Confiabilidad de las alertas** | ¿Las alertas emitidas eran ciertas y se escapó algún evento? | Cada mes, con la serie ya validada y los reportes de campo: tasa de falsas alarmas (alertas sin evento ÷ alertas emitidas) y probabilidad de detección (eventos alertados ÷ eventos ocurridos). Cada falla se revisa para saber si la causa fue el dato. | Línea base con el primer año; después se sigue la tendencia. |

El primero exige guardar la hora de recepción de cada dato, que hoy no está en los archivos (Pregunta 1.12). El segundo une la calidad del dato con lo que le importa al ciudadano: alertas ciertas y a tiempo.

Para comunicar la calidad o la incertidumbre dentro de una alerta:

- **Decir de qué dato sale y de cuándo:** "Nivel de 1,20 m a las 14:05, dato preliminar". Si el sensor no transmite, decirlo ("sin dato desde las 13:41") en lugar de mostrar el último valor como si fuera actual.
- **Un nivel de certeza en palabras sencillas**, ligado al campo `certainty` del Protocolo Común de Alertas (CAP, recomendación UIT-T X.1303): "Observado" cuando dos fuentes coinciden (por ejemplo, nivel y lluvia), "Probable" cuando lo indica un solo sensor sin confirmar o un pronóstico con más de 50 % de probabilidad, y "Posible" con una probabilidad menor.
- **Rangos en los pronósticos**, no un solo número: "entre 1,0 y 1,4 m en la próxima hora (80 % de probabilidad)". Y verificar que el rango cumpla lo que promete: en la Tarea B, el intervalo del 80 % de la temperatura cubrió el 72 % de los casos, así que se quedaba corto.
- **Sin falsa precisión:** "1,2 m" y no "1,2034 m"; las cifras de más sugieren una exactitud que el sensor no tiene.

**Fuentes:** UNDRR, Early Warnings for All (https://www.undrr.org/early-warnings-for-all); OMM, Early Warnings for All (https://wmo.int/activities/early-warnings-all); UNDRR y OMM (2026), Global Status of Multi-Hazard Early Warning Systems 2026 (https://www.undrr.org/quick/105090) y nota de prensa de la OMM del 11 de noviembre de 2026 (https://wmo.int/media/press-release/early-warning-protection-expands-worldwide); OASIS (2010), Common Alerting Protocol 1.2 (https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html).

## Pregunta 1.11. Referentes nacionales e internacionales

Se comparan con SIATA un referente nacional, el IDEAM (su portal DHIME y su publicación en datos.gov.co), y dos internacionales de calidad del aire: la EPA de Estados Unidos (AirNow y AQS) y la Agencia Europea de Medio Ambiente (EEA). Los dos internacionales resuelven el mismo problema que SIATA: publicar en tiempo real datos que todavía no están validados. Se consultaron el 17 y el 18 de diciembre de 2026.

| Dimensión | SIATA | IDEAM (Colombia) | EPA (Estados Unidos) | EEA (Unión Europea) |
|---|---|---|---|---|
| Publicación y acceso | Geoportal en tiempo real sin descarga; repositorio con DOI y archivos mensuales; JSON internos sin documentar; `robots.txt` bloquea los buscadores (Pregunta 1.9). | DHIME: búsqueda de estaciones por departamento, municipio, nombre o código, y límites de descarga publicados. datos.gov.co: API con manual para desarrolladores. | Dos canales: AirNow, en tiempo real, y AQS, el histórico validado, con API documentada (OpenAPI), registro con llave y límites publicados. | Un servicio de descarga con datos verificados y provisionales ("Up-To-Date") desde 2013, en Parquet, con API documentada y servicios de mapas (OGC WMS). |
| Documentación y banderas de calidad | El control de calidad se menciona en las preguntas frecuentes, pero no hay bandera por dato. | Nivel de aprobación en cada dato: preliminar (900), en revisión (1100) y definitivo (1200); procedimiento público de gestión de datos preliminares. | Calificadores, método, límite de detección e incertidumbre en cada dato; resultados públicos de sus controles de calidad (blancos, auditorías). | Dos banderas por dato con vocabularios públicos: verificación (verificado, preliminarmente verificado, no verificado) y validez (válido, no válido, no válido por mantenimiento o calibración, entre otras). |
| Metadatos | Solo los de la cita: sin cobertura, unidades, método ni linaje. | datos.gov.co: diccionario de columnas, unidad en cada fila y fechas separadas de actualización de datos y de metadatos. DHIME: altitud, categoría y fecha de instalación de cada estación. | Hora local y UTC, unidad, datum y fecha del último cambio en cada valor. | ISO 19115/19139 con INSPIRE: linaje, cobertura espacial y temporal, frecuencia y custodio. |
| Comunicación de la incertidumbre | La ficha de calidad del aire no dice si el dato es preliminar; el desfase de uno a dos meses del repositorio solo se explica en las preguntas frecuentes. | datos.gov.co advierte que los datos "no han sido validados por el IDEAM"; DHIME explica los niveles de aprobación antes de descargar. | La guía de uso de AirNow exige mostrar que los datos son preliminares; AQS avisa que el dato validado puede tardar seis meses o más. | La bandera de verificación separa lo provisional de lo verificado en el mismo archivo. |
| Gobernanza y licencias | "Condiciones personalizadas"; términos "en proceso de redacción" con un PDF ya publicado, que hay que aceptar para poder leer. | datos.gov.co publica con CC BY-SA 4.0, pero DHIME da una licencia de uso personal, no comercial y revocable: el mismo dato con dos licencias. Exige una forma de citar. | La guía de uso de AirNow pide dar crédito, no alterar los valores y no usarlos con fines regulatorios. | Política de datos con licencia abierta (ODC-BY o similar) por defecto; cada proveedor declara sus condiciones en los metadatos. |
| Debilidad observada | Las de la Pregunta 1.9. | Fecha sin zona horaria en datos.gov.co. | La validación completa tarda meses. | El 17 de diciembre sus servicios en línea tenían una interrupción temporal. |

**Tres prácticas que SIATA podría adoptar**

| Práctica | Referente | Beneficio | Esfuerzo | Riesgos |
|---|---|---|---|---|
| 1. Estado de validación y bandera de calidad en cada dato, con su diccionario público | IDEAM (900, 1100 y 1200); EEA (verificación y validez) | El usuario sabe qué valores puede usar y para qué, y el geoportal puede rotular "preliminar" sin ambigüedad. SIATA ya hace control de calidad (Pregunta 1.9, F2): falta publicarlo. | Medio: dos columnas más en los archivos, el diccionario de códigos y una regla de quién y cuándo pasa un dato de preliminar a validado. | Una bandera que nadie mantiene se vuelve ruido, y cambiar el estado de datos ya descargados obliga a versionar (Pregunta 1.8). |
| 2. Una licencia abierta estándar, la misma en todos los canales y legible antes de aceptar | EEA (ODC-BY o CC BY 4.0 en los metadatos); el IDEAM muestra el problema de tener dos | Seguridad jurídica para reutilizar y citar los datos (FAIR R1.1). | Bajo en lo técnico; medio en lo institucional, por la revisión jurídica. | Demora en la aprobación y temor a la responsabilidad por mal uso, que se maneja con cláusulas de alcance como las de datos.gov.co ("no han sido validados"). |
| 3. Dos canales con API documentada: tiempo real preliminar e histórico validado | EPA (AirNow y AQS); EEA (provisionales y verificados) | Los desarrolladores dejan de depender de JSON internos (Pregunta 1.9, F3) y nadie confunde un dato preliminar con uno validado. | Alto si se construye una API nueva; bajo para empezar, documentando la API de Dataverse y los JSON actuales con su estado. | Costo de soporte y compromiso de estabilidad: hay que versionar la API y fijar límites de uso. |

Las tres coinciden con recomendaciones de la auditoría (F2, S3 y F3 de la Pregunta 1.9), y los referentes muestran que son viables en instituciones públicas parecidas a SIATA.

**Fuentes** (consultadas el 17 y el 18 de diciembre de 2026):

- IDEAM, DHIME, consulta y descarga de datos hidrometeorológicos: https://atencionciudadano.ideam.gov.co/ ([capturas 22](img/22_ideam_dhime_terminos_niveles_aprobacion_2026-12-17.jpg) y [23](img/23_ideam_dhime_licencia_uso_personal_no_comercial_2026-12-17.jpg)).
- IDEAM, procedimiento de gestión de datos preliminares (SPA-P003): https://ideam.gov.co/file-download/download/public/12162
- IDEAM, conjunto "Precipitación" en datos.gov.co: https://www.datos.gov.co/Ambiente-y-Desarrollo-Sostenible/Precipitaci-n/s54a-sgyg/about_data ([captura 24](img/24_ideam_datosgovco_precipitacion_licencia_ccbysa_2026-12-17.jpg)).
- IDEAM, manual para consumir datos hidrometeorológicos: https://ideam.gov.co/sites/default/files/transparencia/planeacion/manual_consumo_de_datos.pdf
- EPA, AirNow, "About the data": https://www.airnow.gov/about-the-data, y guía de uso de los datos: https://docs.airnowapi.org/docs/DataUseGuidelines.pdf
- EPA, AQS Data API: https://aqs.epa.gov/aqsweb/documents/data_api.html ([captura 26](img/26_epa_aqs_api_validado_vs_tiempo_real_2026-12-17.jpg)).
- EEA, servicio de descarga de datos de calidad del aire: https://www.eea.europa.eu/en/datahub/datahubitem-view/778ef9f5-6293-4846-badd-56a29c70880d ([captura 25](img/25_eea_interrupcion_temporal_servicios_2026-12-17.jpg), la interrupción del 17 de diciembre).
- EEA y Eionet, vocabularios de verificación y de validez: https://dd.eionet.europa.eu/vocabulary/aq/observationverification y https://dd.eionet.europa.eu/vocabulary/aq/observationvalidity
- EEA, ejemplo de metadatos ISO 19115 en su catálogo: https://sdi.eea.europa.eu/catalogue/srv/api/records/1a2301e1-34eb-42f3-950c-ec4461bc7a24
- EEA, política de datos: https://www.eea.europa.eu/en/datahub/eea-data-policy

## Pregunta 1.12. Vacíos y aspectos no considerados

Ordenados por su efecto en las alertas y por lo rápido que se pueden atacar:

| Prioridad | Vacío o riesgo | Por qué importa | Acción |
|---|---|---|---|
| 1 | **Trazabilidad del mantenimiento y la calibración** | Sin una bitácora de campo ligada a los datos no se sabe si un cambio viene del ambiente o del equipo. En la Parte 2, el nivel de la 803 cambia de régimen el 4 de marzo (su variabilidad baja de 2,16 a 1,37 cm sin cambio en la lluvia) y la 367 registra un tercio de la lluvia: ninguno de los dos se puede explicar con los datos. | Bitácora digital de cada visita (fecha y hora, estación, sensor, intervención y certificado de calibración) que el control de calidad lea para marcar los periodos de intervención, como la bandera −99 de la EEA ("no válido por mantenimiento o calibración"), y que actualice los metadatos WIGOS de la estación (OMM No. 1192). |
| 2 | **Hora confiable de cada dato** | Los registros del piranómetro venían 5 horas adelantados, y solo se notó porque había radiación de noche (Tarea A); en el nivel o en la lluvia, un error así pasaría inadvertido y movería la alerta de hora. Además, sin la hora de recepción no se puede medir la oportunidad (Pregunta 1.10). | Sincronizar los registradores con NTP o GPS, anotar la deriva del reloj en cada visita y guardar dos marcas de tiempo por dato, la de medición y la de recepción, en UTC. |
| 3 | **Cobertura y equidad de la red** | Los indicadores de calidad solo evalúan las estaciones que existen: una quebrada o un barrio de ladera sin sensor no aparece en ningún tablero, aunque sea donde más riesgo hay. | Cruzar la ubicación de las estaciones con la población expuesta (mapas de amenaza de los planes de ordenamiento y población por barrio) para medir qué parte de ella vive en una cuenca con sensor, y priorizar allí las estaciones nuevas. |
| 4 | **Retroalimentación de los usuarios** | No se encontró un canal para reportar, desde la ficha de una estación, un valor raro o un evento que el sensor no vio; el contacto del repositorio es una "Solicitud de Datos" genérica (Pregunta 1.9). Los reportes ciudadanos son la verdad de campo que necesita el indicador de confiabilidad de las alertas. | Un botón "reportar" en cada ficha y un registro público de incidencias con su respuesta; los reportes confirmados alimentan el control de calidad y las tasas de falsas alarmas y de detección (Pregunta 1.10). |
| 5 | **Las cámaras como segunda fuente** | SIATA tiene cámaras en vivo en el geoportal y sobre quebradas, como La Tigra (Venecia, 2024), y ninguna de las etapas de control de la Pregunta 1.6 las usa. Una cámara puede mostrar si una quebrada crece cuando su sensor está sin comunicación o marca un valor sospechoso. | Un piloto de visión por computador que estime el nivel en quebradas con cámara y sensor, con un antecedente en el valle (Toro Ramos, 2019). Antes, reglas de privacidad: encuadre sobre el cauce, difuminado de personas y retención limitada (Ley 1581 de 2012; Pregunta 1.7). |

**Fuentes:** Toro Ramos, C. A. (2019), *Aplicaciones de la visión artificial como herramienta de gestión de riesgo aplicadas al monitoreo hidrometeorológico en el Valle de Aburrá*, tesis de maestría, Universidad Nacional de Colombia (https://repositorio.unal.edu.co/handle/unal/76945); Minuto30 (11 de julio de 2024), "SIATA instaló sensores y cámaras de monitoreo en la quebrada La Tigra tras avalancha en Venecia" (https://www.minuto30.com/amp/siata-instalo-camaras-de-monitoreo-en-la-quebrada-la-tigra-venecia/1618111/); vocabulario de validez de la EEA (enlace en la Pregunta 1.11).
