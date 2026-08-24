import socket
import threading
import psutil
import time

from compartido import descubrir_udp

FORMAT = 'utf-8'

#ESTO ESTA HECHO ASI NO MAS PARA IR PROBANDO
#HAY MOMENTOS QUE TE MANDAN DOS COSAS SEGUIDAS Y TE PIDE EL INPUT IGUAL Y TENES QUE MANDAR VACIO NO MAS
#Y AHI TE MANDA LO QUE TENDRIA QUE DECIRTE

def metric(server):
    while True:
        server.sendall ((f"METRIC CPU_VALUE {psutil.cpu_percent()}").encode(FORMAT))
        server.sendall((f"METRIC RAM_VALUE {psutil.virtual_memory().percent}").encode(FORMAT))
        time.sleep(2)


def client():
    #Conectarse a server
    datos = descubrir_udp()
    if datos is None: 
        return

    ip, tcp_port, umbral_cpu, umbral_mem = datos
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect((ip, tcp_port))
    print(server.recv(1024))
    reg = False

    while reg == False:
        parts = input().split()
        command = parts[0]
        key = parts[1] if len(parts) > 1 else ""
        #CHECK COMMAND SEA REGISTER Y KEY NO SEA VACIO
        if command != "REGISTER" or key == "":
            print("Please REGISTER before continuing")
        else:
            server.sendall(f"{command} {key}\n".encode())
            response = server.recv(1024).decode()
            print(response)
            if(response == "VALID KEY\n"):
                reg = True
                print("You have been registered succesfully")
            else:
                print("Invalid key, please try again")

    #Despues del register crear dos hilos, uno que recibe y otro que envia las metricas cada 15scomp
    metric(server)

client()