import streamlit as st
import plotly.graph_objects as go
import numpy as np
from datetime import datetime

# Configuración de la página - Estilo corporativo/Laboratorio
st.set_page_config(
    page_title="Simulador Dieléctrico | Alta Tensión",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados para un aspecto sobrio y profesional
st.markdown("""
    <style>
    .main-header {font-size: 28px; font-weight: 600; color: #1E3A8A; margin-bottom: 0px;}
    .sub-header {font-size: 16px; color: #475569; margin-bottom: 20px;}
    .status-safe {color: #059669; font-weight: bold; font-size: 20px;}
    .status-danger {color: #DC2626; font-weight: bold; font-size: 20px;}
    .log-box {background-color: #F1F5F9; padding: 10px; border-radius: 5px; font-family: monospace; font-size: 12px; color: #334155;}
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">Sistema de Análisis de Rigidez Dieléctrica</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Módulo de Evaluación de Tensión Crítica de Maniobra (Categoría II) - Ecuación de Gallet y Leroy</div>', unsafe_allow_html=True)

# --- PANEL LATERAL: PARÁMETROS DE INGRESO ---
st.sidebar.markdown("### Parámetros del Sistema")

st.sidebar.markdown("**1. Condiciones Atmosféricas**")
altitud = st.sidebar.number_input("Altitud de instalación (msnm):", min_value=0, max_value=5000, value=2200, step=100)

st.sidebar.markdown("**2. Configuración Electródica**")
distancia = st.sidebar.slider("Distancia dieléctrica fase-tierra (m):", min_value=1.0, max_value=12.0, value=4.5, step=0.1)

opciones_k2 = {
    "Conductor - Estructura (K2 = 1.25)": 1.25,
    "Conductor - Ventana (K2 = 1.20)": 1.20,
    "Conductor - Plano (K2 = 1.10)": 1.10
}
seleccion_k2 = st.sidebar.selectbox("Geometría del aislamiento:", list(opciones_k2.keys()))
k2 = opciones_k2[seleccion_k2]

st.sidebar.markdown("**3. Esfuerzo Eléctrico**")
tension_aplicada = st.sidebar.slider("Tensión transitoria aplicada (kV pico):", min_value=500, max_value=3500, value=1200, step=50)

# --- NÚCLEO DE CÁLCULO (Basado en la teoría normalizada) ---
# Cálculo de la densidad relativa del aire
delta = np.exp(-altitud / 8150)

# Cálculo de la TCM estándar despejada de Gallet y Leroy
tcm_estandar = (3400 * distancia * k2) / (8 + distancia)

# Cálculo de la TCM operativa (corregida por altitud)
tcm_operativa = tcm_estandar * delta

# Evaluación del estado dieléctrico
ruptura_dielectrica = tension_aplicada >= tcm_operativa

# --- INTERFAZ PRINCIPAL ---
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    st.metric(label="Densidad relativa del aire (δ)", value=f"{delta:.4f}")
with col2:
    st.metric(label="TCM Estándar (Nivel del mar)", value=f"{tcm_estandar:.1f} kV")
with col3:
    st.metric(label="TCM Operativa (Condiciones reales)", value=f"{tcm_operativa:.1f} kV", delta=f"{tcm_operativa - tcm_estandar:.1f} kV", delta_color="inverse")

st.markdown("---")

col_izq, col_der = st.columns([2, 1])

with col_izq:
    st.markdown("### Monitoreo de Esfuerzo Dieléctrico")
    
    # Gráfico tipo Gauge industrial
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = tension_aplicada,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Tensión Aplicada vs Límite Dieléctrico", 'font': {'size': 18}},
        gauge = {
            'axis': {'range': [0, 3500], 'tickwidth': 1, 'tickcolor': "black"},
            'bar': {'color': "#1E3A8A"},
            'bgcolor': "white",
            'borderwidth': 1,
            'bordercolor': "#CBD5E1",
            'steps': [
                {'range': [0, tcm_operativa], 'color': "#E2E8F0"},
                {'range': [tcm_operativa, 3500], 'color': "#FEE2E2"}
            ],
            'threshold': {
                'line': {'color': "#DC2626", 'width': 3},
                'thickness': 0.8,
                'value': tcm_operativa
            }
        }
    ))
    
    fig.update_layout(height=350, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col_der:
    st.markdown("### Diagnóstico del Sistema")
    
    if ruptura_dielectrica:
        st.markdown('<p class="status-danger">ESTADO: DESCARGA DISRUPTIVA</p>', unsafe_allow_html=True)
        st.error("El esfuerzo eléctrico ha superado la rigidez del medio aislante. Probabilidad de flameo superior al límite de diseño.")
    else:
        st.markdown('<p class="status-safe">ESTADO: OPERACIÓN SEGURA</p>', unsafe_allow_html=True)
        st.success("El nivel de aislamiento en aire es adecuado para soportar el transitorio ingresado.")
        
    st.markdown("**Registro de Evaluación (Log):**")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_text = f"""
    > TIMESTAMP: {timestamp}
    > ALTITUD: {altitud} msnm
    > DISTANCIA: {distancia} m
    > CONFIG: {seleccion_k2}
    > V_APLICADA: {tension_aplicada} kV
    > V_CRITICA: {tcm_operativa:.1f} kV
    > RESULTADO: {"FALLA" if ruptura_dielectrica else "EXITO"}
    """
    st.markdown(f'<div class="log-box">{log_text}</div>', unsafe_allow_html=True)

# Sección analítica inferior
st.markdown("### Análisis Paramétrico: Soportabilidad vs Distancia")
distancias_array = np.linspace(1.0, 12.0, 50)
tcm_std_array = (3400 * distancias_array * k2) / (8 + distancias_array)
tcm_op_array = tcm_std_array * delta

fig_line = go.Figure()
fig_line.add_trace(go.Scatter(x=distancias_array, y=tcm_std_array, mode='lines', name='TCM Estándar (δ=1.0)', line=dict(dash='dash', color='#94A3B8')))
fig_line.add_trace(go.Scatter(x=distancias_array, y=tcm_op_array, mode='lines', name=f'TCM Operativa (δ={delta:.3f})', line=dict(color='#1E3A8A', width=2)))

# Punto actual
fig_line.add_trace(go.Scatter(x=[distancia], y=[tcm_operativa], mode='markers', name='Punto de Operación', marker=dict(color='#DC2626', size=10)))

fig_line.update_layout(
    xaxis_title="Distancia Dieléctrica (metros)",
    yaxis_title="Tensión Crítica de Maniobra (kV)",
    height=400,
    margin=dict(l=20, r=20, t=30, b=20),
    plot_bgcolor='white',
    hovermode="x unified"
)
fig_line.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#F1F5F9')
fig_line.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#F1F5F9')

st.plotly_chart(fig_line, use_container_width=True)