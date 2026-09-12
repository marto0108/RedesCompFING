from socket import *
import threading
from collections import deque
import queue
import logging
import time 
from pathlib import Path

ADMIN_KEY = "admin123"
CLIENT_KEY = "123"
HOST = ""
PORT = 6050
FORMAT = 'utf-8'
INTENTOS = 3
UMBRAL_CPU = 75.0
UMBRAL_MEM = 75.0

ALERT_LOG = Path(__file__).with_name("bitacora.log")
alert_logger = logging.getLogger("alertas")
alert_logger.setLevel(logging.WARNING)

alert_handler = logging.FileHandler(ALERT_LOG, encoding="utf-8")
alert_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
)
alert_logger.addHandler(alert_handler)
alert_logger.propagate = False

agents = {}
last_id = 0;
agents_lock = threading.Lock()
conexiones = set()
conexiones_lock = threading.Lock()


def registrarCliente(conn, addr):
    global last_id
    global agents
    global agents_lock
    with agents_lock:
        id = last_id 
        agents[last_id] = {
            "conn": conn,
            "addr": addr,
            "cpu": deque(maxlen=10),
            "mem": deque(maxlen=10),
            "cli_lock": threading.Lock(), #Lock para que un admin solo a la vez acceda
            "cli_queue": queue.Queue() #La cola es para que el menu cliente ponga ahi los proc para el admin
        }
        last_id += 1
    return id

def admin_menu(client_socket, addr):
    # Add admin functionalities here
    while True:

        data = client_socket.recv(1024)
        if not data:
            print(f"Cliente admin {addr} desconectado")
            break
            
        buffer = data.decode(FORMAT).split()
        print(f"buffer {buffer}")
        command = buffer[0]
        print(f"Command {command}")
        match command:
            case "END":
                break
            case "LIST_AGENTS":
                print("admin L")
                with agents_lock:
                    ids = list(agents.keys())
                respuesta = f"AGENTS {len(ids)} " + " ".join(str(i) for i in ids) + "\n"
                client_socket.sendall(respuesta.encode(FORMAT))
            case "GET_PROC":
                if len(buffer) != 2:
                    client_socket.sendall("ERROR formato invalido\n".encode(FORMAT))
                    continue

                try:
                    id_agente = int(buffer[1])
                    with agents_lock:
                        agent = agents.get(id_agente)
                except ValueError:
                    agent = None
                if agent:
                    with agent["cli_lock"]:
                        agent["conn"].sendall(("GET_PROC\n").encode(FORMAT))
                        try:
                            response = agent["cli_queue"].get(timeout=20)
                        except:
                            client_socket.sendall(b"ERROR timeout\n")
                            continue
                        response = f"PROC {buffer[1]} {response}\n"

                        client_socket.sendall(response.encode(FORMAT))
                else:
                    client_socket.sendall(("ERROR no agent\n").encode(FORMAT))

            case "GET_METRIC":
                if len(buffer) != 3:
                    client_socket.sendall("ERROR formato invalido\n".encode(FORMAT))
                    continue

                id_cliente = buffer[1]
                metrica = buffer[2]

                if metrica != "CPU" and metrica != "MEM":
                    client_socket.sendall("ERROR metrica invalida\n".encode(FORMAT))
                    continue
                else:
                    clave = metrica.lower()
                try:
                    id_cliente = int(id_cliente)
                except ValueError:
                    client_socket.sendall("ERROR id invalido\n".encode(FORMAT))
                    continue
                with agents_lock:
                    agent = agents.get(int(id_cliente))
                    valores = list(agent[clave]) if agent else None

                if valores is None:
                    client_socket.sendall("ERROR no existe ese agente\n".encode(FORMAT))

                else:
                    respuesta = f"MEASUREMENTS {id_cliente} {metrica} {len(valores)} " + " ".join(str(v) for v in valores) +  "\n"
                    client_socket.sendall(respuesta.encode(FORMAT))

            case _:
                client_socket.sendall("Admin command received: ".encode(FORMAT) + command.encode(FORMAT) + "\n".encode(FORMAT))
    client_socket.sendall("Exiting Admin Menu.\n".encode(FORMAT))
    return

def recibir_linea(server, buffer):    
    while "\n" not in buffer["message"]:
        try: 
            data = server.recv(4096)
        except(ConnectionResetError, BrokenPipeError, OSError):
            return None

        if not data:
            return None
        buffer["message"] += data.decode(FORMAT)
    linea, buffer["message"] = buffer["message"].split("\n", 1)
    return linea

def client_menu(client_socket, addr, id):
    global agents_lock
    buffer = {"message": ""}
    active = True
    try: 
        while active:
            line = recibir_linea(client_socket, buffer)

            if line is None:
                print(f"Agente {id} {addr} se desconecto sin END")
                break

            parts = line.split()

            if not parts:
                client_socket.sendall("ERROR\n".encode(FORMAT))
                continue

            command = parts[0]
            if command == "METRIC" or command == "ALERT":
                if len(parts) > 1:
                    atr_1 = parts[1]
                else:
                    atr_1 = ""

                if len(parts) > 2:
                    try:
                        atr_2 = float(parts[2])
                    except ValueError:
                        client_socket.sendall("ERROR\n".encode(FORMAT))
                else:
                    atr_2 = ""

            match command:
                case "METRIC":
                    if (atr_1 == "" or (atr_2 == "" or atr_2 > 100.0 or atr_2 < 0)):
                        client_socket.sendall("ERROR\n".encode(FORMAT))
                    else:
                        if atr_1 == "CPU":
                            agents[id]["cpu"].append(atr_2)
                            print("id:", id, "cpu:", agents[id]["cpu"])

                        elif atr_1 == "MEM":
                            agents[id]["mem"].append(atr_2)
                            print("id:", id, "mem:", agents[id]["mem"])

                        else:
                            client_socket.sendall("ERROR\n".encode(FORMAT))
                case "ALERT":
                    if (atr_1 == "" or (atr_2 == "" or atr_2 > 100.0 or atr_2 < 0)):
                        client_socket.sendall("ERROR\n".encode(FORMAT))
                    else:
                        if atr_1 == "CPU":
                            print(f"ALERT CPU {atr_2} from agent {id}")
                            alert_logger.warning(
                                "agent_id=%s | address=%s | metric=CPU | value=%.2f",
                                id,
                                addr[0],
                                atr_2,
                            )
                        else:
                            if atr_1 == "MEM":
                                print(f"ALERT MEM {atr_2} from agent {id}")
                                alert_logger.warning(
                                    "agent_id=%s | address=%s | metric=MEM | value=%.2f",
                                    id,
                                    addr[0],
                                    atr_2,
                                )
                            else:
                                client_socket.sendall("ERROR\n".encode(FORMAT))
                case "PROC": #Ahora solo el menu_cliente recibe mensajes del cliente, y lo que sea para admin lo manda a la cola
                    procs = line.split(" ", 1)[1] if " " in line else ""
                    agents[id]["cli_queue"].put(procs)
                case "END":
                    active = False
    
    finally: 
        with agents_lock:
            agents.pop(id, None)

        try:
            client_socket.close()
        except OSError:
            pass
        
        print(f"Agente {id} eliminado. Quedan: {list(agents.keys())}")
        

    for agent_key in agents:
        print("id:", agent_key, "address:", agents[agent_key]["addr"])
                        


def handle_client(client_socket, addr):
    tries = INTENTOS
    while tries > 0:
        try:
            data = client_socket.recv(1024)

            if not data: 
                break

            message = data.decode(FORMAT).split()

            if not message:
                continue

            command = message[0]
            arg = message[1] if len(message) > 1 else ""

            if len(message) > 2:
                    tries -= 1
                    client_socket.sendall("ERROR\n".encode(FORMAT))   
            else:
                match command: 
                    case "REGISTER":
                        if arg == CLIENT_KEY:
                            id = registrarCliente(client_socket, addr)

                            client_socket.sendall("REG_RESP\n".encode(FORMAT))

                            for agent_key in agents:
                                print("id:", agent_key, "address:", agents[agent_key]["addr"])

                            client_menu(client_socket, addr, id)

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
                    case "END":
                        break
                    case _:
                        tries -= 1
                        client_socket.sendall("ERROR\n".encode(FORMAT))

        except (ConnectionResetError, BrokenPipeError, OSError):
            print(f"Conexion en {addr} fue interrumpida de golpe")
            break
    

    with conexiones_lock:
        conexiones.discard(client_socket)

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
        print(data, userAddress)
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

        with conexiones_lock:
            conexiones.add(cli_socket)

        client_thread = threading.Thread(target=handle_client, args=(cli_socket, cli_address), daemon=True)
        client_thread.start()

tcp_thread = threading.Thread(target=tcp_server, daemon=True)
udp_thread = threading.Thread(target=udp_server, daemon=True)

tcp_thread.start()
udp_thread.start()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nApagando servidor...")

    try:   
        with conexiones_lock:
            pendientes = list(conexiones)
        for c in pendientes:
            try:
                c.shutdown(SHUT_RDWR)   # el recv de cada hilo devuelve ""
            except OSError:
                pass
        time.sleep(0.5)                 # deja que los hilos hagan su limpieza
    except KeyboardInterrupt: # Si se spamea el Control + C lo ignora y lo lee una vez sola
        pass
    print(f"Servidor cerrado. Agentes que quedaban: {len(agents)}")