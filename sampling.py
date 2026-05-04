import micropython 
micropython.alloc_emergency_exception_buf(200)
from ssd1306 import SSD1306_I2C
from machine import Pin, I2C
from machine import ADC, Pin
from fifo import Fifo
from piotimer import Piotimer
import time
from display import Display
from led import Led

#PIN_ADC0 = 26
#SAMPLE_RATE = 250  # Hz,250 samples per second, means 4 ms per sample

class isr_adc:
    def __init__(self, adc_pin_nr):
        self.av = ADC(adc_pin_nr)
        self.samples = Fifo(512)

    def handler(self, tid):
        self.samples.put(self.av.read_u16())
#ia = isr_adc(PIN_ADC0)
#tmr = Piotimer(mode=Piotimer.PERIODIC, freq=SAMPLE_RATE, callback=ia.handler)


class Sampling:
    def __init__(self):
        PIN_ADC0 = 26
        SAMPLE_RATE = 250
        self.oled = Display()
        self.ia = isr_adc(PIN_ADC0)
        self.tmr = Piotimer(mode=Piotimer.PERIODIC, freq=SAMPLE_RATE, callback=self.ia.handler)
                # BUTTON VARIABLE- to stop measuring and back to main menu
        self.button = Pin(12, Pin.IN, Pin.PULL_UP)
        self.button_released = False
                #LED VARIABLES
        self.led = Led(20)
        self.led.brightness(1)
        self.led_timer = 0
        self.led.off()
                # TIME RELATED VARIABLES:
        self.cur_min = (1 << 16) - 1 # 65535
        self.cur_max = 0
        self.last_report = time.ticks_ms()
        self.absolute_time_ms = 0
        self.now = time.ticks_ms() 
        
                #REGISTERING BEAT VARIABLES:
        self.previous_value = 0
        self.before_previous = 0
        self.below_threshold = True
        self.threshold = (1 << 16) - 1 # 65535
        self.bottom_threshold = (1 << 16) // 4
        self.PPI_list =[]
        self.life_BPM = 0
        self.bpm = 0
        self.mean = 0
        self.last_beat_time = 0
        self.bottom_thresh_buffer = 0
                #-----FILTERING VARIABLES:
        self.SMA_WINDOW = 5
        self.sma_buffer = []
        self.filtered_sample = 0
                #----- SCREEN VARIABLES:
        self.x = 0
        self.y = 0
        self.last_screen = time.ticks_ms() 
        self.draw_counter = 0 
        self.last_x = 0
        self.last_y = 32
        self.screen_min = (1 << 16) - 1
        self.screen_max = 0
        self.draw_counter = 0
    
    # METHODS:    
        
    def sma_update(self, buffer, sample): # TO FILTER
        self.sma_buffer.append(sample)
        if len(self.sma_buffer) > self.SMA_WINDOW:
            self.sma_buffer.pop(0)
        return sum(self.sma_buffer) / len(self.sma_buffer)
    

    def update_threshold(self):    # TO UPDATE THE THRESHOLD: each 2 sec
        if time.ticks_diff(self.now, self.last_report) >= 2000:
            self.threshold = self.cur_min + (self.cur_max - self.cur_min) * 0.65    # threshold persentage %
            self.bottom_threshold = self.cur_min + (self.cur_max - self.cur_min) * 0.3 # bottom thresh
            #---adjusting screen each 2 sec:
            self.screen_min = self.cur_min
            self.screen_max = self.cur_max
            
            self.last_report = self.now
            self.cur_min = (1 << 16) - 1 # 65535
            self.cur_max = 0
            self.absolute_time_ms += 2000

        #----------    
    def pulse_screen(self, BPM):    # SHOWING LIFE SIGNAL ON THE SCREEN
 #   draw_counter += 1
 #   if draw_counter >= 7:
 #       draw_counter = 0
        self.x, self.last_x, self.last_y = self.oled.live_pulse_screen(self.filtered_sample, self.x, self.y, self.last_x, self.last_y, self.screen_min, self.screen_max, self.life_BPM)
        self.now_screen = time.ticks_ms()
        if time.ticks_diff(self.now_screen, self.last_screen) >= 50: 
            self.oled.show()
            self.last_screen = self.now_screen
#--------- 
    def peak_detection(self):    # FINDING SLOPE:
        if self.below_threshold == True and self.before_previous < self.previous_value and self.previous_value > self.filtered_sample:
            if self.previous_value > self.threshold:
                self.bottom_thresh_buffer = 0
             # ignoring first 5 sec of noise before collecting PPIs: 
                if self.absolute_time_ms > 5000: 
                    self.PPI_list.append(time.ticks_diff(self.now, self.last_beat_time))
                    print(self.cur_min, " ", self.filtered_sample, " ", self.cur_max, "time ms-", time.ticks_diff(self.now, self.last_beat_time), self.absolute_time_ms) #Beat
                    
                    #led
                    self.led.on()
                    self.led_timer = self.now
                
                self.below_threshold = False
                self.last_beat_time = self.now
                
                #calculating mean ppi in process for very last samples:
                if len(self.PPI_list)>1:
                    self.mean = sum(self.PPI_list)/len(self.PPI_list)
                    self.life_BPM = int(60000/self.mean)
                
        if time.ticks_diff(self.now, self.led_timer) >= 150: # to turn led off in 150ms
            self.led.off()
            self.led_timer = 0
            
        if self.filtered_sample < self.bottom_threshold:
            self.bottom_thresh_buffer += 1
            if self.bottom_thresh_buffer == 8: # - defenetly lower, not a noise 
                self.below_threshold = True
                self.bottom_thresh_buffer = 0
        else:
            self.bottom_thresh_buffer = 0           
        
    def run_sampling(self, interrupt_button = None): # MAIN LOOP TO COLLECT SAMPLES:
        while True:
            #for interrupting by SW0
            if interrupt_button and interrupt_button.is_pressed():
                self.tmr.deinit()
                self.led.off()
                return[1]
        
            #TIME:
            self.update_threshold()
#             for now interruption only with SW0
# #-----------# TO STOP MEASUING
#             if self.button.value() == 1: #button should be relesed 
#                 self.button_released = True
#             if self.button_released == True and self.button.value() == 0: #button pressed again to stop
#                 self.led.off()
#                 self.tmr.deinit()
#                 self.PPI_list = [1]
#                 return self.PPI_list
#----------- 
            #READING VALUES:
            if not self.ia.samples.empty(): # Drain FIFO whenever data is available (prevents FIFO from filling up).
                value = self.ia.samples.get()
                self.now = time.ticks_ms()
                
            # FILTERING
                self.filtered_sample = self.sma_update(self.sma_buffer, value)
                
            # setting min and max:
                if self.filtered_sample < self.cur_min: self.cur_min = self.filtered_sample
                if self.filtered_sample > self.cur_max: self.cur_max = self.filtered_sample
            # DETECTING PEAK
                self.peak_detection()
            # RENEWING VARIABLES
                self.before_previous = self.previous_value
                self.previous_value = self.filtered_sample
            # #40 SEC: (35 + 5 sec of noise)
                if self.absolute_time_ms > 40000:
                    print("done")
                    print(self.PPI_list)
                    self.tmr.deinit()  #stop
                    self.led.off()
                    return self.PPI_list
            #-- SCREEN:
            self.draw_counter += 1
            if self.draw_counter >= 7: # we show every 7th sample on the screen
                self.draw_counter = 0
                self.pulse_screen(self.life_BPM)
             


#######------
    #TO RUN:
#start_sampling = Sampling()
#print(start_sampling.run_sampling())
