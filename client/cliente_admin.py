FORMAT = 'utf-8'
import socket

def recibir_linea(server, buffer):
    #Lo que hace esta funcion es recibir la data y hasta que no llegue a un \n no parar de pedir y te retorna la linea completa
    #Es necesaria para el get_proc por que envia tanta data que no te da en un recv solo y hacerlo enorme es una chanchada
    #Y tcp no respeta frontera entre mensajes o algo asi podemos decir
    
    while "\n" not in buffer["message"]:
        try:
            data = server.recv(4096)
        
        except socket.timeout:
            print("El servidor no llego a responder")
            return None

        except OSError:
            return None

        if not data:
            print("El servidor cerro la conexion")
            return None
        buffer["message"] += data.decode(FORMAT)
    linea, buffer["message"] = buffer["message"].split("\n", 1)
    return linea

def admin(server):
    agentes = []
    buffer = {"message": ""}

    server.settimeout(25)
    try:
        while True : 

            entrada = input("> ").strip().split()

            if not entrada: 
                continue
            
            comando = entrada[0]

            match comando:
                case "L":
                    server.sendall(("LIST_AGENTS\n").encode(FORMAT))
                    linea = recibir_linea(server, buffer)

                    if linea is None:
                        break

                    partes = linea.split()
                    if not partes or partes[0] != "AGENTS":
                        print(f"Ocurrio un error en la respuesta {linea}\n")
                        continue
                    cantidad = partes[1]
                    agentes = partes[2:]
                    print(f"Hay {cantidad} agentes conectados")
                    for i, id_agente in enumerate(agentes, start=1):
                        print(f"id: {id_agente}")

                case "P": #Se chequea si el id es un numero o es parte de los conectados en el server. La entrdada creo tenemos que chequearla aca si no no se como hacemos para mandar el mensaje, Un try y que sea vacio de ultima
                    if len(entrada) != 2:
                        print("Comando invalido")
                    else:
                        id_agente = entrada[1]
                        server.sendall((f"GET_PROC {id_agente}\n").encode(FORMAT))
                        linea = recibir_linea(server, buffer)
                        if linea is None:
                            break
                        print(linea)

                case "M":
                    #Saque el validar que sea un agente. Que se haga solo server side eso
                    if len(entrada) != 3:
                        print("Comando invalido, formato adecuado: 'M <id> <CPU | MEM>'")
                        continue

                    id_agente = entrada[1]
                    metrica = entrada[2].upper()

                    server.sendall((f"GET_METRIC {id_agente} {metrica}\n").encode(FORMAT))
                    linea = recibir_linea(server, buffer)
                    if linea is None:
                        break
                    print(linea)

                case "END":
                    server.sendall("END\n".encode(FORMAT))
                    break
                case _:
                    print("Comando invalido")

    except(KeyboardInterrupt, EOFError):
        print("\n Cerrando admin...")
    except(OSError):
        print("Se perdio la conexion con el servidor")

    finally:
        try:
            server.sendall("END\n".encode(FORMAT))
            
        except(OSError):
            pass
        server.close()
        print("Admin cerrado")



        