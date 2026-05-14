import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

# --- 1. Bulletproof File Paths ---
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(script_dir, 'squad_telemetry.csv')
model_path = os.path.join(script_dir, 'health_status_model.pkl')

print("Loading IoT squad telemetry data...")
try:
    data = pd.read_csv(csv_path)
except FileNotFoundError:
    print(f"Error: Could not find 'squad_telemetry.csv' at {csv_path}.")
    print("Please run your telemetry generation script first.")
    exit()

# --- 2. Feature Engineering & Target Separation ---
# Drop metadata and location to train purely on vitals and battery
columns_to_drop = ['Soldier_ID', 'Timestamp', 'Latitude', 'Longitude', 'Combat_Status']
X = data.drop(columns=columns_to_drop)
y = data['Combat_Status']

# --- 3. Train/Test Split ---
print("Splitting data into training (80%) and testing (20%) sets...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# --- 4. Train the AI (The Health Analytics Engine) ---
print("Training the Random Forest Classifier...")
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# --- 5. Evaluate Performance ---
print("\n--- Model Evaluation ---")
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print(f"Overall Accuracy: {accuracy * 100:.2f}%\n")

print("Detailed Classification Report:")
print(classification_report(y_test, y_pred))

# --- 6. Save the Production Artifact ---
joblib.dump(model, model_path)

print(f"\nSuccess! Health status model trained and saved as '{model_path}'.")
print("Ready for deployment to the wearable device's edge computing module.")