# RedesCompFING

Server side:

    Login segun Admin o cliente
    Almacenar  clientes (Address, ConnectionObject)
    Almacenar ultimas 10 metricas de los clientes

    Funciones:
        Pedir procesos a cliente
        Listar Agentes
        Devolver metricas de cliente



    Login:
        No entiendo si entras en medio general y cuando haces Admin o Register te convertis en uno o en otro
        Supongo entras si haces Admin solo te deja hacer continuar haciendo intentos de ADMIN, y si haces de REGISTER al reves

        Flujo:
            Te conectas al server
            se crea un hilo con la conexion y te manda al register
            Mandas Admin o register y verificas la clave,
            si es correcta dejas entrar y el hilo pasa al menu correspondiente
            si no resta intentos y te deja de vuelta

            si envias un mensaje distinto de register o admin responde ERROR

    Menu Cliente:
        Recibir comando
            METRIC
            ALERT
            END
            GET_PROC??
        error si un mensaje invalido o incorrecto

    Menu Admin:
        Recibir comando:
            LIST_AGENTS
            GET_PROC <id_agente>
            GET_METRIC <id_agente> <nombre_metrica>
            END
        error si un mensaje invalido o incorrecto

            

 
