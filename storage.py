import config
import json
import os
from display import Display
import time
from umqtt.simple import MQTTClient

#Configure JSON files
#Save and load


class FileHandling:
    def __init__(self, data, time):
        self.data = data
        self.ntpStamp = time
    
    #Saves Kubios response into JSON file on Pico
    def saveData(self):
        self._addNtpStamp()
        #Checking how many saved responses, and appending new response
        #If file contains more than 5 responses, earliest file will be deleted before file is appended
        counter = 0
        with open(config.dataFile, "r") as file:
            for line in file:
                counter += 1
                
            #Deletes the earliest record so there is not more than 5 saved responses in the history
            if counter > 4:
                self._deleteFirstLine()
            
            with open(config.dataFile, "a") as file:
                #Converts the dictionary to a string
                #Since new json objects should be appended over time
                file.write(json.dumps(self.data) + "\n")
    
    def _deleteFirstLine(self):
        temporaryFile = "temporary.jsonl"
        
        with open(config.dataFile, "r") as file:
            #Reads all lines of file, and saves to a list so we can access the lines by indexes
            lines = file.readlines()
            #Reads all lines except the first, and writes them to a new file
            with open(temporaryFile, "w") as fileTemporary:
                for i in range(1, len(lines)):
                    fileTemporary.write(lines[i])
            
            #Removes the old file, and changes the name of the new file to the same as the old file's name
            os.remove(config.dataFile)
            os.rename(temporaryFile, config.dataFile)
            print("First line is deleated")
            
    def _addNtpStamp(self):
        self.data["ntpStamp"] = self.ntpStamp




class History:
    def __init__(self):
        self.oled = Display().oled
        
    def historyList(self):
        #Reading file
        with open(config.dataFile, "r") as file:
            #Reads all lines of file, and saves them to a list
            lines = file.readlines()
            
            y = 10
            self.oled.fill(0)
            #Displays all Kubios responses
            for i in range(0, len(lines)):
                self.oled.text(f"Measurement {i + 1}", 0, y, 1)
                y += 10
            
            self.oled.show()
            time.sleep(2)
            self._showData(0)
            
    def _showData(self, index):
        with open(config.dataFile, "r") as file:
            lines = file.readlines()
            #The response we want to access data from, converted from string to a dictionary
            lines.reverse()
            data = json.loads(lines[index])
            
            ntpStamp = data["ntpStamp"]
            meanHr = data["data"]["analysis"]["mean_hr_bpm"]
            meanPpi = data["data"]["analysis"]["mean_rr_ms"]
            rmssd = data["data"]["analysis"]["rmssd_ms"]
            sdnn = data["data"]["analysis"]["sdnn_ms"]
            sns = data["data"]["analysis"]["sns_index"]
            pns = data["data"]["analysis"]["pns_index"]
            
            
            self.oled.fill(0)
            self.oled.text(f"{ntpStamp[2]:02d}.{ntpStamp[1]:02d}.{ntpStamp[0]} {ntpStamp[3]:02d}:{ntpStamp[4]:02d}", 0, 0, 1)
            self.oled.text(f"MEAN HR: {int(meanHr)}bpm", 0, 11, 1)
            self.oled.text(f"MEAN PPI: {int(meanPpi)}ms", 0, 20, 1)
            self.oled.text(f"RMSSD: {int(rmssd)}ms", 0, 29, 1)
            self.oled.text(f"SDNN: {int(sdnn)}ms", 0, 38, 1)
            self.oled.text(f"SNS: {sns:.3f}", 0, 47, 1)
            self.oled.text(f"PNS: {pns:.3f}", 0, 56, 1)
            self.oled.show()




class Database:
    def __init__(self, mac, patientName):
        #Real mac address of Pico
        self.realMac = mac
        #Stores the latest valid MQTT response
        self.latestResponse = None
        self.patientName = patientName
        
    
    def mqttCallback(self, topic, msg):
        #Is called automatically when a MQTT message arrives
        
        #Ignores messages from any other topic than database/response
        if topic != config.responseTopicDatabase:
            return
        try:
            #Converts json message to Python object
            self.latestResponse = json.loads(msg)
        except ValueError:
            #If message is not valid
            self.latestResponse = None
    
    def payloadRegisterDevice(self):
        return {
            "mac": self.realMac,
            "device_name": config.deviceName
            }
    
    def payloadAddPatient(self):
        return {
            "mac": self.realMac,
            "patient_name": self.patientName
            }
    
    
    def payloadListPatients(self):
        return {
            "mac": self.realMac
            }
    
    def payloadAddMeasurements(self, id, data):
        return {
            "mac": self.realMac, 
            "timestamp": time.time(),
            "mean_hr": data["data"]["analysis"]["mean_hr_bpm"],
            "mean_ppi": data["data"]["analysis"]["mean_rr_ms"],
            "rmssd": data["data"]["analysis"]["rmssd_ms"],
            "sdnn": data["data"]["analysis"]["sdnn_ms"],
            "sns": data["data"]["analysis"]["sns_index"], 
            "pns": data["data"]["analysis"]["pns_index"], 
            "patient_id": int(id)
        }
    
    
    
    
    
    def _checkMessages(self, client):
        startTime = time.ticks_ms()
        
        #Waiting for database response
        while True:
            #Checking if response has arrived
            client.check_msg()
            
            if self.latestResponse is not None and self.latestResponse.get("mac") == self.realMac:
                print("Response received:")
                print(json.dumps(self.latestResponse))
                break
            
            if time.ticks_diff(time.ticks_ms(), startTime) > config.timeoutMsDatabase:
                raise RuntimeError("Timed out waiting for database/resposne")
            
            time.sleep_ms(200)
            
            
            
    
    def saveHistory(self, publishTopic, payload):
        #Creates Mqtt client and connects it to the broker
        client = MQTTClient(client_id = self.realMac,
                            server = config.brokerIp,
                            port = config.brokerPort)
        
        client.set_callback(self.mqttCallback)   #Registering callback
        
        #Connecting broker and subcribing to the database response topic
        client.connect()
        client.subscribe(config.responseTopicDatabase)
        
        #Publishing registration request to topic
        client.publish(publishTopic, json.dumps(payload))
        print("Published to database/devices/add")
        print(json.dumps(payload))
        
        #Checking for incoming mqtt messages
        #self._checkMessages(client)
        startTime = time.ticks_ms()
        
        #Waiting for database response
        while True:
            #Checking if response has arrived
            client.check_msg()
            
            if self.latestResponse is not None and self.latestResponse.get("mac") == self.realMac:
                print("Response received:")
                print(json.dumps(self.latestResponse))
                break
            
            if time.ticks_diff(time.ticks_ms(), startTime) > config.timeoutMsDatabase:
                raise RuntimeError("Timed out waiting for database/resposne")
            
            time.sleep_ms(200)
        
        client.disconnect()
        print("done")
        return self.latestResponse
    
    
    #Sends request for list of measurements
    #Gives the ID for existing patient
    def getPatientId(self):
        dataList = self.saveHistory(config.requestPatientList, self.payloadListPatients())
        patientList = dataList["data"]
        print("patientList", patientList)

        id = None
        for i in range(len(patientList)):
            if patientList[i]["Name"] == self.patientName:
                id = patientList[i]["ID"]
        
        print(id)
        return id
    
    
