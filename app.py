import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind

# Configuración inicial de la página
st.set_page_config(
    page_title="Dashboard Rotación de Personal - IBM HR Analytics",
    page_icon="📊",
    layout="wide"
)

# Carga de datos con caché para optimizar rendimiento
@st.cache_data
def cargar_datos():
    df = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    return df

df = cargar_datos()

# ==============================================================================
# TÍTULO Y DESCRIPCIÓN GENERAL
# ==============================================================================
st.title("📊 Análisis de Rotación de Personal (IBM HR Analytics)")
st.markdown(
    """
    **Autor:** Jaime Alberto Pérez Zuleta | **Curso:** Programación para el Análisis de Datos (UNAD - Grupo 14)  
    Este tablero interactivo presenta los hallazgos clave sobre los factores asociados a la salida de colaboradores, 
    diseñado para apoyar la toma de decisiones estratégicas en retención de talento.
    """
)
st.divider()

# ==============================================================================
# SIDEBAR - FILTROS INTERACTIVOS
# ==============================================================================
with st.sidebar:
    st.header("🎛️ Panel de Filtros")
    st.write("Ajusta los criterios para explorar segmentos específicos de la organización:")

    # Filtro 1: Variable categórica (Departamento)
    departamentos = sorted(df["Department"].unique().tolist())
    dept_seleccionados = st.multiselect(
        "Selecciona el Departamento:",
        options=departamentos,
        default=departamentos
    )

    # Filtro 2: Variable categórica adicional (Horas Extra)
    overtime_opcion = st.selectbox(
        "¿Realiza Horas Extra (OverTime)?",
        options=["Todos", "Yes", "No"]
    )

    # Filtro 3: Variable numérica (Rango de Edad - Slider)
    edad_min = int(df["Age"].min())
    edad_max = int(df["Age"].max())
    rango_edad = st.slider(
        "Rango de Edad (años):",
        min_value=edad_min,
        max_value=edad_max,
        value=(edad_min, edad_max)
    )

# Aplicar filtros al DataFrame
df_filtrado = df[
    (df["Department"].isin(dept_seleccionados)) &
    (df["Age"] >= rango_edad[0]) &
    (df["Age"] <= rango_edad[1])
]

if overtime_opcion != "Todos":
    df_filtrado = df_filtrado[df_filtrado["OverTime"] == overtime_opcion]

# Validación en caso de que los filtros dejen la tabla vacía
if df_filtrado.empty:
    st.warning("⚠️ No hay empleados que coincidan con los filtros seleccionados. Por favor amplía los criterios en el panel izquierdo.")
    st.stop()

# ==============================================================================
# SECCIÓN 1: EXPLORACIÓN DE DATOS Y MÉTRICAS CLAVE
# ==============================================================================
st.header("1. Exploración de Datos y Métricas Clave")

total_registros = len(df_filtrado)
media_ingreso = df_filtrado["MonthlyIncome"].mean()
std_ingreso = df_filtrado["MonthlyIncome"].std()
tasa_rotacion = (df_filtrado["Attrition"] == "Yes").mean() * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Empleados", f"{total_registros:,}")
col2.metric("Ingreso Mensual Promedio", f"${media_ingreso:,.0f} USD")
col3.metric("Desviación Estándar Ingreso", f"${std_ingreso:,.0f} USD")
col4.metric("Tasa de Rotación (Salida)", f"{tasa_rotacion:.1f}%")

with st.expander("📋 Ver tabla de datos filtrados (clic para desplegar)", expanded=False):
    columnas_mostrar = [
        "Age", "Attrition", "Department", "JobRole",
        "MonthlyIncome", "OverTime", "YearsAtCompany", "YearsSinceLastPromotion"
    ]
    st.dataframe(df_filtrado[columnas_mostrar], use_container_width=True)

st.divider()

# ==============================================================================
# SECCIÓN 2: VISUALIZACIONES INTERACTIVAS (BASADAS EN TAREA 3 - PARTE 3)
# ==============================================================================
st.header("2. Visualizaciones del Análisis Exploratorio")

col_g1, col_g2 = st.columns(2)

# Gráfico 1: Conteo de empleados por Departamento y estado de salida
with col_g1:
    st.subheader("Colaboradores por Departamento y Rotación")
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    sns.countplot(data=df_filtrado, x="Department", hue="Attrition", palette="Set2", ax=ax1)
    ax1.set_title("Distribución de personal según permanencia")
    ax1.set_xlabel("Departamento")
    ax1.set_ylabel("Número de personas")
    ax1.legend(title="¿Se fue?")
    plt.xticks(rotation=10)
    st.pyplot(fig1)

# Gráfico 2: Distribución del Ingreso Mensual según salida (Violín mejorado Tarea 3)
with col_g2:
    st.subheader("Distribución del Ingreso según Permanencia")
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    sns.violinplot(
        data=df_filtrado, x="Attrition", y="MonthlyIncome",
        hue="Attrition", palette="pastel", legend=False, ax=ax2
    )
    ax2.set_title("Comparación de ingresos: quienes se quedan vs. se van")
    ax2.set_xlabel("¿Dejó la empresa?")
    ax2.set_ylabel("Ingreso Mensual (USD)")
    st.pyplot(fig2)

col_g3, col_g4 = st.columns(2)

# Gráfico 3: Dispersión Edad vs Ingreso coloreado por Attrition
with col_g3:
    st.subheader("Relación entre Edad, Ingreso y Salida")
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    sns.scatterplot(
        data=df_filtrado, x="Age", y="MonthlyIncome",
        hue="Attrition", alpha=0.75, palette="Set1", ax=ax3
    )
    ax3.set_title("Edad vs. Ingreso Mensual por estado de rotación")
    ax3.set_xlabel("Edad (años)")
    ax3.set_ylabel("Ingreso Mensual (USD)")
    ax3.legend(title="¿Se fue?")
    st.pyplot(fig3)

# Gráfico 4: Cantidad de colaboradores por Rol (JobRole)
with col_g4:
    st.subheader("Distribución por Rol en la Organización")
    fig4, ax4 = plt.subplots(figsize=(6, 4))
    orden_roles = df_filtrado["JobRole"].value_counts().index
    sns.countplot(data=df_filtrado, y="JobRole", order=orden_roles, color="#4C72B0", ax=ax4)
    ax4.set_title("Número de colaboradores por cargo")
    ax4.set_xlabel("Número de personas")
    ax4.set_ylabel("Cargo / Rol")
    st.pyplot(fig4)

st.divider()

# ==============================================================================
# SECCIÓN 3: VALIDACIÓN ESTADÍSTICA (LENGUAJE CLARO)
# ==============================================================================
st.header("3. Validación Estadística de Diferencias Salariales")

grupo_queda = df_filtrado[df_filtrado["Attrition"] == "No"]["MonthlyIncome"]
grupo_sale = df_filtrado[df_filtrado["Attrition"] == "Yes"]["MonthlyIncome"]

if len(grupo_queda) > 1 and len(grupo_sale) > 1:
    t_stat, p_val = ttest_ind(grupo_queda, grupo_sale, equal_var=False)
    prom_queda = grupo_queda.mean()
    prom_sale = grupo_sale.mean()
    diferencia = prom_queda - prom_sale

    c1, c2, c3 = st.columns(3)
    c1.metric("Ingreso Promedio (Se quedan)", f"${prom_queda:,.0f} USD")
    c2.metric("Ingreso Promedio (Se van)", f"${prom_sale:,.0f} USD")
    c3.metric("Brecha Salarial Promedio", f"${diferencia:,.0f} USD")

    if p_val < 0.05:
        st.success(
            f"**Conclusión práctica:** La diferencia de **${diferencia:,.0f} USD** mensuales entre quienes permanecen "
            f"y quienes deciden irse es real y consistente (no se debe al azar). En el segmento seleccionado, "
            f"las personas que abandonan la compañía perciben salarios significativamente más bajos."
        )
    else:
        st.info(
            "**Conclusión práctica:** En este segmento específico filtrado, los ingresos promedio entre quienes "
            "se quedan y quienes se van son similares; la diferencia observada puede deberse a variaciones normales del grupo."
        )
else:
    st.warning("Se requieren registros tanto de empleados activos como retirados en el filtro actual para comparar ingresos.")

st.divider()

# ==============================================================================
# SECCIÓN 4: HALLAZGOS Y NARRATIVA PARA AUDIENCIA NO TÉCNICA
# ==============================================================================
st.header("4. Hallazgos Clave y Recomendaciones para la Dirección")

st.markdown(
    """
    ### ¿Qué analicé?
    Analicé la información laboral y demográfica de **1.470 colaboradores** de una organización (conjunto de datos IBM HR Analytics) 
    para comprender qué condiciones laborales, salariales y de desarrollo profesional están asociadas con la renuncia voluntaria del personal. 
    Se revisaron aspectos cotidianos como el área de trabajo, el cargo, la edad, la remuneración mensual, la realización de horas extra 
    y el tiempo transcurrido desde el último ascenso.

    ### ¿Qué encontré?
    * **La rotación se concentra en perfiles jóvenes y con menor remuneración:** El 16,1% del total de empleados dejó la empresa. 
      Quienes renuncian ganan en promedio **$4.787 USD mensuales**, frente a **$6.833 USD** de quienes permanecen.
    * **Las horas extra aumentan el desgaste:** Los colaboradores que trabajan tiempo adicional (OverTime) presentan una proporción 
      notablemente mayor de salida en comparación con quienes mantienen jornadas regulares.
    * **El estancamiento en el cargo desmotiva:** Existe una alta dispersión en los años sin promoción; los colaboradores que llevan 
      varios años en el mismo puesto sin crecimiento salarial ni ascenso muestran mayor propensión a retirarse, especialmente en áreas 
      operativas y comerciales como *Research & Development* y *Sales*.

    ### ¿Qué significa?
    Para la organización, la fuga de talento no ocurre de forma aleatoria: responde a una combinación de **sobrecarga operativa (horas extra), 
    brecha salarial en cargos iniciales y falta de movilidad interna**. Perder personal capacitado en áreas clave como ventas e investigación 
    genera costos ocultos en reclutamiento, curva de aprendizaje y pérdida de continuidad en los proyectos.

    ### ¿Qué se recomendaría?
    1. **Implementar alertas tempranas de retención:** Identificar trimestralmente a los colaboradores con salarios en el rango bajo, 
       alta carga de horas extra y más de dos años sin ascenso para realizar entrevistas de seguimiento y planes de carrera.
    2. **Revisar la compensación y carga laboral en cargos críticos:** Ajustar las bandas salariales de entrada en roles con alta rotación 
       (como representantes de ventas y técnicos de laboratorio) y redistribuir cargas para reducir el exceso de horas extra.
    3. **Fortalecer planes de desarrollo interno:** Crear rutas claras de crecimiento y reconocimiento para evitar el estancamiento 
       profesional en empleados con buen desempeño.
    """
)
