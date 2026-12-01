import socket
import tkinter
from tkinter import *
from tkinter import ttk

# HOST = "127.0.0.1"
# PORT = 5000


def connexion():
    # connexion au serveur
    HOST = ip.get()
    PORT = int(port.get())

    client.connect((HOST, PORT))

    connexionMessage = ttk.Label(cadre, text = f"Connexion à {HOST} en cours ..." )
    connexionMessage.grid()

fenetre = Tk()
fenetre.title ("Application Client")
fenetre.geometry ("800x800")
cadre = ttk.Frame(fenetre, padding=10)
cadre.grid()

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

ip = ttk.Entry(cadre)
ip.grid(column=0, row=1)

port = ttk.Entry(cadre)
port.grid(column=1, row=1)

bouton_connexion = ttk.Button(cadre, text="Connexion", command=connexion)
bouton_connexion.grid()

entree = ttk.Entry(cadre)
entree.grid()

bouton_quitter = ttk.Button(cadre, text="Quitter", command=fenetre.destroy)
bouton_quitter.grid()


fenetre.mainloop()


# creation du socket TCP
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)








#envoi d'un message

texte = entree.get().encode()
client.sendall(texte)


#réception de la réponse
data = client.recv(1024).decode()
print("réponse du serveur :", data)


#fermer la connexion
client.close()
