import pandas as pd
import numpy as np

# Set random seed for reproducibility
np.random.seed(42)

# Generate 3 hours of patrol data (1 reading per minute)
time_steps = 180
squad_size = 5

data = []
for soldier_id in range(1, squad_size + 1):
    for t in range(time_steps):
        # Base vitals (Optimal)
        base_hr = np.random.randint(70, 100)
        base_spo2 = np.random.randint(96, 100)
        battery = max(0, 100 - (t * 0.15)) # Slow drain
        
        # Simulate Combat Stress / Sprinting (Spikes in HR, drops in SpO2)
        if 60 < t < 90: # Ambush/Firefight simulation
            base_hr += 50
            base_spo2 -= 4
            
        # 1. THE NOISE INJECTION: Simulating severe physical movement artifacts
        raw_hr = base_hr + np.random.normal(0, 15) # +/- 15 BPM wild fluctuations
        
        data.append([soldier_id, t, raw_hr, base_spo2, 36.5, 5.0, battery])

# Create DataFrame
df = pd.DataFrame(data, columns=['Soldier_ID', 'Timestamp', 'Raw_Heart_Rate', 'SpO2_Level', 'Body_Temp', 'Movement_Speed', 'Battery_Level'])

# 2. THE SIGNAL PROCESSING: Simulating a discrete digital filter on the microcontroller
df['Filtered_Heart_Rate'] = df['Raw_Heart_Rate'].rolling(window=5, min_periods=1).mean()

# 3. COMBAT STATUS LOGIC (Target Variable)
def determine_status(row):
    if row['Filtered_Heart_Rate'] > 140 and row['SpO2_Level'] < 93:
        return 'Critical'
    elif row['Filtered_Heart_Rate'] > 120 or row['Battery_Level'] < 20:
        return 'Fatigued'
    else:
        return 'Optimal'

df['Combat_Status'] = df.apply(determine_status, axis=1)

# Save the upgraded dataset
df.to_csv('squad_telemetry.csv', index=False)
print("Upgraded Noisy/Filtered Telemetry Data Generated Successfully!")