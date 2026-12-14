import socket
import json
from tkinter import ttk, messagebox
from tkinter import *

client = None

def connexion():
    global client

    if client is not None:
        messagebox.showerror(title="Erreur", message="Vous êtes déjà connecté au serveur")
        return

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
        client.sendall(encodage_json().encode())
        reponse()
    

def reponse():
    try :
        if client is not None:
            data = client.recv(4096).decode()
            #decodage json
            donnees = json.loads(data)
            print(donnees["reponse_serveur"])
            reponse_Serveur.config(state="normal")                    # autoriser la modification
            # reponse_Serveur.delete("1.0", END)                        # effacer l'ancienne réponse
            reponse_Serveur.see(END)
            reponse_Serveur.insert(END, donnees["reponse_serveur"])   # écrire la nouvelle
            reponse_Serveur.config(state="disabled")                  # repasser en lecture seule

    except json.JSONDecodeError as e:
        messagebox.showerror(title="Erreur", message= f"Erreur de communication avec le serveur : {e}")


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


def encodage_json():
    donnees = {"action" : entree.get(),
               "equipement" : dictionnaireEquipements[appareil.get()],
               "nouv_nom" : valeur.get()}
    donnee_json = json.dumps(donnees, ensure_ascii=False)
    print(donnee_json)
    print("Type obtenu :", type(donnee_json).__name__)
    return donnee_json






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


#Combobox actions à réaliser
listeActions = ["consulter", "hostname", "ping", "show "]
entree = ttk.Combobox(bloc_gestion, values=listeActions)
entree.grid(row=0, column=0)


#Combobox equipements
dictionnaireEquipements = {"Router" : "192.168.173.254", "Switch" : "192.168.174.1", "Point d'accès" : "192.168.174.2"}
listeEquipements = list(dictionnaireEquipements.keys())
appareil = ttk.Combobox(bloc_gestion, values=listeEquipements)
appareil.grid(row=0, column=1)


valeur = ttk.Entry(bloc_gestion)
valeur.grid(row=1, column=1)

bouton_envoi = ttk.Button(bloc_gestion, text="Envoyer", command=envoi)
bouton_envoi.grid(row=2, column=0)

# Zone de réponse : un Text (de tkinter, pas de ttk) et les barres de défilement
bloc_resultat.grid_rowconfigure(0, weight=1)      # le texte prend toute la hauteur
bloc_resultat.grid_columnconfigure(0, weight=1)   # et toute la largeur

reponse_Serveur = Text(bloc_resultat, wrap="word", state="disabled")
reponse_Serveur.grid(row=0, column=0, sticky="nsew")

# La barre pilote le texte (command) ...
barre_verticale = ttk.Scrollbar(bloc_resultat, orient="vertical", command=reponse_Serveur.yview)
barre_verticale.grid(row=0, column=1, sticky="ns")
barre_horizontale = ttk.Scrollbar(bloc_resultat, orient="horizontal", command=reponse_Serveur.xview)
barre_horizontale.grid(row=1, column=0, sticky="ew")

# ... et le texte informe la barre (yscrollcommand / xscrollcommand)
reponse_Serveur.config(yscrollcommand=barre_verticale.set, xscrollcommand=barre_horizontale.set)


bouton_quitter = ttk.Button(bloc_gestion, text="Quitter", command=fermer)
bouton_quitter.grid()


fenetre.mainloop()