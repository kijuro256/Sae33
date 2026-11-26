# Client

import socket
# creation du socket TCP
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# connexion au serveur
client.connect(("192.168.173.2", 5000))




# Serveur

import socket
import threading

HOST = "192.168.173.2"
PORT = 5000

nb_clients = 0
lock = threading.Lock()

def gerer_cleint(connexion, address):
    global nb_clients
    print(f"Client connecté : {adress}")

    with lock:
        nb_clients += 1
        client_id = nb_clients
        print(f" Nombre total de clients" f"(protégé) = {nb_clients}")
        
        msg = connexon.recv(1024).decode("utf-8")
        reponse = f"Bienvenue!"
        connexion.sendall(reponse.encode("utf-8"))
        connexion.close()


serveur.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.socket.bind((HOST, PORT))
serveur.socket.listen(2)

print(f"Serveur en attente de clients sur le port {PORT}... ")

# Boucle infinie qui accepte les clients
while True
# Attente de la connexion d'un client
connexion, address = serveur.socket.accept()
# Creation d'un thread pour gérer ce client
thread_client = threading.Thread(target=gerer_client, args=(connexion, address))
#on démarre le thread
thread_client.start()