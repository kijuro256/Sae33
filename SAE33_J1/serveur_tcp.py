# Serveur

import socket
from tkinter import *
import threading
import json
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# global est un mot-clé permet à une fonction de modifier la variable principale au lieu de créer une nouvelle variable locale temporaire
# pas nécessaire pour le dictionaire "liste_clients = {}" car c'est un objet mutable, on modifie uniquement son contenu interne
# espace global = le fichier, espace global = la fonction

# creation du socket serveur, receptionne ip et port pour démarrer l'ecoute
serveur = None
liste_clients = {}
compteur_clients = 0
serveur_actif = False



################################################################################################################################################
################################################################################################################################################
###############################     FONCTIONS DE GESTION DES CLIENTS            #############################################################
################################################################################################################################################
################################################################################################################################################


# Thread principal : Tkinter, la fenetre
def demarrer_ecoute():

    global serveur_actif, serveur, serveur_commentaire, en_ecoute

    IpConnexion = ip.get()
    PortConnexion = port.get()
    
    try:

        serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # .bind() récupère un tuple, Python demande à l'OS de privatiser un couple (ip, port)
        serveur.bind((IpConnexion, int(PortConnexion)))
        en_ecoute.config(text=f"Serveur en attente de clients sur le port {PortConnexion}...")
        # Ouverture de la file d'attente qui acceuillera 5 clients, non bloquante
        serveur.listen(5)
        serveur_actif = True
        # creation du thread 1 
        # target = le nom de la fonction que le thread va exécuter
        # args = les paramètres nécessaire à la fonction sous forme de tuple , SI UN SEUL paramètres (serveur,)
        # daemon = True, permet de supprimer les threads d'arrière plan si la fenêtre et fermées, sans cela thread zombie 
        t1 = threading.Thread(target=accept_clients, daemon=True)
        t1.start()
        

    except OSError as e:
        messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion : {e}" )










# Thread 1: Attente d'un client
def accept_clients():
    global compteur_clients, serveur_commentaire, serveur_etat, en_ecoute

    while serveur_actif == True:
        try:
            # serveur.accept() sasie le premier client de " .listen()", fonction bloquante
            # serveur.accept() creer un socket "client" avec l'adresse IP et le PORT dans "address" pour chaque client qui se connecte 
            # "address" est un tuple a deux éléments : address = ('192.168.173.2', 5000)
            client, address = serveur.accept()
            compteur_clients += 1
            serveur_etat = 1
            en_ecoute.config(text=f"Client : {address[0]} connecté sur le port : {address[1]}")
            liste_clients[compteur_clients] = {"id": compteur_clients, "socket": client, "ip": address}
            

            # creation du thread 1 
            # target = le nom de la fonction que le thread va exécuter
            # args = les paramètres nécessaire à la fonction , SI UN SEUL paramètres (serveur,)
            # daemon = True, permet de supprimer les threads d'arrière plan si la fenêtre et fermées, sans cela thread zombie 
            t2 = threading.Thread(target=gerer_client, args=(client, address), daemon=True)
            t2.start()
        except OSError as e:
            if serveur_actif == True:
                en_ecoute.config(text=f"Client : {address[0]} déconnecté")
                messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion : {e}" )
            break





# Thread 2: Gère un client
def gerer_client(client, address):
    
    while serveur_actif == True:
        try:
            donnees = client.recv(1024).decode()
            if not donnees:
                en_ecoute.config(text=f"Client : {address[0]} s'est déconnecté")
                break
            else:
                print(f"Message du client {address[0]}:", donnees)
        except OSError as e:
            if serveur_actif == True:
                en_ecoute.config(text=f"Client : {address[0]} s'est déconnecté brutalement")
                messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion : {e}" )
            break
        
    client.close()





def eteindre_serveur():
    global serveur, serveur_actif, serveur_etat 
    if serveur_actif == True:
        if serveur is not None:
            # serveur.close() libère le port TCP pour acceuillir le client suivant
            en_ecoute.config(text="Serveur éteint")
            serveur_actif = False
            serveur.close()
        




def fermer_interface():

    global serveur, serveur_actif 
    # serveur.close() libère le port TCP pour acceuillir le client suivant
    if serveur_actif == True:
        serveur.close()
        serveur_actif = False
    #fenetre.quit() arrête uniquement la boucle d'événements (mainloop) sans fermer la fenêtre
    #fenetre.destroy() détruit physiquement la fenêtre, tous ses widgets, et libère la mémoire
    fenetre.destroy()


 


# CREATION ET OUVERTURE DE LA FENETRE
fenetre = Tk()
fenetre.title("Interface Serveur")
fenetre.geometry("900x900")
fenetre.config(bg="white")


HOST = "192.168.173.4"
PORT = 5000


# IP
# Texte IP
IpTexte = Label(fenetre, text=f"Adresse IP:", anchor="w", justify=LEFT)
IpTexte.grid(row=0, column=0, pady=5, sticky="ew")
# Saisir IP
IpSaisie = StringVar()
IpSaisie.set(f"{HOST}")
ip = Entry(fenetre, textvariable=IpSaisie)
ip.grid(row=0, column=1, pady=5)

# PORT
# Texte PORT
PortTexte = Label(fenetre, text=f"Port de client TCP:", anchor="w", justify=LEFT)
PortTexte.grid(row=1, column=0, pady=5, sticky="ew")
# Saisir PORT
PortSaisie = IntVar()
PortSaisie.set(PORT) 
port = Entry(fenetre, textvariable=PortSaisie)
port.grid(row=1, column=1, pady=5)





# pas de parenthese a command=demarrer_ecoute sinon la fonction s'éxecute dès la lecture du programme
ecouter = Button(fenetre, text="Ecouter", command=demarrer_ecoute)
ecouter.grid(row=3, column=0, pady=5)

eteindre = Button(fenetre, text="Eteindre", command=eteindre_serveur)
eteindre.grid(row=3, column=5, pady=5)



fermer = Button(fenetre, text="Fermer l'interface", command=fermer_interface)
fermer.grid(row=4, column=4, pady=5)

en_ecoute = Label(fenetre, text=f"Serveur actif")
en_ecoute.grid(row=3, column=2, pady=5)




fenetre.mainloop()




# Je suis etudiant en BUT RT, je souhaite réaliser un code en programmation évenementielle Python avec des notions du programme. Le but de se code est de concevoir l'interface graphique d'un serveur, ce serveur communique des message TCP au format JSON avec ses clients, le serveur peut gérer plusieurs clients, gerer les déconnexion et les erreurs de communications de maniere simple, voici mon code, il comporte quelques incohérences. Indique les moi et explique moi les etapes du code, leur fonctionnement, les concept a saisir afin de corriger mon code . import socket
# gerer la déconnexion

# FORMAT JSON: 


# # ENVOYER UN MESSAGE AVEC LE SERVEUR :
# text_envoi_message = StringVar()
# text_envoi_message.set("Veuillez saisir le texte à envoyer au client")
# envoi_message = Entry(fenetre, textvariable=text_envoi_message)
# envoi_message.grid(row=3, column=1, pady=5)

# envoyer = Button(fenetre, text="Envoyer", command=encode_message)


# def encode_message():
#     connexion.sendall(text_envoi_message.get().encode())



# BOUTON FERMER LE SERVEUR

    