""""
import bme280
import machine
from machine import I2C, Pin
import time
import network
from umqtt.simple import MQTTClient

    #################
    #      BME
    #################
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
bme = bme280.BME280(i2c)

    #################
    #      WIFI
    #################

ssid = "MAHTAB 1982"
password = "1065T0$c"

wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(ssid, password)

while not wifi.isconnected():
    print("\nConnecting...")
    time.sleep(1)

print("\nConnected!")
print(wifi.ifconfig())

    #################
    #     MQTT
    #################
    
mqtt_server = "192.168.137.138"
client = MQTTClient("ESP32", mqtt_server)
client.connect()

print("\nConnected to MQTT broker!\n")



while True:
    
    #################
    #      BME
    #################
    
    bme.read()
    
    data = ("Temprature: " + str(bme.temperature)+
           "\nPressure: " + str(bme.pressure)+
           "\nhumidity: " + str(bme.humidity)+"\n")
    
    print(data)
    
    #################
    #     MQTT
    #################
    
    client.publish(b"esp32/bme280", data.encode())
    
    
    time.sleep(2)
    
######################

"""
import ntptime
import bme280
import machine
from machine import I2C, Pin
import time
import network
import ssl
from umqtt.simple import MQTTClient

#################
#      BME280
#################

i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
bme = bme280.BME280(i2c)

#################
#      WIFI
#################

ssid = "MAHTAB 1982"
password = "1065T0$c"

wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(ssid, password)

timeout = 10
start_time = time.time()

while not wifi.isconnected():
    if time.time() - start_time >= timeout:
        wifi.disconnect()
        raise RuntimeError("Wi-Fi connection timeout after 10 seconds")

    print("Connecting to Wi-Fi...")
    time.sleep(1)

print("\nWi-Fi connected!")
print(wifi.ifconfig())

print("Synchronizing time...")

try:
    ntptime.settime()
    print("Time synchronized!")
    print(time.localtime())
except Exception as e:
    print("NTP synchronization failed:", e)

#################
#    MQTT / TLS
#################

mqtt_server = "192.168.137.138"
mqtt_port = 8883

# Load the CA certificate stored on the ESP32
with open("ca.crt", "rb") as f:
    ca_cert = f.read()

ssl_params = {
    "cert_reqs": ssl.CERT_REQUIRED,
    "cadata": ca_cert,
    "server_hostname": mqtt_server
}

client = MQTTClient(
    client_id="ESP32",
    server=mqtt_server,
    port=mqtt_port,
    user="pemo",
    password="hama",
    ssl=True,
    ssl_params=ssl_params
)
client.connect()

print("\nTLS handshake successful!")
print("Connected securely to MQTT broker!")

#################
#    MAIN LOOP
#################

while True:

    # Read BME280 sensor
    bme.read()

    data = (
        "Temperature: " + str(bme.temperature) +
        "\nPressure: " + str(bme.pressure) +
        "\nHumidity: " + str(bme.humidity) + "\n"
    )

    print(data)

    # Publish sensor readings over encrypted MQTT
    client.publish(b"esp32/bme280", data.encode())

    time.sleep(2)    
    
    