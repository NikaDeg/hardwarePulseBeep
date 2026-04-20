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

#states in order
    
menu = 0
instructions = 1
first_results = 2
collecting = 3
sending = 4
second_results = 5
kubios = 6
error_kubios = 7
kubios_results = 8
history = 9
history_results = 10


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

        if state == menu and (menu_index == 0 or menu_index == 1 or menu_index == 2):
            
            state = instructions
            #oled.instructions()
        
        elif state == menu and menu_index == 3:
            
            state = history
            #adding later
            #oled.

        elif state == instructions and menu_index == 0:
            
            ##still have quastion about state 
            state = first_results
            #oled.first_option_results()
        
        elif state == instructions and (menu_index == 1 or menu_index == 2):
            
            state = collecting
            #oled.collecting()
        
        elif state == collecting :
            
            state = sending
            #oled.sending()

        elif state == sending and menu_index == 1 :
            
            state = second_results
            #oled.second_option_results()
            
        elif state == sending and menu_index == 2 :
            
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
                
   
   
   #here what states are actually do + drawings
                    
    if state == menu:
        if state != last_state or menu_index != last_menu_index:
            oled.main_menu(menu_index)
        
    elif state == instructions:
        if state != last_state:
            oled.instructions()

    elif state == first_results:
        
        #function from other file
        #measuring and calculating
        if state != last_state:
            oled.first_option_results(bpm)

    elif state == collecting:
        
        
        #functions to add ?
        if state != last_state:
            oled.collecting()
        

    elif state == sending:
        
        #functions to add ?
        if state != last_state:
            oled.sending()
        

    elif state == second_results:
        
        #info to add
        if state != last_state:
            oled.second_option_results(22, 44, 56, 77)
            
    
    elif state == kubios_results:
        
        #info to add
        if state != last_state:
            oled.kubios_results(22, 44, 56, 77, 665, 1)
    
    
    elif state == history:
        
        #info to add
        if state != last_state:
            oled.history()
            
            
    elif state == history_results:
        
        #info to add
        if state != last_state:
            date = "20.04.26"
            time = "12:35"
            oled.history_results(date, time, 22, 44, 56, 77, 665, 1)        
    
    
    last_state = state
    last_menu_index = menu_index
    
