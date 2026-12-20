#!/usr/bin/env python3

import sqlite3
import json
import time
import os

import config
from azure.iot.device import IoTHubDeviceClient, Message


DB = "/home/#USERNAME/sensor_data.db"
STATE_FILE = "/home/#USERNAME/minoriot-setup/azure_last_id.txt"


def get_last_id():
    if not os.path.exists(STATE_FILE):
        return 0

    with open(STATE_FILE, "r") as f:
        content = f.read().strip()

    if not content:
        return 0

    return int(content)


def save_last_id(last_id):
    with open(STATE_FILE, "w") as f:
        f.write(str(last_id))


def get_current_max_id():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT COALESCE(MAX(id), 0) FROM measurements")
    max_id = cursor.fetchone()[0]

    conn.close()

    return max_id


def get_new_measurements(last_id):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, timestamp, temperature, humidity, pressure
        FROM measurements
        WHERE id > ?
        ORDER BY id ASC
        """,
        (last_id,)
    )

    rows = cursor.fetchall()
    conn.close()

    return rows



def send_measurement(client, row):
    from datetime import datetime

    data = {
        "deviceId": "Raspberry Pi - ESP32",
        "timestamp": row["timestamp"],
        "sentToAzure": datetime.now().astimezone().isoformat(),
        "temperature": row["temperature"],
        "humidity": row["humidity"],
        "pressure": row["pressure"]
    }

    message = Message(json.dumps(data))
    message.content_encoding = "utf-8"
    message.content_type = "application/json"

    client.send_message(message)

    print(f"Sent to Azure - SQLite ID {row['id']}:")
    print(json.dumps(data, indent=2))


def main():

    last_id = get_last_id()

    # If this is the first run, ignore all historical data.
    # Start from the newest row currently in the database.
    if last_id == 0:
        last_id = get_current_max_id()
        save_last_id(last_id)

    print(f"Starting from database ID: {last_id}")

    print("Connecting to Azure IoT Hub...")

    client = IoTHubDeviceClient.create_from_connection_string(
        config.IOTHUB_DEVICE_CONNECTION_STRING
    )

    client.connect()

    print("Connected to Azure IoT Hub")

    try:
        while True:

            rows = get_new_measurements(last_id)

            for row in rows:

                try:
                    send_measurement(client, row)

                    last_id = row["id"]
                    save_last_id(last_id)

                    print(f"Updated last_id to {last_id}")

                except Exception as e:
                    print(f"Error sending measurement: {e}")
                    break

            time.sleep(2)

    except KeyboardInterrupt:
        print("Stopping...")

    finally:
        client.shutdown()


if __name__ == "__main__":
    main()
