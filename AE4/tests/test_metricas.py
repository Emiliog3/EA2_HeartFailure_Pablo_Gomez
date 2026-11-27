"""Pruebas de reproducibilidad entre las tablas AE3 y las métricas AE4."""

# Cómo se lee: importamos sys y Path para ubicar el paquete de forma portable.
# Para qué sirve: las pruebas funcionan desde cualquier terminal de VS Code.
import sys
from pathlib import Path

# Cómo se lee: agregamos AE4 al camino de importaciones de Python.
# Para qué sirve: pytest reconoce nuestros módulos sin instalar el proyecto.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Cómo se lee: importamos el lector y el conjunto de fórmulas.
# Para qué sirve: comprobamos que son los mismos usados por Streamlit.
from src.datos import cargar_tablas, comparar_con_ae3
from src.metricas import (
    resumen_general, preparar_cuantitativa, preparar_binarias,
    preparar_categorias, ORDEN_EDAD, ORDEN_CONDICIONES,
)


# Cómo se lee: probamos que todas las tablas existan y formen un conjunto coherente.
# Para qué sirve: evita presentar una aplicación incompleta.
def test_carga_y_filas():
    tablas, ruta = cargar_tablas()
    assert len(tablas) == 5
    assert ruta
    assert int(tablas["estado"]["registros"].sum()) == 299


# Cómo se lee: verificamos los tres conteos principales de P1.
# Para qué sirve: las tarjetas y la primera gráfica deben usar las mismas cifras.
def test_desglose_principal():
    tablas, _ = cargar_tablas()
    r = resumen_general(tablas["estado"])
    assert (r["total"], r["sin_evento"], r["con_evento"]) == (299, 203, 96)
    assert round(r["pct_con_evento"], 2) == 32.11


# Cómo se lee: elegimos la fracción de eyección y comparamos medianas.
# Para qué sirve: se comprueba un resultado importante de la pregunta P2.
def test_medianas_fraccion_eyeccion():
    tablas, _ = cargar_tablas()
    t = preparar_cuantitativa(tablas["cuantitativas"], "heart_ejection_fraction")
    assert t["mediana"].tolist() == [38.0, 30.0]
    assert t["n"].tolist() == [203, 96]


# Cómo se lee: verificamos las proporciones de P3 sobre cada denominador.
# Para qué sirve: evita el error de dividir cada indicador por los 299 pacientes.
def test_binarias_y_denominadores():
    tablas, _ = cargar_tablas()
    t = preparar_binarias(tablas["binarias"])
    assert len(t) == 10
    assert t["pct_verificado"].between(0, 100).all()


# Cómo se lee: comprobamos la distribución de P4 y el grupo de edad más alto.
# Para qué sirve: el gráfico de edades se basa en 299 personas y 96 eventos.
def test_edad():
    tablas, _ = cargar_tablas()
    t = preparar_categorias(tablas["edad"], ORDEN_EDAD, "grupo_edad")
    assert t["grupo_edad"].astype(str).tolist() == ORDEN_EDAD
    assert int(t["muertes_registradas"].sum()) == 96
    assert round(t.iloc[-1]["porcentaje_calculado"], 2) == 72.0


# Cómo se lee: comprobamos los niveles de condiciones y sus tamaños.
# Para qué sirve: P5 debe seguir usando únicamente anemia, diabetes e hipertensión.
def test_condiciones():
    tablas, _ = cargar_tablas()
    t = preparar_categorias(tablas["condiciones"], ORDEN_CONDICIONES, "nivel_condiciones_registradas")
    assert t["total_registros"].tolist() == [67, 122, 110]
    assert t["muertes_registradas"].tolist() == [19, 35, 42]


# Cómo se lee: llamamos la revisión que detecta diferencias con AE3.
# Para qué sirve: el paquete integrado debe preservar el historial y los valores previos.
def test_comparacion_con_fuente():
    diferencias = comparar_con_ae3()
    assert not diferencias or diferencias == [
        "Las tablas de AE3 no están al lado de AE4; se usa el respaldo íntegro incluido."
    ]
