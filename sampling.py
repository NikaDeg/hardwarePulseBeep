import micropython 
micropython.alloc_emergency_exception_buf(200)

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
threshold = None
#absolute_time_ms = 0
#count = 0

#registering beat variables:
previous_value = 0
below_threshold = True
#PPI_list =[]
last_beat_time = 0

bottom_thresh_buffer = 0 # to detect that value is defenetly under the bottom threshold

while True:
    #-----------     TO UPDATE THE THRESHOLD: each 2 sec
    now = time.ticks_ms()
    if time.ticks_diff(now, last_report) >= 2000:   # 2000 = each 2 sec
        threshold = cur_min + (cur_max - cur_min) * 0.72   # threshold persentage %
        bottom_threshold = cur_min + (cur_max - cur_min) * 0.3 # bottom check to reset "below" on 30%.
        last_report = now
        #count = 0 HZ
        cur_min = (1 << 16) - 1 # 65535
        cur_max = 0
    #----------
    if not ia.samples.empty(): # Drain FIFO whenever data is available (prevents FIFO from filling up).
        value = ia.samples.get()
        #count += 1
        if value < cur_min: cur_min = value
        if value > cur_max: cur_max = value
    
    #   ---------- FINDING SLOPE:
        if below_threshold == True:
            
            if threshold is not None and below_threshold == True and value > threshold and previous_value < threshold:
                # setting timer-buffer to clean noise: ignore everything for 450ms after the beat
                if now - last_beat_time >= 450: #Max detectable ≈ 133 BPM with this buffer
                    print(cur_min, " ", value, " ", cur_max, "time ms-", time.ticks_diff(now, last_beat_time)) #Beat
                    below_threshold = False
                    last_beat_time = now
                    
        if threshold is not None and value < bottom_threshold:
            bottom_thresh_buffer += 1
            if bottom_thresh_buffer == 15: # - defenetly lower, not a noise 
                below_threshold = True
                bottom_thresh_buffer = 0
        
        previous_value = value
