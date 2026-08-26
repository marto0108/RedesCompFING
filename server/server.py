from socket import *
import threading

ADMIN_KEY = "admin123"
CLIENT_KEY = "123"
HOST = ""
PORT = 6050
FORMAT = 'utf-8'
INTENTOS = 3
UMBRAL_CPU = 80.0
UMBRAL_MEM = 80.0

def admin_menu(client_socket, addr):
    client_socket.sendall("Welcome to the Admin Menu. You can perform administrative tasks here.\n".encode(FORMAT))
    # Add admin functionalities here
    while True:

        data = client_socket.recv(1024)
        if not data:
            print(f"Cliente admin {addr} desconectado")
            break

        command = data.decode(FORMAT).strip()
        if command == "QUIT":
            break
        else:
            client_socket.sendall("Admin command received: ".encode(FORMAT) + command.encode(FORMAT) + "\n".encode(FORMAT))
    client_socket.sendall("Exiting Admin Menu.\n".encode(FORMAT))
    return

def client_menu(client_socket, addr):
    while True:
        data = client_socket.recv(1024)
        #Para que no printee basura cuando cortas la conexion 
        if not data:
            print(f"Cliente comun {addr} se ha desconectado")
            break
        print(data.decode(FORMAT))


def handle_client(client_socket, addr):
    client_socket.sendall("Please Register as a User or Admin\n".encode(FORMAT))
    tries = INTENTOS
    while tries > 0:
        message = client_socket.recv(1024).decode(FORMAT).split()
        command = message[0]
        arg = message[1] if len(message) > 1 else ""

        if len(message) > 2:
                tries -= 1
                client_socket.sendall("ERROR\n".encode(FORMAT))   
        else:
            match command: 
                case "REGISTER":
                    if arg == CLIENT_KEY:
                        client_socket.sendall("REG_RESP\n".encode(FORMAT))
                        client_menu(client_socket, addr)
                        break
                    else:
                        tries -= 1
                        client_socket.sendall("ERROR\n".encode(FORMAT))
                case "ADMIN":
                    if arg == ADMIN_KEY:
                        client_socket.sendall("ADMIN_RESP\n".encode(FORMAT))
                        admin_menu(client_socket, addr)
                        break
                    else:
                        tries -= 1
                        client_socket.sendall("ERROR\n".encode(FORMAT))
                case "QUIT":
                    break
                case _:
                    tries -= 1
                    client_socket.sendall("ERROR\n".encode(FORMAT))

    client_socket.close()
    return


def udp_server():
    #abrir el socket para UDP (usa SOCK_DGRAM)
    serverUDP = socket(AF_INET, SOCK_DGRAM)
    serverUDP.bind((HOST, PORT))
    print("binf udp")
    print("[UDP] esperando DISCOVER")

    while True : 
        data, userAddress = serverUDP.recvfrom(1024)
        print("llega mensaje")
        msg = data.decode(FORMAT).strip() #con strip le saco los espacios al principio y al final

        if msg == "DISCOVER":

            #Esto se deberia de sacar cuando entreguemos, pero es para ver que anda
            print(f"Recibi DISCOVER desde {userAddress}")

            respuesta = f"SERVER {UMBRAL_CPU} {UMBRAL_MEM} {PORT}\n"
            serverUDP.sendto(respuesta.encode(FORMAT), userAddress)

def tcp_server():
    
   # abrir el socket para TCP (usa sock_stream)  
    server = socket(AF_INET, SOCK_STREAM)
    #El ReUseAddress sirve para que no tire "Address already in use" cuando apagas el server y lo prendes de nuevo
    server.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    print("bind tcp")
    server.listen()

    while True:
        cli_socket, cli_address = server.accept()
        print(f"Connection from {cli_address} has been established.")

        client_thread = threading.Thread(target=handle_client, args=(cli_socket, cli_address))
        client_thread.start()


tcp_thread = threading.Thread(target = tcp_server)
#El proceso no espera a que termine este hilo para morir, como el hilo tiene un while true, por eso uso daemon 
udp_thread = threading.Thread(target = udp_server, daemon=True) 

tcp_thread.start()
udp_thread.start()