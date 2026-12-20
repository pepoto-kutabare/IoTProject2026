# IoTProject2026
 Micropython script to send BME280 data to a MQTT broker with TLS certificate handling. Project by Petar Kolev and Mohammad Najifazirini.

**1. wokwi folder – Main ESP32 Program**

This folder contains the Wokwi simulation of the ESP32 microcontroller connected to a BME280 environmental sensor. [Wokwi](https://wokwi.com/) is a free-access online microelectronics emulator. Here a Logic Analyzer is incorporated to capture and monitor the digital communication signals between the ESP32 and the sensor, particularly the I²C (SDA and SCL) lines. The captured signals are intended to be exported and subsequently analyzed using PulseView, allowing a closer examination of the communication protocol, signal timing and data transmission between the devices. One can copy paste all the files into the website to get the files we used, export into .vcd and paste into PulseView to examine simulated I2C communicaiton. It is a nice emulated alternative for individuals who do not have all the needed physical devices at hand

**2. main.py – Main ESP32 Program**

This is the main MicroPython script executed by the ESP32, connecting to the BME280 sensor using I²C and to the the Wi-Fi network, synchronizing the time using NTP, and establishes a secure MQTT connection using TLS. It then continuously reads temperature, humidity and pressure measurements and publishes them to a MQTT topic `esp32/bme280` every two seconds.

**3. bme280.py – Sensor Driver**

This file contains the MicroPython driver for the BME280 sensor. It handles communication with the sensor and allows the retrieval of temperature, humidity and atmospheric pressure measurements.

**4. boot.py – Startup Configuration**

This file is used for the ESP32's initial startup configuration and performs a given operation at the time of boot. It is irrelevant in this case, left empty, thus not present.

**5. ca.crt – TLS Certificate**

This file contains the Certificate Authority (CA) certificate used by the ESP32 to verify the identity of the MQTT broker. It helps establish a trusted, encrypted connection and protects communication between the ESP32 and the broker. We are aware that in any practical and industrial settings posting it out in the open is a detrimental mistake, but in this specific case it is published here for the sake of assessment of our work.

**6. mqtt_database.py – Raspberry Pi Python**

This file materializes the MQTT broker with Mosquitto, authencitates TLS certificate signatures when the client tries to connect and creates a listening loop for the ESP32 messages. It also creates a SQLite database to store readings.

**7. sqlite_to_azure.py - Raspberry Pi Python**

This script retrieves new sensor measurements from the Raspberry Pi's SQLite database and sends them to Azure IoT Hub as JSON messages, including the sensor values and timestamps. It makes use of tracking of the last successfully sent database ID to avoid resending old measurements, repeats the process every two seconds. It safely disconnects from Azure when stopped.

**8. appette.py – Raspberry Pi Sensor Dashboard**

This file implements an interactive web-based dashboard using Streamlit to visualize and analyze the environmental measurements collected by the BME280 sensor and stored in the Raspberry Pi's SQLite database. It is stored inside the Raspberry Pi. It retrieves temperature, humidity and atmospheric pressure readings directly from the database. Those values get monitored the latest  through gauge indicators and time-series graphs. The dashboard provides several time-frame filtering options such as from the  last 15 minutes to the last 30 days, as well as custom date selection. It automatically refreshes every five seconds to display newly recorded measurements. It can also show the underlying received measurement data in tabular form. 

**9. sensor_data.db - SQLite Database File**

The database and table gets created here
