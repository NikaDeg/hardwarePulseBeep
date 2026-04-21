import network
import json
import time
import ubinascii
from umqtt.simple import MQTTClient
import config
from display import Display
from storage import FileHandling, Database, History
import ntptime

#Wi-Fi - connection
#MQTT
#Kubios communication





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
        self.latestResponse = None
        
    
    #Gets the real MAC address of the Pico
    def realMac(self, wlan):
        wlanMac = wlan.config('mac')
        return ubinascii.hexlify(wlanMac).decode().upper()
        
    
    #Connects to MQTT
    def createClient(self, mac):
        client = MQTTClient(client_id = mac,
                            server = self.brokerIp,
                            port = self.brokerPort)
        client.connect(clean_session=True)
        return client
    
    #Is automatically called when a subscribed MQTT message arrives
    def mqttCallback(self, topic, msg):
        
        #Ignores all messages that are not from topic kubios/response
        if topic != config.responseTopic:
            return
        
        try:
            #Tries to convert JSON text to Python object
            self.latestResponse = json.loads(msg)
        except ValueError:
            #If not possible, store as None
            self.latestResponse = None
    
    
    #Builds the JSON request payload to be sent Kubios proxy
    def buildRequestPayload(self, macAddress):
        return {
            "mac": macAddress,     #Pico's identity, real MAC address
            "type": "RRI",         #means data contains PPI values
            "data": [
                828, 836, 852, 760, 800, 796, 856, 824, 808, 776,
                724, 816, 800, 812, 812, 812, 756, 820, 812, 800
                ],
            "analysis": {"type": "readiness"}   #requests readiness analysis
            }
    
    
    #Saves Kubios results to a JSON file locally on Pico
    def saveJsonToPico(self, filename, data):
        #'w' will create the file if it does not exist, and
        #overwrite the old contents if it already exists
        with open(filename, "w") as file:
            json.dump(data, file)
    
    #Displays Kubios results to OLED screen
    def toScreen(self):
        #Getting the values from Kubios response
        meanHr = self.latestResponse["data"]["analysis"]["mean_hr_bpm"]
        meanPpi = self.latestResponse["data"]["analysis"]["mean_rr_ms"]
        rmssd = self.latestResponse["data"]["analysis"]["rmssd_ms"]
        sdnn = self.latestResponse["data"]["analysis"]["sdnn_ms"]
        sns = self.latestResponse["data"]["analysis"]["sns_index"]
        pns = self.latestResponse["data"]["analysis"]["pns_index"]
        
        #Calling kubios_results from display class to show results
        Display().kubios_results(meanHr, meanPpi, rmssd, sdnn, sns, pns)
        
    
    
    
    def _checkMessages(self, client, realMac):
        startTime = time.ticks_ms()
        database = Database(realMac, "test4")   #Instance of Database class
        
        #Loop that checks for incoming mqtt messages
        while True:
            client.check_msg()
            
            #Will print the response to the console and save it to a file,
            #if the response is valid and MAC address matches Pico's
            if self.latestResponse and self.latestResponse.get("mac") == realMac:
                print("Response received!")
                #Code for Level 3
                ntptime.settime()     
                realTime = time.localtime(time.time() + 3*3600)  #UTC + 3 hours for Finish timezone
                FileHandling(self.latestResponse, realTime).saveData()
                
                #Code for Level 4
                database.saveHistory(config.requestTopicDatabase, database.payloadRegisterDevice())   #Registers device in database
                
                #Should only be called when a new patient is registered, on one of first pages when selecting patient
                #IF WE HAVE TIME
                #database.saveHistory(config.registerPatient, database.payloadAddPatient())   #Registers patient
                
                #patientId = database.getPatientId()  #Gets patient list
                #Saves new data to database
                #database.saveHistory(config.saveMeasurements, database.payloadAddMeasurements(patientId, self.latestResponse))
                Display().history()
                break
    
            #Stops waiting if the timeout is exceeded
            #Will change it to print message to screen instead
            if time.ticks_diff(time.ticks_ms(), startTime) > config.timeoutMs:
                raise RuntimeError("Timed out while waiting for kubios/response")  
    
            #Small delay so the loop does not run too aggressively.
            time.sleep_ms(200)
            
        
    
    def run(self, wlan):
        
        realMac = self.realMac(wlan)   #Retrieves the real MAC address of Pico
        
        #Connects to MQTT
        try:
            client = self.createClient(realMac)
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
    
        client.set_callback(self.mqttCallback)  #Sets the callback function for the mqtt messages
        client.subscribe(config.responseTopic)  #Subscribe to the Kubios response topic
        
        self.latestResponse = None   #Clears old stored response before new request is sent
        
        requestPayload = self.buildRequestPayload(realMac)   #Builds the request JSON
        
        print("Published to kubios/request")
        print(json.dumps(requestPayload))
        #Publishes the request to kubios/request
        client.publish(config.requestTopic, json.dumps(requestPayload))

        self._checkMessages(client, realMac)   #Checks for incomming mqtt messages
        
        #Disconnect after work is done
        client.disconnect()
        print("Done")
        
        #Print results to screen has to come here
        #self.toScreen()
        
        
    def simpleMqtt(self, hrvData, wlan):
        realMac = self.realMac(wlan)
        client = self.createClient(realMac)
        client.connect(clean_session = True)
        try:
            client.publish(config.requestTopic, hrvData)
            print("Data sent")
        except Exception as e:
            print(f"Failed to send MQTT message: {e}")



#MAIN
            

try:
    #Creates wlan instance, and connects the Pico to Wifi
    wlan = Wifi(config.ssid, config.password)
    realWlan = wlan.connectWifi()
except Exception as e:
    print(f"Failed to connect to WiFi: {e}")
else:
    #Sends HRV data over MQTT
    mqttClient = MqttKubios(config.brokerIp, config.brokerPort)
#    mqttClient.run(realWlan)
    mqttClient.simpleMqtt("Hello", realWlan)




