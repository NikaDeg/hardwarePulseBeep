from menu import Menu, Encoder, Button
from display import Display


#Initializing the menu class
menu = Menu(Display(), Encoder(10, 11), Button(12), Button(9))

#Loop for starting running the whole device
while True:
    menu.run()
