from sampling import Sampling
from display import Display

class Processing():
    def __init__(self):
        self.start_sampling = Sampling()
        self.PPI_list_unfiltered = self.start_sampling.run_sampling()
        self.mean_PPI = 0
        self.BPM = 0
        self.PPI_list =[]
    #PPI_list_unfiltered = [1000, 932, 936, 1022, 987, 934, 934, 984, 1047, 974, 946, 1027, 997, 932, 1803, 983, 933, 896, 986, 1029, 947, 971, 986, 985, 934, 884, 945, 974, 946, 881, 883]


    #cleaning the PPI_list from unrealistic beats
    def filtering_PPI_list(self, PPI_list_unfiltered):
        #for checking:
        self.PPI_list = []
        #print("UNFILTERED LEN", len(self.PPI_list_unfiltered))
        local_mean_PPI = sum(self.PPI_list_unfiltered)/len(self.PPI_list_unfiltered)
        #print("mean_PPI :", self.mean_PPI)
        #print("PPI * 1.5", self.mean_PPI*1.5)
        #self.BPM = 60000/self.mean_PPI
        #print(f"BPM {BPM:.2f}")
        #print("-----")

        # FILTERING:
        #PPI_list = []
        for value in self.PPI_list_unfiltered:
            if value < local_mean_PPI*1.5 and value > local_mean_PPI * 0.5:
                self.PPI_list.append(value)
                #now we have nice and clean PPI list
        return self.PPI_list

    def calculate_mean_PPI(self, PPI_list_unfiltered):
        self.PPI_list = self.filtering_PPI_list(self.PPI_list_unfiltered)
        return sum(self.PPI_list)/len(self.PPI_list)

    #--------BPM calculation
    def calculate_BPM(self, PPI_list_unfiltered):
        self.PPI_list = self.filtering_PPI_list(self.PPI_list_unfiltered)
        mean_PPI = self.calculate_mean_PPI(self.PPI_list_unfiltered)
        print("LEN", len(self.PPI_list))
        #print("mean_PPI :", self.mean_PPI)
        self.BPM = 60000/mean_PPI
        #print(f"BPM {self.BPM:.2f}")
        return self.BPM
    #---------

    def calculate_SDNN(self, PPI_list_unfiltered):
        self.PPI_list = self.filtering_PPI_list(self.PPI_list_unfiltered)
        mean_PPI = self.calculate_mean_PPI(self.PPI_list_unfiltered)
        difference_list =[]
        for value in self.PPI_list:
            difference = (value - mean_PPI)**2
            difference_list.append(difference)
        difference_mean = sum(difference_list)/(len(difference_list)-1)
        SDNN = difference_mean**0.5
        return SDNN
    
    # RMSSD
    def calculate_RMSSD(self, PPI_list_unfiltered):
        self.PPI_list = self.filtering_PPI_list(self.PPI_list_unfiltered)
        difference_list = []
        for i in range(len(self.PPI_list) - 1):
            difference = (self.PPI_list[i] - self.PPI_list[i+1])**2
            difference_list.append(difference)
        difference_mean = sum(difference_list) / len(difference_list)
        
        RMSSD = difference_mean**0.5
        return RMSSD
    
p = Processing()

mean = p.calculate_mean_PPI(p.PPI_list_unfiltered)
print(f"Mean PPI: {mean:.2f} ms")

bpm = p.calculate_BPM(p.PPI_list_unfiltered)
print(f"BPM: {bpm:.2f}")
print()

sdnn = p.calculate_SDNN(p.PPI_list_unfiltered)
print(f"SDNN: {sdnn:.2f} ms")

RMSSD = p.calculate_RMSSD(p.PPI_list_unfiltered)
print(f"RMSSD: {RMSSD:.2f} ms")
