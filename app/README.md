# Tablero de calidad de datos (Tarea F)

Borrador funcional en Streamlit para explorar los resultados de las Tareas A a D sin programar. Se abre desde la raíz del repositorio con:

```bash
streamlit run app/tablero.py
```

Lee solo las tablas de `outputs/tablas/`, que están en el repositorio: funciona sin los CSV crudos.

## Para quién es

- **Principal:** quien coordina la red de estaciones y el equipo de mantenimiento. No programa y necesita saber, sin abrir los datos, qué estación revisar, por qué y desde cuándo.
- **Secundario:** quien va a usar una serie (para un modelo o un informe) y quiere ver antes sus huecos, banderas y anomalías.

## Preguntas que responde

| Pestaña | Preguntas |
|---|---|
| Salud de la red | ¿Qué hay que atender primero? ¿Qué series están en crítico o en alerta, y por cuál indicador? ¿Desde cuándo? |
| Series de tiempo | ¿Cómo se ve la variable en el periodo? ¿Dónde hay huecos, anomalías y banderas? ¿Cuánto cambia si uso solo los datos válidos? ¿Qué se espera para el día siguiente, con qué error y con qué incertidumbre? |
| Anomalías | ¿Qué estación y qué tipo de falla pesan más? ¿Qué eventos hubo, con qué regla o modelo y con qué severidad? |
| Relaciones | ¿Qué variables se mueven juntas? ¿Con cuánto retraso? ¿Es una relación real o el ciclo diario compartido? |
| Ayuda | ¿Qué significa cada variable, unidad, bandera y umbral? ¿De dónde salen los datos y hasta qué fecha? ¿Qué no muestra el tablero? |

## Jerarquía de la información

1. **¿Hay algo grave?** Arriba, tres cifras: series en estado crítico, en alerta y aceptables, según su peor indicador. Debajo, qué atender primero, en palabras: qué serie, qué falla y cuánto (por ejemplo, el 10 % de los minutos con dato del nivel no pasa las reglas de calidad), y los hallazgos que el semáforo no muestra, como el reloj del piranómetro.
2. **¿Dónde y de qué tipo?** El semáforo: cada estación y variable con sus tres indicadores, con símbolo, color y valor, y la más grave arriba.
3. **¿Desde cuándo?** El calendario: un cuadro por día y por serie, con los mismos colores. Arranca con el peor de los tres indicadores de cada día, para que ningún problema quede escondido detrás de otro indicador.
4. **¿Qué pasó exactamente?** El detalle va en las pestañas de series, anomalías y relaciones.
5. **¿Cómo lo leo?** La ayuda, siempre a un clic.

El filtro de fechas está en la barra lateral y aplica a todas las pestañas menos Relaciones, cuyas correlaciones son de todo el periodo.

## Wireframe

```
+---------------------------------------------------------------------------+
| Calidad de datos de la red de estaciones                                  |
| cuatro estaciones de SIATA, un registro por minuto; periodo elegido       |
+----------------+----------------------------------------------------------+
| Periodo        | Salud de la red | Series de tiempo | Anomalías | ...     |
|                +----------------------------------------------------------+
| Fechas         |  En estado crítico     En alerta       Aceptables        |
| [01/12/2025 -  |         1                  0               11            |
|  30/04/2026]   |  +- Qué atender primero ------+ +- Lo que el semáforo -+ |
|                |  | X nivel: el 10 % de los    | |  no muestra: reloj   | |
|                |  |   minutos no pasa reglas   | |  y lluvia de la 367  | |
|                |  +----------------------------+ +----------------------+ |
|                |  SEMÁFORO DEL PERIODO (lo más grave arriba)              |
|                |  estación  variable  completitud  validez    conformidad |
|                |  nivel     nivel     ok 99,9 %    X 89,7 %   ok 100 %    |
|                |  ...       ...       ...          ...        ...         |
|                |  leyenda: ok aceptable, ! alerta, X crítico, - sin dato  |
|                |  umbrales de cada indicador                              |
|                |                                                          |
|                |  CALENDARIO  (o) peor de los tres  ( ) completitud ...   |
|                |  una fila por serie, una columna por día                 |
|                |  > ver la tabla por día                                  |
+----------------+----------------------------------------------------------+

Series de tiempo
+---------------------------------------------------------------------------+
| Estación [Meteorológica 367 v]   Variable [Temperatura v]                 |
| [ ] solo los minutos que pasan todas las reglas  [x] pronóstico a 24 h    |
|                                                                           |
|  3 semanas o menos: serie por hora, huecos en franjas grises, marcas en   |
|  las horas con minutos sospechosos o con falla y pronóstico con su banda  |
|  del 80 %. Más de 3 semanas: media y rango de cada día                    |
|  error típico del pronóstico | veces que el intervalo contuvo el dato     |
|  nota: cómo leer la serie y cómo se hizo el pronóstico                    |
|                                                                           |
|  minutos con problemas por día (barras apiladas por bandera)              |
|  > ver los datos                                                          |
+---------------------------------------------------------------------------+

Anomalías: filtros (estación, tipo, regla o modelo, severidad) -> cifras -> minutos
           por estación y tipo (barras apiladas) -> tabla, de lo más grave a lo más
           leve -> descargar
Relaciones: versión de la correlación -> matriz -> correlación cruzada con rezagos
Ayuda: fuente y fecha de corte -> variables y unidades -> banderas -> umbrales -> limitaciones
```

## Decisiones de diseño

| Criterio | Cómo lo resuelve el tablero |
|---|---|
| Relación datos-tinta | Fondo blanco, rejilla tenue, sin barra de herramientas ni adornos. El color se usa para el estado, para separar lo observado del pronóstico y para el tipo de anomalía. El calendario no lleva líneas entre días: con 151 días se vería como un código de barras. |
| Ejes honestos | Las barras empiezan en 0 y cada gráfico tiene un solo eje y. Los huecos no se rellenan ni se unen con una línea: se ven como franjas grises. |
| Daltonismo | Paleta Okabe-Ito. El estado nunca va solo en color: ✓ aceptable, ▲ alerta, ✖ crítico, siempre con su texto. No depende de distinguir rojo y verde. |
| Dirección del viento | Es circular: la media por hora se calcula con seno y coseno, y se grafica en puntos de 0 a 360° (de 359° a 1° no hay un salto que una línea pueda mostrar), con una rosa de vientos de 16 sectores. |
| Lluvia | Es intermitente: barras desde 0, no una línea. Si el rango pasa de 14 días se suma por día, y solo cuentan los días con sus 24 horas. |
| Periodos largos | Más de 3 semanas por hora son miles de puntos que suben y bajan cada día y no se leen: la serie pasa a la media de cada día con una franja del mínimo al máximo, y el pronóstico, a su media diaria. Con 3 semanas o menos se ve cada hora. |
| Orden | Lo más grave va primero: la serie crítica encabeza el semáforo y el calendario, y la tabla de anomalías arranca por las de severidad alta y más minutos. |
| Velocidad de carga | El tablero no lee los crudos (más de 200.000 filas por archivo): lee tablas por hora ya resumidas (43.488 filas) y las guarda en caché. |
| Incertidumbre | El pronóstico va con su intervalo del 80 %, su error típico y la cobertura que tuvo en marzo y abril; la lluvia, con la probabilidad de que llueva. Las banderas se ven sobre la serie. |
| Tablas | Cada gráfico tiene su tabla en un desplegable, para quien prefiera leer los números. |

## Lo que haría con más tiempo

- Actualizarlo solo: correr cada día el cálculo de las tablas con los datos nuevos y publicar el tablero en la nube.
- Avisar por correo o por chat cuando una serie pase a estado crítico, en vez de esperar a que alguien abra el tablero.
- Un mapa de las estaciones, con las ubicaciones del Repositorio de Datos SIATA: la 35 y la 367 en el mismo sitio, la 803 a 242 m y el piranómetro 6004 a 21,6 km, en Barbosa.
- En el nivel, arrancar con los valores válidos: hoy, en la serie cruda, un aviso explica que los picos son valores falsos y cómo quitarlos.
- Reentrenar los modelos con los datos nuevos y mostrar el error de los últimos días.
- Probarlo con el equipo de mantenimiento y ajustar las preguntas, los textos y los umbrales con lo que digan.
- Una bitácora: quién revisó cada alerta y qué hizo.
- Medir la latencia, si los archivos trajeran la hora en que llegó cada dato.

## En la nube (opcional)

Streamlit Community Cloud abre el tablero desde el repositorio público de GitHub, sin servidor propio: se elige el repositorio, la rama `main` y el archivo `app/tablero.py`, con Python 3.11, e instala `requirements.txt`. Como las tablas están en el repositorio, no necesita los datos crudos.
