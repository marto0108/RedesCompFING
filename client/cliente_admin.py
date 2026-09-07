FORMAT = 'utf-8'


def recibir_linea(server, buffer):
    #Lo que hace esta funcion es recibir la data y hasta que no llegue a un \n no parar de pedir y te retorna la linea completa
    #Es necesaria para el get_proc por que envia tanta data que no te da en un recv solo y hacerlo enorme es una chanchada
    #Y tcp no respeta frontera entre mensajes o algo asi podemos decir
    
    while "\n" not in buffer["message"]:
        data = server.recv(4096)
        if not data:
            break
        buffer["message"] += data.decode(FORMAT)
    linea, buffer["message"] = buffer["message"].split("\n", 1)
    return linea

def admin(server):
    agentes = []
    buffer = {"message": ""}
    while True : 

        entrada = input("> ").strip().split()

        if not entrada: 
            break
        
        comando = entrada[0]

        if comando == "L":
            server.sendall(("LIST_AGENTS\n").encode(FORMAT))
            linea = recibir_linea(server, buffer)
            partes = linea.split()
            if partes[0] != "AGENTS":
                print(f"Ocurrio un error en la respuesta {linea}")
                break
            cantidad = int(partes[1])
            agentes = partes[2:]
            print(f"Hay {cantidad} agentes conectados")
            for i, id_agente in enumerate(agentes, start=1):
                print(f"id: {id_agente}")
       
        elif comando == "P":
            if len(entrada) != 2 or not entrada[1].isnumeric():
                print("Comando invalido")
            elif not agentes:
                print(f"Ejecute L previamente para poder usar este comando")
            else:
                ordinal = int(entrada[1])

                if ordinal < 1 or ordinal > len(agentes):
                    print(f"Orden fuera de rango, va de 1 a {len(agentes)}")
                else:
                    id_agente = agentes[ordinal-1]
                    server.sendall((f"GET_PROC {id_agente}\n").encode(FORMAT))
                    linea = recibir_linea(server, buffer)
                    print(linea)

        elif comando == "M":
            if(len(entrada) != 3 or not entrada[1].isnumeric()) :
                print("Comando invalido.")

            elif not agentes: 
                print("Ejecute L previamente para poder usar este comando")

            else: 
                ordinal = int(entrada[1])
                metrica = entrada[2].upper()

                if ordinal < 1 or ordinal > len(agentes):
                    print(f"Orden fuera de rango, va de 1 a {len(agentes)}")
                
                elif metrica != "CPU" and metrica != "MEM":
                    print("Metrica invalida, debe ser CPU o MEM")
            
                else:
                    id_agente = agentes[ordinal-1]
                    server.sendall((f"GET_METRIC {id_agente} {metrica}\n").encode(FORMAT))
                    linea = recibir_linea(server, buffer)
                    print(linea)

        elif comando == "END":
            server.sendall("END\n".encode(FORMAT))
            break 




    