# 2.4 Computación en la nube, modelos híbridos y repositorios

## Pregunta 1.7. Arquitectura de datos híbrida para SIATA

**Propuesta:** un modelo híbrido. Lo que no puede fallar, la adquisición y las alertas, se queda en el centro de datos de SIATA, cerca de las estaciones y sin depender del enlace a internet. El resto (histórico, validación completa, repositorio de calidad y publicación) va a la nube pública, en AWS, con servicios administrados.

```mermaid
flowchart LR
    subgraph EST["Estaciones (cientos)"]
        DL["Datalogger con memoria local"]
    end
    subgraph ONP["On-premise: centro de datos de SIATA"]
        RX["Receptor y búfer local"]
        QCT["Control de calidad en tiempo real (etapas 1 a 4)"]
        BDO["Base operativa (últimos 30 días)"]
        ALE["Modelos y alertas críticas"]
        SYNC["Agente de sincronización"]
    end
    subgraph NUBE["Nube (AWS)"]
        S3C["S3 crudo, inmutable"]
        PROC["Validación completa y productos (Fargate y Step Functions)"]
        S3V["S3 validado: Parquet con banderas"]
        S3P["S3 producto: agregados, indicadores y pronósticos"]
        CAT["Repositorio de calidad: catálogo, diccionario, reglas y linaje"]
        PUB["API y datos abiertos (API Gateway y CloudFront)"]
        OBS["Observabilidad (CloudWatch y SNS)"]
        ESP["Alertas en espera (warm standby)"]
    end
    DL --> RX --> QCT --> BDO --> ALE
    ALE --> DIF["Difusión de alertas: app, SMS y sirenas"]
    RX --> SYNC -->|"HTTPS, cada minuto"| S3C
    S3C --> PROC
    PROC --> S3V
    PROC --> S3P
    S3P --> PUB --> USU["Ciudadanía, investigadores y desarrolladores"]
    PROC -.-> CAT
    PROC -.-> OBS
    DL -.->|"ruta secundaria (IoT Core)"| ESP
    ESP -.-> DIF
```

### (a) Conceptos base y elección

- **Modelos de servicio.** En IaaS se alquila infraestructura (máquinas virtuales, como EC2) y uno administra el sistema operativo y el software. En PaaS el proveedor administra la plataforma y uno solo pone el código y los datos (Fargate, Lambda, Athena). En SaaS se usa un software completo (por ejemplo, un servicio de correo o de tableros).
- **Modelos de despliegue.** Nube pública (infraestructura compartida de un proveedor), nube privada (infraestructura dedicada, propia o de un tercero) e híbrida (las dos, conectadas).
- **Elección para SIATA: híbrida, y en la parte pública, sobre todo PaaS.** Las alertas son críticas para la ciudad y no pueden depender del enlace a internet ni de un proveedor externo. La publicación, el histórico y el reprocesamiento, en cambio, tienen picos (una emergencia multiplica las consultas) y crecen cada año: la nube pública los absorbe pagando por uso. PaaS reduce la carga de operación de un equipo pequeño: no hay servidores que parchar.

### (b) Capas de almacenamiento y formatos

| Capa | Qué guarda | Formato y partición |
|---|---|---|
| Crudo | Lo que llegó de cada estación, sin cambios. Nunca se modifica: es la fuente para reprocesar. | El formato de origen, comprimido, por estación y fecha de llegada. Versionado y con bloqueo de escritura (S3 Object Lock). |
| Validado | El mismo valor, con su bandera, la versión de las reglas que la asignó y la hora en UTC. | Parquet, por variable y fecha (año, mes, día). |
| Producto | Agregados por hora y por día, indicadores de calidad, pronósticos y tablas pequeñas para tableros, como en la Tarea F. | Parquet para análisis; CSV y JSON para datos abiertos. |

Parquet es columnar, comprimido y tipado: una consulta lee solo las columnas y las particiones que necesita. Las fechas se guardan en UTC y la zona horaria se declara en los metadatos; la hora local se usa solo al mostrar. Un reloj 5 horas corrido, como el del piranómetro de la Parte 2, se detecta y se corrige más fácil si la convención es explícita. Los archivos pequeños de cada minuto se compactan una vez al día.

### (c) Orquestación, cómputo y reprocesamiento

- **Orquestación:** AWS Step Functions, programado con Amazon EventBridge: cada 10 minutos, la validación completa de los lotes nuevos del crudo; cada día, los indicadores, los agregados y los pronósticos.
- **Cómputo:** contenedores en AWS Fargate con el mismo código de validación que corre en el centro de datos (las funciones de `src/` de la Parte 2, empaquetadas en una imagen de Docker). Se paga solo mientras corren.
- **Reprocesamiento idempotente:** cada tarea procesa una partición completa (una variable y un día) y la **reescribe entera**, nunca la complementa. Correrla dos veces da el mismo resultado, sin duplicados. La ruta de salida incluye la versión de las reglas, así que al cambiar un umbral se reprocesa el histórico con la versión nueva sin borrar la anterior, y se pueden comparar. Un dato que llega tarde dispara el reprocesamiento de su día. Cada partición guarda un manifiesto: archivos de entrada con su hash, versión de las reglas y del código, y fecha de la corrida.

### (d) Modelo híbrido

| Componente | On-premise | Nube | Justificación |
|---|---|---|---|
| Adquisición y búfer local en estación o centro de datos | Sí: memoria del datalogger y búfer del receptor. | Solo una ruta secundaria de ingesta (AWS IoT Core) para las estaciones críticas. | La adquisición no puede depender de internet; la memoria local guarda los datos si se cae la comunicación. |
| Datos crudos históricos | Copia de los últimos 30 días, para la operación. | Sí: S3, inmutable y replicado en otra región. | Almacenamiento barato, durable y sin límite; es la fuente para reprocesar. |
| Validación y control de calidad | Sí: etapas rápidas (1 a 4 de la Pregunta 1.6), minuto a minuto, para las alertas. | Sí: la cadena completa, con coherencia espacial y reprocesamiento. | Las alertas necesitan datos revisados en segundos; lo pesado escala mejor en la nube. |
| Repositorio de calidad (catálogo, banderas, reglas) | Copia de solo lectura de las reglas vigentes. | Sí: catálogo, diccionario, reglas versionadas, linaje e indicadores. | Una sola fuente de verdad para todos los usuarios; la copia local deja validar sin enlace. |
| Publicación para usuarios (API, datos abiertos) | No. | Sí: API, datos abiertos y tableros. | En una emergencia las consultas se multiplican; la nube escala y no satura el enlace del centro de datos. |
| Modelos y alertas de operación crítica | Sí, el servicio principal. | Una copia en espera (warm standby) y el entrenamiento de los modelos. | La alerta no puede esperar a un proveedor externo; entrenar modelos necesita cómputo por ratos. |

**Sincronización.** Un agente en el centro de datos envía a S3 lotes de cada minuto por HTTPS. Cada registro se identifica por estación, variable y fecha, así que reenviar un lote no lo duplica. El agente guarda hasta dónde envió y, si el enlace se cae, sigue acumulando en el búfer local (con capacidad para al menos 7 días) y, al volver, envía el atraso en orden. Cada noche, una tarea compara los conteos por estación y día en los dos lados, como el indicador de completitud, y pide lo que falte. En el otro sentido, las reglas y el código salen del repositorio de Git hacia los dos entornos con el mismo proceso de despliegue.

**Continuidad.** Si se cae el enlace, el centro de datos sigue adquiriendo, validando y alertando solo; la nube se pone al día cuando vuelve. Si se cae el proveedor o su región, las alertas no se enteran; el portal y la API se recuperan en otra región a partir de los datos replicados y de la infraestructura como código. Si se cae el centro de datos, las estaciones críticas siguen enviando por la ruta secundaria y la copia en espera de las alertas en la nube toma el control.

### (e) Repositorio de calidad en la nube

- **Catálogo de datos:** AWS Glue Data Catalog, con una ficha por conjunto (ISO 19115) consultable también por personas.
- **Diccionario de variables y banderas:** archivos versionados en Git (variable, unidad, resolución, rango, significado de cada bandera), publicados junto con los datos.
- **Reglas de validación versionadas:** en Git, con versiones semánticas (Pregunta 1.8); cada dato validado guarda la versión que lo marcó.
- **Linaje:** el manifiesto de cada partición (de qué archivos salió, con qué código y con qué reglas).
- **Indicadores de calidad:** los de la Pregunta 1.3, por estación, variable y día, en la capa de producto y en un tablero como el de la Tarea F.
- **Salidas para el usuario:** una API y descargas de datos abiertos, con DOI y licencia.
- **Control de acceso por rol:** con AWS IAM Identity Center y Lake Formation. El operador lee todo y escribe en la base operativa; el analista lee validado y producto; quien mantiene las reglas solo las cambia mediante revisión en Git; el público ve los datos abiertos; el auditor lee los registros.
- **Retención:** crudos para siempre (después de un año, en una clase de almacenamiento más barata); validados de la versión vigente para siempre, y los de versiones anteriores un año más; productos regenerables; registros de acceso, dos años.
- **Respaldo y recuperación:** S3 con versionado, bloqueo de escritura en el crudo y réplica en otra región; respaldos diarios de la base operativa.

| Servicio | RPO (cuánto dato se puede perder) | RTO (en cuánto tiempo vuelve) |
|---|---|---|
| Alertas | Casi cero: los datos quedan en el datalogger y en el búfer. | 15 minutos, con la copia en espera. |
| Datos crudos | 5 minutos. | 4 horas para consultar el histórico. |
| API, datos abiertos y productos | 24 horas: se regeneran desde los crudos. | 8 horas. |

### (f) Seguridad y cumplimiento

- **Identidades:** acceso con inicio de sesión único y doble factor (IAM Identity Center); las tareas usan roles, no llaves guardadas en el código.
- **Mínimo privilegio:** cada rol y cada tarea solo puede lo que necesita (la validación lee el crudo y escribe el validado, nada más); cuentas separadas para desarrollo, pruebas y producción.
- **Cifrado:** en reposo con llaves administradas (AWS KMS) y en tránsito con TLS; los secretos, en AWS Secrets Manager.
- **Auditoría:** AWS CloudTrail registra cada acceso y cada cambio.
- **Normativa en Colombia:** la Ley 1581 de 2012 de protección de datos personales aplica a las cuentas de usuarios, los reportes ciudadanos y las imágenes de cámaras en las que aparezcan personas (con anonimización y retención limitada); si esos datos se guardan fuera del país, hay que cumplir sus reglas de transferencia internacional. La Ley 1712 de 2014 (transparencia y acceso a la información pública) y la Resolución MinTIC 1519 de 2020 orientan la publicación de datos abiertos y su accesibilidad. La Ley 1523 de 2012 enmarca el papel de SIATA en la gestión del riesgo de desastres.

### (g) Observabilidad

- **Calidad:** los tres indicadores de la Pregunta 1.3 por estación, variable y hora, publicados como métricas (CloudWatch).
- **Alertas sobre la red:** una estación sin datos en 10 minutos, una validez que baja del umbral de alerta o un reloj que se corre avisan al equipo responsable (SNS, por correo o chat), con el semáforo de la Tarea F.
- **Alertas sobre la plataforma:** tareas que fallan o se demoran, particiones que no se actualizan, errores y latencia de la API.
- **Revisión:** un tablero operativo en vivo y un informe semanal de calidad.

### (h) Costos

Estimación cualitativa: con cientos de estaciones, unas pocas variables y un dato por minuto, el volumen es de decenas a cientos de GB al año, así que el almacenamiento es barato. El cómputo es moderado: lotes pequeños cada minuto y tareas diarias. El costo que más puede crecer es la **salida de datos**: las descargas y las consultas a la API del público, que se disparan en una emergencia. Tres decisiones para controlarlo:

1. **Caché y productos ya calculados:** servir los datos abiertos y la API por CloudFront y entregar agregados en Parquet comprimido, no consultas sobre el crudo. También se puede postular el conjunto al programa de datos abiertos de AWS, que cubre el almacenamiento y la salida de los conjuntos que acepta.
2. **Ciclo de vida del almacenamiento:** pasar el crudo de más de un año y las versiones viejas a clases más baratas, de forma automática.
3. **Pagar solo por uso, con presupuestos:** cómputo que se apaga cuando no corre, etiquetas por servicio y alertas de presupuesto (AWS Budgets).

### (i) Infraestructura como código y despliegue continuo

- Toda la infraestructura (buckets, roles, tareas, orquestación y API) se describe en Terraform, en el mismo repositorio de Git, y se cambia solo por solicitud de cambio.
- **Integración continua (GitHub Actions):** en cada solicitud de cambio corren el formato, las pruebas automáticas de las reglas y el plan de Terraform, que muestra qué va a cambiar.
- **Despliegue continuo:** al aceptar el cambio se construye la imagen de Docker, se despliega en pruebas, se corre sobre un mes de referencia y, con aprobación, pasa a producción en la nube y en el centro de datos. Volver atrás es desplegar la imagen anterior.

## Pregunta 1.8. Flujo de trabajo con Git para cinco personas

- **Estrategia de ramas:** una rama `main` protegida, siempre desplegable; nadie escribe en ella directamente. Cada cambio va en una rama corta (de uno a tres días), como `feat/persistencia-nivel` o `fix/salto-presion`, que entra a `main` por una solicitud de cambio (*pull request*).
- **Convención de commits:** Conventional Commits, con tipo y alcance (`feat(calidad): marca la radiación de noche`, `fix(...)`, `docs(...)`, `test(...)`), un asunto corto en imperativo y un cuerpo que explica qué y por qué. Es la convención de este repositorio.
- **Revisión de código:** al menos una aprobación, y dos si el cambio toca reglas o umbrales; un archivo CODEOWNERS exige la aprobación de quien responde por las reglas. La plantilla de la solicitud pide qué cambia, por qué, cómo se probó y **cuántas banderas cambia**: la integración continua corre las reglas vieja y nueva sobre un mes de referencia y publica qué porcentaje de minutos cambia de bandera, por estación y variable.
- **Pruebas automáticas (CI):** formato y estilo (ruff, black), pruebas unitarias de cada regla con casos sintéticos (un valor justo en el límite, un salto apenas por encima del umbral, un hueco) y una prueba de integración con una muestra pequeña de datos reales. Si algo falla, no se puede aceptar el cambio.
- **Versiones del algoritmo de calidad:** versiones semánticas con etiquetas de Git y un registro de cambios. MAYOR cuando cambia el significado de las banderas; MENOR cuando una regla o un umbral nuevo cambia banderas; PARCHE para correcciones que no deberían cambiar ninguna. Cada dato validado guarda la versión que lo marcó, y un cambio mayor o menor viene con su plan de reprocesamiento (Pregunta 1.7).
- **Datos grandes:** nunca en Git. Viven en el almacenamiento de objetos y el código los referencia por ruta y hash (como el SHA-256 que verifica `src/carga.py`). En el repositorio solo hay datos de prueba pequeños; si hace falta versionar datos medianos, DVC o Git LFS.
- **Secretos:** nunca en el repositorio. `.env` en `.gitignore`, secretos en GitHub Actions y AWS Secrets Manager, y acceso de la integración continua a AWS con credenciales temporales (OIDC), sin llaves fijas. Un escáner de secretos revisa cada commit antes de subirlo; si uno se filtra, se revoca de inmediato, porque borrarlo del historial no basta.
- **Un buen README** dice: para qué sirve el código y qué no hace; cómo instalarlo, con versiones fijas; cómo correrlo y probarlo con un solo comando; de dónde salen los datos y cómo acceder a ellos; la estructura del repositorio; dónde están el diccionario de variables y banderas, las reglas y su registro de cambios; cómo contribuir (ramas, commits y revisión); a quién contactar; y la licencia.
