from socket import *
import threading
from collections import deque
import queue

ADMIN_KEY = "admin123"
CLIENT_KEY = "123"
HOST = "localhost"
PORT = 6050
FORMAT = 'utf-8'
INTENTOS = 3
UMBRAL_CPU = 80.0
UMBRAL_MEM = 80.0

agents = {}
last_id = 0;
agents_lock = threading.Lock()

def registrarCliente(conn, addr):
    global last_id
    global agents
    global agents_lock
    with agents_lock:
        agents[last_id] = {
            "conn": conn,
            "addr": addr,
            "metricas": {"CPU": deque(maxlen=10), "MEM": deque(maxlen=10)},
            "cola_resp": queue.Queue(),
            "cli_lock": threading.Lock()
        }
        last_id += 1


def admin_menu(client_socket, addr):
    client_socket.sendall("Welcome to the Admin Menu. You can perform administrative tasks here.\n".encode('utf-8'))
    # Add admin functionalities here
    while True:
        command = client_socket.recv(1024).decode('utf-8').strip()
        if command == "QUIT":
            break
        else:
            client_socket.sendall("Admin command received: ".encode('utf-8') + command.encode('utf-8') + "\n".encode('utf-8'))
    client_socket.sendall("Exiting Admin Menu.\n".encode('utf-8'))
    return

def client_menu(client_socket, addr):
    while True:
        print(client_socket.recv(1024).decode())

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
                        registrarCliente(client_socket, addr)
                        client_socket.sendall("REG_RESP\n".encode(FORMAT))
                        for agent_key in agents:
                            print("id:", agent_key, "address:", agents[agent_key]["addr"])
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

    server.bind((HOST, PORT))
    print("bind tcp")
    server.listen()

    while True:
        cli_socket, cli_address = server.accept()
        print(f"Connection from {cli_address} has been established.")

        client_thread = threading.Thread(target=handle_client, args=(cli_socket, cli_address))
        client_thread.start()


tcp_thread = threading.Thread(target = tcp_server)
udp_thread = threading.Thread(target = udp_server) 

tcp_thread.start()
udp_thread.start()