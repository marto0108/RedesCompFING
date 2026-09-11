import socket
import threading
import psutil
import time

FORMAT = "utf-8"
send_lock = threading.Lock()

def comunicacionServer(server, evento_cierre, umbral_cpu, umbral_mem):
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
        try:    
            if message == "GET_PROC\n":
                print("GET_PROC")
                partes = []
                for p in psutil.process_iter(['pid', 'name'], ad_value=None):
                    info = p.info
                    if info['name'] is not None:
                        partes.append(f"{info['pid']}:{info['name']}")

                proc_str = ", ".join(partes)
                server.sendall(f"PROC {proc_str}\n".encode(FORMAT))

            CPU = psutil.cpu_percent()
            if CPU > umbral_cpu:
                server.sendall ((f"ALERT CPU {CPU}\n").encode(FORMAT))
            MEM = psutil.virtual_memory().percent
            if  MEM > umbral_mem:
                server.sendall((f"ALERT MEM {MEM}\n").encode(FORMAT))

            if time.monotonic() - lastMetricTime >= 15:
                CPU = psutil.cpu_percent()
                MEM = psutil.virtual_memory().percent
                server.sendall ((f"METRIC CPU {CPU}\n").encode(FORMAT))                    
                server.sendall((f"METRIC MEM {MEM}\n").encode(FORMAT))
                lastMetricTime = time.monotonic()
        except (ConnectionResetError, BrokenPipeError, OSError):
            print("Connection Error")
            evento_cierre.set()

            break

def comun(server, umbral_cpu, umbral_mem):

    evento_cierre = threading.Event()
        
    metric_thread = threading.Thread(target = comunicacionServer, args = (server, evento_cierre, umbral_cpu, umbral_mem))
    metric_thread.start()

    try: 
        while not evento_cierre.is_set():
            command = input()
            if command == "END":
                break
    except(KeyboardInterrupt, EOFError):
        print("\nCerrando cliente...")

    finally:
        evento_cierre.set()
        metric_thread.join()
        
        try:
            server.sendall("END\n".encode(FORMAT))
        
        except OSError:
            pass
        server.close()
        print("Agente cerrado")
    