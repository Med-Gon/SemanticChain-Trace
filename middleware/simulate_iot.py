import requests
import time
import random
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000/api/v1/iot/telemetry"
BATCH_ID = "LOT-MAROC-FRAISE-2026"
DEVICE_ID = "SENSOR-DHT22-01"

print(f"--- SIMULATEUR IOT DYNAMIQUE (PFE) ---")
print(f"Simulation active pour le Lot: {BATCH_ID}")
print(f"Appuyez sur CTRL+C pour arrêter le capteur.\n")

def send_data(temp, hum):
    payload = {
        "batch_id": BATCH_ID,
        "temperature": round(temp, 2),
        "humidity": round(hum, 2),
        "device_id": DEVICE_ID,
        "latitude": 33.5731, # Casablanca
        "longitude": -7.5898,
        "timestamp": datetime.now().isoformat()
    }
    try:
        response = requests.post(API_URL, json=payload)
        status = "✅ OK" if response.status_code == 200 else "⚠️ ALERT"
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Temp: {temp}°C | Hum: {hum}% | Server: {status}")
    except Exception as e:
        print(f"❌ Erreur connexion: {e}")

# Boucle de simulation
try:
    while True:
        # 1. Simuler une température normale (entre 2°C et 5°C pour des fraises)
        temp = random.uniform(2.5, 4.5)
        hum = random.uniform(80, 85)
        
        # 2. Simuler un incident aléatoire (10% de chance)
        if random.random() < 0.1:
            print("\n🚨 SIMULATION D'UNE RUPTURE DE LA CHAINE DU FROID...")
            temp = random.uniform(15.0, 25.0)
            send_data(temp, hum)
            time.sleep(2) # Pause pour laisser l'alerte s'afficher
        else:
            send_data(temp, hum)
        
        time.sleep(5) # Envoi toutes les 5 secondes

except KeyboardInterrupt:
    print("\nCapteur déconnecté.")
