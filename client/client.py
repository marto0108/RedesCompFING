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
    print(ip, tcp_port, umbral_cpu, umbral_mem)
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect((ip, tcp_port))
    print(server.recv(1024))

    while True:
        server.sendall(input().encode(FORMAT))
        response = server.recv(1024).decode()

        match response:
            case "REG_RESP\n":
                #enviar cliente_comun.py
                print(response)
                break
            case "ADMIN_RESP\n":
                #enviar cliente_admin.py
                print(response)
                break
            case "ERROR\n":
                print(response)
        
client()