import network


#Wi-Fi - connection
#MQTT
#Kubios communication



wlan_sta = network.WLAN(network.STA_IF)
wlan_sta.active(True)
wlan_mac = wlan_sta.config('mac')
print(wlan_mac.hex().upper())
