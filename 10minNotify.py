import playsound3
from time import sleep

sleep(30)
playsound3.playsound('notify.mp3')  # Toca o som do
first = True
while True:
    if first:
        sleep(530)
        playsound3.playsound('notify.mp3')  # Toca o som do
    else:
        sleep(600)  # Espera por 10 minutos (600 segundos)
        print("30s segundos")
        playsound3.playsound('notify.mp3')  # Toca o som do
    first = False