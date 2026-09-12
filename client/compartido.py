from socket import *

broadcastAdress = "255.255.255.255"
serverPort = 6050

def descubrir_udp(intentos=5, timeout=3): 
    clientSocket = socket(AF_INET, SOCK_DGRAM) 
    clientSocket.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)
    
    clientSocket.settimeout(timeout)

    for intento in range(intentos):
        try:
            clientSocket.sendto("DISCOVER\n".encode(), (broadcastAdress, serverPort))
            print("antes de data")  
            data, serverAddress = clientSocket.recvfrom(2048)
            print(data, serverAddress)
            print("HOLA CACHORRO")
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



  