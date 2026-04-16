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
        
    def realMac(self, wlan):
        wlanMac = wlan.config('mac')
        return ubinascii.hexlify(wlanMac).decode().upper()
        
    def createClient(self, wlan):
        client = MQTTClient(client_id = self.realMac(wlan),
                            server = self.brokerIp,
                            port = self.brokerPort)
        client.connect(clean_session=True)
        return client
    
    def run(self, wlan):
        #Connects to MQTT
        try:
            client = self.createClient(wlan)
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
    
        #Sends MQTT message
        try:
            topic = config.requestTopic
            message = "HRV data"   #List of real HRV data from Maria's code later
            client.publish(topic, message)
            print(f"Sending to MQTT: {topic} -> {message}")
        except Exception as e:
            print(f"FFailed to send MQTT message: {e}")




#MAIN 1
            

try:
    #Creates wlan instance, and connects the Pico to Wifi
    wlan = Wifi(config.ssid, config.password)
    realWlan = wlan.connectWifi()
except Exception as e:
    print(f"Failed to connect to WiFi: {e}")
else:
    #Sends HRV data over MQTT
    mqttClient = MqttKubios(config.brokerIp, config.brokerPort)
    mqttClient.run(realWlan)
