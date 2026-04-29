from machine import Pin
import time
from fifo import Fifo
import micropython
from display import Display
from sampling import Sampling    ####################
from processing import Processing ###################
micropython.alloc_emergency_exception_buf(200)
from connection import MqttKubios, Wifi
import config
from storage import Database

class Encoder:
    def __init__(self, a, b):
        self.a = Pin(a, Pin.IN)
        self.b = Pin(b, Pin.IN)
        self.fifo = Fifo(30, typecode='i')
        self.a.irq(handler=self.handler, trigger=Pin.IRQ_RISING, hard=True)
        self.shouldAddValue = False

    
    def handler(self, pin):
        if self.shouldAddValue == True:     #Will only put values into fifo during certain states so it does not fill up in the background
            if self.b():
                self.fifo.put(-1)
            else:
                self.fifo.put(1)

class Button:
    def __init__(self, pin):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.pressed = False
        self.last_press = 0
        self.pin.irq(trigger=Pin.IRQ_FALLING, handler=self.handler)


    def handler(self, pin):
        start_time = time.ticks_ms()
        if time.ticks_diff(start_time, self.last_press) > 250:
            self.pressed = True
            self.last_press = start_time

    def is_pressed(self):
        if self.pressed:
            self.pressed = False
            return True
        return False

class Menu:
    def __init__(self, display, encoder, button, return_button):
        self.display = display
        self.encoder = encoder
        self.button = button
        self.return_button = return_button
        
        
        #indexes in menu options
    
        self.measure_HR_index = 0
        self.HRV_analysis_index = 1
        self.kubios_menu_index = 2
        self.history_menu_index = 3

        #states 
    
        self.main_menu = 10
        self.instructions = 11
        self.first_results = 12
        self.collecting = 13
        self.sending = 14
        self.second_results = 15
        self.error_kubios = 16
        self.kubios_results = 17
        self.history = 18
        self.history_results = 19
        self.user_selection = 20
        self.settings_page = 21
        self.checkWifi = 22
        
        #starting from the main_menu
        
        self.state = self.user_selection
        self.last_state = None
        self.menu_index = 0
        self.last_menu_index = -1
        
        #Filtered PPI list and usernames
        self.filtered_PPI_list = []
        self.patient_names = self.get_users()
        self.user = None

    def check_button(self):
        
        #checking if return_button is pressed
        if self.return_button.is_pressed():
            self.state = self.main_menu
            self.menu_index = 0
            return
        
        #scrolling here by rotating the encoder
        
        if self.encoder.fifo.has_data() and (self.state == self.main_menu or self.state == self.history or self.state == self.user_selection or self.state == self.settings_page):
            
            
            while self.encoder.fifo.has_data():
                
                move = self.encoder.fifo.get()
                self.menu_index += move
                
                last_menu_index = 3 #if self.state == self.main_menu else 4

                if self.menu_index < 0:
                    self.menu_index = 0
                elif self.menu_index > last_menu_index:
                    self.menu_index = last_menu_index + 1
       
                    
        # actions when pressing button, choosing option
        
        if self.button.is_pressed():

            if self.state == self.main_menu:
                if self.menu_index == self.measure_HR_index or self.menu_index == self.HRV_analysis_index or self.menu_index == self.kubios_menu_index:
                    self.state = self.instructions
                elif self.menu_index == self.history_menu_index:
                    self.state = self.history
                else:
                    self.state = self.settings_page

            elif self.state == self.instructions:
                if self.menu_index == self.measure_HR_index:       # measure_HR -> instuctions -> collecting ->
                    self.state = self.first_results
                    
                elif self.menu_index == self.HRV_analysis_index:    # HRV_analysis -> instuctions -> collecting ->
                    self.state = self.second_results
                    
                else:
                    self.state = self.kubios_results     
        
            elif self.state == self.collecting: self.state = self.sending
    
            elif self.state == self.sending:
                if self.menu_index == self.HRV_analysis_index :
                    self.state = self.second_results
                else:
                    self.state = self.kubios_results
                    self.display.sending()
            
            elif self.state == self.history: self.state = self.history_results
                
            elif self.state == self.first_results or self.state == self.second_results or self.state == self.kubios_results or self.state == self.history_results:
                self.state = self.main_menu
                
            elif self.state == self.user_selection:
                #sets username as long as patient_names is not an empty list
                if not self.patient_names == []:
                    self.user = self.patient_names[self.menu_index]
                    self.menu_index = 0
                self.state = self.main_menu    #Sets new state to main menu
            
            elif self.state == self.settings_page:
                #Index 0 means that user wants to change user, and index 1 means that user wants to check wifi connection
                if self.menu_index == 0:
                    self.state = self.user_selection
                else:
                    self.state = self.checkWifi
            
            elif self.state == self.checkWifi: self.state = self.main_menu
  
    
    def check_states(self):
        #Checks the current state, and will only set encoder.shouldAddValue to True if during certain states to avoid fifo to fill up
        if not (self.state == self.main_menu or self.state == self.history or self.state == self.user_selection or self.state == self.settings_page):
            self.encoder.shouldAddValue = False
        else:
            self.encoder.shouldAddValue = True
        
        #do nothing if state or menu_index did not change
        if self.state == self.last_state and self.menu_index == self.last_menu_index: return
        
        #here what states are actually do + drawings
        if self.state == self.main_menu: self.display.main_menu(self.menu_index)
        
        elif self.state == self.instructions: self.display.instructions()

        elif self.state == self.first_results: #														
            # START MEASURING:
            sampling = Sampling()
            sampling_PPI_list = sampling.run_sampling(self.return_button)
            
            if sampling_PPI_list == [1]: #interrupded
                self.button.pressed = False
                self.display.sample_interrupt()
                
            else:    # PROCESS COLLECTED DATA
                processing = Processing(sampling_PPI_list)            
                bpm_first_result = int(processing.calculate_BPM(processing.PPI_list_unfiltered))
                self.display.first_option_results(bpm_first_result)
            
        #####################
        elif self.state == self.second_results:																					
            #MEASURING:
            sampling = Sampling()
            sampling_PPI_list = sampling.run_sampling(self.return_button)
            
            if sampling_PPI_list == [1]: #interrupded
                self.button.pressed = False
                self.display.sample_interrupt()
            else: # PROCESS COLLECTED DATA
                processing = Processing(sampling_PPI_list)
                bpm = int(processing.calculate_BPM(processing.PPI_list_unfiltered))
                mean_PPI_value = int(processing.calculate_mean_PPI(processing.PPI_list_unfiltered))
                RMSSD = processing.calculate_RMSSD(processing.PPI_list_unfiltered)
                SDNN = processing.calculate_SDNN(processing.PPI_list_unfiltered)
                #(self, hr, ppi, rmssd, sdnn):
                self.display.second_option_results(bpm, mean_PPI_value, RMSSD, SDNN) ######
                
                realWlan = self.connectWifi()
                if realWlan is not None:
                    hrvData = [bpm, mean_PPI_value, RMSSD, SDNN]
                    MqttKubios(config.brokerIp, config.brokerPort, self.filtered_PPI_list, self.user).simpleMqtt(hrvData, realWlan)

        elif self.state == self.kubios_results:
            sampling_PPI_list = Sampling().run_sampling(self.return_button)  #Unfiltered PPI list from sampling of 40 seconds
            if sampling_PPI_list == [1]:
                self.button.pressed = False
                self.display.sample_interrupt()
            else:
                self.filtered_PPI_list = Processing(sampling_PPI_list).filtering_PPI_list(sampling_PPI_list)   #Filters the unfiltered list that was collected
                self.display.sending()
                #Gets wlan to be sent to kubios part later, and connects to Wifi
                realWlan = self.connectWifi()
                if realWlan is not None:
                    #Sends data to Kubios as long as the device is actually connected to Wifi
                    MqttKubios(config.brokerIp, config.brokerPort, self.filtered_PPI_list, self.user).run(realWlan)
                else:
                    self.display.kubios_error()  #Displays error page if wifi is not connected
        
        elif self.state == self.history and self.state != self.last_state:
            #reset indexes to select first history
            self.menu_index = 0
            self.last_menu_index = 0
            self.display.show_history_list(self.menu_index)
            
        elif self.state == self.history and self.menu_index != self.last_menu_index: self.display.show_history_list(self.menu_index)
                    
        elif self.state == self.history_results: self.display.show_history(self.menu_index)
            
        elif self.state == self.user_selection:
            #Was not connected to Wifi if patient_names is an empty list. Will display user selection page if device connected to wifi
            if self.patient_names == []:
                self.display.wifiNotConnected()
            else:
                if self.menu_index > 2: self.menu_index = 2
                self.display.user_selection(self.menu_index, self.patient_names)
            
        elif self.state == self.settings_page:
            if self.menu_index > 1: self.menu_index = 1
            self.display.showSettings(self.menu_index)
            
        elif self.state == self.checkWifi: self.display.checkWifi()
    
        self.last_state = self.state
        self.last_menu_index = self.menu_index
        
    def show_history_list(self, count):
        self.state = self.history
    
    
    #Connects to Wifi
    def connectWifi(self):
        #Connecting to Wifi
        try:
            #Creates wlan instance, and connects the Pico to Wifi
            wlan = Wifi(config.ssid, config.password)
            realWlan = wlan.connectWifi()
            return realWlan
        except Exception as e:
            print(f"Failed to connect to WiFi: {e}")
    
    
    #Get patient name that the user chooses
    def get_users(self):
        self.display.connectingWifi()
        realWlan = self.connectWifi()  #Tries to connect to Wifi
        
        if not(realWlan and realWlan.isconnected()):  #Will return empty list if wifi failed to connect
            print("Wifi connection failed")
            return []
        #If wifi was conncted successfully, it will try to retrieve the list of patients from Kubios, and save it to self.patient_names    
        try:
            realMac = MqttKubios(config.brokerIp, config.brokerPort, None, None).realMac(realWlan)
            patientList = Database(realMac, None).getPatientList()
            if patientList is None or "data" not in patientList:
                return []
            patientNames =  []
            for i in range(len(patientList["data"])):
                patientNames.append(patientList["data"][i]["Name"])    
            return patientNames
        except:
            print("Could not connect to Wifi")
            return []
    
    
    
    def run(self):
        self.check_button()
        self.check_states()
        




