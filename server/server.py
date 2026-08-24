import socket
import threading

ADMIN_KEY = "admin123"
CLIENT_KEY = "123"
HOST = "localhost"
PORT = 6050
FORMAT = 'utf-8'
INTENTOS = 3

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

def server_init():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.bind((HOST, PORT))
    server.listen()

    while True:
        cli_socket, cli_address = server.accept()
        print(f"Connection from {cli_address} has been established.")

        client_thread = threading.Thread(target=handle_client, args=(cli_socket, cli_address))
        client_thread.start()


server_init()
