# IoTProject2026
 Micropython script to send BME280 data to a MQTT broker with TLS certificate handling. Project by Petar Kolev and Mohammad Najifazirini.

**1. main.py – Main ESP32 Program**

This is the main MicroPython script executed by the ESP32, connecting to the BME280 sensor using I²C and to the the Wi-Fi network, synchronizing the time using NTP, and establishes a secure MQTT connection using TLS. It then continuously reads temperature, humidity and pressure measurements and publishes them to a MQTT topic `esp32/bme280` every two seconds.

**2. bme280.py – Sensor Driver**

This file contains the MicroPython driver for the BME280 sensor. It handles communication with the sensor and allows the retrieval of temperature, humidity and atmospheric pressure measurements.

**3. boot.py – Startup Configuration**

This file is used for the ESP32's initial startup configuration and performs a given operation at the time of boot. It is irrelevant in this case, left empty, thus not present.

**4. ca.crt – TLS Certificate**

This file contains the Certificate Authority (CA) certificate used by the ESP32 to verify the identity of the MQTT broker. It helps establish a trusted, encrypted connection and protects communication between the ESP32 and the broker. We are aware that in any practical and industrial settings posting it out in the open is a detrimental mistake, but in this specific case it is published here for the sake of assessment of our work.

**5. mqtt_database.py – Raspberry Pi Python**

This file materializes the MQTT broker with Mosquitto, authencitates TLS certificate signatures when the client tries to connect and creates a listening loop for the ESP32 messages. It also creates a SQLite database to store readings.

**6. sqlite_to_azure.py - Raspberry Pi Python**

This script retrieves new sensor measurements from the Raspberry Pi's SQLite database and sends them to Azure IoT Hub as JSON messages, including the sensor values and timestamps. It makes use of tracking of the last successfully sent database ID to avoid resending old measurements, repeats the process every two seconds. It safely disconnects from Azure when stopped.
