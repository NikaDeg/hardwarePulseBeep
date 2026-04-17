import micropython 
micropython.alloc_emergency_exception_buf(200)
from ssd1306 import SSD1306_I2C
from machine import Pin, I2C
from machine import ADC, Pin
from fifo import Fifo
from piotimer import Piotimer
import time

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

# time realted variables:
cur_min = (1 << 16) - 1 # 65535
cur_max = 0
last_report = time.ticks_ms()
threshold = (1 << 16) - 1 # 65535
bottom_threshold = (1 << 16) // 4
absolute_time_ms = 0
now = time.ticks_ms() #  !!!!!!!!!


#registering beat variables:
previous_value = 0
before_previous = 0
below_threshold = True
PPI_list =[]
last_beat_time = 0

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

bottom_thresh_buffer = 0 # to detect that value is defenetly under the bottom threshold


#----- SCREEN
i2c = I2C(1, scl=Pin(15), sda=Pin(14), freq=400000)
oled = SSD1306_I2C(128, 64, i2c)
oled.fill(0)
x = 0
#y = 0
last_screen = time.ticks_ms() 
draw_counter = 0 
last_x = 0
last_y = 32


while True:
    #-----------     TO UPDATE THE THRESHOLD: each 2 sec
    now = time.ticks_ms()
    if time.ticks_diff(now, last_report) >= 2000:   # 2000 = each 2 sec
        threshold = cur_min + (cur_max - cur_min) * 0.65    # threshold persentage %
        bottom_threshold = cur_min + (cur_max - cur_min) * 0.4 # bottom check to reset "below".
        last_report = now
        #count = 0 HZ
        cur_min = (1 << 16) - 1 # 65535
        cur_max = 0
        absolute_time_ms += 2000
        
        #print(latest_raw, latest_filtered)

    #----------
    if not ia.samples.empty(): # Drain FIFO whenever data is available (prevents FIFO from filling up).
        value = ia.samples.get()
#now = time.ticks_ms()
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
                # setting timer-buffer to clean noise: ignore everything for 450ms after the beat
                if time.ticks_diff(now, last_beat_time) >= 450: #Max detectable ≈ 133 BPM with this buffer
                    
                 # ------ #ignoring first 5 sec:
                    if absolute_time_ms > 5000: 
                        PPI_list.append(time.ticks_diff(now, last_beat_time))
                    print(cur_min, " ", value, filtered_sample, " ", cur_max, "time ms-", time.ticks_diff(now, last_beat_time)) #Beat
                    below_threshold = False
                    last_beat_time = now
                    
                    #calculating mean ppi in process:
                    if len(PPI_list)>0:
                        try: #print last mean of last 10 beats
                            recent_PPI = PPI_list[-10:]
                            print("average of last 10 sec:", int(sum(recent_PPI) / len(recent_PPI)))    # SHOULD BE ON THE SCREEN, ITS MEAN OF LAST 10 BEATS
                        except:
                            pass
                    #print("time ms-", time.ticks_diff(now, last_beat_time))
                    

        if filtered_sample < bottom_threshold:
            bottom_thresh_buffer += 1
            if bottom_thresh_buffer == 12: # - defenetly lower, not a noise 
                below_threshold = True
                bottom_thresh_buffer = 0
        else:
            bottom_thresh_buffer = 0
            
        #print(before_previous, previous_value,filtered_sample)            
        before_previous = previous_value
        previous_value = filtered_sample
        
        if absolute_time_ms > 40000:   #40 SEC AS A TEST
            print("done")
            break
            
#--------  SCREEN
    draw_counter += 1
    if draw_counter >= 7: # we show every 7th sample on the screen
        draw_counter = 0
        screen_y = 63 - int((filtered_sample - cur_min) * 63 / (cur_max - cur_min + 1))
        screen_y = max(0, min(63, screen_y))
        
        oled.line(last_x, last_y, x, screen_y, 1)  # connect previous to current
        
        last_x = x
        last_y = screen_y
        x += 1
        if x >= 128:
            oled.scroll(-1, 0)
            oled.fill_rect(127, 0, 1, 64, 0)
            x = 127
            last_x = 126  #
        
    now_screen = time.ticks_ms()
    if time.ticks_diff(now_screen, last_screen) >= 80:
        oled.show()
        last_screen = now_screen
#---------

        
# BPM part:probably should be in the other file already dedicated only for calcualations,
# This part maybe just returns PPI_list and other file works on it.
# dont forget to filter all trash - like skipped beats for example  !!!
if len(PPI_list) > 0:
    mean_PPI = int(sum(PPI_list)/len(PPI_list))
print(mean_PPI)
#BPM = int(60000/mean_PPI)
#print("BPM ", BPM)    # total calculations should filter the beat skip and too low values.



