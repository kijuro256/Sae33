# Client

import socket
# creation du socket TCP
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# connexion au serveur
client.connect(("192.168.173.1", 5000))

#envoi d'un message
client.send(b"Bonjour piti phoque")

#réception de la réponse
data = client.recv(1024).decode()
print("réponse du serveur :", data)

#fermer la connexion
client.close()

