import socket
from tkinter import *
import threading
import json
import mariadb
import paramiko
from tkinter import ttk, messagebox
from datetime import datetime

################################################################################################################################################
################################################################################################################################################
###############################     FONCTIONS DE GESTION DES CLIENTS            ################################################################
################################################################################################################################################
################################################################################################################################################


# Thread princIPal : Tkinter, la fenetre
def demarrer_ecoute():
    global serveur_actif, serveur, message_serveur

    IPConnexion = Ip.get()
    PortConnexion = Port.get()
    # Le bloc try / except OSError sert à intercepter les erreurs réseau ou système sans faire planter ton application
    # Le except affiche proprement une boîte d'erreur à l'utilisateur.
    try:
        # Address Family - Internet : Indique que ton serveur utilisera le protocole IPv4 ( AF_INET6 si IPv6 )
        # transport TCP (mode connecté, fiable, avec contrôle d'erreur et garantie d'ordre des paquets) UDP = SOCK_DGRAM.
        serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # .bind() récupère un tuple, Python demande à l'OS de privatiser un couple (IP, Port)
        serveur.bind((IPConnexion, int(PortConnexion)))

        message_serveur.config(text=f"Serveur actif en attente de clients sur le port {PortConnexion}...")

        # Ouverture de la file d'attente qui acceuillera 5 clients, non bloquante
        serveur.listen(5)

        serveur_actif = True

        # creation du thread 1 
        # target = le nom de la fonction que le thread va exécuter
        # args = les paramètres nécessaire à la fonction sous forme de tuple , SI UN SEUL paramètres (serveur,)
        # daemon = True, permet de supprimer les threads d'arrière plan si la fenêtre et fermées, sans cela thread zombie 
        t1 = threading.Thread(target=accept_clients, daemon=True)
        t1.start()

        connexion_bdd()
        ssh_connexion()

        curseur = connection.cursor(dictionary=True)
        curseur.execute("SELECT * FROM equipement")
        user = curseur.fetchall()
        print(user)
        
    # Si l'adresse IP n'appartient pas a une carte réseau, si le port est déjà occupé
    except OSError as e:
        messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion : {e}")

    
def ssh_connexion():
    global ssh_login, ssh_password

    SSH_client = paramiko.client.SSHClient()
    SSH_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    SSH_client.connect("192.168.173.254", username=ssh_login, password=ssh_password)
    _stdin, _stdout, _stderr = SSH_client.exec_command("en")
    _stdin, _stdout, _stderr = SSH_client.exec_command("rtlry")
    _stdin, _stdout, _stderr = SSH_client.exec_command("sh run")

    print(_stdout.read().decode())


    SSH_client.close()


def connexion_bdd():

    global serveurconnect, connection

    try:
        connection = mariadb.connect(
            user="admin",
            password="rtlry",
            host="127.0.0.1",
            port=3307,
            database="sae33"
        )
        serveurconnect.config(text=" Connecté à la BDD")
        return connection
    
    except mariadb.Error as e:
            messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion à la Base de Donnée : {e}")

    



# Thread 1: Attente d'un client
def accept_clients():
    global compteur_clients, message_serveur, InfosClient

    # stop la boucle au cas ou on eteint le serveur
    while serveur_actif == True:
        try:
            # serveur.accept() sasie le premier client de " .listen()", fonction bloquante
            # serveur.accept() creer un socket "client" avec l'adresse IP et le Port dans "address" pour chaque client qui se connecte 
            # "address" est un tuple a deux éléments : address = ('192.168.173.2', 5000)
            client, address = serveur.accept()

            compteur_clients += 1
            liste_clients[compteur_clients] = {"id": compteur_clients, "socket": client, "ip": address}

            message_serveur.config(text=f"Client : {address[0]} connecté sur le port : {address[1]}")
            # AucunClient.config(text=f" Clients connectés:")
            time = datetime.now()
            InfosClient=(address[0], time.strftime("%d/%m/%Y %H:%M:%S"), "Actif")
            ajouter_client()
            
            

            # creation du thread 1 
            # target = le nom de la fonction que le thread va exécuter
            # args = les paramètres nécessaire à la fonction , SI UN SEUL paramètres (serveur,)
            # daemon = True, permet de supprimer les threads d'arrière plan si la fenêtre et fermées, sans cela thread zombie 
            t2 = threading.Thread(target=gerer_client, args=(client, address), daemon=True)
            t2.start()

        # permet de gérer les coupures brutales (câble débranché, crash du client) ou le moment où on clique sur « Éteindre »
        except OSError as e:

            if serveur_actif == True:
                message_serveur.config(text=f"Client : {address[0]} déconnecté")
                # client_inactif()
                
                messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion : {e}" )

            break






# Thread 2: Gère un client
def gerer_client(client, address):
    global InfosClient
    
    while serveur_actif == True:
        try:
            donnees = client.recv(1024).decode()

            if not donnees:
                message_serveur.config(text=f"Client : {address[0]} s'est déconnecté")
                client_inactif()

                time = datetime.now()
                InfosClient=(address[0], time.strftime("%d/%m/%Y %H:%M:%S"), "Inactif")
                ajouter_client()

                break

            else:
                print(f"Message du client {address[0]}:", donnees)

        except OSError as e:

            if serveur_actif == True:
                message_serveur.config(text=f"Client : {address[0]} s'est déconnecté brutalement")
                client_inactif()
                messagebox.showerror(title="Erreur", message=f"Impossible d'établir la connexion : {e}" )
            break
        
    client.close()


def client_inactif():
    pass


################################################################################################################################################
################################################################################################################################################
###############################     FONCTIONS DE GESTION DU SERVEUR             ################################################################
################################################################################################################################################
################################################################################################################################################

def eteindre_serveur():
    global serveur, serveur_actif
    if serveur_actif == True:
            # serveur.close() libère le Port TCP pour acceuillir le client suivant
            message_serveur.config(text="Serveur éteint")
            serveur_actif = False
            serveur.close()
    # ON POURRA GRISER LE BOUTON        
    else:
        message_serveur.config(text="Le serveur est déjà éteint")


def ajouter_client():
    global InfosClient

    # AucunClient.grid_forget()
    
    tableau.insert("", END, values=(InfosClient[0], InfosClient[1], InfosClient[2]))
    tableau.grid(row=4, column=4, pady=5)
    


################################################################################################################################################
################################################################################################################################################
###############################     FONCTIONS DE GESTION DE L INTERFACE         ################################################################
################################################################################################################################################
################################################################################################################################################


def fermer_interface():

    global serveur, serveur_actif 
    # serveur.close() libère le Port TCP pour acceuillir le client suivant
    if serveur_actif == True:
        serveur.close()
        serveur_actif = False
    #fenetre.quit() arrête uniquement la boucle d'événements (mainloop) sans fermer la fenêtre
    #fenetre.destroy() détruit physiquement la fenêtre, tous ses widgets, et libère la mémoire
    fenetre.destroy()






def equipement():
    pass

def change_hostname():
    pass

def change_interface():
    pass

def creer_vlan():
    pass

def faire_ping():
    pass

















################################################################################################################################################
################################################################################################################################################
###############################                     FENETRE                     ################################################################
################################################################################################################################################
################################################################################################################################################




################################################################################################################################################
###############################           CREATION DES VARIABLES GLOBALES       ################################################################
################################################################################################################################################



# global est un mot-clé permet à une fonction de modifier la variable princIPale au lieu de créer une nouvelle variable locale temporaire
# pas nécessaire pour le dictionaire "liste_clients = {}" car c'est un objet mutable, on modifie uniquement son contenu interne
# espace global = le fichier, espace global = la fonction

# creation du socket serveur, receptionne IP et Port pour démarrer l'ecoute
serveur = None
liste_clients = {}
compteur_clients = 0
serveur_actif = False
HOST = "192.168.173.2"
PORT = 5000
connection = None
ssh_login = "rt"
ssh_password = "rtlry"





# CREATION ET OUVERTURE DE LA FENETRE
fenetre = Tk()
fenetre.title("Interface Serveur")
fenetre.geometry("900x900")
fenetre.config(bg="white")
fenetre.minsize(500, 500)



################################################################################################################################################
###############################           CREATION DES VARIABLES IP et Port      ###############################################################
################################################################################################################################################



# IP
# Texte IP
IPTexte = Label(fenetre, text=f"Adresse IP:", anchor="w", justify=LEFT)
IPTexte.grid(row=0, column=0, pady=5, sticky="ew")
# Saisir IP
IPSaisie = StringVar()
IPSaisie.set(f"{HOST}")
Ip = Entry(fenetre, textvariable=IPSaisie)
Ip.grid(row=0, column=1, pady=5)




# Port
# Texte Port
PortTexte = Label(fenetre, text=f"Port de client TCP:", anchor="w", justify=LEFT)
PortTexte.grid(row=1, column=0, pady=5, sticky="ew")
# Saisir Port
PortSaisie = IntVar()
PortSaisie.set(PORT) 
Port = Entry(fenetre, textvariable=PortSaisie)
Port.grid(row=1, column=1, pady=5)


################################################################################################################################################
###############################           BOUTONS DE BASE                        ###############################################################
################################################################################################################################################


# pas de parenthese a command=demarrer_ecoute sinon la fonction s'éxecute dès la lecture du programme
ecouter = Button(fenetre, text="Ecouter", command=demarrer_ecoute)
ecouter.grid(row=3, column=0, pady=5)

eteindre = Button(fenetre, text="Eteindre", command=eteindre_serveur)
eteindre.grid(row=3, column=5, pady=5)

fermer = Button(fenetre, text="Fermer l'interface", command=fermer_interface)
fermer.grid(row=4, column=4, pady=5)


################################################################################################################################################
###############################           AFFICHAGE                              ###############################################################
################################################################################################################################################


message_serveur = Label(fenetre, text=f"")
message_serveur.grid(row=3, column=2, pady=5)

colonnes = ("ip", "conn", "etat")
tableau = ttk.Treeview(fenetre, columns=colonnes, show="headings")

tableau.heading("ip", text="Adresse IP")
tableau.heading("conn", text="Connecté depuis")
tableau.heading("etat", text="Etat")

tableau.column("ip", width=150, anchor="center")
tableau.column("conn", width=150, anchor="center")
tableau.column("etat", width=80, anchor="center")

# AucunClient=Label(fenetre, text="Aucun client connecté", anchor="w", justify=RIGHT)
# AucunClient.grid(row=1, column=10, pady=5, sticky="ew")


serveurconnect = Label(fenetre, text=" Non connecté à la BDD", anchor="w", justify=RIGHT)
serveurconnect.grid(row=10, column=11, pady=5, sticky="ew")



fenetre.mainloop()




# Je suis etudiant en BUT RT, je souhaite réaliser un code en programmation évenementielle Python avec des notions du programme. Le but de se code est de concevoir l'interface graphique d'un serveur, ce serveur communique des message TCP au format JSON avec ses clients, le serveur peut gérer plusieurs clients, gerer les déconnexion et les erreurs de communications de maniere simple, voici mon code, il comPorte quelques incohérences. Indique les moi et explique moi les etapes du code, leur fonctionnement, les concept a saisir afin de corriger mon code . imPort socket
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


# QUESTIONS:
# CLASS sERVEURrESEAU ET CLASS INTERFACE POO
#Tkinter n'est pas thread-safe : modifier un widget depuis un thread autre que le thread principal peut faire planter aléatoirement l'interface. Utilise fenetre.after(0, lambda: message_serveur.config(...)) pour déléguer l'affichage au thread principal. OUUUUUUUUU LOCK ?
#Bug de variable dans except de accept_clients : Si une erreur survient pendant serveur.accept() (par exemple quand tu éteins le serveur), la variable address n'existe pas encore. L'appel à address[0] dans le bloc except va provoquer une UnboundLocalError.
# Fermeture incomplète des clients à l'arrêt : Dans eteindre_serveur(), tu fermes le socket serveur, mais tu ne fermes pas les sockets des clients déjà connectés stockés dans liste_clients, ni ne vides ce dictionnaire.
#  #