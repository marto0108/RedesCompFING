import socket

#ESTO ESTA HECHO ASI NO MAS PARA IR PROBANDO
#HAY MOMENTOS QUE TE MANDAN DOS COSAS SEGUIDAS Y TE PIDE EL INPUT IGUAL Y TENES QUE MANDAR VACIO NO MAS
#Y AHI TE MANDA LO QUE TENDRIA QUE DECIRTE

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.connect(("localhost", 6050))
print(server.recv(1024))  
while True:
    server.sendall(input("Enter command: ").encode('utf-8'))
    print(server.recv(1024).decode('utf-8'))  
