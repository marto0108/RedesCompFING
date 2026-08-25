import socket
import threading
import psutil
import time

FORMAT = "utf-8"

def metric(server, umbral_cpu, umbral_ram):
    while True:
        cpu_value = psutil.cpu_percent()
        ram_value = psutil.virtual_memory().percent
        if cpu_value < umbral_cpu:
            server.sendall ((f"METRIC CPU_VALUE {cpu_value}\n").encode(FORMAT))
        else:
            server.sendall ((f"ALERT CPU_VALUE {cpu_value}\n").encode(FORMAT))
        if  ram_value < umbral_ram:
            server.sendall((f"METRIC RAM_VALUE {ram_value}\n").encode(FORMAT))
        else:
            server.sendall((f"ALERT RAM_VALUE {ram_value}\n").encode(FORMAT))
        time.sleep(2)

def proc(server):
    while True:
        message = server.recv(1024).decode
        if message == "GET_PROC":
            processes = psutil.process_iter()
            for process in processes:
                print(f"Process ID: {process.pid}, Name: {process.name()}")


def comun(server, umbral_cpu, umbral_ram):
    metric_thread = threading.Thread(target = metric, args = (server, umbral_cpu, umbral_ram))
    metric_thread.start()

    proc_thread = threading.Thread(target = proc, args = (server,))
    proc_thread.start()