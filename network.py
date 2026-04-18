import network
import json
import time
import ubinascii
from umqtt.simple import MQTTClient
import config
from display import Display
from storage import FileHandling, Database
import ntptime

#Wi-Fi - connection
#MQTT
#Kubios communication



#2nd send and receive data from Kubios
#3rd save at least 3 files of history with NTP timestamp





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
        
        
        
        #Display instance, so that we can write to OLED screen
        oled = Display()
        screen = oled.oled
        screen.fill(0)
        screen.text(f"MEAN HR: {int(meanHr)}bpm", 0, 5, 1)
        screen.text(f"MEAN PPI: {int(meanPpi)}ms", 0, 15, 1)
        screen.text(f"RMSSD: {int(rmssd)}ms", 0, 25, 1)
        screen.text(f"SDNN: {int(sdnn)}ms", 0, 35, 1)
        screen.text(f"SNS: {sns:.3f}", 0, 45, 1)
        screen.text(f"PNS: {pns:.3f}", 0, 55, 1)
        screen.show()
    
    
    
    def run(self, wlan):
        #Retrieves the real MAC address of Pico
        realMac = self.realMac(wlan)
        
        #Connects to MQTT
        try:
            client = self.createClient(realMac)
        except Exception as e:
            print(f"Failed to connect to MQTT: {e}")
    
    
        
        #Sets the callback function for the mqtt messages
        client.set_callback(self.mqttCallback)
        
        #Subscribe to the Kubios response topic
        client.subscribe(config.responseTopic)
        
        #Clears old stored response before new request is sent
        self.latestResponse = None
        
        #Builds the request JSON
        requestPayload = self.buildRequestPayload(realMac)
        
        #Publishes the request to kubios/request
        print("Published to kubios/request")
        print(json.dumps(requestPayload))
        client.publish(config.requestTopic, json.dumps(requestPayload))
        
        #Saves current time so that the loop stops after 15 seconds
        startTime = time.ticks_ms()
        
        #Loop that checks for incoming mqtt messages
        while True:
            client.check_msg()
            
            #Will print the response in the sonsole and save it to a file,
            #if the response is valid and MAC address matches Pico's
            if self.latestResponse and self.latestResponse.get("mac") == realMac:
                print("Response received!")
                #Code for Level 3
#                 ntptime.settime()     
#                 realTime = time.localtime(time.time() + 3*3600)  #UTC + 3 hours for Finish timezone
#                 FileHandling(self.latestResponse, realTime).saveData()
                
                Database(realMac, "test2").saveHistory(config.requestTopicDatabase, Database(realMac, "test2").payloadRegisterDevice())   #Registers device in database
                
                #Should only be called when a new patient is registered, on one of first pages when selecting patient
                #Database(realMac, "test2").saveHistory(config.registerPatient, Database(realMac, "test3").payloadAddPatient())   #Registers patient
                
                patientId = Database(realMac, "test2").getPatientId()  #Gets patient list
                #Saves new data to database
                Database(realMac, "test2").saveHistory(config.saveMeasurements, Database(realMac, "test2").payloadAddMeasurements(patientId, self.latestResponse))
                break
    
            #Stops waiting if the timeout is exceeded
            #Will change it to print message to screen instead
            if time.ticks_diff(time.ticks_ms(), startTime) > config.timeoutMs:
                raise RuntimeError("Timed out while waiting for kubios/response")  
    
            #Small delay so the loop does not run too aggressively.
            time.sleep_ms(200)
        
        #Disconnect after work is done
        client.disconnect()
        print("Done")
        
        #Print results to screen has to come here
        self.toScreen()
        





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
    mqttClient.run(realWlan)


