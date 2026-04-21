from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
import config

class Display:
    def __init__(self):
        i2c = I2C(1, scl=Pin(15), sda=Pin(14), freq=400000)
        self.oled = SSD1306_I2C(128, 64, i2c)

    def clear_all(self):
        self.oled.fill(0)

    def show(self):
        self.oled.show()

    # the main menu
    # here 'selected' - is the option of the menu selected by user
    # arrow is on the selected menu option
    
    def main_menu(self, selected_option):
        self.clear_all()
        options_list = ["1.Measure HR", "2.HRV Analysis", "3.Kubios", "4.History"]

        for i in range(len(options_list)):
            option = options_list[i]
            y = 10 + i * 10

            self.oled.text(option, 0, y)

            if i == selected_option:
                self.oled.text("<-", 110, y)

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
        self.oled.text("Heart Rate:", 20, 8)  
        self.oled.text(f"{bpm} BPM", 33, 20)
        self.oled.text("Press to STOP", 10, 48)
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
        self.oled.text(f"RMSSD:{rmssd}", 0, 24)
        self.oled.text(f"SDNN:{sdnn}", 0, 36)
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
        self.oled.text(f"Mean HR:{hr}", 0, 0)
        self.oled.text(f"Mean PPI:{ppi}", 0, 9)
        self.oled.text(f"RMSSD:{rmssd}", 0, 18)
        self.oled.text(f"SDNN:{sdnn}", 0, 27)
        self.oled.text(f"SNS:{sns}", 0, 36)
        self.oled.text(f"PNS:{pns}", 0, 45)
        self.oled.text("Press to RETURN", 0, 56)
        self.show()
        
    def history(self):
        
        #Reading file
        with open(config.dataFile, "r") as file:
            #Reads all lines of file, and saves them to a list
            lines = file.readlines()
            
            y = 10
            self.clear_all()
            #Displays all Kubios responses
            for i in range(0, len(lines)):
                self.oled.text(f"Measurement {i + 1}", 0, y, 1)
                y += 10
            
            self.show()
        
    def history_results(self, date, time, hr, ppi, rmssd, sdnn, sns, pns):
        
        self.clear_all()
        self.oled.text(f" {date} {time}", 0, 0)
        self.oled.text(f"Mean HR:{hr}", 0, 10)
        self.oled.text(f"Mean PPI:{ppi}", 0, 19)
        self.oled.text(f"RMSSD:{rmssd}", 0, 28)
        self.oled.text(f"SDNN:{sdnn}", 0, 37)
        self.oled.text(f"SNS:{sns}", 0, 46)
        self.oled.text(f"PNS:{pns}", 0, 55)
        self.show()    
        
        
        

  
    
        

