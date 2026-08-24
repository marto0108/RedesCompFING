import psutil
import time

while True: 
    print("cpu", psutil.cpu_percent())
    print("ram: ", psutil.virtual_memory().percent)
    time.sleep(2)
