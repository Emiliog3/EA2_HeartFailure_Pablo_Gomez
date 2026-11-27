"""Aplicación AE4: métricas y visualización de registros de insuficiencia cardíaca.

Proyecto Integrador III — IU Digital de Antioquia.
Docente: Andrés Felipe Callejas Jaramillo.
Estudiante: Pablo Emilio Gómez Gómez.

Esta aplicación presenta resultados descriptivos calculados en AE3. No realiza
pronósticos clínicos ni sustituye la interpretación de profesionales de salud.
"""

# BLOQUE 1. Herramientas principales.
# Cómo se lee: importamos Path para construir rutas independientes del equipo.
# Para qué sirve: la aplicación puede iniciarse desde Visual Studio Code o la nube.
from pathlib import Path

# Cómo se lee: importamos sys para incluir la carpeta de nuestros módulos.
# Para qué sirve: hace posible encontrar los archivos de código de AE4.
import sys

# Cómo se lee: importamos pandas para presentar y exportar tablas.
# Para qué sirve: evita utilizar resultados escritos manualmente en la interfaz.
import pandas as pd

# Cómo se lee: importamos Plotly Express para crear visualizaciones interactivas.
# Para qué sirve: permite comparar resultados con etiquetas y escalas precisas.
import plotly.express as px

# Cómo se lee: importamos Plotly Graph Objects para personalizar barras y etiquetas.
# Para qué sirve: prepara gráficos claros durante una presentación de diez minutos.
import plotly.graph_objects as go

# Cómo se lee: importamos Streamlit con el alias st.
# Para qué sirve: construye la aplicación web y sus controles de navegación.
import streamlit as st

# BLOQUE 2. Acceso a nuestros módulos.
# Cómo se lee: obtenemos la carpeta donde está ubicado app.py.
# Para qué sirve: no dependemos del directorio actual de la terminal.
CARPETA_AE4 = Path(__file__).resolve().parent

# Cómo se lee: incluimos la carpeta AE4 en la búsqueda de módulos Python.
# Para qué sirve: importa el paquete src tanto localmente como desde GitHub.
sys.path.insert(0, str(CARPETA_AE4))

# Cómo se lee: importamos la carga y las comprobaciones definidas en datos.py.
# Para qué sirve: todas las pantallas consultan la misma información validada.
from src.datos import cargar_tablas, comparar_con_ae3

# Cómo se lee: importamos las métricas y catálogos explicados en metricas.py.
# Para qué sirve: separa los cálculos de la presentación de gráficos.
from src.metricas import (
    VARIABLES_NUMERICAS, ORDEN_EDAD, ORDEN_CONDICIONES, ORDEN_ESTADOS,
    resumen_general, preparar_cuantitativa, preparar_binarias,
    preparar_categorias,
)

# BLOQUE 3. Configuración visual y carga reproducible.
# Cómo se lee: fijamos título, ícono y distribución de la página.
# Para qué sirve: mejora la legibilidad en un computador y en proyección de clase.
st.set_page_config(
    page_title="Proyecto Integrador III | Analítica descriptiva",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Cómo se lee: guardamos el texto metodológico que debe permanecer visible.
# Para qué sirve: recuerda que el estudio no estima causalidad ni riesgo individual.
ADVERTENCIA = (
    "Estos resultados describen exclusivamente los 299 registros históricos "
    "del conjunto seleccionado. Los porcentajes no son tasas poblacionales, "
    "ni prueban causas, diagnósticos o pronósticos individuales."
)

# Cómo se lee: almacenamos las tablas en caché mientras los archivos no cambian.
# Para qué sirve: evita volver a leer cinco CSV con cada interacción de la página.
@st.cache_data(show_spinner=False)
def obtener_datos():
    # Cómo se lee: cargamos las cinco tablas y conservamos su procedencia.
    # Para qué sirve: visualizamos exactamente los resultados documentados en AE3.
    return cargar_tablas()


# Cómo se lee: intentamos abrir las tablas antes de dibujar los indicadores.
# Para qué sirve: ofrece un error comprensible si alguien olvida copiar los CSV.
try:
    tablas, carpeta_datos = obtener_datos()
except (OSError, ValueError, AssertionError, KeyError) as error:
    st.error("No fue posible validar las tablas de AE3. Revise las rutas y los CSV del proyecto.")
    st.exception(error)
    st.stop()

# Cómo se lee: construimos los indicadores globales a partir de P1.
# Para qué sirve: las cifras de portada se mantienen vinculadas a los datos.
resumen = resumen_general(tablas["estado"])

# Cómo se lee: definimos una paleta constante para los dos estados del seguimiento.
# Para qué sirve: evita cambiar el significado de un color entre los gráficos.
COLORES = {"No registró muerte": "#247C9B", "Registró muerte": "#C65B46"}

# BLOQUE 4. Títulos y menú lateral.
# Cómo se lee: presentamos el nombre completo del proyecto, sin confundirlo con otras materias.
# Para qué sirve: identifica la actividad, la institución y el enfoque analítico.
st.title("Proyecto Integrador III · Analítica de Datos")
st.caption("AE4 · Métricas y visualización | IU Digital de Antioquia | Pablo Emilio Gómez Gómez")
st.markdown("### Caracterización descriptiva de registros de pacientes con insuficiencia cardíaca")

# Cómo se lee: creamos las opciones de navegación del panel izquierdo.
# Para qué sirve: permite dedicar la demostración a una pregunta por vez.
secciones = [
    "Inicio y necesidad",
    "P1 · Desenlace registrado",
    "P2 · Variables cuantitativas",
    "P3 · Indicadores binarios",
    "P4 · Grupos de edad",
    "P5 · Condiciones registradas",
    "Calidad, conclusiones y descargas",
]

# Cómo se lee: mostramos una selección única para las siete secciones.
# Para qué sirve: la exposición avanza ordenadamente sin perder el contexto.
with st.sidebar:
    st.markdown("## Explorar resultados")
    pagina = st.radio("Sección", secciones, label_visibility="collapsed")
    st.divider()
    st.caption("Fuente: mstz/heart_failure · configuración death · split train")
    st.caption("299 registros · 13 variables originales · 19 tras AE3")
    st.caption("Preparación: AE3 | Visualización: AE4")
    st.info("Los datos proceden de un conjunto clínico histórico; esta aplicación no es una herramienta de atención médica.")

# Cómo se lee: mostramos una advertencia común para todas las pantallas.
# Para qué sirve: mantiene el alcance ético y estadístico del ejercicio.
st.caption(ADVERTENCIA)

# BLOQUE 5. Función pequeña para descargar resultados comprobados.
# Cómo se lee: declaramos un botón reutilizable que transforma la tabla a CSV.
# Para qué sirve: facilita al docente revisar los mismos números de la aplicación.
def descargar(
    tabla: pd.DataFrame,
    nombre: str,
    etiqueta: str = "Descargar la tabla de esta pregunta (CSV)",
) -> None:
    # Cómo se lee: escribimos el DataFrame en CSV sin su índice interno.
    # Para qué sirve: mantiene la estructura original y las etiquetas legibles.
    contenido = tabla.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        etiqueta,
        data=contenido,
        file_name=nombre,
        mime="text/csv",
        key=f"descarga_{nombre}",
    )


# BLOQUE 6. Pantalla inicial.
# Cómo se lee: mostramos el problema analítico, el conjunto y el alcance.
# Para qué sirve: conecta la aplicación con la ideación documentada en EA2.
if pagina == "Inicio y necesidad":
    st.subheader("Necesidad que orienta el proyecto")
    st.write(
        "Un equipo universitario requiere comprender la composición de registros "
        "históricos de personas con insuficiencia cardíaca y comparar las variables "
        "disponibles según la presencia o ausencia de muerte registrada durante el "
        "seguimiento. Se trata de un escenario académico, no de una institución "
        "asistencial ni de una muestra de Bogotá o Colombia."
    )
    st.markdown(
        "**Pregunta central:** ¿Cómo se caracterizan y qué diferencias descriptivas "
        "se observan en las variables demográficas, clínicas y de estilo de vida "
        "disponibles entre los pacientes que registraron y los que no registraron "
        "muerte durante el seguimiento?"
    )

    # Cómo se lee: distribuimos cuatro tarjetas basadas en los conteos validados.
    # Para qué sirve: sintetiza la base de trabajo antes de entrar a las preguntas.
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registros analizados", f"{resumen['total']:,}")
    c2.metric("Variables originales", "13")
    c3.metric("Sin muerte registrada", f"{resumen['sin_evento']} · {resumen['pct_sin_evento']:.2f} %")
    c4.metric("Con muerte registrada", f"{resumen['con_evento']} · {resumen['pct_con_evento']:.2f} %")

    st.markdown("#### Ruta de trabajo y respuestas")
    st.markdown(
        "**EA1:** carga desde Hugging Face y transformaciones iniciales.  "
        "\n**EA2:** formulación de la necesidad y reconocimiento de 299 × 13.  "
        "\n**AE3:** controles de calidad, seis variables derivadas y cinco tablas.  "
        "\n**AE4:** indicadores, visualizaciones, interpretación y comunicación."
    )
    st.info(
        "Se trabajan cinco preguntas operativas: distribución del desenlace; "
        "comparación de variables cuantitativas; indicadores binarios; grupos "
        "de edad; y número de condiciones registradas."
    )
    st.write(
        "**Fuente documentada:** Hugging Face `mstz/heart_failure`, "
        "configuración `death`, split `train`; conjunto subyacente "
        "Heart Failure Clinical Records de UCI, asociado al estudio de Chicco y Jurman (2020)."
    )

# BLOQUE 7. Primera pregunta: distribución del desenlace.
# Cómo se lee: contamos y graficamos los dos grupos de seguimiento.
# Para qué sirve: responde cuántos registros corresponden a cada estado.
elif pagina == "P1 · Desenlace registrado":
    st.subheader("P1. ¿Cómo se distribuye el desenlace registrado durante el seguimiento?")
    st.write("**Métrica:** n de registros por estado; porcentaje = n del estado / 299 × 100. **Unidad:** registros y %. ")
    a, b = st.columns(2)
    a.metric("No registró muerte", f"{resumen['sin_evento']} registros", f"{resumen['pct_sin_evento']:.2f} %", delta_color="off")
    b.metric("Registró muerte", f"{resumen['con_evento']} registros", f"{resumen['pct_con_evento']:.2f} %", delta_color="off")

    # Cómo se lee: construimos barras con la tabla de resultados de AE3.
    # Para qué sirve: presenta tamaño y proporción sin ocultar los denominadores.
    fig = px.bar(
        tablas["estado"], x="estado_seguimiento", y="registros",
        color="estado_seguimiento", color_discrete_map=COLORES,
        text="registros", custom_data=["porcentaje"],
        title="Registros según el desenlace documentado",
        labels={"estado_seguimiento": "Estado durante el seguimiento", "registros": "Número de registros"},
    )
    fig.update_layout(showlegend=False, yaxis_range=[0, 230])
    # Cómo se lee: mostrar el conteo y el porcentaje de cada barra.
    # Para qué sirve: conocer ambos valores sin utilizar el cursor.
    fig.update_traces(
        texttemplate="%{y:.0f} (%{customdata[0]:.2f} %)",
        textposition="outside",
        textfont_size=14,
        cliponaxis=False,
        hovertemplate="%{x}<br>%{y} registros<br>%{customdata[0]:.2f} %<extra></extra>",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.success("**Respuesta:** 203 de 299 registros (67,89 %) no documentan muerte; 96 (32,11 %) sí la registran.")
    st.write("**Utilidad:** dimensiona los grupos que se comparan en las demás preguntas. **Limitación:** esta distribución no es una tasa poblacional ni considera tiempos de seguimiento uniformes.")
    descargar(tablas["estado"], "AE4_P1_estado_seguimiento.csv")

# BLOQUE 8. Segunda pregunta: distribuciones cuantitativas.
# Cómo se lee: seleccionamos una de las siete variables numéricas disponibles.
# Para qué sirve: compara media y mediana por grupo sin alterar las unidades.
elif pagina == "P2 · Variables cuantitativas":
    st.subheader("P2. ¿Qué diferencias descriptivas aparecen en las mediciones cuantitativas?")
    st.write("**Métricas:** n, media, mediana, desviación estándar, cuartiles y rango observado por estado. **Unidad:** depende de la variable elegida.")
    opciones = list(VARIABLES_NUMERICAS)
    variable = st.selectbox(
        "Variable de interés", options=opciones, index=2,
        format_func=lambda codigo: f"{VARIABLES_NUMERICAS[codigo][0]} ({VARIABLES_NUMERICAS[codigo][1]})",
    )
    etiqueta, unidad = VARIABLES_NUMERICAS[variable]
    elegida = preparar_cuantitativa(tablas["cuantitativas"], variable)

    # Cómo se lee: cada barra representa la mediana calculada por AE3.
    # Para qué sirve: las comparaciones siguen siendo explícitamente descriptivas.
    fig = px.bar(
        elegida, x="estado_seguimiento", y="mediana", color="estado_seguimiento",
        color_discrete_map=COLORES, text="mediana",
        title=f"{etiqueta}: mediana observada por estado",
        labels={"estado_seguimiento": "Estado durante el seguimiento", "mediana": f"Mediana ({unidad})"},
    )
    fig.update_layout(showlegend=False, yaxis_rangemode="tozero")
    # Cómo se lee: presentar la mediana con dos decimales y su unidad.
    # Para qué sirve: interpretar cada variable en su escala original.
    fig.update_traces(
        texttemplate="%{text:,.2f} " + unidad,
        textposition="outside",
        textfont_size=14,
        cliponaxis=False,
    )
    st.plotly_chart(fig, use_container_width=True)
    columnas = ["estado_seguimiento", "n", "media", "mediana", "desviacion_estandar", "q1", "q3", "minimo", "maximo"]
    st.dataframe(elegida[columnas], hide_index=True, use_container_width=True)
    med = dict(zip(elegida["estado_seguimiento"].astype(str), elegida["mediana"]))
    st.success(
        f"**Respuesta:** la mediana de {etiqueta.lower()} es {med[ORDEN_ESTADOS[0]]:,.2f} {unidad} "
        f"entre los registros sin muerte documentada y {med[ORDEN_ESTADOS[1]]:,.2f} {unidad} "
        "en los registros con muerte documentada."
    )
    st.write("**Utilidad:** permite reconocer contrastes que pueden orientar una exploración académica posterior. **Limitación:** las cifras no estiman efectos clínicos ni ajustan por otros factores; los tiempos de seguimiento son desiguales.")
    descargar(elegida, f"AE4_P2_{variable}.csv")

# BLOQUE 9. Tercera pregunta: indicadores binarios.
# Cómo se lee: representamos cada condición dentro de su propio grupo de seguimiento.
# Para qué sirve: no confundimos un porcentaje dentro del grupo con un total poblacional.
elif pagina == "P3 · Indicadores binarios":
    st.subheader("P3. ¿Cómo se distribuyen las características binarias entre ambos estados?")
    st.write("**Métrica:** porcentaje con indicador igual a 1 = registros con indicador / n del estado × 100. **Unidad:** % dentro de cada grupo.")
    datos = preparar_binarias(tablas["binarias"])
    # Cómo se lee: ubicamos indicadores en vertical y porcentajes en el eje horizontal.
    # Para qué sirve: los nombres clínicos largos permanecen legibles en la exposición.
    fig = px.bar(
        datos, y="indicador", x="porcentaje_en_grupo", orientation="h",
        text="porcentaje_en_grupo",
        color="estado_seguimiento", barmode="group", color_discrete_map=COLORES,
        labels={"indicador": "Indicador registrado", "porcentaje_en_grupo": "Porcentaje dentro del grupo (%)", "estado_seguimiento": "Estado"},
        title="Indicadores binarios registrados: comparación dentro de cada estado",
        hover_data=["registros_con_indicador_1", "n_grupo"],
    )
    # Cómo se lee: configurar el eje porcentual entre cero y cien.
    # Para qué sirve: comparar las condiciones bajo la misma escala.
    fig.update_layout(
        xaxis_range=[0, 100],
        legend_title_text="Estado",
        height=550,
    )

    # Cómo se lee: mostrar cada porcentaje al final de su barra.
    # Para qué sirve: facilitar la lectura durante la sustentación.
    fig.update_traces(
        texttemplate="%{text:.2f} %",
        textposition="outside",
        textfont_size=13,
        cliponaxis=False,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        datos[["indicador", "estado_seguimiento", "registros_con_indicador_1", "n_grupo", "porcentaje_en_grupo"]],
        hide_index=True, use_container_width=True,
    )
    st.success(
        "**Respuesta:** por ejemplo, la anemia aparece en el 40,89 % del grupo sin muerte registrada "
        "y en el 47,92 % del grupo con muerte registrada; la presión arterial alta, "
        "en 32,51 % y 40,62 %, respectivamente."
    )
    st.write("**Utilidad:** identifica diferencias de composición de los grupos. **Limitación:** estas proporciones no demuestran que una condición explique el desenlace; no hay control de confusión ni equivalencia de seguimiento.")
    descargar(datos, "AE4_P3_indicadores_binarios.csv")

# BLOQUE 10. Cuarta pregunta: grupos de edad.
# Cómo se lee: contamos el evento registrado dentro de rangos descriptivos de edad.
# Para qué sirve: cada porcentaje conserva su denominador y tamaño de grupo.
elif pagina == "P4 · Grupos de edad":
    st.subheader("P4. ¿Cómo varía la proporción observada del evento por grupo de edad?")
    st.write("**Métrica:** registros con muerte documentada / total de registros del grupo etario × 100. **Unidad:** %; se acompaña de n.")
    datos = preparar_categorias(tablas["edad"], ORDEN_EDAD, "grupo_edad")
    fig = px.bar(
        datos, x="grupo_edad", y="porcentaje_con_muerte_registrada",
        text="porcentaje_con_muerte_registrada",
        color="grupo_edad", color_discrete_sequence=["#27778f"],
        title="Porcentaje con muerte documentada dentro de cada grupo de edad",
        labels={"grupo_edad": "Grupo de edad (años)", "porcentaje_con_muerte_registrada": "Porcentaje del grupo (%)"},
        hover_data=["muertes_registradas", "total_registros"],
    )
    fig.update_layout(showlegend=False, yaxis_range=[0, 100])
    # Cómo se lee: mostrar el porcentaje encima de cada barra.
    # Para qué sirve: mantener visibles las diferencias entre grupos.
    fig.update_traces(
        texttemplate="%{text:.2f} %",
        textposition="outside",
        textfont_size=14,
        cliponaxis=False,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(datos.drop(columns="porcentaje_calculado"), hide_index=True, use_container_width=True)
    st.success(
        "**Respuesta:** se registraron 11 eventos entre 47 personas menores de 50 años (23,40 %) "
        "y 18 entre 25 personas de 80 años o más (72,00 %). Se trata de proporciones observadas "
        "dentro de grupos de tamaño distinto."
    )
    st.write("**Utilidad:** orienta qué grupos ameritan una revisión descriptiva más detallada. **Limitación:** los cortes no son umbrales clínicos, el grupo de 80+ tiene 25 registros y no existe ajuste por duración de seguimiento u otras variables.")
    descargar(datos.drop(columns="porcentaje_calculado"), "AE4_P4_grupos_edad.csv")

# BLOQUE 11. Quinta pregunta: conteo de condiciones registradas.
# Cómo se lee: organizamos los registros según 0, 1 o 2–3 condiciones.
# Para qué sirve: compara distribuciones sin presentar el conteo como escala clínica.
elif pagina == "P5 · Condiciones registradas":
    st.subheader("P5. ¿Cómo se distribuye el desenlace según el número de condiciones registradas?")
    st.write("**Métrica:** proporción con muerte registrada = eventos / total del grupo de condiciones × 100. **Unidad:** %. Condiciones sumadas: anemia, diabetes e hipertensión registradas.")
    datos = preparar_categorias(tablas["condiciones"], ORDEN_CONDICIONES, "nivel_condiciones_registradas")
    fig = px.bar(
        datos, x="nivel_condiciones_registradas", y="porcentaje_con_muerte_registrada",
        text="porcentaje_con_muerte_registrada", color="nivel_condiciones_registradas",
        color_discrete_sequence=["#27778f", "#3D8E88", "#B87442"],
        title="Porcentaje con muerte documentada por número de condiciones",
        labels={"nivel_condiciones_registradas": "Condiciones registradas", "porcentaje_con_muerte_registrada": "Porcentaje dentro del grupo (%)"},
        hover_data=["muertes_registradas", "total_registros"],
    )
    fig.update_layout(showlegend=False, yaxis_range=[0, 100])
    # Cómo se lee: mostrar el porcentaje encima de cada barra.
    # Para qué sirve: mantener visibles las diferencias entre grupos.
    fig.update_traces(
        texttemplate="%{text:.2f} %",
        textposition="outside",
        textfont_size=14,
        cliponaxis=False,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(datos.drop(columns="porcentaje_calculado"), hide_index=True, use_container_width=True)
    st.success(
        "**Respuesta:** el evento aparece en 19/67 registros sin condiciones (28,36 %), "
        "35/122 con una condición (28,69 %) y 42/110 con dos o tres condiciones (38,18 %)."
    )
    st.write("**Utilidad:** permite comparar composiciones según tres indicadores disponibles. **Limitación:** el conteo omite otras condiciones, no equivale a una escala de comorbilidad y no demuestra causalidad.")
    descargar(datos.drop(columns="porcentaje_calculado"), "AE4_P5_condiciones.csv")

# BLOQUE 12. Conclusiones, transparencia y descarga integral.
# Cómo se lee: cerramos con hallazgos comprobados, recomendaciones y límites.
# Para qué sirve: cumple el último componente de la presentación e informe.
else:
    st.subheader("Conclusiones, recomendaciones y control de calidad")
    st.markdown(
        "**Conclusión 1.** En el conjunto se documentaron 96 eventos entre 299 registros; "
        "no debe extrapolarse este porcentaje a una población general.\n\n"
        "**Conclusión 2.** Se observan diferencias descriptivas entre los grupos en edad, "
        "fracción de eyección, creatinina sérica y duración de seguimiento.\n\n"
        "**Conclusión 3.** La representación por edad muestra proporciones diferentes "
        "según el grupo, pero esos cortes y resultados no son clínicamente predictivos.\n\n"
        "**Conclusión 4.** El conteo simple de tres condiciones es útil para organizar "
        "los registros, no para construir un índice clínico."
    )
    st.markdown(
        "**Recomendaciones:** conservar la trazabilidad entre AE3 y AE4; explicitar los denominadores; "
        "presentar mediana y dispersión cuando corresponda; e incorporar en estudios futuros "
        "diseños adecuados para analizar duración del seguimiento y posibles factores de confusión."
    )
    st.warning(
        "**Limitaciones:** conjunto pequeño y específico; registros históricos; "
        "ausencia de representatividad colombiana; seguimiento no homogéneo; "
        "variables disponibles restringidas; agrupaciones descriptivas; imposibilidad "
        "de establecer asociaciones ajustadas, causalidad o pronósticos individuales."
    )

    # Cómo se lee: mostramos los controles que ya fueron generados por AE3.
    # Para qué sirve: el docente puede revisar qué se comprobó y qué no se alteró.
    calidad = CARPETA_AE4 / "datos" / "control_calidad.csv"
    if calidad.exists():
        st.markdown("#### Evidencias de calidad registradas en AE3")
        st.dataframe(pd.read_csv(calidad), hide_index=True, use_container_width=True)
    diferencias = comparar_con_ae3()
    if diferencias and diferencias != ["Las tablas de AE3 no están al lado de AE4; se usa el respaldo íntegro incluido."]:
        st.error("Existen diferencias entre AE3 y AE4: " + ", ".join(diferencias))
    elif not diferencias:
        st.success("Coincidencia comprobada: las cinco tablas de AE4 son iguales a las del directorio AE3/resultados.")
    else:
        st.info(diferencias[0])

    # Cómo se lee: exponemos la ruta exacta utilizada para cada visualización.
    # Para qué sirve: facilita auditar la procedencia y reproducir todo el trabajo.
    st.caption(f"Carpeta de resultados cargada: {carpeta_datos}")
    st.markdown("#### Descargas independientes de las cinco preguntas")
    # Identificamos cada pregunta con un nombre comprensible.
    nombres_descarga = {
        "estado": "P1 - Desenlace registrado",
        "cuantitativas": "P2 - Variables cuantitativas",
        "binarias": "P3 - Indicadores binarios",
        "edad": "P4 - Grupos de edad",
        "condiciones": "P5 - Condiciones registradas",
    }

    # Recorremos las tablas y generamos su botón correspondiente.
    for clave, tabla in tablas.items():
        descargar(
            tabla,
            f"AE4_{clave}.csv",
            f"Descargar {nombres_descarga[clave]} (CSV)",
        )
    st.markdown(
        "**Referencias principales:** UCI Heart Failure Clinical Records; "
        "Hugging Face `mstz/heart_failure`; Chicco y Jurman (2020). "
        "El informe final en PDF integra referencias y metodología."
    )

# Cómo se lee: cerramos con un pie de página común a toda la aplicación.
# Para qué sirve: identifica el responsable académico y la versión de los resultados.
st.divider()
st.caption("Proyecto Integrador III · AE4 | Datos y resultados preparados en AE3 (noviembre de 2026) | Elaboración académica en Python y Streamlit")
