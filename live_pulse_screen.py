    def live_pulse_screen(self, filtered_sample, x,y, last_x, last_y, screen_min, screen_max):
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
            return x, last_x, last_y