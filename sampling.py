import micropython 
micropython.alloc_emergency_exception_buf(200)
from ssd1306 import SSD1306_I2C
from machine import Pin, I2C
from machine import ADC, Pin
from fifo import Fifo
from piotimer import Piotimer
import time

from display import Display
oled = Display()

PIN_ADC0 = 26
SAMPLE_RATE = 250  # Hz,250 samples per second, means 4 ms per sample

class isr_adc:
    def __init__(self, adc_pin_nr):
        self.av      = ADC(adc_pin_nr)
        self.samples = Fifo(512)

    def handler(self, tid):
        self.samples.put(self.av.read_u16())

ia = isr_adc(PIN_ADC0)
tmr = Piotimer(mode=Piotimer.PERIODIC, freq=SAMPLE_RATE, callback=ia.handler)


#Class Sampling

def sampling():							# create git on you computer to trsnsfer files 
        # time realted variables:
    cur_min = (1 << 16) - 1 # 65535
    cur_max = 0
    last_report = time.ticks_ms()
    absolute_time_ms = 0
    now = time.ticks_ms() #  !!!

    #registering beat variables:
    previous_value = 0
    before_previous = 0
    below_threshold = True
    threshold = (1 << 16) - 1 # 65535
    bottom_threshold = (1 << 16) // 4
    PPI_list =[]
    last_beat_time = 0
    bottom_thresh_buffer = 0 # to detect that value is defenetly under the bottom threshold
    
        #-----FILTER :
    SMA_WINDOW = 5
    sma_buffer = []
    latest_raw = 0
    latest_filtered = 0
    filtered_sample = 0
    def sma_update(buffer, sample):
        buffer.append(sample)

        if len(buffer) > SMA_WINDOW:
            buffer.pop(0)
        return sum(buffer) / len(buffer)
    #-----
    
    #----- SCREEN variables
    x = 0
    y = 0
    last_screen = time.ticks_ms() 
    draw_counter = 0 
    last_x = 0
    last_y = 32
    screen_min = (1 << 16) - 1
    screen_max = 0
    
    while True:
        #-----------     TO UPDATE THE THRESHOLD: each 2 sec
        if time.ticks_diff(now, last_report) >= 2000:   # 2000 = each 2 sec
            threshold = cur_min + (cur_max - cur_min) * 0.65    # threshold persentage %
            bottom_threshold = cur_min + (cur_max - cur_min) * 0.3 # bottom check to reset "below".
            #---udjusting screen each 2 sec:
            screen_min = cur_min
            screen_max = cur_max
            #---
            last_report = now
            cur_min = (1 << 16) - 1 # 65535
            cur_max = 0
            absolute_time_ms += 2000
            

        #----------
        if not ia.samples.empty(): # Drain FIFO whenever data is available (prevents FIFO from filling up).
            value = ia.samples.get()
            now = time.ticks_ms()
                    # ----filtering:
            filtered_sample = sma_update(sma_buffer, value)
            latest_raw = value
            latest_filtered = filtered_sample
            #-----setting min and max:
            if filtered_sample < cur_min: cur_min = filtered_sample
            if filtered_sample > cur_max: cur_max = filtered_sample

            
        #   ---------- FINDING SLOPE:
            #if below_threshold == True:
            if below_threshold == True and before_previous < previous_value and previous_value > filtered_sample:
                if previous_value > threshold: # and previous_value < threshold:
                    bottom_thresh_buffer = 0

                 # ------ #ignoring first 5 sec:
                    if absolute_time_ms > 5000: 
                        PPI_list.append(time.ticks_diff(now, last_beat_time))
                    print(cur_min, " ", value, filtered_sample, " ", cur_max, "time ms-", time.ticks_diff(now, last_beat_time), absolute_time_ms) #Beat
                    #oled.vline(x, 0, 64, 1)
                    below_threshold = False
                    last_beat_time = now
                    
                    #calculating mean ppi in process for very last samples:
                    #if len(PPI_list)>5:
                        #recent_PPI = PPI_list[-5:]
                            #print("average of last 5 sec:", int(sum(recent_PPI) / len(recent_PPI)))    # SHOULD BE ON THE SCREEN, ITS MEAN OF LAST 10 BEATS
                    #print("time ms-", time.ticks_diff(now, last_beat_time))
                    
            if filtered_sample < bottom_threshold:
                bottom_thresh_buffer += 1
                if bottom_thresh_buffer == 8: # (it used to be 12), - defenetly lower, not a noise 
                    below_threshold = True
                    bottom_thresh_buffer = 0
            else:
                bottom_thresh_buffer = 0
                
            #print(before_previous, previous_value,filtered_sample)            
            before_previous = previous_value
            previous_value = filtered_sample
            
            if absolute_time_ms > 35000:   #35 SEC AS A TEST
                print("done")
                tmr.deinit()  #stops time stuff
                break
                
    #--------  SCREEN
        draw_counter += 1
        if draw_counter >= 7: # we show every 7th sample on the screen
            draw_counter = 0
            
            x, last_x, last_y = oled.live_pulse_screen(filtered_sample, x, y, last_x, last_y, screen_min, screen_max)
            
            now_screen = time.ticks_ms()
            if time.ticks_diff(now_screen, last_screen) >= 50: 
                oled.show()
                last_screen = now_screen
                
    return PPI_list
#---------

sampling()




