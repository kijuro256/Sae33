# Serveur

import socket

HOST = "192.168.173.1"
PORT = 5000

serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.bind((HOST, PORT))
serveur.listen(1)

print(f"Serveur en attente de clients sur le port {PORT}... ")

conn, address = serveur.accept()
print(f"Connecté avec {address}")

donnees = conn.recv(1024).decode()
print("Message reçu:", donnees)

message = "Bonjour client"
conn.send(message.encode())

conn.close()
serveur.close()


