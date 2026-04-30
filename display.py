import network
from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
import config
import json
import framebuf
import user
import wifi_signal
import heart_logo
import flower

class Display:
    def __init__(self):
        i2c = I2C(1, scl=Pin(15), sda=Pin(14), freq=400000)
        self.oled = SSD1306_I2C(128, 64, i2c)
        self.image = framebuf.FrameBuffer(user.img, 8, 8, framebuf.MONO_VLSB)
        self.image2 = framebuf.FrameBuffer(wifi_signal.img, 9, 8, framebuf.MONO_VLSB)
        self.image3 = framebuf.FrameBuffer(heart_logo.img_logo, 128, 64, framebuf.MONO_HLSB)
        self.image4 = framebuf.FrameBuffer(flower.img, 8, 8, framebuf.MONO_VLSB)
        
    def clear_all(self):
        self.oled.fill(0)

    def show(self):
        self.oled.show()

    
    #Page to choose user from
    def user_selection(self, user_index, user_list):
        self.clear_all()
        
        for i in range(len(user_list)):
            option = user_list[i]
            y = 10 + i * 10
            
            self.oled.blit(self.image4, 0, y)
            self.oled.text(option, 15, y)
            
            if i == user_index:
                self.oled.text("<-", 110, y)
                
        self.show()
        
    #For showing settings options
    def showSettings(self, index):
        self.clear_all()
        self.oled.blit(self.image, 5, 20)
        self.oled.text("Change user", 20, 20)
        self.oled.blit(self.image2, 5, 40)
        self.oled.text("Check Wifi", 20, 40)
        if index == 0:
            self.oled.text("<-", 110, 20)
        else:
            self.oled.text("<-", 110, 40)
        
        self.oled.show()
        
    #Display that shows wether the device is connected to Wifi or not when choosing that option in settings
    def checkWifi(self):
        wifiStatus = network.WLAN(network.STA_IF)  #Gets the Wifi status
        self.clear_all()
        self.oled.blit(self.image2, 60, 5)
        if wifiStatus.isconnected():
            self.oled.text("Is connected", 15, 30)
        else:
            self.oled.text("Not connected", 15, 30)
        self.show()
            
    
    #Display that is shown if wifi connection failes
    def wifiNotConnected(self):
        print("in wifiNotConnected")
        self.clear_all()
        self.oled.text("WiFi connection", 5, 25, 1)
        self.oled.text("failed", 40, 35, 1)
        self.show()
        
    #Display that shows when starting up
    def connectingWifi(self):
        self.clear_all()
        self.oled.blit(self.image3, 0, 0)
        self.show()
    
    # the main menu
    # here 'selected' - is the option of the menu selected by user
    # arrow is on the selected menu option
    
    def main_menu(self, selected_option):
        self.clear_all()
        options_list = ["1.Measure HR", "2.HRV Analysis", "3.Kubios", "4.History", "5.Settings"]

        for i in range(len(options_list)):
            option = options_list[i]
            y = 10 + i * 10
            
            #highlighting selected option
            if i == selected_option:
                self.oled.fill_rect(0, y-1, 128, 10, 1)  
                self.oled.text(option, 0, y, 0)
            else:
                self.oled.text(option, 0, y, 1)

        self.show()
            
    # instructions screen
    
    def instructions(self):
        
        self.clear_all()
        self.oled.text("Place finger on", 4, 0)
        self.oled.text("sensor", 40, 8)
        self.oled.text("in 3 seconds", 15, 35)
        self.oled.text("PRESS BUTTON", 15, 50)
        self.show()

    # 1st menu option + results screen
    # here we take bpm number from other file (measuring)
    
    def first_option_results(self, bpm):   

        self.clear_all()
        self.oled.text(f"Heart Rate:", 20, 8)
        self.oled.text(f"{bpm} BPM", 33, 20)
        self.oled.text("Press to RETURN", 10, 48)
        self.show()

    # 2nd menu option screen1
    
    def collecting(self):
        
        self.clear_all()
        self.oled.text("Collecting", 20, 8)
        self.oled.text("data...", 25, 20)
        self.oled.text("WAIT 30s", 25, 48)
        self.show()

    # 2nd menu option screen2
     
    def sending(self):
        
        self.clear_all()
        self.oled.text("Sending data...", 5, 20)
        self.show()
    
    # 2nd menu option screen3 with results from measurements file
    # + press button to return to the main menu
    
    def second_option_results(self, hr, ppi, rmssd, sdnn):
        
        self.clear_all()
        self.oled.text(f"Mean HR:{hr}", 0, 0)
        self.oled.text(f"Mean PPI:{ppi}", 0, 12)
        self.oled.text(f"RMSSD:{rmssd:.2f}", 0, 24)
        self.oled.text(f"SDNN:{sdnn:.2f}", 0, 36)
        self.oled.text("Press to RETURN", 0, 53)
        self.show()
        
    def kubios_error(self):
        
        self.clear_all()
        self.oled.text("ERROR", 40, 0)
        self.oled.text("sending data", 15, 12)
        self.oled.text("Press to RETURN", 0, 53)
        self.show()
                   
    def kubios_results(self, hr, ppi, rmssd, sdnn, sns, pns):
        
        self.clear_all()
        self.oled.text(f"Mean HR:{hr:.0f}", 0, 0)
        self.oled.text(f"Mean PPI:{ppi:.0f}", 0, 9)
        self.oled.text(f"RMSSD:{rmssd:.2f}", 0, 18)
        self.oled.text(f"SDNN:{sdnn:.2f}", 0, 27)
        self.oled.text(f"SNS:{sns:.2f}", 0, 36)
        self.oled.text(f"PNS:{pns:.2f}", 0, 45)
        self.oled.text("Press to RETURN", 0, 56)
        self.show()
        
    def show_history_list(self, history_index):
        #Reading file
        with open(config.dataFile, "r") as file:
            #Reads all lines of file, and saves them to a list
            lines = file.readlines()
            lines.reverse()
            
            y = 10
            self.clear_all()
            
            for i in range(len(lines)):
                option = lines[i]
                y = 10 + i * 10
                
                #highlighted selected option 
                if i == history_index:
                    self.oled.fill_rect(0, y-1, 128, 10, 1)
                    self.oled.text(f"Measurement {i + 1}", 0, y, 0)
                else:
                    self.oled.text(f"Measurement {i + 1}", 0, y, 1)
            
            self.show()
            
    def show_history(self, history_index):
        #Reading file
        with open(config.dataFile, "r") as file:
            #Reads all lines of file, and saves them to a list
            lines = file.readlines()
            lines.reverse()
            
            selected_history = lines[history_index]
            data = json.loads(selected_history) 
            
            hr = data["data"]["analysis"]["mean_hr_bpm"]
            ppi = data["data"]["analysis"]["mean_rr_ms"]
            rmssd = data["data"]["analysis"]["rmssd_ms"]
            sdnn = data["data"]["analysis"]["sdnn_ms"]
            sns = data["data"]["analysis"]["sns_index"]
            pns = data["data"]["analysis"]["pns_index"]
            
            ntp = data["ntpStamp"]

            date = f"{ntp[2]:02d}.{ntp[1]:02d}.{ntp[0]}"
            time = f"{ntp[3]:02d}:{ntp[4]:02d}:{ntp[5]:02d}"
            
            self.clear_all()
            self.oled.text(f"{date} {time}", 0, 0)
            self.oled.text(f"Mean HR:{hr:.0f}", 0, 10)
            self.oled.text(f"Mean PPI:{ppi:.0f}", 0, 19)
            self.oled.text(f"RMSSD:{rmssd:.2f}", 0, 28)
            self.oled.text(f"SDNN:{sdnn:.2f}", 0, 37)
            self.oled.text(f"SNS:{sns:.2f}", 0, 46)
            self.oled.text(f"PNS:{pns:.2f}", 0, 55)
            self.show() 
            

    #Display for the live pulse signal
    def live_pulse_screen(self, filtered_sample, x,y, last_x, last_y, screen_min, screen_max, bpm):
        y = 63 - int((filtered_sample - screen_min) * 63 / (screen_max - screen_min + 1)) 
        y = max(0, min(63, y))
        self.oled.line(last_x, last_y, x, y, 1)
        last_x = x
        last_y = y
        x += 1
        if x >= 128:
            self.oled.scroll(-1, 0)
            self.oled.fill_rect(127, 0, 1, 64, 0)
            x = 127
            last_x = 126  #
        self.oled.fill_rect(1, 50, 52, 14, 0)
        self.oled.text(f"{bpm}BPM", 1, 54, 1)
        return x, last_x, last_y
    
    def sample_interrupt(self):
        self.clear_all()
        self.oled.text("MEASURING IS", 15, 19)
        self.oled.text("INTERRUPTED", 17, 32)
        self.show()
