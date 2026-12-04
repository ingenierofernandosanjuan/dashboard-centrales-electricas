import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
import seaborn as sns
import streamlit as st

# -------------------------------------------------------------------------
# 1. CONFIGURACIÓN DE LA PÁGINA Y CARGA DE DATOS
# -------------------------------------------------------------------------
st.set_page_config(
    page_title="Análisis Global de Centrales Eléctricas",
    page_icon="⚡",
    layout="wide",
)

# AJUSTE: nombres de las tecnologías en español para el público no técnico
NOMBRES_ES = {
    "Hydro": "Hidráulica", "Solar": "Solar", "Wind": "Eólica", "Gas": "Gas",
    "Oil": "Petróleo", "Coal": "Carbón", "Biomass": "Biomasa", "Waste": "Residuos",
    "Nuclear": "Nuclear", "Geothermal": "Geotérmica", "Cogeneration": "Cogeneración",
    "Storage": "Almacenamiento", "Other": "Otra", "Wave and Tidal": "Mareomotriz",
    "Petcoke": "Coque de petróleo",
}


# Usamos @st.cache_data para que los datos se carguen una sola vez y la app sea rápida
@st.cache_data
def cargar_datos():
    df = pd.read_csv("dataset.csv")
    # Eliminamos registros sin tecnología definida
    df = df.dropna(subset=["fuel1"]).copy()
    # AJUSTE: la generación negativa es un error del dataset, la dejamos como vacía
    df.loc[df["generation_gwh_2016"] < 0, "generation_gwh_2016"] = np.nan
    # AJUSTE: columna con el nombre de la tecnología en español
    df["tecnologia"] = df["fuel1"].map(NOMBRES_ES).fillna(df["fuel1"])
    return df


df = cargar_datos()

# -------------------------------------------------------------------------
# 2. TÍTULO Y DESCRIPCIÓN
# -------------------------------------------------------------------------
st.title("⚡ Panorama Global de Generación Eléctrica")
# AJUSTE: el total se calcula con los datos y no queda escrito a mano
st.markdown(f"""
Este tablero presenta **{len(df):,} centrales eléctricas de todo el mundo**,
tomadas del *Global Power Plant Database* del World Resources Institute.
Permite comparar el tamaño de las plantas y la energía que producen según su tecnología.
""")
st.divider()

# -------------------------------------------------------------------------
# 3. BARRA LATERAL (FILTROS)
# -------------------------------------------------------------------------
st.sidebar.header("🎛️ Filtros")
st.sidebar.markdown("Ajusta los filtros y todo el tablero se actualiza:")

tecnologias_disponibles = sorted(df["tecnologia"].unique())

# Filtro 1: selección de tecnologías
tecnologias_seleccionadas = st.sidebar.multiselect(
    label="Tecnología:",
    options=tecnologias_disponibles,
    default=tecnologias_disponibles,
)

# Filtro 2: rango de capacidad instalada (MW)
cap_min = float(df["capacity_mw"].min())
cap_max = float(df["capacity_mw"].max())

rango_capacidad = st.sidebar.slider(
    label="Capacidad instalada (MW):",
    min_value=cap_min,
    max_value=cap_max,
    value=(cap_min, cap_max),
    step=1.0,  # T4-B: paso de 1 MW para poder elegir plantas pequeñas
)

# Aplicamos ambos filtros
df_filtrado = df[
    (df["tecnologia"].isin(tecnologias_seleccionadas))
    & (df["capacity_mw"] >= rango_capacidad[0])
    & (df["capacity_mw"] <= rango_capacidad[1])
]

# Aviso si los filtros dejan la tabla vacía
if df_filtrado.empty:
    st.warning("⚠️ No hay centrales con esos filtros. Amplía tu selección en el panel izquierdo.")
    st.stop()

# -------------------------------------------------------------------------
# 4. SECCIÓN: EXPLORACIÓN DE DATOS
# -------------------------------------------------------------------------
st.header("1. Exploración de datos")
st.markdown("Resumen de las centrales que cumplen con los filtros seleccionados:")

total_centrales = len(df_filtrado)
promedio_capacidad = df_filtrado["capacity_mw"].mean()
desviacion_capacidad = df_filtrado["capacity_mw"].std()

col1, col2, col3 = st.columns(3)
col1.metric("Número de centrales", f"{total_centrales:,}")
col2.metric("Capacidad promedio", f"{promedio_capacidad:,.1f} MW")
col3.metric(
    "Variación de tamaño (desv. estándar)",
    f"{desviacion_capacidad:,.1f} MW" if pd.notna(desviacion_capacidad) else "N/A",
)

st.subheader("Detalle de centrales filtradas")
columnas_mostrar = ["name", "country_long", "tecnologia", "capacity_mw", "generation_gwh_2016"]
df_vista = df_filtrado[columnas_mostrar].rename(
    columns={
        "name": "Nombre de la central",
        "country_long": "País",
        "tecnologia": "Tecnología",
        "capacity_mw": "Capacidad (MW)",
        "generation_gwh_2016": "Generación 2016 (GWh)",
    }
)
# T4-B: formato de números en la tabla con column_config
st.dataframe(
    df_vista, width="stretch", height=280,
    column_config={
        "Capacidad (MW)": st.column_config.NumberColumn(format="%.1f"),
        "Generación 2016 (GWh)": st.column_config.NumberColumn(format="%.1f"),
    },
)

# T4-B: botón para descargar las centrales filtradas
st.download_button(
    label="📥 Descargar datos filtrados (CSV)",
    data=df_vista.to_csv(index=False).encode("utf-8"),
    file_name="centrales_filtradas.csv",
    mime="text/csv",
)

st.divider()

# -------------------------------------------------------------------------
# 5. SECCIÓN: VISUALIZACIONES
# -------------------------------------------------------------------------
st.header("2. Visualizaciones")
sns.set_theme(style="whitegrid")

# --- Gráfica 1: número de centrales por tecnología ---
st.subheader("Cantidad de centrales por tecnología")
fig1, ax1 = plt.subplots(figsize=(10, 5))  # T4-B: más alto para 15 tecnologías
conteo_tec = df_filtrado["tecnologia"].value_counts()
sns.barplot(x=conteo_tec.values, y=conteo_tec.index, color="#2a9d8f", ax=ax1)
# AJUSTE: etiquetas con el valor de cada barra
ax1.bar_label(ax1.containers[0], fmt="{:,.0f}", padding=3, fontsize=8)
ax1.set_xlabel("Cantidad de centrales")
ax1.set_ylabel("")
st.pyplot(fig1)
plt.close(fig1)  # T4-B: libera memoria

graf_col1, graf_col2 = st.columns(2)

# --- Gráfica 2: capacidad vs. generación ---
with graf_col1:
    st.subheader("Tamaño vs. energía producida (2016)")
    df_gen = df_filtrado.dropna(subset=["generation_gwh_2016"]).copy()
    # AJUSTE: solo 6 colores (las tecnologías principales) y el resto como "Otras",
    # para que los colores no se confundan
    principales = ["Hidráulica", "Solar", "Eólica", "Gas", "Carbón", "Nuclear"]
    df_gen["grupo"] = df_gen["tecnologia"].where(df_gen["tecnologia"].isin(principales), "Otras")

    fig2, ax2 = plt.subplots(figsize=(6, 4.5))
    sns.scatterplot(
        data=df_gen, x="capacity_mw", y="generation_gwh_2016",
        hue="grupo", palette="tab10", alpha=0.6, ax=ax2,
    )
    ax2.set_xlabel("Capacidad instalada (MW)")
    ax2.set_ylabel("Energía generada en 2016 (GWh)")
    ax2.legend(title="Tecnología", fontsize="small")
    st.pyplot(fig2)
    plt.close(fig2)
    # T4-B: se aclara cuántas centrales tienen dato de 2016
    st.caption(
        f"Cada punto es una central. Mientras más grande, más energía produce. "
        f"Solo {len(df_gen):,} de las {len(df_filtrado):,} centrales filtradas tienen dato de generación en 2016."
    )

# --- Gráfica 3: tamaño por tecnología ---
with graf_col2:
    st.subheader("Rango de tamaños por tecnología")
    orden_mediana = (
        df_filtrado.groupby("tecnologia")["capacity_mw"].median().sort_values(ascending=False).index
    )
    fig3, ax3 = plt.subplots(figsize=(6, 4.5))
    sns.boxplot(
        data=df_filtrado, x="capacity_mw", y="tecnologia", order=orden_mediana,
        color="#8ecae6", fliersize=2, ax=ax3,
    )
    # Escala logarítmica para que las plantas gigantes no aplasten a las pequeñas
    ax3.set_xscale("log")
    ax3.set_xlabel("Capacidad instalada (MW), escala logarítmica")
    ax3.set_ylabel("")
    st.pyplot(fig3)
    plt.close(fig3)
    # T4-B: explicación más directa de cómo leer el gráfico
    st.caption(
        "Cómo leerlo: la caja agrupa a la mitad de las centrales de cada tecnología, "
        "la línea dentro de la caja es el tamaño típico y los puntos sueltos son centrales "
        "mucho más grandes o más pequeñas de lo normal. Cada marca del eje vale 10 veces la anterior."
    )

st.divider()

# -------------------------------------------------------------------------
# 6. SECCIÓN: VALIDACIÓN ESTADÍSTICA (PRUEBA T DE WELCH)
# -------------------------------------------------------------------------
st.header("3. Validación estadística: ¿son más grandes las plantas eólicas o las solares?")
st.markdown("""
Para saber si la diferencia de tamaño entre los parques **solares** y **eólicos** es real o
producto de la casualidad, aplicamos una comparación estadística conocida como *prueba t de Welch*.
""")

datos_solar = df_filtrado[df_filtrado["fuel1"] == "Solar"]["capacity_mw"].dropna()
datos_eolica = df_filtrado[df_filtrado["fuel1"] == "Wind"]["capacity_mw"].dropna()

if len(datos_solar) >= 2 and len(datos_eolica) >= 2:
    t_stat, p_valor = stats.ttest_ind(datos_solar, datos_eolica, equal_var=False)
    prom_solar = datos_solar.mean()
    prom_eolica = datos_eolica.mean()

    c1, c2 = st.columns(2)
    c1.metric(f"Tamaño promedio solar ({len(datos_solar):,} plantas)", f"{prom_solar:,.1f} MW")
    c2.metric(f"Tamaño promedio eólica ({len(datos_eolica):,} plantas)", f"{prom_eolica:,.1f} MW")

    if p_valor < 0.05:
        mayor = "eólicas" if prom_eolica > prom_solar else "solares"
        st.success(f"""
        **Conclusión:** la diferencia es estadísticamente significativa. Con los filtros actuales,
        las centrales **{mayor}** son más grandes en promedio (**{max(prom_eolica, prom_solar):,.1f} MW**
        frente a **{min(prom_eolica, prom_solar):,.1f} MW**), y los datos indican que es una diferencia
        real y no una variación aleatoria.
        """)
    else:
        st.info("""
        **Conclusión:** con los filtros actuales **no hay una diferencia clara** de tamaño
        entre las plantas solares y las eólicas.
        """)
else:
    st.warning("ℹ️ Incluye **Solar** y **Eólica** en el filtro de tecnologías para ver esta comparación.")

st.divider()

# -------------------------------------------------------------------------
# 7. SECCIÓN: HALLAZGOS
# -------------------------------------------------------------------------
st.header("4. Hallazgos principales")
# AJUSTE: hallazgos escritos con mi propia interpretación (ejercicio T4-C)
st.markdown("""
1. **Hay muchas centrales renovables, pero son pequeñas.** Las hidráulicas, solares y eólicas
   son cerca del 61 % de todas las centrales del mundo, aunque la mayoría son de poca capacidad.
   El carbón y la energía nuclear tienen menos plantas, pero mucho más grandes. Incluso entre
   renovables hay diferencias: un parque eólico promedio (45.8 MW) es cuatro veces más grande
   que uno solar (10.6 MW).

2. **Las centrales más grandes suelen producir más energía, pero el tamaño no lo es todo.**
   En las centrales con datos de 2016, la capacidad y la energía generada van muy de la mano.
   Eso no significa que ampliar una planta garantice más producción, porque la tecnología pesa
   mucho: una central nuclear entrega cerca del 90 % de lo que podría generar en el año, mientras
   que una solar ronda el 20 %, porque depende de las horas de sol. Al comparar o planear
   inversiones, conviene mirar la energía que realmente produce cada tecnología y no solo
   los megavatios instalados.

3. **Los datos deben revisarse antes de tomar decisiones.** Solo 3 de cada 10 centrales
   reportan su generación de 2016, y la base tiene errores como coordenadas imposibles o
   generación negativa. Las conclusiones de este tablero son una buena guía general, pero
   cualquier decisión puntual debe validarse con datos de la propia planta.
""")
