from menu import Menu, Encoder, Button
from display import Display



#Has start running menu script that then branches out and runs everything else aswell
menu = Menu(Display(), Encoder(10, 11), Button(12))
while True:

    menu.run()

