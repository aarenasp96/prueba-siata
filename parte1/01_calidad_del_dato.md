# 2.1 Calidad de los datos: marco conceptual

## Pregunta 1.1. ¿Qué significa que un dato hidrometeorológico tenga calidad?

### (a) Calidad como aptitud para el uso

Un dato tiene calidad cuando sirve para el uso que se le va a dar. La norma ISO/IEC 25012 lo define como el grado en que las características del dato satisfacen las necesidades declaradas e implícitas cuando se usa en condiciones especificadas, e ISO 8000 como el grado en que sus características cumplen los requisitos. En las dos, la calidad no es una propiedad absoluta del dato: depende de para qué se usa.

Un ejemplo de la Parte 2: el pluviómetro de la estación meteorológica 367 registra un tercio de la lluvia de la pluviométrica 35, que está en el mismo sitio. Sus datos sirven para saber si llovió, pero no para saber cuánto: tienen calidad para un uso y no para el otro. Lo mismo pasa con la oportunidad: un dato de nivel que llega dos horas tarde sirve para la climatología, pero no para una alerta por creciente.

Tres dimensiones de ISO/IEC 25012, llevadas a una red hidrometeorológica:

| Dimensión | Qué significa para un dato de la red | Ejemplo en los datos de la Parte 2 |
|---|---|---|
| Exactitud | El valor está cerca del valor real de la variable. | El sensor de nivel 803 reporta días enteros en unos 165 cm en una quebrada que suele tener unos 3 cm. |
| Completitud | Están todos los datos que la estación debía enviar. | El piranómetro 6004 perdió 29 horas seguidas el 8 y el 9 de abril. |
| Consistencia | El dato no contradice a otros con los que debería coincidir: otra variable, otro sensor u otra estación. | Los dos pluviómetros de la 35 casi siempre coinciden; el de la 367, en el mismo sitio, registra un tercio de su lluvia. |
| Actualidad (oportunidad) | El dato está disponible a tiempo para su uso. | Los archivos no traen la hora de llegada de cada dato, así que la oportunidad no se puede medir con ellos. |

DAMA-DMBOK 2 usa dimensiones parecidas (completitud, validez, exactitud, consistencia, oportunidad y unicidad); los tres indicadores de la Pregunta 1.3 salen de ellas.

### (b) Calidad del dato, del instrumento y del proceso

- **Calidad del dato:** las propiedades del valor registrado y de su contexto: que esté, que pase las reglas de control, que sea coherente con otros datos y que tenga los metadatos para interpretarlo (unidades, hora, ubicación).
- **Calidad del instrumento:** la del sensor que mide. Incluye la **exactitud** (qué tan cerca mide del valor de referencia, con su incertidumbre), la **calibración** (comparación periódica contra un patrón, con un certificado y una fecha) y la **trazabilidad metrológica** (una cadena de calibraciones documentada hasta los patrones nacionales o del Sistema Internacional; en Colombia, el Instituto Nacional de Metrología). También cuentan la instalación y la exposición del sensor, que la guía OMM No. 8 clasifica.
- **Calidad del proceso:** cómo se adquiere, transmite, almacena, valida, corrige y publica el dato: procedimientos documentados, mantenimiento, sincronización de relojes, control de cambios en las reglas y registro de cada corrección.

Las tres se necesitan entre sí. Un buen sensor con un mal proceso produce malos datos: el reloj del piranómetro va 5 horas adelantado, un problema de configuración y no del sensor. Y un buen proceso no arregla un sensor descalibrado, pero sí lo detecta y lo marca.

### (c) Un dato físicamente plausible no es necesariamente correcto

Las reglas de control de calidad verifican que un dato sea posible (que esté dentro de límites físicos, que no salte de forma imposible, que no se quede pegado), no que sea verdadero. Un dato puede pasarlas y estar mal:

- **Fuera de contexto:** 165 cm es un nivel posible para un río, pero no para la quebrada de la 803, que suele tener unos 3 cm. Pasa una regla de rango genérica y está mal.
- **A la hora equivocada:** los valores del piranómetro son magnitudes normales de radiación, pero con el reloj adelantado aparecen de noche. Cada valor es posible; la combinación con la hora no.
- **Sesgo sistemático:** cada minuto de lluvia de la 367 es un valor posible; el error solo aparece al sumar y comparar con la 35, en el mismo sitio, que registra unas 3 veces más.
- **Deriva lenta:** un sensor que se descalibra poco a poco produce valores plausibles durante meses.

Por eso la plausibilidad es necesaria pero no suficiente: para saber si un dato es correcto hace falta compararlo con una referencia independiente (otro sensor, otra estación, una calibración o una visita a campo).

## Pregunta 1.2. Niveles del dato

| Aspecto | Dato crudo | Dato validado con metadatos | Dato para consumo del usuario |
|---|---|---|---|
| Definición | Lo que registra y transmite el datalogger, sin cambios: código de la estación, fecha, hora y valor. | El mismo valor, con una bandera de calidad por dato y su contexto documentado. Las correcciones (por ejemplo, de la hora) quedan registradas y son reversibles. | Un producto para una decisión: agregados por hora o por día, indicadores, mapas, alertas o pronósticos, hechos solo con datos aptos para ese uso. |
| Unidades y resolución | Las del equipo, a veces implícitas, con la resolución del sensor (por ejemplo, lo que suma un vuelco del pluviómetro). | Explícitas y estandarizadas (Sistema Internacional y unidades de la OMM), con la resolución y la incertidumbre del sensor declaradas. | Las que entiende el usuario, con una resolución que no aparente más precisión de la que hay. |
| Banderas de calidad | Ninguna, o códigos internos sin documentar, como la columna `calidad` de estos archivos. | Una bandera por dato con un esquema documentado (por ejemplo QARTOD: 1 pasa, 3 sospechoso, 4 falla, 9 faltante) y la versión de las reglas que la asignó. | Resumidas en lenguaje simple: un semáforo, un nivel de confianza o la marca "provisional". |
| Metadatos mínimos | Código de la estación, variable, fecha y hora. | Ubicación y altitud, sensor y fecha de su última calibración, intervalo de muestreo, zona horaria, unidades, linaje y versión del control de calidad (estándar de metadatos WIGOS). | Fuente, fecha de actualización, cobertura, limitaciones conocidas, licencia, forma de citar y contacto. |
| Tratamiento de faltantes | Ausentes o con valores centinela (−999) mezclados con los datos. | Marcados con su bandera (9) y los centinelas convertidos en nulos; no se rellenan en silencio. | Se declaran ("faltan 3 horas"). Un agregado solo se calcula con un mínimo de datos (por ejemplo, la lluvia del día con al menos el 95 % de los minutos), y cualquier relleno se indica. |
| Usuario típico | El equipo de operación y mantenimiento de la red. | Analistas, investigadores y modeladores. | Ciudadanía, entidades de gestión del riesgo, medios y tomadores de decisión. |
| Riesgo de mal uso | Tomar un −999 o un valor de falla como dato real, o usar una hora mal puesta. | Ignorar las banderas, usar los datos sospechosos como válidos o mezclar datos validados con versiones distintas de las reglas. | Leer un dato provisional como definitivo o sobreinterpretar decimales y tendencias; una falsa alarma o una alerta omitida resta confianza en el sistema. |

**La diferencia entre niveles.** Del crudo al validado, el valor medido no se cambia: se le agrega información (bandera, unidades, metadatos y correcciones documentadas), de modo que cualquiera pueda saber qué tan confiable es y deshacer una corrección si resulta equivocada. Del validado al de consumo, el dato sí se transforma: se filtra por sus banderas, se agrega, se simplifica y se acompaña de una medida de confianza que un usuario no técnico pueda leer. En cada paso se gana facilidad de uso y se pierde detalle; por eso los niveles anteriores se conservan sin cambios, para poder reprocesar cuando cambien las reglas o se descubra un error.
