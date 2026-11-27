"""Definiciones y cálculos reproducibles de la etapa de métricas AE4."""

# Cómo se lee: importamos pandas para procesar DataFrames.
# Para qué sirve: todas las métricas parten de las tablas reales de AE3.
import pandas as pd

# Cómo se lee: asociamos nombres comprensibles y unidades a cada medición.
# Para qué sirve: la persona que consulta la aplicación sabe qué está comparando.
VARIABLES_NUMERICAS = {
    "age": ("Edad", "años"),
    "creatinine_phosphokinase_concentration_in_blood": ("Creatina fosfoquinasa (CPK)", "mcg/L"),
    "heart_ejection_fraction": ("Fracción de eyección", "%"),
    "platelets_concentration_in_blood": ("Plaquetas", "kiloplaquetas/mL, según documentación de origen"),
    "serum_creatinine_concentration_in_blood": ("Creatinina sérica", "mg/dL"),
    "serum_sodium_concentration_in_blood": ("Sodio sérico", "mEq/L"),
    "days_in_study": ("Tiempo de seguimiento", "días"),
}

# Cómo se lee: fijamos el orden con que se muestran los resultados de los grupos.
# Para qué sirve: los gráficos conservan una lectura coherente de principio a fin.
ORDEN_ESTADOS = ["No registró muerte", "Registró muerte"]
ORDEN_EDAD = ["<50", "50-59", "60-69", "70-79", "80+"]
ORDEN_CONDICIONES = ["0 condiciones", "1 condición", "2 o 3 condiciones"]


# Cómo se lee: definimos una función que obtiene las tres cifras de apertura.
# Para qué sirve: muestra el tamaño de la base y sus dos grupos sin recalcularlos a mano.
def resumen_general(tabla_estado: pd.DataFrame) -> dict[str, float]:
    """Calcula tamaño del conjunto, distribución y proporción observada."""
    # Cómo se lee: construimos un índice a partir de la etiqueta de seguimiento.
    # Para qué sirve: evitamos suponer que los estados siempre aparecen en el mismo orden.
    serie = tabla_estado.set_index("estado_seguimiento")["registros"]
    total = int(serie.sum())
    sin_evento = int(serie["No registró muerte"])
    con_evento = int(serie["Registró muerte"])

    # Cómo se lee: convertimos los conteos en participaciones sobre la base total.
    # Para qué sirve: expresamos la distribución sin llamarla tasa de riesgo poblacional.
    return {
        "total": total,
        "sin_evento": sin_evento,
        "con_evento": con_evento,
        "pct_sin_evento": 100 * sin_evento / total,
        "pct_con_evento": 100 * con_evento / total,
    }


# Cómo se lee: escogemos una variable clínica o demográfica para el gráfico P2.
# Para qué sirve: el usuario explora media, mediana y dispersión por estado.
def preparar_cuantitativa(tabla: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Selecciona una variable preservando medias, medianas y tamaños de AE3."""
    # Cómo se lee: solo aceptamos columnas expresamente documentadas.
    # Para qué sirve: evitamos que una entrada inesperada produzca un resultado ambiguo.
    if variable not in VARIABLES_NUMERICAS:
        raise ValueError(f"Variable no documentada: {variable}")

    # Cómo se lee: filtramos las dos filas de la variable requerida.
    # Para qué sirve: cada gráfico utiliza exactamente los grupos de su misma medida.
    resultado = tabla.loc[tabla["variable"] == variable].copy()
    if len(resultado) != 2:
        raise ValueError(f"Se esperaban dos estados para {variable}.")

    # Cómo se lee: creamos una categoría ordenada para presentar los estados.
    # Para qué sirve: facilita la comparación en el mismo orden en la aplicación.
    resultado["estado_seguimiento"] = pd.Categorical(
        resultado["estado_seguimiento"], categories=ORDEN_ESTADOS, ordered=True
    )
    return resultado.sort_values("estado_seguimiento")


# Cómo se lee: preparamos las frecuencias P3 para una comparación homogénea.
# Para qué sirve: todas las barras usarán un denominador explícito dentro de cada grupo.
def preparar_binarias(tabla: pd.DataFrame) -> pd.DataFrame:
    """Devuelve prevalencias descriptivas de los indicadores codificados como 1."""
    resultado = tabla.copy()
    # Cómo se lee: recalculamos el porcentaje sobre el tamaño del grupo.
    # Para qué sirve: comprobamos que el porcentaje no use el total de 299 por error.
    resultado["pct_verificado"] = (
        100 * resultado["registros_con_indicador_1"] / resultado["n_grupo"]
    )
    assert ((resultado["pct_verificado"] - resultado["porcentaje_en_grupo"]).abs() < 0.011).all()
    return resultado


# Cómo se lee: preparamos porcentajes por categoría de edad o condiciones.
# Para qué sirve: la base de cada proporción es el total de esa misma categoría.
def preparar_categorias(tabla: pd.DataFrame, orden: list[str], columna: str) -> pd.DataFrame:
    """Comprueba los denominadores y conserva el orden interpretativo."""
    resultado = tabla.copy()
    resultado["porcentaje_calculado"] = (
        100 * resultado["muertes_registradas"] / resultado["total_registros"]
    )
    assert ((resultado["porcentaje_calculado"] - resultado["porcentaje_con_muerte_registrada"]).abs() < 0.011).all()
    resultado[columna] = pd.Categorical(resultado[columna], categories=orden, ordered=True)
    return resultado.sort_values(columna)
