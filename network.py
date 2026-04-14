import network
import json
import time
import ubinascii
from umqtt.simple import MQTTClient

#Wi-Fi - connection
#MQTT
#Kubios communication



#1st connect to WiFi and send the basic HRV analysis data over MQTT


#Information and settings needed for WiFi-connection
#Can be put into own file for constants, config.py

ssid = "KME759_AG8"
password = "Group_eight8"
broker_ip = "192.168.8.253"
broker_port = 21883



wlan_sta = network.WLAN(network.STA_IF)
wlan_sta.active(True)
wlan_mac = wlan_sta.config('mac')
print(wlan_mac.hex().upper())