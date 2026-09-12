import socket
import threading
import psutil
import time

from cliente_comun import comun
from cliente_admin import admin
from compartido import descubrir_udp

FORMAT = 'utf-8'

def client():
    #Conectarse a server
    datos = descubrir_udp()
    if datos is None: 
        return

    ip, tcp_port, umbral_cpu, umbral_mem = datos
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect((ip, tcp_port))

    try:
        while True:
            

            server.sendall((input(">") + "\n").encode(FORMAT))
            response = server.recv(1024).decode()

            if not response :
                print("La conexion con el servidor es inexistente")
                break

            match response:
                case "REG_RESP\n":
                    print(response)
                    comun(server, umbral_cpu, umbral_mem)
                    break
                case "ADMIN_RESP\n":
                    print(response)
                    admin(server)
                    break
                case "ERROR\n":
                    print(response)

    except (KeyboardInterrupt, EOFError):
        print("\nSaliendo...")
    except OSError:
        print("Se perdio la conexion con el servidor")
    finally:
        server.close()    
client()