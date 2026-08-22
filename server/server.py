import socket
import threading

ADMIN_KEY = "admin123"
CLIENT_KEY = "123"
HOST = "localhost"
PORT = 6050
FORMAT = 'utf-8'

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
    client_socket.sendall("Welcome to the Client Menu. You can perform client tasks here.\n".encode('utf-8'))
    # Add client functionalities here
    while True:
        command = client_socket.recv(1024).decode(FORMAT).strip()
        if command == "QUIT":
            break
        client_socket.sendall("Client command received: ".encode(FORMAT) + command.encode(FORMAT) + "\n".encode(FORMAT))
    return

def handle_client(client_socket, addr):
    client_socket.sendall("Please Register as a User or Admin\n".encode(FORMAT))
    
    while True:
        command, arg = client_socket.recv(1024).decode(FORMAT).split()
        match command:
            case "REGISTER":
                if arg == CLIENT_KEY:
                    client_socket.sendall("Client access granted.\n".encode(FORMAT))
                    client_menu(client_socket, addr)
                    break
                else:
                    client_socket.sendall("Invalid client key. Please try again.\n".encode(FORMAT))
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
