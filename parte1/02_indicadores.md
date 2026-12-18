# 2.2 Indicadores de calidad de los datos entregados

## Pregunta 1.3. Tres indicadores de calidad

Los tres se calculan para cada estación, variable y día, y cada uno responde una pregunta distinta:

| Indicador | Dimensión de calidad | Pregunta |
|---|---|---|
| Completitud | Completitud (ISO/IEC 25012 y DAMA-DMBOK) | ¿Llegaron los datos? |
| Validez | Validez (DAMA-DMBOK): cumplimiento de las reglas de control de calidad | ¿Son buenos los datos que llegaron? |
| Conformidad temporal | Consistencia temporal (calidad temporal en ISO 19157) | ¿Llegaron con la fecha bien puesta? |

No son redundantes: un dato puede llegar (completitud) y estar mal (validez), o estar bien y tener una fecha irregular (conformidad). Y cumplen los criterios de la pregunta:

- **Medibles:** son conteos de registros, sin juicio manual.
- **Automatizables:** se calculan con código (`src/indicadores.py`, con pruebas en `tests/test_indicadores.py`) y alimentan el semáforo del tablero de la Tarea F.
- **Accionables:** cada uno tiene un responsable y una acción según su color.
- **Comparables:** son porcentajes, cada estación se mide contra su propio intervalo de muestreo y los umbrales son los mismos para todas las variables.

De cada día se guardan el numerador y el denominador, no solo el porcentaje: el indicador de un mes, de un año o de toda la red suma los conteos de sus días y luego divide, para que un día con pocos datos no pese lo mismo que uno completo.

### Indicador 1: completitud

| Campo | Descripción |
|---|---|
| Nombre y dimensión de calidad | Completitud de datos. Dimensión: completitud. |
| Objetivo y pregunta que responde | Detectar estaciones o sensores que dejaron de transmitir. ¿Qué parte de los registros que la estación debía enviar llegó con un valor? |
| Fórmula | Completitud = R / E × 100. **E** (esperados): posiciones de la rejilla del intervalo de muestreo de la estación en el día: 1440 con 1 minuto, 288 con 5 y 144 con 10. **R** (recibidos): posiciones con al menos un registro con valor, que no sea nulo ni centinela (−999). Un registro con segundos cuenta en su posición y una posición repetida cuenta una sola vez. |
| Unidad de medida y periodicidad | Porcentaje (0 a 100 %). Se calcula cada día, sobre el día anterior. |
| Fuente de datos y nivel de agregación | La tabla de registros (codigo, fecha_hora, valor, calidad) y el intervalo nominal de cada estación, de su ficha técnica. Por estación, variable y día. |
| Umbrales de semáforo y justificación | Aceptable: 95 % o más. Alerta: de 80 % a 95 %. Crítico: menos de 80 %. El 95 % es el mínimo con el que la Tarea B suma la lluvia de un día (1368 de 1440 minutos): por debajo, la suma ya no es confiable, porque cada minuto que falta la baja. Bajo 80 % faltan más de 4,8 horas, y puede faltar una parte entera del ciclo diario, como las horas de tormenta de la tarde. |
| Responsable y acción correctiva | Equipo de telemetría y comunicaciones. En alerta: revisar la transmisión y la energía de la estación. En crítico: visita a campo (datalogger, batería, panel solar y módem) y recuperar los datos que haya guardado el datalogger. |
| Limitaciones y posibles sesgos | Cuenta un valor aunque esté mal: eso lo mide la validez. Depende de conocer el intervalo nominal de cada estación. Una estación que repite o rellena valores cuando falla parece completa. |

En los datos de la Parte 2, 1.808 de 1.812 días-variable están en verde. Solo el piranómetro sale del verde: alerta el 5 y el 23 de diciembre, y crítico el 8 y el 9 de abril (23,7 % y 54,7 %), durante el corte de 29 horas.

### Indicador 2: validez

| Campo | Descripción |
|---|---|
| Nombre y dimensión de calidad | Validez de datos. Dimensión: validez, la forma medible de acercarse a la exactitud cuando no hay una referencia externa. |
| Objetivo y pregunta que responde | Detectar sensores que miden mal aunque transmitan. ¿Qué parte de los datos que llegaron pasa todas las reglas automáticas de control de calidad? |
| Fórmula | Validez = V / C × 100. **C**: minutos con valor (banderas 1, 3 y 4). **V**: minutos con bandera 1, los que pasan todas las reglas. Las banderas siguen el esquema QARTOD (1 pasa, 3 sospechoso, 4 falla, 9 faltante). Un minuto sospechoso no cuenta como válido, porque el indicador mide qué parte de los datos se puede usar sin revisarla. |
| Unidad de medida y periodicidad | Porcentaje. Diaria. |
| Fuente de datos y nivel de agregación | Las banderas por minuto del control de calidad (Pregunta 1.6 y Tarea C). Por estación, variable y día. |
| Umbrales de semáforo y justificación | Aceptable: 98 % o más. Alerta: de 90 % a 98 %. Crítico: menos de 90 %. En las variables meteorológicas, la validez diaria tiene una mediana de 99,9 % o más y su percentil 5 está por encima de 99 %: el 2 % deja margen para unos 29 minutos al día marcados por eventos reales, como noches estables o bordes de nubes. Bajo 90 %, más de 2,4 horas del día no se pueden usar sin revisarlas. |
| Responsable y acción correctiva | Equipo de instrumentación y mantenimiento. En alerta: revisar las anomalías del día y confirmar si son eventos reales. En crítico: inspeccionar el sensor (limpieza, calibración y cero de referencia) y, si el evento era real, revisar los umbrales de las reglas. |
| Limitaciones y posibles sesgos | Depende de las reglas: un sensor que deriva despacio dentro del rango plausible pasa (Pregunta 1.1 c). La bandera 3 incluye eventos físicos reales, así que castiga un poco a datos buenos. Para el nivel de una quebrada no hay umbrales de la OMM: salen de los mismos datos. |

En los datos de la Parte 2, el nivel de la 803 es el problema de la red: 59 días críticos y 51 en alerta de 151, y 89,7 % en todo el periodo. Las demás variables tienen 99,8 % o más.

### Indicador 3: conformidad temporal

| Campo | Descripción |
|---|---|
| Nombre y dimensión de calidad | Conformidad temporal. Dimensión: consistencia temporal (calidad temporal en ISO 19157). |
| Objetivo y pregunta que responde | Detectar dataloggers con el reloj o la configuración de muestreo mal puestos. ¿Qué parte de los registros llegó con una fecha regular? |
| Fórmula | Conformidad = F / N × 100. **N**: registros recibidos. **F**: registros con fecha regular. Un registro no es regular si su fecha no cae en la rejilla del intervalo (tiene segundos, como 03:02:23), si repite una posición que ya tenía un registro o si es anterior a un registro previo (llegó desordenado). |
| Unidad de medida y periodicidad | Porcentaje. Diaria. |
| Fuente de datos y nivel de agregación | La columna fecha_hora, en el orden en que llegaron los registros. Por estación y día: la fecha es del registro, así que vale para todas sus variables. |
| Umbrales de semáforo y justificación | Aceptable: 99,9 % o más. Alerta: de 99 % a 99,9 %. Crítico: menos de 99 %. Con muestreo de 1 minuto, 99,9 % admite a lo sumo un registro irregular al día. Más de unos 14 ya no son casos aislados: el reloj o la configuración del datalogger falla de forma sistemática. |
| Responsable y acción correctiva | Equipo de sistemas a cargo de los dataloggers. En alerta: revisar la sincronización del reloj (NTP o GPS). En crítico: revisar la configuración de muestreo y corregir el reloj. Las fechas con segundos se pueden llevar a la rejilla, pero las repetidas obligan a decidir qué registro vale. |
| Limitaciones y posibles sesgos | No detecta un reloj corrido horas enteras: los registros del piranómetro, 5 horas adelantados, caen en minutos exactos (eso lo detecta la validez, con la regla de radiación de noche). No mide la latencia, porque los archivos no traen la hora de llegada de cada dato. En un día con pocos registros, uno irregular pesa más. |

En los datos de la Parte 2, la meteorológica, la pluviométrica y el nivel no tienen registros irregulares. El piranómetro tiene 15 registros con segundos, 12 de ellos en domingo, entre las 22:01 y las 22:03: parece un ajuste semanal de su reloj. Solo un día queda en alerta: el 9 de abril, cuando volvió del corte.

## Pregunta 1.4. Consulta para la completitud

En SQL (DuckDB), sobre la tabla del enunciado `registros(codigo, fecha_hora, valor, calidad)` y una tabla `estaciones(codigo, intervalo_min)` con el intervalo nominal de muestreo de cada estación, en minutos:

```sql
-- Completitud diaria de cada estación: registros con valor / registros esperados.
WITH posiciones AS (
    -- cada registro con valor, llevado a su posición en la rejilla de su estación
    SELECT DISTINCT  -- una posición repetida cuenta una sola vez
        r.codigo,
        time_bucket(to_minutes(e.intervalo_min), r.fecha_hora) AS posicion
    FROM registros AS r
    JOIN estaciones AS e USING (codigo)
    WHERE r.valor IS NOT NULL
      AND r.valor NOT IN (-999, -9999)  -- valores centinela: no son dato
),
recibidos AS (
    SELECT codigo, CAST(posicion AS DATE) AS dia, COUNT(*) AS recibidos
    FROM posiciones
    GROUP BY codigo, dia
),
esperados AS (
    -- todos los días del periodo, también los que no tienen ningún registro
    SELECT e.codigo, CAST(d.dia AS DATE) AS dia, 1440 // e.intervalo_min AS esperados
    FROM estaciones AS e
    CROSS JOIN generate_series(TIMESTAMP '2025-12-01', TIMESTAMP '2026-04-30', INTERVAL 1 DAY) AS d(dia)
)
SELECT
    x.codigo,
    x.dia,
    x.esperados,
    COALESCE(r.recibidos, 0) AS recibidos,
    ROUND(100.0 * COALESCE(r.recibidos, 0) / x.esperados, 2) AS completitud_pct
FROM esperados AS x
LEFT JOIN recibidos AS r USING (codigo, dia)
ORDER BY x.codigo, x.dia;
```

La columna `calidad` no entra: si el dato llegó pero es malo, eso lo cuenta la validez. Si la tabla trae varias variables por estación, basta con agregar la variable a los cruces y a los `GROUP BY`.

**Estaciones con intervalos de muestreo distintos:**

- Cada estación se mide contra su propio intervalo. Una de 5 minutos espera 288 registros al día, no 1440: completa, da 100 %, igual que una de 1 minuto completa. Medida contra la rejilla de 1 minuto daría 20 % sin que le falte un solo dato.
- `time_bucket` lleva cada registro a su posición en la rejilla de su estación, así que un registro con segundos cuenta en su posición. `DISTINCT` hace que una posición repetida cuente una sola vez: una estación que envía de más no pasa del 100 %.
- El intervalo nominal sale de la ficha técnica de la estación (sus metadatos WIGOS). Si no se conoce, se estima con el intervalo más frecuente entre registros consecutivos, que no se deja engañar por los huecos.
- Si una estación cambia de intervalo, `estaciones` pasa a ser una tabla de vigencias (`codigo, desde, hasta, intervalo_min`) y el cruce se hace también por fecha.
- Para un periodo largo o para toda la red se suman los recibidos y los esperados antes de dividir; no se promedian porcentajes.

La misma lógica está en Python en `src/indicadores.py` (función `completitud`), con pruebas en `tests/test_indicadores.py`. El notebook `05_tablero.ipynb` (Celda 7) la prueba con los datos reales: la lluvia de la pluviométrica, tomada cada 5 minutos como si fuera una estación de 5 minutos, da 99,998 % contra su propio intervalo y 20 % contra la rejilla de 1 minuto.
