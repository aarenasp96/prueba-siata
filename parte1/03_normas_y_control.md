# 2.3 Normas y estándares

## Pregunta 1.5. Una práctica concreta por grupo de estándares

| Estándar | Tema | Aplicación en SIATA |
|---|---|---|
| DAMA-DMBOK 2 | Gobierno y dimensiones de calidad | Nombrar un responsable de datos por red (meteorológica, pluviométrica, nivel, calidad del aire) que mantenga el diccionario de variables y banderas y responda por los indicadores de completitud, validez y conformidad de la Pregunta 1.3, revisados cada mes en un comité de datos. |
| ISO 8000 e ISO/IEC 25012 y 25024 | Modelo y medición de calidad del dato | Tomar las características de ISO/IEC 25012 como lista de qué medir, definir cada indicador con su fórmula y método de medición según ISO/IEC 25024 (como en las fichas de la 1.3) y declarar en el catálogo los requisitos de calidad que cumple cada conjunto de datos (ISO 8000). |
| ISO 19115 y 19157 | Metadatos y calidad geoespacial | Publicar cada estación con una ficha de metadatos ISO 19115 (coordenadas, altitud, responsable, periodo y linaje) y reportar su calidad con los elementos de ISO 19157 (completitud, consistencia lógica, exactitud posicional y calidad temporal), para evitar, por ejemplo, que las coordenadas de un mismo sitio difieran 30 m entre la ficha del geoportal y los datos internos. |
| OMM No. 8 y No. 100 | Calidad de instrumentos y de datos climatológicos | Aplicar a cada sensor la clasificación de emplazamientos y los requisitos de calibración de la guía No. 8, con los límites de rango, salto y persistencia de la OMM en el control automático, y seguir la guía No. 100 (control de calidad climatológico y homogeneización) antes de publicar normales o tendencias. |
| OMM No. 1131 y metadatos WIGOS | Gestión de calidad y metadatos de estaciones | Gestionar los datos en un sistema que cumpla las especificaciones de la No. 1131 (crudos conservados, versiones y banderas trazables) y registrar cada estación con el estándar de metadatos WIGOS (No. 1192): sensor, calibraciones, intervalo de muestreo, zona horaria y procesamiento. |
| Principios FAIR | Acceso y reutilización de datos | Dar a cada conjunto un DOI y metadatos legibles por máquina (el repositorio Dataverse de SIATA ya asigna DOI), con una API documentada, formatos abiertos, licencia explícita y el diccionario de banderas, para que los datos sean encontrables, accesibles, interoperables y reutilizables. |

## Pregunta 1.6. Cadena de control de calidad de datos meteorológicos

Principio: **marcar, nunca borrar**. Cada prueba deja una bandera por dato y el dato crudo no se toca, así un extremo real queda disponible y marcado. Las banderas siguen el esquema QARTOD (IOOS, 2020): **1** pasa, **3** sospechoso, **4** falla, **9** faltante. Cada minuto recibe la bandera más grave de las pruebas que no pasó. Los umbrales de rango, salto y persistencia son los de la guía de la OMM para estaciones automáticas (Zahumenský, 2004).

| Etapa | Prueba | Umbral | Bandera |
|---|---|---|---|
| 1. Formato y completitud | La fecha existe, cae en la rejilla del intervalo de la estación y no se repite; el valor es numérico y no es un centinela. | Valor vacío, −999 o −9999. Fecha con segundos o repetida. | 9 si no hay valor. Una fecha con segundos se lleva a su minuto; si dos registros caen en el mismo minuto con valores distintos, 3 a ambos. |
| 2. Rango | El valor está dentro de los límites físicos de la variable. | Temperatura de −80 a 60 °C; humedad de 0 a 100 %; presión de 500 a 1100 hPa; viento de 0 a 75 m/s; radiación de 0 a 1600 W/m²; lluvia de 0 a 40 mm por minuto. | 4 fuera del rango. |
| 3. Coherencia temporal | **Salto:** el cambio frente al minuto anterior no es imposible. **Persistencia:** el valor varía algo en la última hora (un sensor pegado no varía). | Salto máximo en un minuto: 3 °C, 10 % de humedad, 0,5 hPa y 800 W/m². Variación mínima en 60 minutos: 0,1 °C, 1 % de humedad (solo con humedad menor que 95 %) y 0,1 hPa. | 3 en los dos casos: pueden ser reales (una noche estable, el borde de una nube) y piden revisión. |
| 4. Coherencia interna | Las variables de la misma estación no se contradicen. | La ráfaga no puede ser menor que el viento medio. La radiación debe ser 0 de 19:00 a 4:59, hora local. La radiación por encima de la constante solar (1361 W/m²) es de alto interés. | 4 si la ráfaga es menor que la media o si hay radiación de noche (sensor o reloj mal). 3 sobre la constante solar (puede ser realce por nubes). |
| 5. Coherencia espacial | El dato es coherente con otros sensores del mismo sitio o de estaciones vecinas. | Los dos pluviómetros de una estación no difieren en más de 2 vuelcos en 10 minutos. Un vuelco con humedad menor que 70 % y sin lluvia en la estación vecina (±30 minutos) es lluvia sin respaldo. | 3 en los dos casos. |

Notas sobre la cadena:

- **El orden importa.** Las pruebas baratas y seguras van primero: no tiene sentido buscar un salto en un valor que ya está fuera de rango.
- **En tiempo real y en diferido.** Las etapas 1 a 4 corren minuto a minuto, para que las alertas usen datos ya revisados. Las pruebas que necesitan más contexto, como la coherencia con estaciones vecinas o un límite climatológico del sitio (por ejemplo, los percentiles 0,1 y 99,9 de cada mes en el histórico, con bandera 3), corren después y pueden cambiar una bandera de 1 a 3.
- **Cada bandera guarda la versión de las reglas que la asignó**, para poder reprocesar el histórico cuando cambie un umbral (Pregunta 1.7).

Las etapas 2 a 5 son las reglas que se implementaron en la Tarea C (`src/calidad.py`, con pruebas en `tests/test_calidad.py`); de la etapa 1, la Parte 2 marca los faltantes con 9 y mide las fechas irregulares con el indicador de conformidad temporal (Pregunta 1.3). Con los datos de la Parte 2, la regla de la radiación de noche marca 33.338 minutos con la hora del archivo y ninguno con la hora corregida: así se confirma que el reloj del piranómetro va 5 horas adelantado. Y casi todo lo que marcan las etapas 3 y 4 en la meteorológica resulta ser un evento real (noches estables, la marea diaria de la presión, realce por nubes), por eso esas pruebas dan bandera 3 y no 4.
