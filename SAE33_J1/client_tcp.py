# Client

import socket
# creation du socket TCP
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# connexion au serveur
client.connect(("192.168.173.2", 5000))




