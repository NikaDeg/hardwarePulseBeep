import network
import json
import time
import ubinascii
from umqtt.simple import MQTTClient
import config

#Wi-Fi - connection
#MQTT
#Kubios communication



#1st connect to WiFi and send the basic HRV analysis data over MQTT


#Information and settings needed for WiFi-connection
#Can be put into own file for constants, config.py

ssid = config.ssid
password = config.password
brokerIp = config.brokerIp
brokerPort = config.brokerPort

#MQTT topics used for publishing and subscription
#Are constants that can be saved in other file later
requestTopic = config.requestTopic
responseTopic = config.responseTopic
timeoutMs = config.timeoutMs        #The maximum waiting time for Kubios reply


class Wifi:
    def __init__(self, ssid, password):
        self.ssid = ssid
        self.password = password
    
    def connectWifi(self):
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        
        #If not already connected, then connect
        if not wlan.isconnected():
            print("Connecting to Wi-Fi...")
            wlan.connect(self.ssid, self.password)
            
            #Watis until Pico is connected, waits for 250ms per iteration
            while not wlan.isconnected():
                time.sleep_ms(250)
        print("Wi-Fi connected:", wlan.ifconfig()[0])
        return wlan




class MqttKubios:
    def __init__(self, brokerIp, brokerPort):
        self.brokerIp = brokerIp
        self.brokerPort = brokerPort
        
    def realMac(self):
        wlanSta = network.WLAN(network.STA_IF)
        wlanSta.active(True)
        wlanMac = wlanSta.config('mac')
        return wlanMac
        
    def createClient(self):
        client = MQTTClient(client_id = self.realMac(),
                            server = self.brokerIp,
                            port = self.brokerPort)
        client.connect(clean_session=True)
        return client
    
    def run(self):
        #Connects to MQTT
        try:
            client = self.createClient()
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
    
        #Sends MQTT message
        try:
            topic = requestTopic
            message = "HRV data"   #List of real HRV data from Maria's code later
            client.publish(topic, message)
            print(f"Sending to MQTT: {topic} -> {message}")
        except Exception as e:
            print(f"FFailed to send MQTT message: {e}")




#MAIN
            

try:
    #Creates wlan instance, and connects the Pico to Wifi
    wlan = Wifi(ssid, password)
    wlan.connectWiif()
except Exception as e:
    print(f"Failed to connect to WiFi: {e}")
else:
    #Sends HRV data over MQTT
    mqttClient = MqttKubios(brokerIP, brokerPort)
    mqttClient.run()
