from socket import *
import threading

ADMIN_KEY = "admin123"
CLIENT_KEY = "123"
HOST = ""
PORT = 6050
FORMAT = 'utf-8'
UMBRAL_CPU = 80.0
UMBRAL_MEM = 80.0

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
    
    while True:
        command, arg = client_socket.recv(1024).decode(FORMAT).split()
        match command:
            case "REGISTER":
                if arg == CLIENT_KEY:
                    client_socket.sendall("VALID KEY\n".encode(FORMAT))
                    client_menu(client_socket, addr)
                    break
                else:
                    client_socket.sendall("INVALID KEY\n".encode(FORMAT))
            case "ADMIN":
                if arg == ADMIN_KEY:
                    client_socket.sendall("Admin access granted.\n".encode(FORMAT))
                    admin_menu(client_socket, addr)
                    break
                else:
                    client_socket.sendall("Invalid admin key. Please try again\n".encode(FORMAT))
            case "QUIT":
                break
            case _:
                client_socket.sendall("Invalid command. Please insert REGISTER or ADMIN and the provided key.\n".encode(FORMAT))

    client_socket.sendall("Closing connection to server\n".encode(FORMAT))
    client_socket.close()
    return


def udp_server():
    #abrir el socket para UDP (usa SOCK_DGRAM)
    serverUDP = socket(AF_INET, SOCK_DGRAM)
    serverUDP.bind((HOST, PORT))
    print("[UDP] esperando DISCOVER")

    while True : 
        data, userAddress = serverUDP.recvfrom(2048)
        msg = data.decode(FORMAT).strip() #con strip le saco los espacios al principio y al final

        if msg == "DISCOVER":

            #Esto se deberia de sacar cuando entreguemos, pero es para ver que anda
            print(f"Recibi DISCOVER desde {userAddress}")

            respuesta = f"SERVER {UMBRAL_CPU} {UMBRAL_MEM} {PORT}\n"
            serverUDP.sendto(respuesta.encode(FORMAT), userAddress)

def server_init():
    
   # abrir el socket para TCP (usa sock_stream)  
    server = socket(AF_INET, SOCK_STREAM)

    server.bind((HOST, PORT))
    server.listen()

    #Daemon true para que el proceso muera si tiro CTRL+C
    threading.Thread(target=udp_server, daemon=True).start()

    while True:
        cli_socket, cli_address = server.accept()
        print(f"Connection from {cli_address} has been established.")

        client_thread = threading.Thread(target=handle_client, args=(cli_socket, cli_address))
        client_thread.start()


server_init()
