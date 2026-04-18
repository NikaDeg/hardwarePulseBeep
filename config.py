#Information and settings needed for WiFi-connection
ssid = "KME759_AG8"
password = "Group_eight8"
brokerIp = "192.168.8.253"
brokerPort = 21883

#MQTT topics used for publishing and subscription
requestTopic = b"kubios/request"
responseTopic = b"kubios/response"
timeoutMs = 15000       #Maximum time we will wait for response from Kubios

# Name of the file where the latest Kubios response will be saved on the Pico.
# If the program is run again, this file will be overwritten with the new result.
dataFile = "kubios_response.json"


#The the that will be stored for this device in the database
deviceName = "My Pico Device"


#MQTT topics for device registration, response, register patient, request list
#of patient, and save patient measurements
requestTopicDatabase = b"database/devices/add"
responseTopicDatabase = b"database/response"
registerPatient = b"database/patients/add"
requestPatientList = b"database/patients/list"
saveMeasurements = b"database/records/add"
timeoutMsDatabase = 10000       #Maximum time we will wait for response from database
