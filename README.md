# Calidad de datos de cuatro estaciones de SIATA

Solución de la prueba técnica para Profesional en Ciencia de Datos (calidad de datos). Se analizan cinco meses de datos minuto a minuto, del 1 de diciembre de 2025 al 30 de abril de 2026, de cuatro estaciones: la meteorológica 367, la de nivel 803, el piranómetro 6004 y la pluviométrica 35.

| Parte | Dónde está |
|---|---|
| Parte 1: conceptual, estándares y arquitectura | [`parte1/`](parte1/) |
| Parte 2: análisis (Tareas A a D) | [`notebooks/`](notebooks/) y [`src/`](src/) |
| Tablero (Tarea F) | [`app/`](app/), con su diseño en [`app/README.md`](app/README.md) |
| Uso de IA | [`MANIFIESTO_IA.md`](MANIFIESTO_IA.md) |

## Resumen ejecutivo

**En corto:** tres de las cuatro estaciones tienen un problema que cambia los resultados si no se corrige: el sensor de nivel, el reloj del piranómetro y el pluviómetro de la meteorológica. Ninguno se ve mirando una sola columna; aparecieron al cruzar variables, horas y estaciones. Con los datos ya revisados, la temperatura y el nivel se pronostican a 24 horas mejor que repitiendo el día anterior, y la lluvia de la 35 avisa unos minutos antes de que suba el nivel de la 803.

### Hallazgos y recomendaciones, por prioridad

| # | Qué encontramos | Por qué importa | Qué recomiendo |
|---|---|---|---|
| 1 | **El 10 % de los datos del sensor de nivel (803) no pasa las reglas de calidad:** valores negativos, días enteros en unos 165 cm en una quebrada de unos 3 cm y saltos de cientos de centímetros en un minuto. 59 de los 151 días quedan en estado crítico. | Es la variable de las alertas por creciente: un falso 165 cm es una falsa alarma, y un nivel negativo puede esconder una creciente real. | Visita técnica para revisar el sensor y su cero de referencia; mientras tanto, usar solo los datos que pasan las reglas (el tablero los separa). |
| 2 | **El reloj del piranómetro (6004) está 5 horas adelantado**, probablemente en hora UTC: en el archivo, el sol sale hacia las 11 de la mañana. | Los ciclos del día, las reglas que dependen del sol y las relaciones con otras estaciones salen mal. | Ajustar el reloj y declarar la zona horaria en los datos. En este análisis ya se corrige. |
| 3 | **La meteorológica (367) registra un tercio de la lluvia** de la pluviométrica (35), en el mismo sitio: 268,6 frente a 848,1 mm, y la diferencia crece en los aguaceros. | Toda cifra de lluvia de la 367 queda subestimada, y un factor fijo no la corrige. | Usar la 35 para las cantidades y revisar o calibrar el pluviómetro de la 367. |
| 4 | **La lluvia de la 35 anticipa la subida del nivel de la 803**, que está a 242 m. Tras un aguacero, el nivel sube 5,4 cm en mediana (1,7 cm sin lluvia) y su pico llega unos 12 minutos después. | Son minutos de ventaja para una alerta temprana. | Usar la lluvia de la 35 como señal de aviso y confirmarlo con más estaciones de la cuenca. |
| 5 | **Cortes de comunicación:** el piranómetro perdió 29 horas seguidas el 8 y el 9 de abril. | Sin datos no hay alerta ni pronóstico, y nadie se entera hasta revisar los archivos. | Avisar automáticamente cuando una estación pase a estado crítico; el tablero ya calcula el semáforo de cada día. |

### Salud de la red

El tablero (Tarea F, se abre con un solo comando) resume cada estación y variable con tres indicadores: completitud (¿llegaron los datos?), validez (¿pasan las reglas de calidad?) y conformidad temporal (¿llegaron con la hora bien puesta?). En todo el periodo, 11 de las 12 series están en verde en los tres; la excepción es la validez del nivel (89,7 %). El calendario muestra qué días falló cada una.

### ¿Se puede pronosticar?

Cada día de marzo y abril se pronosticaron las 24 horas siguientes solo con lo que se sabía hasta la medianoche anterior, como si el modelo estuviera en operación:

| Variable | Error típico a 24 horas | Frente a repetir el día anterior |
|---|---|---|
| Temperatura | 1,0 °C | 17 % menos error |
| Nivel | 0,9 cm | 13 % menos error |
| Radiación | 78 W/m² | 10 % menos: las nubes no se ven venir con un día de anticipación |
| Lluvia del día | probabilidad de que llueva | apenas mejor que el promedio de los días anteriores |

Cada pronóstico trae un rango que debería contener el valor real 8 de cada 10 veces; en la práctica lo contuvo entre 7 y 9 de cada 10.

### El tablero

<p>
  <img src="informe/img/tablero_salud.png" alt="Salud de la red en el tablero" width="49%">
  <img src="informe/img/tablero_pronostico.png" alt="Pronóstico de la temperatura con su rango del 80 % en el tablero" width="49%">
</p>

*A la izquierda, la salud de la red: el semáforo y el calendario de cada serie. A la derecha, el pronóstico de la temperatura a 24 horas, con su rango del 80 %.*

### Siguientes pasos

- Llevar el proceso a producción (propuesta más abajo), con avisos cuando una estación pase a estado crítico.
- Pedir a SIATA el significado de sus códigos de calidad y la ficha técnica de cada sensor.
- Con más meses de datos, cubrir las dos temporadas de lluvia del año y volver a entrenar los modelos.

## Cómo ejecutarlo

Requisitos: Python 3.11 y Git.

```bash
git clone https://github.com/aarenasp96/prueba-siata.git
cd prueba-siata
python -m venv .venv
.venv\Scripts\activate          # Windows; en Linux o macOS: source .venv/bin/activate
pip install -r requirements.txt
```

**Datos.** Los CSV originales no están en el repositorio: son de uso exclusivo para la evaluación y `.gitignore` los excluye. Van en `data/raw/` con estos nombres:

- `Estacion_meteorologica_367_2025-12-01_2026-04-30.csv`
- `Estacion_nivel_803_2025-12-01_2026-04-30.csv`
- `Estacion_piranometro_6004_2025-12-01_2026-04-30.csv`
- `Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv`

`src/carga.py` verifica el SHA-256 de cada archivo contra el del enunciado antes de leerlo.

**Pruebas automáticas:**

```bash
pytest
```

**Notebooks**, en orden del 01 al 05, cada uno con Restart y Run All (por ejemplo, en VS Code con el entorno `.venv`). Del 02 en adelante, cada uno guarda sus tablas en `outputs/tablas/`, de donde las leen los notebooks siguientes y el tablero.

| Notebook | Tarea | Guarda en `outputs/tablas/` |
|---|---|---|
| `01_eda.ipynb` | A: análisis exploratorio | |
| `02_modelado.ipynb` | B: preprocesamiento y pronóstico | `series_horarias.csv`, `lluvia_diaria.csv` |
| `03_calidad.ipynb` | C: anomalías y banderas de calidad | `anomalias.csv`, `banderas_diarias.csv` |
| `04_relaciones.ipynb` | D: correlaciones e hipótesis | `correlaciones.csv`, `correlacion_cruzada.csv` |
| `05_tablero.ipynb` | F: indicadores y tablas del tablero | `indicadores_diarios.csv`, `series_por_hora.csv`, `pronosticos.csv` |

**Tablero:**

```bash
streamlit run app/tablero.py
```

Lee solo `outputs/tablas/`, que sí está en el repositorio: se abre sin los datos crudos.

## Estructura del repositorio

```
src/               funciones: carga, perfilamiento, preprocesamiento, modelado,
                   calidad, relaciones, indicadores y datos del tablero
tests/             pruebas automáticas, entre ellas las de las reglas de calidad
notebooks/         el análisis de las Tareas A a D y F, con sus hallazgos
outputs/tablas/    tablas derivadas, que sí se publican
app/               el tablero en Streamlit y su diseño
informe/img/       capturas del tablero para este resumen
parte1/            respuestas de la Parte 1
data/raw/          CSV originales (no se publican)
requirements.txt   versiones fijas de las librerías
```

- Los datos crudos no se modifican: `src/carga.py` solo los lee y verifica su hash.
- Toda transformación está en funciones de `src/`, con pruebas en `tests/`, y cada cifra de los notebooks sale de código que se puede volver a correr.

## Supuestos principales

- Las estaciones están en hora local (UTC−5), salvo el piranómetro, que viene 5 horas adelantado: se le restan 5 horas (notebook 01, hallazgo 1).
- Las ubicaciones son las de las fichas de cada estación en el Repositorio de Datos SIATA: la 35 y la 367 están en el mismo sitio, la 803 a 242 m y el piranómetro 6004 a 21,6 km, en Barbosa (notebook 04, Celda 6b).
- −999 y los demás valores centinela son datos faltantes.
- Los códigos de la columna `calidad` de SIATA no están documentados: se usan como una pista, no como la verdad (notebook 03).
- Para resumir una hora se exigen al menos 30 minutos con dato; para sumar la lluvia de un día, 1368 minutos, el 95 % (notebook 02).
- El nivel se modela solo con los datos de calidad 1 (notebook 02).
- Los pronósticos se evalúan con origen móvil: cada día de marzo y abril se pronostica solo con lo que se sabía hasta la medianoche anterior, para que el modelo no vea el futuro (notebook 02).

## Propuesta para llevarlo a producción en la nube

El código ya está en funciones con pruebas; en producción cambian de dónde llegan los datos, cada cuánto se corre y dónde quedan las salidas.

1. **Ingesta.** Los datos por minuto llegan a los servidores de SIATA y se copian sin cambios a un almacenamiento de objetos en la nube (Amazon S3), por estación y fecha. El crudo no se modifica nunca: es la fuente para reprocesar.
2. **Proceso.** Lo que hoy se hace a mano al correr los notebooks 02 a 05 pasa a un script que llama a las mismas funciones de `src/`. Una imagen de Docker con ese script, `src/` y `requirements.txt` corre como tarea programada (AWS Fargate): cada 10 minutos, las reglas de calidad sobre los datos nuevos; cada día, los indicadores, las series por hora y los pronósticos. Las salidas se guardan en Parquet, por fecha.
3. **Tablero y avisos.** El tablero corre como un servicio web con acceso restringido y lee las tablas del día. Cuando una estación pasa a estado crítico, se avisa por correo o chat al equipo de mantenimiento.
4. **Cambios al código.** Cada cambio llega por una solicitud de cambio en GitHub; GitHub Actions corre las pruebas antes de aceptarlo y, al aceptarlo, construye y publica la imagen.
5. **Monitoreo y costos.** Registros y avisos si una tarea falla o se demora. Con unos pocos MB al día por estación, las tareas que solo cobran mientras corren cuestan poco.

Lo que necesita respuesta en minutos, como las alertas, puede correr en los servidores de SIATA, cerca de los datos, y lo demás en la nube: un esquema híbrido. La arquitectura completa está en la respuesta 1.7 de la Parte 1 ([`parte1/04_nube_y_repositorios.md`](parte1/04_nube_y_repositorios.md)).
