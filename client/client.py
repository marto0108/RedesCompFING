import socket
import threading
import psutil
import time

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
    #Discover 

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect(("localhost", 6050))
    print(server.recv(1024))

    while True:
        server.sendall(input("hola").encode(FORMAT))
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