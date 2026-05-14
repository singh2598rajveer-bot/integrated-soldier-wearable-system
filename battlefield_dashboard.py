import streamlit as st
import pandas as pd
import joblib
import os
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go

# --- 1. Page Configuration ---
st.set_page_config(page_title="BMS Command Center", layout="wide", page_icon="🪖")

# --- 2. Load the AI Engine ---
@st.cache_resource # Caches the model so it doesn't reload on every slider click
def load_model():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(script_dir, 'health_status_model.pkl')
    try:
        return joblib.load(model_path), True
    except FileNotFoundError:
        return None, False

model, model_loaded = load_model()

# --- 3. Sidebar (Data Telemetry Input) ---
st.sidebar.title("📡 Wearable Telemetry Link")
st.sidebar.markdown("Simulate incoming data from the soldier's edge node.")

soldier_id = st.sidebar.selectbox("Select Soldier ID", ["S-01", "S-02", "S-03", "S-04", "S-05"])

st.sidebar.subheader("Biometrics & Hardware")
hr = st.sidebar.slider("Heart Rate (bpm)", 40, 200, 85)
spo2 = st.sidebar.slider("SpO2 Level (%)", 70, 100, 96)
temp = st.sidebar.slider("Body Temp (°C)", 34.0, 40.0, 37.0, step=0.1)
speed = st.sidebar.slider("Movement Speed (km/h)", 0.0, 15.0, 4.0, step=0.1)
battery = st.sidebar.slider("Battery Level (%)", 0, 100, 85)

st.sidebar.subheader("Geospatial Coordinates")
# Defaulting to mountainous terrain coordinates (Leh/Ladakh region)
lat = st.sidebar.number_input("Latitude", value=34.152600, format="%.6f")
lon = st.sidebar.number_input("Longitude", value=77.577100, format="%.6f")

# --- 4. Predictive Analytics ---
if model_loaded:
    # Package data exactly as the model expects it
    input_data = pd.DataFrame({
        'Heart_Rate': [hr],
        'SpO2_Level': [spo2],
        'Body_Temp': [temp],
        'Movement_Speed': [speed],
        'Battery_Level': [battery]
    })
    status = model.predict(input_data)[0]
else:
    status = "Unknown"

# --- 5. Main UI Layout ---
st.title("🛡️ Integrated Soldier Wearable System")
st.markdown("Real-time combat monitoring and situational awareness dashboard.")

col1, col2 = st.columns([2, 1]) # Make the map column slightly wider

# --- Left Column: Situational Awareness (Map) ---
with col1:
    st.subheader("🗺️ Tactical Map")
    
    # Determine marker color based on AI prediction
    if status == 'Optimal':
        marker_color = 'green'
        icon_type = 'info-sign'
    elif status == 'Fatigued':
        marker_color = 'orange'
        icon_type = 'warning-sign'
    elif status == 'Critical':
        marker_color = 'red'
        icon_type = 'exclamation-sign'
    else:
        marker_color = 'gray'
        icon_type = 'question-sign'

    # Create the map centered on the soldier
    m = folium.Map(location=[lat, lon], zoom_start=15, tiles="CartoDB positron")
    
    # Add the interactive marker
    folium.Marker(
        [lat, lon],
        popup=f"<b>{soldier_id}</b><br>Status: {status}",
        tooltip=f"View {soldier_id}",
        icon=folium.Icon(color=marker_color, icon=icon_type)
    ).add_to(m)

    # Render map in Streamlit
    st_folium(m, width=700, height=500)

# --- Right Column: Health Monitoring (Gauges) ---
with col2:
    st.subheader("⚕️ Vitals Monitoring")
    
    # Status Alert Box
    if status == "Optimal":
        st.success(f"**{soldier_id} Status: OPTIMAL** \n\n Unit is fully operational.")
    elif status == "Fatigued":
        st.warning(f"**{soldier_id} Status: FATIGUED** \n\n Monitor closely. Endurance dropping.")
    elif status == "Critical":
        st.error(f"**{soldier_id} Status: CRITICAL** \n\n IMMEDIATE EVAC / ASSISTANCE REQUIRED.")
    else:
        st.error("⚠️ Model not loaded. Please ensure 'health_status_model.pkl' is in the directory.")

    # Helper function to create clean gauges
    def create_gauge(value, title, min_val, max_val, safe_min, safe_max):
        fig = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = value,
            title = {'text': title},
            gauge = {
                'axis': {'range': [min_val, max_val]},
                'bar': {'color': "black"},
                'steps': [
                    {'range': [min_val, safe_min], 'color': "lightcoral"},
                    {'range': [safe_min, safe_max], 'color': "lightgreen"},
                    {'range': [safe_max, max_val], 'color': "lightcoral" if title != "Battery (%)" else "lightgreen"}
                ]
            }
        ))
        fig.update_layout(height=200, margin=dict(l=10, r=10, t=40, b=10))
        return fig

    # Render Plotly Gauges
    # HR: Safe zone roughly 60-120 bpm for active patrol
    st.plotly_chart(create_gauge(hr, "Heart Rate (BPM)", 40, 200, 60, 120), use_container_width=True)
    
    # SpO2: Safe zone > 90%
    st.plotly_chart(create_gauge(spo2, "SpO2 Level (%)", 70, 100, 90, 100), use_container_width=True)
    
    # Battery: Safe zone > 25%
    st.plotly_chart(create_gauge(battery, "Battery (%)", 0, 100, 25, 100), use_container_width=True)