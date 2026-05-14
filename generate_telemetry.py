import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

# Set seed for reproducibility
np.random.seed(42)

# --- Configuration ---
num_soldiers = 5
soldier_ids = [f"S-0{i+1}" for i in range(num_soldiers)]
duration_hours = 3
freq_minutes = 1
total_steps = duration_hours * 60

# Starting coordinates: Mountainous terrain (approx. Leh/Ladakh region)
start_lat = 34.1526
start_lon = 77.5771

data_records = []
start_time = datetime.now().replace(microsecond=0, second=0)

# --- Generate Time-Series Data per Soldier ---
for soldier in soldier_ids:
    # Initialize soldier baselines
    lat, lon = start_lat, start_lon
    heart_rate = np.random.uniform(75, 90)
    spo2 = np.random.uniform(94, 98)
    body_temp = np.random.uniform(36.5, 37.2)
    battery = 100.0
    
    # Introduce specific scenarios for certain soldiers to ensure varied combat statuses
    is_exhausted = (soldier == "S-03") # Will experience high HR and dropping SpO2
    is_freezing = (soldier == "S-05")  # Will experience hypothermia simulation
    
    for step in range(total_steps):
        current_time = start_time + timedelta(minutes=step)
        
        # 1. Location (Random walk)
        lat += np.random.normal(0, 0.0001)
        lon += np.random.normal(0, 0.0001)
        
        # 2. Movement Speed (Fluctuates between 0 and 6 km/h)
        speed = max(0, np.random.normal(3, 1.5))
        if step % 20 == 0: speed = 0 # Occasional halts
        
        # 3. Vitals & Battery (Evolving over time)
        battery -= np.random.uniform(0.3, 0.7) # Gradual drain
        
        if is_exhausted and step > 90:
            heart_rate += np.random.uniform(0.5, 2.0) # HR climbs
            spo2 -= np.random.uniform(0.1, 0.5)       # SpO2 drops
        elif is_freezing and step > 120:
            body_temp -= np.random.uniform(0.05, 0.15) # Temp drops
        else:
            # Normal fluctuations based on speed
            heart_rate = 80 + (speed * 10) + np.random.normal(0, 5)
            spo2 = max(85, min(100, spo2 + np.random.normal(0, 0.5)))
            body_temp = max(35, min(38, body_temp + np.random.normal(0, 0.1)))
            
        # Floor/Ceiling checks
        heart_rate = min(190, max(50, heart_rate))
        spo2 = min(100, max(75, spo2))
        battery = max(0, battery)
        
        # 4. Determine Combat Status Label
        status = 'Optimal'
        
        # Critical thresholds
        if heart_rate > 160 or spo2 < 85 or body_temp < 35.0 or battery < 10.0:
            status = 'Critical'
        # Fatigued thresholds
        elif heart_rate > 130 or spo2 < 90 or body_temp < 36.0 or battery < 25.0:
            status = 'Fatigued'
            
        # Record the minute's telemetry
        data_records.append({
            'Soldier_ID': soldier,
            'Timestamp': current_time,
            'Latitude': round(lat, 6),
            'Longitude': round(lon, 6),
            'Heart_Rate': round(heart_rate),
            'SpO2_Level': round(spo2, 1),
            'Body_Temp': round(body_temp, 1),
            'Movement_Speed': round(speed, 2),
            'Battery_Level': round(battery, 1),
            'Combat_Status': status
        })

# --- Convert to DataFrame and Save ---
df = pd.DataFrame(data_records)

# Save safely to the script's directory
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_filename = os.path.join(script_dir, 'squad_telemetry.csv')

df.to_csv(csv_filename, index=False)

print(f"✅ Simulation complete! 3-hour patrol data for {num_soldiers} soldiers generated.")
print(f"💾 File saved successfully to: {csv_filename}")
print("\nCombat Status Distribution:")
print(df['Combat_Status'].value_counts())