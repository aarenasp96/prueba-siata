# Manifiesto de uso de IA

## ¿Qué hice con la IA?

La herramienta de IA que usé fue Claude, de Anthropic, con el modelo Opus 5.5, a través de Claude Code. Personalmente, me parece un modelo muy capaz y poderoso.

La usé en toda la prueba:

- **Planificación.** Inicialmente abordé con ella la planificación: lectura del enunciado, plan para cada entregable y tarea, estructura inicial de las carpetas y el archivo inicial `requirements.txt` (iniciales porque, claro está, durante el desarrollo de cualquier proyecto pueden surgir cambios). Considero que planificar es una buena práctica.
- **Código.** Claude escribió todo el código: los módulos de `src/`, las pruebas, las celdas de los notebooks y el tablero. Leí parte de él, no todo. Estas herramientas son cada vez más poderosas y sus capacidades crecen de manera exponencial, pero no son infalibles: por eso leo todas las salidas y las visualizaciones, que es donde se evidencia de manera más directa un error o una "novedad", y si lo hay, lo abordo por mi parte o de nuevo con la asistencia del modelo. Al final de este documento están los errores que encontramos así.
- **Textos.** Los textos en Markdown de los notebooks, el README con el resumen ejecutivo, el diseño del tablero (`app/README.md`) y propuestas para los mensajes de commit, todos leídos por mí antes de hacer cada commit, previo al push.
- **Parte 1.** Decidí que Claude redactara los borradores de las 12 respuestas, para luego leerlos y ajustarlos donde correspondiera.
- **Capturas de pantalla.** Las del informe de la Parte 1, de la auditoría del portal de SIATA: le pedí al modelo que hiciera un barrido por las diferentes páginas, con base en lo que pide la pregunta de la prueba: qué cambiar, qué sobra, qué falta y el plan de mejora. Yo también lo exploré y evidencié muchos de los hallazgos, aunque no con la extensión, la profundidad y, sobre todo, la velocidad con que lo hizo Claude. Las dos capturas del tablero del resumen ejecutivo también las tomó Claude.
- **Revisión y auditoría del desarrollo mismo de la prueba.** Suena redundante, circular, pero no lo es: es una práctica, en mi opinión, esencial. Con esto, por ejemplo, las interpretaciones de los hallazgos podían cambiar a medida que encontrábamos más evidencia.
- **Estudio.** Cuando desconocía algún término o elemento técnico, me apoyaba en la IA para su explicación, profundización y entendimiento.

## ¿Cómo me apoyé en ella?

La forma fue la siguiente:

1. Claude proponía el plan, con su explicación.
2. Yo lo aprobaba, lo cambiaba parcialmente o lo descartaba.
3. Claude escribía el código y lo probaba por su parte, como un paso de validación previa, con datos sintéticos y, donde correspondía, con los mismos CSV en solo lectura.
4. Yo lo ejecutaba, revisaba las salidas, corría las pruebas y hacía el commit y el push, en orden y documentados.

Hubo iteración y cambios de dirección. Aquí listo varios:

- Propuse revisar los registros por código, para cada una de las estaciones, para inferir qué significa cada uno de los códigos de calidad de SIATA.
- Al ver que la estación meteorológica también mide y reporta lluvia, propuse compararla con las mediciones de la estación pluviométrica. Además, traje del geoportal sus ubicaciones, que mostraron que están en el mismo sitio, así que la comparación era aún más interesante, y lo fue: hay grandes diferencias. Para encontrar las estaciones en el geoportal hice básicamente un barrido manual, de ensayo y error, pasando por las estaciones hasta dar con cada una.
- Ubiqué la estación de nivel 803 en el mapa del geoportal de la misma manera. En su ficha no aparece la ubicación, así que la ubiqué visualmente en Google Maps para poder hablar de la distancia entre estaciones, como pide la parte D2. Luego, los metadatos oficiales de la estación en el repositorio de datos de SIATA confirmaron mi estimado a 5 m. También noté que el piranómetro 6004 no aparece en el geoportal; Claude lo encontró en los metadatos del repositorio de SIATA: está en Barbosa, a unos 21,6 km de las otras tres estaciones.
- Pedí una revisión general del tablero, y una específica de detalles que yo había visto, para mejorarlo.
- Recorrí el geoportal como ciudadano, como cualquier usuario: no hay búsqueda por código o nombre y hay que barrer el mapa con el cursor; las estaciones 35 y 367 se superponen, por lo que una tapa a la otra; la ficha de la 803 no trae coordenadas; la red de piranómetros no tiene capa, es decir, no la vi presente allí; y la 815 aparecía en N4 (que corresponde a "evacuación") con un último dato de hacía más de una hora. De ahí salen varios comentarios y hallazgos de la Pregunta 1.9, como F4 y F6.
- Revisando el geoportal, exploré las cámaras y sus imágenes. De allí surgió mi idea de usar las cámaras como fuente de información y, con esto, plantear un enfoque de visión por computador para pronóstico, clasificación y alerta temprana. Me parece una excelente idea, con mucho potencial; quedó en la Pregunta 1.12.

## ¿Por qué?

**¿Por qué delegué la escritura del código y me apoyé en la IA para el desarrollo de la prueba?** En parte, por el tiempo disponible: es una prueba de una extensión y una complejidad considerables. Pero, honestamente, también porque no usarla sería desaprovecharla: es una herramienta muy poderosa, capaz, eficiente y cómoda de usar. Yo me enfoco en el entendimiento, en la verificación, en el manejo y en la toma de decisiones y de direcciones.

Ahora, no se trata simplemente de decirle a la IA, al modelo que sea: "revisa este documento, ejecútalo de inicio a fin y, cuando esté listo, avísame para enviarlo". Estos modelos también tienen limitaciones, que no debemos desconocer ni ignorar. Debe haber un humano presente, validando y ejerciendo control: lo que se conoce como human in the loop.

**Qué no delegué:** ejecutar el código, hacer los commits y el push, aprobar cada plan, verificar los datos de entrada y escribir este manifiesto. El contenido es mío; le pedí a Claude que le diera formato de Markdown, para su adecuada presentación en el repositorio.

## ¿Qué verifiqué por mi cuenta?

- El SHA-256 de los cuatro CSV, en mi terminal de PowerShell, antes de que existiera siquiera el repositorio; después, también con el código (`src/carga.py`).
- El desfase de 5 horas del piranómetro: lo visualicé directamente en una de las salidas gráficas del notebook del análisis exploratorio (Celda 13).
- Cada notebook, corrido completo de principio a fin, y las pruebas automáticas (`pytest`), antes de cada commit.
- Las cifras del Markdown de B3 a B6: cambié algunas para que coincidieran con las salidas del notebook como tal.
- El docstring de `src/tablero_datos.py`: decía que el notebook 05 regenera todas las tablas del tablero, cuando solo regenera tres, así que esto fue aclarado.

**Errores de la IA que encontramos y corregimos:**

- Una explicación equivocada: atribuyó a Windows frente a Linux una diferencia de decimales en el valor de una de las métricas de evaluación en el gradient boosting. La causa real era que había leído las series de un CSV redondeado a 3 decimales.
- La fecha del cambio de régimen del nivel: era el 4 de marzo, no el 14.
- La regla de los dos pluviómetros comparaba milímetros en vez de vuelcos y marcaba de más.
- El último día del piranómetro salía en estado crítico por un error en la ventana de hora local, ligado a la corrección de las 5 horas que ya se menciona en los hallazgos.
- Interpretaciones que cambiaron con más evidencia, como la del episodio de radiación del 21 de abril, en el que una medición parecía imposible y realmente no lo era: con la hora local corregida, ocurrió cerca del mediodía, y su valor, por encima de la constante solar, es compatible con el realce por nubes.
