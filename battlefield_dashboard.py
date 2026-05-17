import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import joblib

# Set up the tactical interface
st.set_page_config(layout="wide", page_title="BMS - Tactical Edge")

# Load the AI Model and the Data
@st.cache_resource
def load_model():
    try:
        return joblib.load('health_status_model.pkl')
    except:
        return None

@st.cache_data
def load_data():
    try:
        return pd.read_csv('squad_telemetry.csv')
    except:
        return pd.DataFrame()

model = load_model()
df = load_data()

st.title("Integrated Smart Soldier Wearable System")
st.markdown("### Combat Monitoring & Situational Awareness Command Center")

# --- SIDEBAR: Network Status & Live Inputs ---
st.sidebar.header("📡 LoRaWAN Mesh Topology")
# THIS IS THE NEW FEATURE: The EW Jamming Simulator
ew_attack = st.sidebar.checkbox("🚨 SIMULATE EW JAMMING (Isolate Soldier 1)", value=False)

if ew_attack:
    st.sidebar.error("⚠️ EW Attack Detected. Main link severed. Mesh rerouting active.")
else:
    st.sidebar.success("✅ Network Optimal. Direct links established.")

st.sidebar.markdown("---")
st.sidebar.header("🧪 Live AI Diagnostics")
test_hr = st.sidebar.slider("Simulated Heart Rate (BPM)", 50, 200, 85)
test_spo2 = st.sidebar.slider("Simulated SpO2 (%)", 80, 100, 98)
test_temp = st.sidebar.slider("Simulated Body Temp (°C)", 34.0, 41.0, 36.5)
test_speed = st.sidebar.slider("Simulated Speed (km/h)", 0.0, 25.0, 5.0)
test_battery = st.sidebar.slider("Simulated Battery (%)", 0, 100, 80)

# --- MAIN UI: Three Columns for the ultimate layout ---
col1, col2, col3 = st.columns([1.5, 1.5, 1])

# Column 1: The New Decentralized Mesh Visualizer
with col1:
    st.subheader("Live Network Topology")
    st.markdown("Visualizing decentralized multi-hop data routing.")
    
    # Define Node positions (X, Y)
    nodes = {'Command Center': (0, 0), 'Soldier 1': (-2, 2), 'Soldier 2': (2, 2), 'Soldier 3': (0, 3)}
    
    fig_net = go.Figure()
    
    # Logic for routing lines based on the EW Attack
    if not ew_attack:
        # Normal operations: Everyone connects to Command
        edges = [('Soldier 1', 'Command Center'), ('Soldier 2', 'Command Center'), ('Soldier 3', 'Command Center')]
        line_color = 'cyan'
    else:
        # Jammed operations: Soldier 1 is cut off from Command, bounces off Soldier 3
        edges = [('Soldier 1', 'Soldier 3'), ('Soldier 3', 'Command Center'), ('Soldier 2', 'Command Center')]
        line_color = 'orange' # Orange indicates a mesh-hop
        
        # Draw the broken jammed line
        fig_net.add_trace(go.Scatter(x=[nodes['Soldier 1'][0], nodes['Command Center'][0]], 
                                     y=[nodes['Soldier 1'][1], nodes['Command Center'][1]],
                                     mode='lines', line=dict(color='red', dash='dot', width=1), name='Jammed Signal'))

    # Draw the active edges
    for edge in edges:
        x0, y0 = nodes[edge[0]]
        x1, y1 = nodes[edge[1]]
        fig_net.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode='lines', line=dict(color=line_color, width=3), showlegend=False))

    # Draw the Nodes
    node_x = [pos[0] for pos in nodes.values()]
    node_y = [pos[1] for pos in nodes.values()]
    node_names = list(nodes.keys())
    fig_net.add_trace(go.Scatter(x=node_x, y=node_y, mode='markers+text', text=node_names, textposition="bottom center",
                                 marker=dict(size=20, color='lightgreen', line=dict(width=2, color='white')), name='Active Nodes'))

    fig_net.update_layout(height=400, template="plotly_dark", showlegend=False, xaxis=dict(visible=False), yaxis=dict(visible=False))
    st.plotly_chart(fig_net, use_container_width=True)


# Column 2: The Engineering Graph (Signal Processing)
with col2:
    if not df.empty:
        st.subheader("Edge Filter Analysis")
        st.markdown("Raw sensor artifacting vs. embedded digital filtering.")
        
        soldier_data = df[df['Soldier_ID'] == 1] # Auto-focus on Soldier 1 for the demo
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=soldier_data['Timestamp'], y=soldier_data['Raw_Heart_Rate'], mode='lines', name='Raw (Noisy)', line=dict(color='gray', dash='dot')))
        fig.add_trace(go.Scatter(x=soldier_data['Timestamp'], y=soldier_data['Filtered_Heart_Rate'], mode='lines', name='Filtered (Edge)', line=dict(color='red', width=2)))
        fig.update_layout(height=400, template="plotly_dark", xaxis_title="Mission Timeline", yaxis_title="HR (BPM)", margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)

# Column 3: The Live AI Prediction
with col3:
    st.subheader("AI Readiness")
    if model is not None:
        input_data = pd.DataFrame([[test_hr, test_spo2, test_temp, test_speed, test_battery]], columns=['Heart_Rate', 'SpO2_Level', 'Body_Temp', 'Movement_Speed', 'Battery_Level'])
        prediction = model.predict(input_data)[0]
        
        if prediction == 'Critical':
            st.error(f"🚨 STATUS: {prediction.upper()}")
        elif prediction == 'Fatigued':
            st.warning(f"⚠️ STATUS: {prediction.upper()}")
        else:
            st.success(f"✅ STATUS: {prediction.upper()}")
            
        st.metric("Live SpO2", f"{test_spo2}%")
        st.metric("Battery", f"{test_battery}%")