import socket
from tkinter import ttk, messagebox
from tkinter import *

client = None

def connexion():
    global client

    if client is not None:
        messagebox.showerror(title="Erreur", message="Vous êtes déjà connecté au serveur")

    HOST = ip.get()
    try :
        PORT = int(port.get())
    except ValueError:
        messagebox.showerror(title="Erreur", message="Le port doit être un nombre entier.")
        return
    
    # creation du socket TCP
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((HOST, PORT))
    except OSError as e:
        messagebox.showerror(title="Erreur", message= f"Impossible d'établir la connexion : {e}")
        client.close()
        client = None
    else:
        connexionMessage.config(text=f"Connecté à {HOST}")

        



#envoi d'un message et reception du message serveur
def envoi():
    if client is not None:
        client.sendall(entree.get().encode())
        reponse()
    

def reponse():
    if client is not None:
        data = client.recv(1024).decode()
        reponse_Serveur.config(text=data)

def deconnexion():
    global client
    if client is not None:
        client.close()
        connexionMessage.config(text="Déconnecté")
        client = None

#fermer la connexion
def fermer():
    deconnexion()
    fenetre.destroy()






fenetre = Tk()
fenetre.title ("Application Client")
fenetre.geometry ("800x800")

#créer une colonne sur toute la largeur de la page
fenetre.grid_columnconfigure(0, weight=1)

#créer trois lignes divisées également sur la hauteur de la page
for row in range(3):
    fenetre.grid_rowconfigure(row, weight=1 ,uniform="lignes_egales")

bloc_connexion = ttk.LabelFrame(fenetre, padding=10, text="Connexion")
bloc_connexion.grid(row=0, sticky="nsew", padx=10, pady=5)
bloc_gestion = ttk.LabelFrame(fenetre, padding=10, text="Gestion des équipements")
bloc_gestion.grid(row=1, sticky="nsew", padx=10, pady=5)
bloc_resultat = ttk.LabelFrame(fenetre, padding=10, text="Résultats")
bloc_resultat.grid(row=2, sticky="nsew", padx=10, pady=5)






#bloc_connexion adresse ip
ip_var = StringVar()
ip_var.set("192.168.173.1")
texte_ip = ttk.Label(bloc_connexion, text="IP Serveur : ", width=10)
texte_ip.grid(column=0, row=1, sticky="w")
ip = ttk.Entry(bloc_connexion, textvariable=ip_var)
ip.grid(column=1, row=1, padx=5, pady=5)

#bloc_connexion port
port_var = StringVar()
port_var.set(5000)
texte_port = ttk.Label(bloc_connexion, text="Port : ", width=10)
texte_port.grid(column=0, row=2, sticky="w")
port = ttk.Entry(bloc_connexion, textvariable=port_var)
port.grid(column=1, row=2, padx=5, pady=5)


bouton_connexion = ttk.Button(bloc_connexion, text="Connexion", command=connexion, width=20)
bouton_connexion.grid(row=1, column=2, padx=30, pady=5)

bouton_deconnexion = ttk.Button(bloc_connexion, text="Déconnexion", command=deconnexion, width=20)
bouton_deconnexion.grid(row=2, column=2, padx=30, pady=5)

connexionMessage = ttk.Label(bloc_connexion)
connexionMessage.grid(row=3, column=2)

entree = ttk.Entry(bloc_gestion)
entree.grid()

bouton_envoi = ttk.Button(bloc_gestion, text="Envoyer", command=envoi)
bouton_envoi.grid()

reponse_Serveur = ttk.Label(bloc_gestion)
reponse_Serveur.grid()

bouton_quitter = ttk.Button(bloc_gestion, text="Quitter", command=fermer)
bouton_quitter.grid()


fenetre.mainloop()