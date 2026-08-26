import socket
import threading
import psutil
import time

FORMAT = "utf-8"
send_lock = threading.Lock()

def metric(server, umbral_cpu, umbral_ram, evento_cierre):
    global send_lock
    while not evento_cierre.is_set():
        with send_lock: 
  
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
        if evento_cierre.wait(timeout=15):
            break



def proc(server, evento_cierre):
    server.settimeout(1.0)
    while not evento_cierre.is_set():
        try:
            data = server.recv(1024)
        except TimeoutError:
            continue    
        except (ConnectionResetError, BrokenPipeError, OSError):    #Si ce cierra el servidor
            evento_cierre.set()
            print("Error de conexion")                  
            break

        message = data.decode()
        with send_lock:
            if message == "GET_PROC":
                processes = psutil.process_iter()
                for process in processes:
                    print(f"Process ID: {process.pid}, Name: {process.name()}")
            else:
                print(message)

def comun(server, umbral_cpu, umbral_ram):

    evento_cierre = threading.Event()
        
    metric_thread = threading.Thread(target = metric, args = (server, umbral_cpu, umbral_ram, evento_cierre))
    metric_thread.start()

    proc_thread = threading.Thread(target = proc, args = (server, evento_cierre))
    proc_thread.start()

    while not evento_cierre.is_set():
        command = input()
        if command == "END":
            evento_cierre.set()
            metric_thread.join()
            print("CIERRA METRIC")
            proc_thread.join()
            print("CIERRA PROC")
            server.sendall((command + "\n").encode(FORMAT))
    server.close()
    