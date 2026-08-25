import socket
import threading
import psutil
import time

def metric(server):
    while True:
        server.sendall ((f"METRIC CPU_VALUE {psutil.cpu_percent()}").encode(FORMAT))
        server.sendall((f"METRIC RAM_VALUE {psutil.virtual_memory().percent}").encode(FORMAT))
        time.sleep(2)

def proc(server):
    while True:
        message = server.recv(1024).decode
        if message == "GET_PROC":
            processes = psutil.process_iter()
            for process in processes:
                print(f"Process ID: {process.pid}, Name: {process.name()}")


def cliente_admin(server):
    metric_thread = threading.Thread(target = metric, args = (server))
    metric_thread.start()

    proc_thread = threading.Thread(target = proc, args = (server))
    proc_thread.start()