FORMAT = 'utf-8'
def admin(server):
    agentes = []

    while True : 

        entrada = input("> ").strip().split()

        if not entrada: 
            break
        
        comando = entrada[0]

        if comando == "L":
            server.sendall(("LIST_AGENTS\n").encode(FORMAT))
            respuesta = server.recv(1024).decode(FORMAT).strip()

            partes = respuesta.split()

            if partes[0] != "AGENTS":
                print(f"Ocurrio un error en la respuesta {respuesta}")
                break
            
            cantidad = int(partes[1])

            agentes = partes[2:]

            print(f"Hay {cantidad} agentes conectados")

            for i, id_agente in enumerate(agentes, start=1):
                print(f"    {i}, {id_agente}")

        elif comando == "END":
            server.sendall("END\n".encode(FORMAT))
            break 




    