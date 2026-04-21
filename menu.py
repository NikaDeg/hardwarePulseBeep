from machine import Pin
import time
from fifo import Fifo
import micropython
from display import Display

micropython.alloc_emergency_exception_buf(200)

class Encoder:
    def __init__(self, a, b):
        self.a = Pin(a, Pin.IN)
        self.b = Pin(b, Pin.IN)
        self.fifo = Fifo(30, typecode='i')
        self.a.irq(handler=self.handler, trigger=Pin.IRQ_RISING, hard=True)

    def handler(self, pin):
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

#indexes in menu options
    
measure_HR_index = 0
HRV_analysis_index = 1
kubios_menu_index = 2
history_menu_index = 3

#states 
    
menu = 10
instructions = 11
first_results = 12
collecting = 13
sending = 14
second_results = 15
kubios = 16
error_kubios = 17
kubios_results = 18
history = 19
history_results = 20


#initializing
oled = Display()
rot_encoder = Encoder(10, 11)
button = Button(12)

state = menu
last_state = None
menu_index = 0
last_menu_index = -1

last_update = time.ticks_ms()

#CHANGE later:
#getting this number from measuring
bpm = 75


# MAIN LOOP

while True:

    #scrolling here by rotating the encoder
    
    if rot_encoder.fifo.has_data() and state == menu:
        
        while rot_encoder.fifo.has_data():
            move = rot_encoder.fifo.get()
            menu_index += move

            if menu_index < 0:
                menu_index = 0
            if menu_index > 3:
                menu_index = 3
                
        #oled.main_menu(menu_index)

    # actions when pressing button, choosing option
    
    if button.is_pressed():

        if state == menu and (menu_index == measure_HR_index or menu_index == HRV_analysis_index or menu_index == kubios_menu_index):
            
            state = instructions
        
        elif state == menu and menu_index == history_menu_index:
            
            state = history

        elif state == instructions and menu_index == measure_HR_index :
             
            state = first_results        
        
        elif state == instructions and (menu_index == HRV_analysis_index or menu_index == kubios_menu_index):
            
            state = collecting     
        
        elif state == collecting :
            
            state = sending     

        elif state == sending and menu_index == HRV_analysis_index :
            
            state = second_results
                  
        elif state == sending and menu_index == kubios_menu_index :
            
            state = kubios_results   
            
        elif state == first_results:
            
            state = menu
            oled.main_menu(menu_index)

        elif state == second_results:
            
            state = menu
            oled.main_menu(menu_index)
            
        elif state == kubios_results:
            
            state = menu
            oled.main_menu(menu_index)
        
        elif state == history:
            
            state = history_results
            
        elif state == history_results:
            
            state = menu
            oled.main_menu(menu_index)    
                
   #do nothing if state or menu_index did not change
            
    if state == last_state and menu_index == last_menu_index:
        continue
   
   
   #here what states are actually do + drawings
                    
    if state == menu:
        oled.main_menu(menu_index)
        
    elif state == instructions:
        oled.instructions()

    elif state == first_results:
        
        #function from other file
        #measuring and calculating
        oled.first_option_results(bpm)

    elif state == collecting:
        #functions to add ?
        oled.collecting()    

    elif state == sending: 
        #functions to add ?
        oled.sending()   

    elif state == second_results:
        #info to add
        oled.second_option_results(22, 44, 56, 77)       
    
    elif state == kubios_results:
        #info to add
        oled.kubios_results(22, 44, 56, 77, 665, 1)
    
    
    elif state == history:
        #info to add
        oled.history()
                    
    elif state == history_results:
        #info to add
        date = "20.04.26"
        time = "12:35"
        oled.history_results(date, time, 22, 44, 56, 77, 665, 1)        
    
    
    last_state = state
    last_menu_index = menu_index
    
