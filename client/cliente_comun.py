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
    server.settimeout(0.5)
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
                partes = []
                for p in psutil.process_iter(['pid', 'name'], ad_value=None):
                    info = p.info
                    if info['name'] is not None:
                        partes.append(f"{info['pid']}:{info['name']}")

                proc_str = ", ".join(partes)
                server.sendall(f"PROC {proc_str}\n".encode(FORMAT))
                print(proc_str)
            else:
                print(message)

def comunicacionServer(server, evento_cierre, umbral_cpu, umbral_ram):
    server.settimeout(1)
    buffer = ""
    data = ""
    lastMetricTime = time.monotonic() #Cuenta el tiempo en segundos

    while not evento_cierre.is_set():
        message = ''
        try:
            data = server.recv(1024)
            if not data:
                evento_cierre.set()
                break
            message = data.decode()
        except TimeoutError:
            pass
        except (ConnectionResetError, BrokenPipeError, OSError):
            evento_cierre.set()
            break
        if message == "GET_PROC\n":
            print("GET_PROC")
            partes = []
            for p in psutil.process_iter(['pid', 'name'], ad_value=None):
                info = p.info
                if info['name'] is not None:
                    partes.append(f"{info['pid']}:{info['name']}")

            proc_str = ", ".join(partes)
            server.sendall(f"PROC {proc_str}\n".encode(FORMAT))
            print(proc_str)
        if time.monotonic() - lastMetricTime >= 15:
            try:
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
                lastMetricTime = time.monotonic()
            except (ConnectionResetError, BrokenPipeError, OSError):
                evento_cierre.set()
                break

def comun(server, umbral_cpu, umbral_ram):

    evento_cierre = threading.Event()
        
    metric_thread = threading.Thread(target = comunicacionServer, args = (server, evento_cierre, umbral_cpu, umbral_ram))
    metric_thread.start()

    while not evento_cierre.is_set():
        command = input()
        if command == "END":
            evento_cierre.set()
            metric_thread.join()
            print("CIERRA METRIC")
            server.sendall((command + "\n").encode(FORMAT))
    server.close()
    