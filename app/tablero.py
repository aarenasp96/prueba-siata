"""Tablero de calidad de datos de la red de estaciones (Tarea F).

Se abre desde la raíz del repositorio con un solo comando:

    streamlit run app/tablero.py

Solo lee las tablas pequeñas de outputs/tablas/ (las arman los notebooks 03 a
05), así que no necesita los CSV crudos y carga en pocos segundos.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # para importar src/
from src import indicadores as ind  # noqa: E402
from src.carga import ARCHIVOS  # noqa: E402
from src.preprocesamiento import RUTA_TABLAS  # noqa: E402

# Colores Okabe-Ito, que se distinguen con daltonismo (los mismos de los
# notebooks). El color nunca va solo: el semáforo lleva símbolo y texto, y las
# banderas, una forma distinta.
AZUL, MORADO, GRIS, TINTA = "#0072B2", "#CC79A7", "#BBBBBB", "#191919"
ESTADOS = {  # estado: (color, símbolo)
    "aceptable": ("#009E73", "✓"),
    "alerta": ("#E69F00", "▲"),
    "crítico": ("#D55E00", "✖"),
    "sin dato": (GRIS, "–"),
}
BANDERAS = {  # bandera por minuto (Tarea C): (color, nombre en el tablero)
    "sospechoso": ("#E69F00", "sospechoso (bandera 3)"),
    "falla": ("#D55E00", "falla (bandera 4)"),
    "faltante": (GRIS, "sin dato (bandera 9)"),
}
ESTACIONES = {
    "meteorologica": "Meteorológica 367",
    "pluviometrica": "Pluviométrica 35",
    "piranometro": "Piranómetro 6004",
    "nivel": "Nivel 803",
}
VARIABLES = pd.DataFrame(
    [
        # estación, variable, nombre, unidad, cómo se resume cada hora
        ("meteorologica", "t", "Temperatura", "°C", "media"),
        ("meteorologica", "h", "Humedad relativa", "%", "media"),
        ("meteorologica", "pr", "Presión atmosférica", "hPa", "media"),
        ("meteorologica", "vv", "Velocidad del viento", "m/s", "media"),
        ("meteorologica", "vv_max", "Ráfaga máxima", "m/s", "máximo"),
        ("meteorologica", "dv", "Dirección del viento", "grados", "media circular"),
        ("meteorologica", "dv_max", "Dirección de la ráfaga", "grados", "media circular"),
        ("meteorologica", "p", "Lluvia de la meteorológica", "mm", "suma"),
        ("pluviometrica", "p1", "Lluvia, pluviómetro 1", "mm", "suma"),
        ("pluviometrica", "p2", "Lluvia, pluviómetro 2", "mm", "suma"),
        ("piranometro", "radiacion", "Radiación solar", "W/m²", "media"),
        ("nivel", "nivel", "Nivel del agua", "cm", "mediana"),
    ],
    columns=["estación", "variable", "nombre", "unidad", "resumen por hora"],
).set_index(["estación", "variable"])
NOMBRES = dict(zip(VARIABLES.index.get_level_values("variable"), VARIABLES["nombre"]))
LLUVIA, DIRECCION = {"p", "p1", "p2"}, {"dv", "dv_max"}
# Serie de la Tarea B que pronostica cada variable, con su modelo recomendado (B6)
PRONOSTICOS = {
    ("meteorologica", "t"): "temperatura",
    ("piranometro", "radiacion"): "radiacion",
    ("nivel", "nivel"): "nivel",
    ("pluviometrica", "p1"): "lluvia",
}


# ---------------------------------------------------------------- datos
@st.cache_data
def leer(nombre: str, fechas: tuple[str, ...] = ()) -> pd.DataFrame:
    """Lee una tabla de outputs/tablas/ una sola vez por sesión (caché)."""
    return pd.read_csv(RUTA_TABLAS / f"{nombre}.csv", parse_dates=list(fechas))


def etiqueta(estacion: str, variable: str) -> str:
    return f"{ESTACIONES[estacion]} · {VARIABLES.loc[(estacion, variable), 'nombre']}"


def porcentaje(valor: float, decimales: int = 2) -> str:
    """0,9987 -> "99,87 %", con coma decimal."""
    return "–" if pd.isna(valor) else f"{100 * valor:.{decimales}f} %".replace(".", ",")


def estilo(fig: go.Figure, alto: int = 380, titulo_y: str = "", fechas: bool = True) -> go.Figure:
    """Formato común: fondo blanco, rejilla tenue, coma decimal y leyenda arriba."""
    fig.update_layout(
        height=alto,
        margin={"l": 10, "r": 10, "t": 30, "b": 10},
        plot_bgcolor="white",
        separators=",.",
        hovermode="x unified",
        legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0},
        font={"family": "system-ui, -apple-system, Segoe UI, sans-serif", "color": TINTA},
    )
    fig.update_xaxes(showgrid=False, linecolor="#c2c2c2")
    fig.update_yaxes(gridcolor="#e7e7e7", zerolinecolor="#c2c2c2", title=titulo_y)
    if fechas:
        fig.update_xaxes(tickformat="%d/%m/%y", hoverformat="%d/%m/%Y %H:%M")
    return fig


def mostrar(fig: go.Figure, contenedor=st) -> None:
    """Muestra una figura sin la barra de herramientas: se acerca arrastrando y se vuelve con doble clic."""
    contenedor.plotly_chart(fig, config={"displayModeBar": False})


# ---------------------------------------------------------------- F2: salud de la red
def vista_salud(diarios: pd.DataFrame, desde, hasta) -> None:
    st.subheader("¿Qué estaciones entregan datos completos, válidos y con la hora bien puesta?")
    periodo = diarios[diarios["fecha"].between(desde, hasta)]
    resumen = ind.resumir(periodo).reset_index()
    estados = resumen[[f"semáforo {i}" for i in ind.UMBRALES]]
    orden = list(ESTADOS)
    resumen["peor"] = estados.apply(lambda fila: max(fila, key=orden.index), axis=1)

    titulos = {"crítico": "En estado crítico", "alerta": "En alerta", "aceptable": "Aceptables"}
    for columna, (estado, titulo) in zip(st.columns(3), titulos.items()):
        cuantas = (resumen["peor"] == estado).sum()
        columna.metric(
            f"{ESTADOS[estado][1]} {titulo}",
            f"{cuantas} de {len(resumen)}",
            help="Cada estación y variable cuenta según el peor de sus tres indicadores.",
        )

    nombres = [etiqueta(e, v) for e, v in zip(resumen["estación"], resumen["variable"])]
    tabla = pd.DataFrame({"Estación y variable": nombres})
    for indicador in ind.UMBRALES:
        texto = [
            f"{ESTADOS[s][1]} {porcentaje(v)}"
            for v, s in zip(resumen[indicador], resumen[f"semáforo {indicador}"])
        ]
        tabla[indicador.capitalize()] = texto
    colores = resumen[[f"semáforo {i}" for i in ind.UMBRALES]].to_numpy()

    def pintar(datos: pd.DataFrame) -> pd.DataFrame:
        fondo = pd.DataFrame("", index=datos.index, columns=datos.columns)
        for j, indicador in enumerate(ind.UMBRALES):
            fondo[indicador.capitalize()] = [
                f"background-color: {ESTADOS[s][0]}33" for s in colores[:, j]
            ]
        return fondo

    alto = 35 * (len(tabla) + 1) + 3  # todas las filas, sin barra de desplazamiento
    st.dataframe(tabla.style.apply(pintar, axis=None), hide_index=True, height=alto)
    st.markdown(leyenda_estados(), unsafe_allow_html=True)
    st.caption(
        "Umbrales: completitud aceptable desde 95 % y crítica bajo 80 %; validez desde 98 % y "
        "bajo 90 %; conformidad temporal desde 99,9 % y bajo 99 %. El valor del periodo suma "
        "los minutos de todos sus días. La justificación está en la pestaña Ayuda."
    )

    st.markdown("**Día a día**: ¿cuándo empezó cada problema?")
    indicador = st.radio(
        "Indicador", list(ind.UMBRALES), horizontal=True, format_func=str.capitalize
    )
    mostrar(calendario(periodo, indicador))
    with st.expander("Ver la tabla de cada día"):
        numerador, denominador = ind.CONTEOS[indicador]
        dia = periodo.assign(
            serie=[etiqueta(e, v) for e, v in zip(periodo["estación"], periodo["variable"])],
            valor=periodo[numerador] / periodo[denominador].where(periodo[denominador] > 0),
        )
        dia["estado"] = ind.semaforo(dia["valor"], indicador)
        st.dataframe(
            dia[["fecha", "serie", numerador, denominador, "valor", "estado"]],
            hide_index=True,
            column_config={
                "fecha": st.column_config.DateColumn(format="DD/MM/YYYY"),
                "valor": st.column_config.NumberColumn(indicador, format="percent"),
            },
        )


def leyenda_estados() -> str:
    partes = [
        f'<span style="color:{color}">■</span> {simbolo} {estado}'
        for estado, (color, simbolo) in ESTADOS.items()
    ]
    return "&nbsp;&nbsp;".join(partes)


def calendario(periodo: pd.DataFrame, indicador: str) -> go.Figure:
    """Mapa de calor día por serie: el color es el estado del semáforo ese día."""
    numerador, denominador = ind.CONTEOS[indicador]
    d = periodo.copy()
    if indicador == "conformidad":  # es de la estación: igual para todas sus variables
        d = d.drop_duplicates(["fecha", "estación"])
        d["serie"] = d["estación"].map(ESTACIONES)
    else:
        d["serie"] = [etiqueta(e, v) for e, v in zip(d["estación"], d["variable"])]
    d["valor"] = d[numerador] / d[denominador].where(d[denominador] > 0)
    d["estado"] = ind.semaforo(d["valor"], indicador)
    d["código"] = d["estado"].map({e: i for i, e in enumerate(ESTADOS)})
    d["texto"] = [f"{porcentaje(v)} ({e})" for v, e in zip(d["valor"], d["estado"])]
    z = d.pivot(index="serie", columns="fecha", values="código")
    texto = d.pivot(index="serie", columns="fecha", values="texto").reindex_like(z)
    escala = []
    for i, (color, _) in enumerate(ESTADOS.values()):  # escala discreta: un color por estado
        escala += [[i / len(ESTADOS), color], [(i + 1) / len(ESTADOS), color]]
    fig = go.Figure(
        go.Heatmap(
            z=z.to_numpy(),
            x=z.columns,
            y=z.index,
            text=texto.to_numpy(),
            colorscale=escala,
            zmin=-0.5,
            zmax=len(ESTADOS) - 0.5,
            showscale=False,
            xgap=1,
            ygap=2,
            hovertemplate="%{y}<br>%{x|%d/%m/%Y}: %{text}<extra></extra>",
        )
    )
    estilo(fig, alto=90 + 26 * len(z))
    fig.update_layout(hovermode="closest")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


# ---------------------------------------------------------------- F3: series de tiempo
def vista_series(series, pronosticos, desde, hasta) -> None:
    st.subheader("¿Cómo se comportó cada variable, y dónde no hay que fiarse del dato?")
    c1, c2, c3 = st.columns([1, 1, 2])
    estacion = c1.selectbox("Estación", list(ESTACIONES), format_func=ESTACIONES.get)
    variables = VARIABLES.loc[estacion].index
    variable = c2.selectbox(
        "Variable", variables, format_func=lambda v: VARIABLES.loc[(estacion, v), "nombre"]
    )
    solo_validos = c3.toggle(
        "Solo los minutos que pasan todas las reglas de calidad",
        help="Cada hora se recalcula sin los minutos con bandera 3 o 4.",
    )
    unidad = VARIABLES.loc[(estacion, variable), "unidad"]
    clave = PRONOSTICOS.get((estacion, variable))
    ver_pronostico = clave is not None and c3.toggle(
        "Mostrar el pronóstico a 24 h con su intervalo del 80 %", value=True
    )

    datos = series[(series["estación"] == estacion) & (series["variable"] == variable)]
    datos = datos[datos["fecha_hora"].between(desde, hasta + pd.Timedelta("23h"))]
    datos = datos.set_index("fecha_hora")
    valor = datos["valor_validado" if solo_validos else "valor"]

    if variable in LLUVIA:
        fig = grafico_lluvia(valor, unidad)
    elif variable in DIRECCION:
        fig = grafico_direccion(valor)
    else:
        fig = grafico_linea(valor, unidad, datos, marcar_banderas=not solo_validos)
    if ver_pronostico and clave != "lluvia":
        agregar_pronostico(fig, pronosticos[pronosticos["variable"] == clave], desde, hasta)

    if variable in DIRECCION:
        izquierda, derecha = st.columns([3, 1])
        mostrar(fig, izquierda)
        mostrar(rosa_de_vientos(valor), derecha)
    else:
        mostrar(fig)
    st.caption(nota_de_la_serie(variable, solo_validos))
    if ver_pronostico:
        if clave == "lluvia":
            mostrar(grafico_lluvia_diaria(pronosticos, desde, hasta))
        st.caption(nota_del_pronostico(pronosticos[pronosticos["variable"] == clave], clave))

    st.markdown("**Minutos con problemas cada día**, según las banderas de la Tarea C")
    mostrar(grafico_banderas(datos))
    with st.expander("Ver los datos de estas gráficas"):
        st.dataframe(datos.drop(columns=["estación", "variable"]))


def huecos(valor: pd.Series) -> list[tuple]:
    """Inicio y fin de cada racha de horas sin dato."""
    falta = valor.isna()
    racha = (falta != falta.shift()).cumsum()
    horas = valor.index.to_series()
    return [
        (g.iloc[0], g.iloc[-1] + pd.Timedelta("1h")) for _, g in horas[falta].groupby(racha[falta])
    ]


def grafico_linea(valor, unidad, datos, marcar_banderas: bool) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            x=valor.index,
            y=valor,
            mode="lines",
            name="observado (por hora)",
            line={"color": AZUL, "width": 1.5},
            connectgaps=False,
        )
    )
    rachas = huecos(valor)
    for inicio, fin in rachas[:300]:  # los huecos, en gris, para que se vean aunque sean cortos
        fig.add_vrect(x0=inicio, x1=fin, fillcolor=GRIS, opacity=0.35, line_width=0, layer="below")
    if rachas:
        fig.add_trace(
            go.Scatter(  # entrada de leyenda para los huecos
                x=[None],
                y=[None],
                mode="markers",
                name="hora sin dato",
                marker={"symbol": "square", "size": 12, "color": GRIS},
            )
        )
    if marcar_banderas:
        for bandera, simbolo in [("sospechoso", "triangle-up"), ("falla", "x")]:
            horas = datos.index[datos[bandera] > 0]
            color, nombre = BANDERAS[bandera]
            fig.add_trace(
                go.Scatter(
                    x=horas,
                    y=valor.reindex(horas),
                    mode="markers",
                    name=f"hora con minutos {nombre}",
                    marker={
                        "symbol": simbolo,
                        "size": 9,
                        "color": color,
                        "line": {"width": 1, "color": "white"},
                    },
                    customdata=datos.loc[horas, bandera],
                    hovertemplate="%{customdata} min " + bandera + "<extra></extra>",
                )
            )
    return estilo(fig, titulo_y=unidad)


def grafico_lluvia(valor, unidad) -> go.Figure:
    """La lluvia es intermitente: barras desde cero, por hora o por día si el rango es largo."""
    por_dia = valor.index.max() - valor.index.min() > pd.Timedelta("14D")
    if por_dia:  # un día cuenta solo si tiene sus 24 horas: un hueco bajaría la suma
        valor = valor.resample("1D").sum(min_count=24)
    nombre = "lluvia por día" if por_dia else "lluvia por hora"
    fig = go.Figure(go.Bar(x=valor.index, y=valor, name=nombre, marker={"color": AZUL}))
    fig.update_layout(bargap=0.15)
    return estilo(fig, titulo_y=f"{unidad} {'por día' if por_dia else 'por hora'}")


def grafico_direccion(valor) -> go.Figure:
    """La dirección es circular: puntos (no una línea que salte de 359° a 0°) en un eje de 0 a 360°."""
    fig = go.Figure(
        go.Scatter(
            x=valor.index,
            y=valor,
            mode="markers",
            name="dirección (media circular por hora)",
            marker={"color": AZUL, "size": 4, "opacity": 0.6},
        )
    )
    estilo(fig, titulo_y="de dónde viene el viento")
    fig.update_yaxes(
        range=[0, 360], tickvals=[0, 90, 180, 270, 360], ticktext=["N", "E", "S", "O", "N"]
    )
    return fig


def rosa_de_vientos(valor) -> go.Figure:
    """Cuántas horas sopló el viento desde cada uno de 16 sectores."""
    sectores = (np.round(valor.dropna() / 22.5) % 16) * 22.5
    conteo = sectores.value_counts().reindex(np.arange(16) * 22.5, fill_value=0)
    fig = go.Figure(
        go.Barpolar(
            r=conteo.to_numpy(),
            theta=conteo.index,
            marker={"color": AZUL},
            name="horas",
            hovertemplate="%{theta}°: %{r} horas<extra></extra>",
        )
    )
    fig.update_layout(
        height=380,
        margin={"l": 30, "r": 30, "t": 40, "b": 30},
        showlegend=False,
        title={"text": "Horas por dirección", "font": {"size": 13}},
        polar={
            "angularaxis": {
                "direction": "clockwise",
                "rotation": 90,
                "tickvals": [0, 90, 180, 270],
                "ticktext": ["N", "E", "S", "O"],
            }
        },
    )
    return fig


def agregar_pronostico(fig, p, desde, hasta) -> None:
    """Pronóstico a 24 h (uno por medianoche) y su intervalo del 80 % como banda."""
    p = p[p["fecha"].between(desde, hasta + pd.Timedelta("1D 23h"))]
    if p.empty:
        return
    fig.add_trace(
        go.Scatter(
            x=pd.concat([p["fecha"], p["fecha"][::-1]]),
            y=pd.concat([p["superior"], p["inferior"][::-1]]),
            fill="toself",
            fillcolor="rgba(204, 121, 167, 0.25)",
            line={"width": 0},
            name="intervalo del 80 %",
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=p["fecha"],
            y=p["pronostico"],
            mode="lines",
            name="pronóstico a 24 h",
            line={"color": MORADO, "width": 1.5},
        )
    )


def grafico_lluvia_diaria(pronosticos, desde, hasta) -> go.Figure:
    """Lluvia de cada día frente a su pronóstico (cadena de Markov) con el intervalo del 80 %."""
    p = pronosticos[pronosticos["variable"] == "lluvia"]
    p = p[p["fecha"].between(desde, hasta + pd.Timedelta("1D"))]
    fig = go.Figure(
        go.Bar(x=p["fecha"], y=p["observado"], name="lluvia observada", marker={"color": AZUL})
    )
    fig.add_trace(
        go.Scatter(
            x=p["fecha"],
            y=p["pronostico"],
            mode="markers",
            name="pronóstico (valor esperado)",
            marker={"color": MORADO, "size": 8, "symbol": "diamond"},
            error_y={
                "type": "data",
                "symmetric": False,
                "array": p["superior"] - p["pronostico"],
                "arrayminus": p["pronostico"] - p["inferior"],
                "color": MORADO,
                "thickness": 1,
            },
            customdata=p["prob_lluvia"],
            hovertemplate="%{y:.1f} mm; probabilidad de lluvia: %{customdata:.0%}<extra></extra>",
        )
    )
    return estilo(fig, alto=300, titulo_y="mm por día")


def grafico_banderas(datos) -> go.Figure:
    """Minutos de cada día con bandera 3, 4 o 9: barras apiladas desde cero."""
    por_dia = datos[list(BANDERAS)].resample("1D").sum()
    fig = go.Figure()
    for bandera, (color, nombre) in BANDERAS.items():
        fig.add_trace(
            go.Bar(x=por_dia.index, y=por_dia[bandera], name=nombre, marker={"color": color})
        )
    fig.update_layout(barmode="stack", bargap=0.15)
    if por_dia.sum(axis=1).max() <= 10:
        fig.update_yaxes(dtick=1)  # son minutos enteros: sin marcas en 0,5
    return estilo(fig, alto=220, titulo_y="minutos al día")


def nota_de_la_serie(variable, solo_validos: bool) -> str:
    """Cómo leer la gráfica de la serie."""
    if variable in LLUVIA:
        nota = "La lluvia va en barras porque es intermitente: la mayoría de las horas es 0."
    elif variable in DIRECCION:
        nota = (
            "La dirección se promedia con seno y coseno: el promedio de 350° y 10° es 0°, no 180°."
        )
    else:
        nota = "Las franjas grises son horas sin dato: no se rellenan."
        if not solo_validos:
            nota += " Los triángulos y las equis marcan horas con minutos sospechosos o con falla."
    if solo_validos:
        nota += (
            " Sin los minutos marcados, una hora queda vacía si no le quedan minutos suficientes."
        )
    return (
        nota
        + " Para ver unos días de cerca, arrastra el mouse sobre ellos; doble clic para volver."
    )


def nota_del_pronostico(p, clave) -> str:
    """Cómo se hizo el pronóstico y cuánto acertó su intervalo en marzo y abril."""
    adelante = p[p["origen"] == p["origen"].max()]  # el 1 de mayo: después del último dato
    validacion = p[p["origen"] < p["origen"].max()].dropna(subset=["observado"])
    dentro = validacion["observado"].between(validacion["inferior"], validacion["superior"])
    texto = (
        f"Pronóstico de {p['modelo'].iloc[0]}: cada medianoche de marzo y abril se pronosticó el "
        f"día siguiente solo con la historia anterior. En esas fechas, el intervalo del 80 % "
        f"cubrió el {porcentaje(dentro.mean(), 0)} de los valores observados. "
    )
    dia = f"{adelante['fecha'].min():%d/%m/%Y}"
    if clave == "lluvia":
        probabilidad = porcentaje(adelante["prob_lluvia"].iloc[0], 0)
        return texto + f"Para el {dia}, la probabilidad de lluvia es del {probabilidad}."
    return (
        texto
        + f"El tramo del {dia} es el pronóstico hacia adelante: aún no hay dato con qué compararlo."
    )


# ---------------------------------------------------------------- F4: anomalías
def vista_anomalias(anomalias, desde, hasta) -> None:
    st.subheader("¿Qué falló, cuándo y qué tan grave fue?")
    eventos = anomalias[
        (anomalias["inicio"] <= hasta + pd.Timedelta("1D")) & (anomalias["fin"] >= desde)
    ]
    eventos = eventos.assign(
        método=np.where(
            eventos["regla"].str.contains("MAD"), "modelo estadístico (MAD)", "regla determinista"
        ),
        estación=eventos["estación"].map(ESTACIONES),
        variable=eventos["variable"].map(NOMBRES).fillna(eventos["variable"]),
    )
    filtros = {
        "estación": "Estación",
        "tipo": "Tipo",
        "método": "Detectada por",
        "severidad": "Severidad",
    }
    columnas = st.columns(len(filtros))
    for columna, (campo, titulo) in zip(columnas, filtros.items()):
        opciones = sorted(eventos[campo].unique())
        elegidas = columna.multiselect(titulo, opciones, placeholder="Todas")
        if elegidas:
            eventos = eventos[eventos[campo].isin(elegidas)]

    c1, c2, c3 = st.columns(3)
    c1.metric("Eventos", f"{len(eventos):,}".replace(",", "."))
    c2.metric("Minutos marcados", f"{eventos['minutos marcados'].sum():,}".replace(",", "."))
    c3.metric(
        "Eventos de severidad alta", f"{(eventos['severidad'] == 'alta').sum():,}".replace(",", ".")
    )
    st.dataframe(
        eventos.sort_values("inicio", ascending=False)[
            [
                "inicio",
                "fin",
                "minutos marcados",
                "estación",
                "variable",
                "severidad",
                "tipo",
                "regla",
                "método",
                "bandera",
            ]
        ],
        hide_index=True,
        column_config={
            "inicio": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
            "fin": st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm"),
        },
    )
    st.download_button(
        "Descargar estos eventos (CSV)",
        eventos.to_csv(index=False).encode("utf-8"),
        file_name="anomalias_filtradas.csv",
        mime="text/csv",
    )
    st.caption(
        "Severidad: baja si es un evento físico real (el dato es bueno y se marca por interés); "
        "alta si es una falla o dura una hora o más; media en los demás casos. Ningún dato se "
        "borra: solo se marca."
    )


# ---------------------------------------------------------------- F5: relaciones
VERSIONES = {
    "Pearson, serie cruda": ("cruda", "Pearson"),
    "Pearson, sin ciclo diario (desestacionalizada)": ("sin ciclo diario", "Pearson"),
    "Pearson, diferencia de 24 h": ("diferencia de 24 h", "Pearson"),
    "Spearman, serie cruda": ("cruda", "Spearman"),
}


def vista_relaciones(correlaciones, cruzada) -> None:
    st.subheader("¿Qué variables se mueven juntas, y cuánto de eso es solo el ciclo del día?")
    version = st.radio("Correlación por hora calculada con", list(VERSIONES), horizontal=True)
    serie, medida = VERSIONES[version]
    c = correlaciones[(correlaciones["serie"] == serie) & (correlaciones["medida"] == medida)]
    matriz = c.pivot(index="variable 1", columns="variable 2", values="correlación")
    orden = list(dict.fromkeys(c["variable 1"]))
    matriz = matriz.loc[orden, orden]
    debajo = np.tril(np.ones(matriz.shape, dtype=bool), k=-1)  # solo bajo la diagonal: sin repetir
    z = matriz.where(debajo).iloc[1:, :-1]  # la primera fila y la última columna quedan vacías
    texto = z.map(lambda v: "" if pd.isna(v) else f"{v:.2f}".replace(".", ","))
    fig = go.Figure(
        go.Heatmap(
            z=z.to_numpy(),
            x=z.columns,
            y=z.index,
            zmin=-1,
            zmax=1,
            colorscale=[[0, "#D55E00"], [0.5, "#F2F2F2"], [1, AZUL]],
            text=texto.to_numpy(),
            texttemplate="%{text}",
            hovertemplate="%{y} y %{x}: %{z:.2f}<extra></extra>",
            colorbar={"title": "correlación", "tickvals": [-1, -0.5, 0, 0.5, 1]},
            xgap=2,
            ygap=2,
        )
    )
    estilo(fig, alto=430)
    fig.update_layout(hovermode="closest")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    mostrar(fig)
    st.caption(
        "Sin ciclo diario: a cada hora se le resta el promedio de esa hora del día, así que no "
        "cuenta la parte de la relación que solo viene de que las dos variables siguen al sol. "
        "La diferencia de 24 h compara cada hora con la misma hora del día anterior. Sin p-valores: "
        "las horas seguidas no son independientes."
    )

    st.markdown("**Correlación cruzada**: ¿cuánto tarda una variable en responder a otra?")
    par = st.selectbox("Par", list(dict.fromkeys(cruzada["par"])))
    x = cruzada[cruzada["par"] == par]
    unidad = "min" if "(min)" in par else "h"
    pico = x.loc[x["correlación"].abs().idxmax()]
    fig = go.Figure(
        go.Bar(
            x=x["rezago"],
            y=x["correlación"],
            marker={"color": AZUL},
            name="correlación",
            hovertemplate="rezago %{x} " + unidad + ": %{y:.2f}<extra></extra>",
        )
    )
    fig.add_annotation(
        x=pico["rezago"],
        y=pico["correlación"],
        text=f"máxima: {pico['rezago']:+.0f} {unidad}",
        showarrow=True,
        arrowhead=0,
        ay=-30,
    )
    estilo(fig, alto=300, titulo_y="correlación")
    fig.update_xaxes(title=f"rezago ({unidad}): positivo = la segunda variable responde después")
    mostrar(fig)
    with st.expander("Ver las tablas de correlación"):
        st.dataframe(matriz.round(2))
        st.dataframe(x, hide_index=True)


# ---------------------------------------------------------------- F6: ayuda
def vista_ayuda(series) -> None:
    ultima_hora = series["fecha_hora"].max()
    st.subheader("Cómo leer este tablero")
    st.markdown(f"""
**Para quién es.** Para quien coordina la red y el equipo de mantenimiento: muestra qué
estación necesita atención, desde cuándo y por qué, y cuánto confiar en sus datos.

**Fuente y actualización.** Extracciones de cuatro estaciones de SIATA con un registro por
minuto, del 1 de diciembre de 2025 al 30 de abril de 2026. Fecha de corte de los datos:
{ultima_hora:%d/%m/%Y} (hora local). Las tablas del tablero se regeneran con
`notebooks/05_tablero.ipynb` cuando llegan datos nuevos.
""")
    archivos = pd.DataFrame(
        [(v["archivo"], v["codigo"], v["filas"], v["sha256_inicio"]) for v in ARCHIVOS.values()],
        columns=["archivo", "código", "filas", "SHA-256 (inicio)"],
    )
    st.dataframe(archivos, hide_index=True)

    st.markdown(
        "**Variables.** El enunciado no trae diccionario: las unidades se reconstruyeron en la Tarea A."
    )
    st.dataframe(
        VARIABLES.reset_index().assign(estación=lambda d: d["estación"].map(ESTACIONES)),
        hide_index=True,
    )

    st.markdown("**Banderas de calidad por minuto** (esquema QARTOD, Tarea C)")
    st.dataframe(
        pd.DataFrame(
            [
                (1, "pasa", "pasó todas las reglas"),
                (3, "sospechoso", "una regla lo marcó; puede ser un evento real (revisar)"),
                (4, "falla", "valor imposible o error de configuración"),
                (9, "faltante", "no hay registro o el valor es un centinela (-999)"),
            ],
            columns=["bandera", "nombre", "qué significa"],
        ),
        hide_index=True,
    )

    st.markdown("**Códigos de calidad de SIATA**, inferidos de los datos (Tarea C, Celda 14)")
    st.dataframe(
        pd.DataFrame(
            [
                ("Meteorológica", 1511, "lluvia de 0,01 mm, el valor más pequeño", 1),
                ("Meteorológica", 154, "humedad de 100 %", 1),
                ("Meteorológica", 1567, "viento en calma (0 m/s)", 1),
                ("Pluviométrica", 1511, "vuelco en p1 sin vuelco en p2", 3),
                ("Pluviométrica", 1512, "vuelco en p2 sin vuelco en p1", 3),
                ("Pluviométrica", 151, "incluye los -999", 9),
                ("Pluviométrica", 2, "bloque continuo, con lluvia coherente con la 367", 3),
                ("Piranómetro", 1582, "radiación baja al amanecer y al atardecer", 3),
                ("Piranómetro", 1583, "radiación alta: todo lo que pasa de 1361 W/m²", 3),
                ("Nivel", 1504, "nivel negativo, solo en diciembre", 3),
                ("Nivel", 151, "nivel alto falso: bloques de días en unos 165 cm", 4),
                ("Nivel", 251, "como 151, solo en diciembre", 4),
                ("Nivel", 1502, "plausible, pero más alto y ruidoso que calidad 1", 3),
                ("Nivel", 2502, "sin hipótesis firme; casi todo en diciembre", 3),
                ("Nivel", 2, "sin hipótesis firme", 3),
            ],
            columns=["estación", "código", "qué parece significar", "bandera equivalente"],
        ),
        hide_index=True,
    )

    st.markdown("**Semáforo**")
    st.dataframe(
        pd.DataFrame(
            [
                (
                    "Completitud",
                    "registros con valor / registros esperados",
                    "≥ 95 %",
                    "< 80 %",
                    "95 % es el mínimo para calcular la lluvia de un día; con menos de 80 % falta una parte entera del día",
                ),
                (
                    "Validez",
                    "minutos que pasan todas las reglas / minutos con valor",
                    "≥ 98 %",
                    "< 90 %",
                    "las variables meteorológicas casi siempre superan el 99 %; con menos de 90 % hay más de 2,4 h dudosas al día",
                ),
                (
                    "Conformidad temporal",
                    "registros con fecha regular / registros",
                    "≥ 99,9 %",
                    "< 99 %",
                    "a lo sumo un registro irregular al día; con más de 14 el reloj falla de forma sistemática",
                ),
            ],
            columns=["indicador", "fórmula", "aceptable", "crítico", "por qué"],
        ),
        hide_index=True,
    )
    st.caption("Entre los dos umbrales, el estado es alerta.")

    st.markdown("""
**Limitaciones conocidas**
- El reloj del piranómetro va 5 horas adelantado: aquí ya está corregido. Por eso su archivo termina el 30 de abril a las 18:59, hora local.
- La meteorológica registra cerca de un tercio de la lluvia de la pluviométrica, aunque están en el mismo sitio: para cantidades, usar la pluviométrica.
- Las banderas salen de reglas automáticas: una bandera 3 puede ser un evento real (una noche sin viento, el borde de una nube). Un sensor que se desvía despacio dentro de lo plausible no se marca.
- El nivel no tiene norma de la OMM: sus umbrales salen de estos mismos datos, y el 4 de marzo cambia de comportamiento.
- La conformidad temporal no detecta un reloj corrido horas enteras; eso lo detecta la regla de radiación de noche.
- Con 5 meses de datos no hay ciclo anual: los pronósticos valen para días parecidos a los de marzo y abril de 2026.
- La dirección del viento en calma (velocidad cercana a 0) no tiene sentido físico, y el norte aparece como 0 y como 360.
""")


# ---------------------------------------------------------------- página
def main() -> None:
    st.set_page_config(page_title="Calidad de datos de la red", layout="wide")
    diarios = leer("indicadores_diarios", ("fecha",))
    series = leer("series_por_hora", ("fecha_hora",))
    pronosticos = leer("pronosticos", ("fecha", "origen"))
    anomalias = leer("anomalias", ("inicio", "fin"))
    correlaciones, cruzada = leer("correlaciones"), leer("correlacion_cruzada")

    st.title("Calidad de datos de la red de estaciones")
    primero, ultimo = diarios["fecha"].min().date(), diarios["fecha"].max().date()
    with st.sidebar:
        st.header("Periodo")
        rango = st.date_input(
            "Fechas",
            value=(primero, ultimo),
            min_value=primero,
            max_value=ultimo,
            format="DD/MM/YYYY",
        )
        st.caption(
            "El periodo aplica a todas las pestañas, salvo Relaciones, que usa todo el periodo."
        )
    if len(rango) < 2:
        st.info("Elige también la fecha final del periodo.")
        st.stop()
    desde, hasta = pd.Timestamp(rango[0]), pd.Timestamp(rango[1])

    salud, serie, anomalia, relacion, ayuda = st.tabs(
        ["Salud de la red", "Series de tiempo", "Anomalías", "Relaciones", "Ayuda"]
    )
    with salud:
        vista_salud(diarios, desde, hasta)
    with serie:
        vista_series(series, pronosticos, desde, hasta)
    with anomalia:
        vista_anomalias(anomalias, desde, hasta)
    with relacion:
        vista_relaciones(correlaciones, cruzada)
    with ayuda:
        vista_ayuda(series)


main()
