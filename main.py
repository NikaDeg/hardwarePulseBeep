from menu import Menu, Encoder, Button
from connection import Wifi
from display import Display


#Has start running menu script that then branches out and runs everything else aswell
menu = Menu(Display(), Encoder(10, 11), Button(12))
while True:
#     try:
#         #Creates wlan instance, and connects the Pico to Wifi
#         wlan = Wifi(config.ssid, config.password)
#         realWlan = wlan.connectWifi()
#     except Exception as e:
#         print(f"Failed to connect to WiFi: {e}")
#     else:
#         #Sends HRV data over MQTT
#         mqttClient = MqttKubios(config.brokerIp, config.brokerPort)
#         mqttClient.run(realWlan)
#         mqttClient.simpleMqtt("Hello", realWlan)

    menu.run()

