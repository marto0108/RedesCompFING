import threading
import psutil
import time

from socket import *
from cliente_comun import comun
from cliente_admin import admin

FORMAT = 'utf-8'

BROADCASTADDRESS = "255.255.255.255"
PORT = 6050

def ip_y_broadcast_locales():
    """Asumimos una sola red activa: devuelve (ip, broadcast) de la primera
    interfaz IPv4 que no sea loopback. Si no encuentra ninguna (raro), cae
    en (None, BROADCASTADDRESS) y se manda el broadcast limitado sin bind."""
    stats = psutil.net_if_stats()
    for nombre, direcciones in psutil.net_if_addrs().items():
        if nombre not in stats or not stats[nombre].isup:
            continue
        for direccion in direcciones:
            if direccion.family == AF_INET and direccion.address != "127.0.0.1" and direccion.broadcast:
                return direccion.address, direccion.broadcast
    return None, BROADCASTADDRESS

def descubrir_udp(intentos=5, timeout=3):
    ip_local, broadcast = ip_y_broadcast_locales()

    clientSocket = socket(AF_INET, SOCK_DGRAM)
    clientSocket.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)
    if ip_local:
        clientSocket.bind((ip_local, 0))
    clientSocket.settimeout(timeout)

    for intento in range(intentos):
        clientSocket.sendto("DISCOVER\n".encode(), (broadcast, PORT))
        try:
            data, serverAddress = clientSocket.recvfrom(2048)
        except TimeoutError:
            continue
        
        partes = data.decode().strip().split()

        #Me fijo si lo que me llego es realmente desde el servidor
        if(len(partes) != 4 or partes[0] != "SERVER") :
            continue

        try:
            umbral_cpu = float(partes[1])
            umbral_mem = float(partes[2])
            puerto_tcp = int(partes[3])
        except ValueError:
            continue

        ip = serverAddress[0]
        clientSocket.close()
        return (ip, puerto_tcp, umbral_cpu, umbral_mem)
    
    clientSocket.close()
    print("No se encontro el servidor de monitorizacion en la red.")
    return None
    
def client():
    #Conectarse a server
    datos = descubrir_udp()
    if datos is None: 
        return

    ip, tcp_port, umbral_cpu, umbral_mem = datos
    
    server = socket(AF_INET, SOCK_STREAM)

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