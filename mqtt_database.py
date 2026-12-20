
import sqlite3
from datetime import datetime
import paho.mqtt.client as mqtt
import ssl

# Create/open the database
db = sqlite3.connect("sensor_data.db")
cursor = db.cursor()

# Create the table
cursor.execute("""
CREATE TABLE IF NOT EXISTS measurements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    temperature REAL,
    humidity REAL,
    pressure REAL
)
""")
db.commit()

# MQTT settings
MQTT_BROKER =  #INSERT IP 
MQTT_PORT = 8883
MQTT_TOPIC = "esp32/bme280"

MQTT_USERNAME = #INSERT MQTT BROKER NAME
MQTT_PASSWORD = #INSERT MQTT BROKER PASSWORD

# Create MQTT client
client = mqtt.Client()

# Authentication
client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)

# TLS certificate verification
client.tls_set(
    ca_certs="/etc/mosquitto/certs/ca.crt",
    cert_reqs=ssl.CERT_REQUIRED,
    tls_version=ssl.PROTOCOL_TLS_CLIENT
)

# Runs when we connect to MQTT
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected securely to MQTT broker!")
        client.subscribe(MQTT_TOPIC)
        print("Subscribed to:", MQTT_TOPIC)
    else:
        print("Connection failed, code:", rc)

# Runs whenever the ESP32 sends a message
def on_message(client, userdata, msg):
    global cursor, db

    try:
        data = msg.payload.decode()
        print("\nReceived:")
        print(data)

        lines = data.strip().split("\n")

        temperature = float(lines[0].split(":")[1].strip().replace("C", ""))
        pressure = float(lines[1].split(":")[1].strip().replace("hPa", ""))
        humidity = float(lines[2].split(":")[1].strip().replace("%", ""))

        timestamp = datetime.now()

        cursor.execute("""
            INSERT INTO measurements
            (timestamp, temperature, humidity, pressure)
            VALUES (?, ?, ?, ?)
        """, (timestamp, temperature, humidity, pressure))

        db.commit()
        print("Saved to database.")

    except (ValueError, IndexError) as e:
        print("Could not process measurement:", e)

client.on_connect = on_connect
client.on_message = on_message

# Connect to Mosquitto
client.connect(MQTT_BROKER, MQTT_PORT, 60)

# Keep listening
client.loop_forever()
