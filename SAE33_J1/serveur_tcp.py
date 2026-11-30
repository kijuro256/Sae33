# Serveur

import socket
from tkinter import *
from tkinter import ttk

fenetre = Tk()
fenetre.title("Interface Serveur")
fenetre.geometry("900x900")
fenetre.config(bg="white")


HOST = "192.168.173.1"
PORT = 5000


def ecoute_client():
    serveur.listen(1)
    en_ecoute = Label(fenetre, text=f"Serveur en attente de clients sur le port {PORT}...")
    en_ecoute.grid(row=3, column=1, pady=5)


iptexte = Label(fenetre, text=f"Adresse IP:", anchor="w", justify=LEFT)
iptexte.grid(row=0, column=0, pady=5, sticky="ew")
ipsaisie = StringVar()
ipsaisie.set(f"{HOST}") 
ip = Entry(fenetre, textvariable=ipsaisie)
ip.grid(row=0, column=1, pady=5)

porttexte = Label(fenetre, text=f"Port de connexion TCP:", anchor="w", justify=LEFT)
porttexte.grid(row=1, column=0, pady=5, sticky="ew")
portsaisie = IntVar()
portsaisie.set(PORT) 
port = Entry(fenetre, textvariable=portsaisie)
port.grid(row=1, column=1, pady=5)

ecouter = Button(fenetre, text="Ecouter", command=ecoute_client)
ecouter.grid(row=3, column=0, pady=5)


fermer = Button(fenetre, text="Fermer l'interface", command=fenetre.quit)
fermer.grid(row=4, column=4, pady=5)


serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serveur.bind((HOST, PORT))


connexion, address = serveur.accept()
print(f"Connecté avec {address}")

donnees = connexion.recv(1024).decode()
print("Message reçu:", donnees)


text_envoi_message = StringVar()
text_envoi_message.set("Veuillez saisir le texte à envoyer au client")
envoi_message = Entry(fenetre, textvariable=text_envoi_message)
envoi_message.grid(row=3, column=1, pady=5)
message_a_encoder = text_envoi_message.get()
connexion.send(message_a_encoder.encode())

connexion.close()
serveur.close()



fenetre.mainloop()




# Je suis etudiant en BUT RT, je souhaite réaliser un code en programmation évenementielle Python avec des notions du programme. Le but de se code est de concevoir l'interface graphique d'un serveur, ce serveur communique des message TCP au format JSON avec ses clients, le serveur peut gérer plusieurs clients, gerer les déconnexion et les erreurs de communications de maniere simple, voici mon code, il comporte quelques incohérences. Indique les moi et explique moi les etapes du code, leur fonctionnement, les concept a saisir afin de corriger mon code . import socket
# from tkinter import *
# from tkinter import ttk

# fenetre = Tk()
# fenetre.title("Interface Serveur")
# fenetre.geometry("900x900")
# fenetre.config(bg="white")


# HOST = "192.168.173.1"
# PORT = 5000


# def ecoute_client():
#     serveur.listen(1)
#     en_ecoute = Label(fenetre, text=f"Serveur en attente de clients sur le port {PORT}...")
#     en_ecouter.grid(row=3, column=1, pady=5)


# iptexte = Label(fenetre, text=f"Adresse IP:", anchor="w", justify=LEFT)
# iptexte.grid(row=0, column=0, pady=5, sticky="ew")
# ipsaisie = StringVar()
# ipsaisie.set(f"{HOST}") 
# ip = Entry(fenetre, textvariable=ipsaisie)
# ip.grid(row=0, column=1, pady=5)

# porttexte = Label(fenetre, text=f"Port de connexion TCP:", anchor="w", justify=LEFT)
# porttexte.grid(row=1, column=0, pady=5, sticky="ew")
# portsaisie = IntVar()
# portsaisie.set(f"{PORT}") 
# port = Entry(fenetre, textvariable=portsaisie)
# port.grid(row=1, column=1, pady=5)

# ecouter = Button(fenetre, text="Ecouter", command=ecoute_client)
# ecouter.grid(row=3, column=0, pady=5)


# fermer = Button(fenetre, text="Fermer l'interface", command=fenetre.quit)
# fermer.grid(row=4, column=4, pady=5)


# serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# serveur.bind((HOST, PORT))





# fenetre.mainloop()


# connexion, address = serveur.accept()
# print(f"Connecté avec {address}")

# donnees = connexion.recv(1024).decode()
# print("Message reçu:", donnees)


# text_envoi_message = StringVar()
# text_envoi_message.set("Veuillez saisir le texte à envoyer au client")
# envoi_message = Entry(fenetre, textvariable=text_envoi_message)
# envoi_message.grid(row=3, column=1, pady=5)
# connexion.send(envoi_message.encode())

# connexion.close()
# serveur.close()