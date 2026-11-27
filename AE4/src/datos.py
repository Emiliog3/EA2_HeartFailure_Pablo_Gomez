"""Localiza las tablas de AE3, las lee y revisa su coherencia.

El procesamiento principal permanece en AE3. Esta etapa consume resultados
preparados para no recalcularlos de otra manera ni cambiar su significado.
"""

# Cómo se lee: importamos una herramienta para construir rutas de archivos.
# Para qué sirve: permite ejecutar el proyecto en Windows y en Streamlit Cloud.
from pathlib import Path

# Cómo se lee: importamos pandas bajo el nombre corto pd.
# Para qué sirve: nos permite leer cada tabla CSV como un DataFrame.
import pandas as pd

# Cómo se lee: reunimos los nombres de las tablas que responden P1 a P5.
# Para qué sirve: impide olvidar una pregunta en la carga de la aplicación.
TABLAS = {
    "estado": "tabla_01_estado_seguimiento.csv",
    "cuantitativas": "tabla_02_cuantitativas_por_estado.csv",
    "binarias": "tabla_03_binarias_por_estado.csv",
    "edad": "tabla_04_grupo_edad_por_estado.csv",
    "condiciones": "tabla_05_condiciones_registradas_por_estado.csv",
}


# Cómo se lee: declaramos una función que propone dos ubicaciones posibles.
# Para qué sirve: da prioridad a AE3 si existe dentro del mismo repositorio.
def carpetas_de_resultados() -> list[Path]:
    """Primero busca AE3 en GitHub y después la copia de continuidad de AE4."""
    # Cómo se lee: localizamos la carpeta en la que se encuentra este archivo.
    # Para qué sirve: evita depender de la carpeta que esté abierta en la consola.
    carpeta_actual = Path(__file__).resolve().parent

    # Cómo se lee: subimos hasta la raíz del proyecto que contiene la carpeta AE4.
    # Para qué sirve: encontramos AE3 tanto en VS Code como en Streamlit Cloud.
    raiz_repositorio = carpeta_actual.parents[1]

    # Cómo se lee: devolvemos primero los resultados originales y luego el respaldo.
    # Para qué sirve: la aplicación funciona incluso antes de integrar AE4 en GitHub.
    return [raiz_repositorio / "AE3" / "resultados", carpeta_actual.parent / "datos"]


# Cómo se lee: declaramos una función de carga para las cinco preguntas.
# Para qué sirve: centraliza lectura y comprobaciones de los datos utilizados.
def cargar_tablas() -> tuple[dict[str, pd.DataFrame], str]:
    """Entrega las cinco tablas y el nombre de la carpeta de procedencia."""
    # Cómo se lee: recorremos las ubicaciones en el orden definido anteriormente.
    # Para qué sirve: no mezclamos tablas procedentes de carpetas diferentes.
    for carpeta in carpetas_de_resultados():
        # Cómo se lee: verificamos que los cinco CSV estén presentes.
        # Para qué sirve: evitamos construir gráficos a partir de un paquete incompleto.
        if all((carpeta / nombre).is_file() for nombre in TABLAS.values()):
            # Cómo se lee: leemos cada CSV con codificación UTF-8.
            # Para qué sirve: conservamos las etiquetas españolas y los números originales.
            tablas = {
                clave: pd.read_csv(carpeta / nombre, encoding="utf-8")
                for clave, nombre in TABLAS.items()
            }

            # Cómo se lee: llamamos a los controles de consistencia.
            # Para qué sirve: los errores de los CSV no terminan convertidos en gráficos.
            validar_tablas(tablas)

            # Cómo se lee: entregamos las tablas y una ruta legible.
            # Para qué sirve: permite registrar la procedencia dentro de la aplicación.
            return tablas, str(carpeta)

    # Cómo se lee: detenemos la ejecución si no encontramos todas las tablas.
    # Para qué sirve: señala una instalación incompleta en lugar de mostrar cifras inventadas.
    raise FileNotFoundError("No se encontraron las cinco tablas de AE3 ni su respaldo de AE4.")


# Cómo se lee: declaramos una validación cruzada de los resultados.
# Para qué sirve: comprueba que todas las preguntas trabajan con 299 registros.
def validar_tablas(tablas: dict[str, pd.DataFrame]) -> None:
    """Comprueba denominadores, distribuciones y correspondencias entre tablas."""
    # Cómo se lee: extraemos la tabla de estados y comprobamos su estructura.
    # Para qué sirve: el denominador común es el punto de partida de toda la analítica.
    estado = tablas["estado"]
    assert set(estado["estado_seguimiento"]) == {"No registró muerte", "Registró muerte"}
    assert int(estado["registros"].sum()) == 299

    # Cómo se lee: obtenemos los conteos de cada estado por su etiqueta.
    # Para qué sirve: validamos las cifras de referencia sin depender del orden de las filas.
    conteos = dict(zip(estado["estado_seguimiento"], estado["registros"]))
    assert int(conteos["No registró muerte"]) == 203
    assert int(conteos["Registró muerte"]) == 96
    assert abs(float(estado["porcentaje"].sum()) - 100.0) < 0.02

    # Cómo se lee: verificamos las dos distribuciones de grupos y condiciones.
    # Para qué sirve: sus totales deben coincidir con P1 y con la pregunta general.
    for clave in ("edad", "condiciones"):
        tabla = tablas[clave]
        assert int(tabla["total_registros"].sum()) == 299
        assert int(tabla["muertes_registradas"].sum()) == 96
        assert int(tabla["sin_muerte_registrada"].sum()) == 203
        assert (tabla["total_registros"] == tabla["muertes_registradas"] + tabla["sin_muerte_registrada"]).all()
        calculo = 100 * tabla["muertes_registradas"] / tabla["total_registros"]
        assert ((calculo - tabla["porcentaje_con_muerte_registrada"]).abs() < 0.011).all()

    # Cómo se lee: verificamos que cada variable aparezca en los dos estados.
    # Para qué sirve: impide comparar promedios de grupos incompletos o de tamaños erróneos.
    for clave, campo in (("cuantitativas", "variable"), ("binarias", "variable")):
        tabla = tablas[clave]
        for _, grupo in tabla.groupby(campo):
            assert set(grupo["estado_seguimiento"]) == set(conteos)
            columna_n = "n" if clave == "cuantitativas" else "n_grupo"
            assert dict(zip(grupo["estado_seguimiento"], grupo[columna_n])) == conteos


# Cómo se lee: declaramos una comprobación opcional con la carpeta histórica.
# Para qué sirve: evidencia que la copia incluida en AE4 no altera los datos de AE3.
def comparar_con_ae3() -> list[str]:
    """Devuelve diferencias; una lista vacía significa coincidencia exacta de tablas."""
    # Cómo se lee: obtenemos las dos rutas posibles de CSV.
    # Para qué sirve: permite validar la integración en el repositorio original.
    original, respaldo = carpetas_de_resultados()
    if not all((original / archivo).exists() for archivo in TABLAS.values()):
        return ["Las tablas de AE3 no están al lado de AE4; se usa el respaldo íntegro incluido."]

    # Cómo se lee: construimos la lista de diferencias de contenido.
    # Para qué sirve: no consideramos distintos los archivos solo por saltos de línea.
    diferencias = []
    for nombre in TABLAS.values():
        primero = pd.read_csv(original / nombre)
        segundo = pd.read_csv(respaldo / nombre)
        try:
            pd.testing.assert_frame_equal(primero, segundo, check_dtype=False)
        except AssertionError:
            diferencias.append(nombre)
    return diferencias
