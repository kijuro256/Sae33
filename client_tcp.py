import socket
import json
from tkinter import ttk, messagebox
from tkinter import *
import hashlib

client = None



#Connexion au serveur, création du socket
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
        bouton_deconnexion.config(state=NORMAL)
        entree.config(state=NORMAL)
        appareil.config(state=NORMAL)
        valeur.config(state=NORMAL)
        bouton_envoi.config(state=NORMAL)
        authentification()      #Ouvre la fenêtre d'authentification



            ####################################################################
            ####################################################################
            ##################        FENETRE LOGIN        #####################
            ####################################################################
            ####################################################################



def authentification():

    #Fonction qui gère l'envoie et la reception de l'authentification
    def authentification_request():
        hashage = hashlib.sha256(texte.get().encode())
        mot_passe = hashage.hexdigest()

        data = {"action" : "authentification", "user" : user.get(), "password" : mot_passe}
        data_json = json.dumps(data, ensure_ascii=False)
        client.sendall(data_json.encode())
        donnees = reponse()
        if donnees["reponse_serveur"] == "OK":
            top.destroy()
        else :
            messagebox.showerror(title="Erreur", message= f"Mauvais User / Password")

    def annuler_authentification():
        top.destroy()
        deconnexion()


    #Création de la fenêtre de connexion
    top = Toplevel()
    top.geometry("400x200+500+400")
    top.title("Authentification au serveur")
    top.transient(fenetre)  #se place par dessus la fenetre principale
    top.grab_set() #bloque les clics sur la fenetre principale
    top.protocol("WM_DELETE_WINDOW", annuler_authentification)      #Dans le cas où on ferme la fenêtre


    texte_user = ttk.Label(top, text="User : ")
    texte_user.grid(column=0, row=0, sticky="nsew")
    user = ttk.Entry(top)
    user.grid(column=1, row=0, padx=5, pady=5, sticky="nsew")

    texte_password = ttk.Label(top, text="Password : ")
    texte_password.grid(column=0, row=1, sticky="nsew")
    texte = ttk.Entry(top)
    texte.grid(column=1, row=1, padx=5, pady=5, sticky="nsew")

    bouton_login = ttk.Button(top, text="Connexion", command=authentification_request,  width=20)
    bouton_login.grid(row=1, column=2, padx=30, pady=5)



#envoi d'un message et reception du message serveur
def envoi():
    if client is not None:
        client.sendall(encodage_json().encode())
        reponse()


#Gestion de l'encodage json des échanges
def encodage_json():
    donnees = {"action" : entree.get(),
               "equipement" : appareil.get(),
               "ip" : dictionnaireEquipements[appareil.get()],
               "nouv_nom" : valeur.get()}
    donnee_json = json.dumps(donnees, ensure_ascii=False)
    return donnee_json
    

#Reception de la réponse venant du serveur
def reponse():
    try :
        if client is not None:
            data = client.recv(4096).decode()
            #decodage json
            donnees = json.loads(data)
            print(donnees["reponse_serveur"])
            reponse_Serveur.config(state="normal")                    # autoriser la modification
            # reponse_Serveur.delete("1.0", END)                      # effacer l'ancienne réponse
            if donnees["reponse_serveur"] == "OK":
                reponse_Serveur.insert(END, "Authentification réussie")
            elif donnees["reponse_serveur"] == "NO":
                reponse_Serveur.insert(END, "Erreur d'authentification, veuillez réessayer")
            else:
                reponse_Serveur.insert(END, donnees["reponse_serveur"])   # écrire la nouvelle

            reponse_Serveur.insert(END, "\n\n")
            reponse_Serveur.config(state="disabled")                  # repasser en lecture seule
            reponse_Serveur.see(END)                                  # Fait descendre l'affichage en bas du texte
            return donnees

    except json.JSONDecodeError as e:
        messagebox.showerror(title="Erreur", message= f"Erreur de communication avec le serveur : {e}")


#Gestion du bouton déconnexion
def deconnexion():
    global client
    if client is not None:
        client.close()
        connexionMessage.config(text="Déconnecté")
        client = None
        bouton_deconnexion.config(state=DISABLED)
        entree.config(state=DISABLED)
        appareil.config(state=DISABLED)
        valeur.config(state=DISABLED)
        bouton_envoi.config(state=DISABLED)


#fermer la connexion
def fermer():
    deconnexion()
    fenetre.destroy()






            ####################################################################
            ####################################################################
            ###############        FENETRE PRINCIPALE        ###################
            ####################################################################
            ####################################################################


fenetre = Tk()
fenetre.title ("Application Client")
fenetre.geometry ("800x800+150+100")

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




            ####################################################################
            ####################################################################
            ###############        BLOC CONNEXION        #######################
            ####################################################################
            ####################################################################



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

#Bouton connexion
bouton_connexion = ttk.Button(bloc_connexion, text="Connexion", command=connexion, width=20)
bouton_connexion.grid(row=1, column=2, padx=30, pady=5)

#Bouton déconnexion
bouton_deconnexion = ttk.Button(bloc_connexion, text="Déconnexion", command=deconnexion, width=20, state=DISABLED)
bouton_deconnexion.grid(row=2, column=2, padx=30, pady=5)

#Message connecté / déconnecté
connexionMessage = ttk.Label(bloc_connexion)
connexionMessage.grid(row=3, column=2)



            ####################################################################
            ####################################################################
            #########        BLOC GESTION DES EQUIPEMENTS      #################
            ####################################################################
            ####################################################################



#Combobox actions à réaliser
listeActions = ["consulter", "hostname", "ping", "show "]
entree = ttk.Combobox(bloc_gestion, values=listeActions, state=DISABLED)
entree.grid(row=0, column=0)

#Combobox equipements
dictionnaireEquipements = {"Router" : "192.168.173.254", "Switch" : "192.168.174.1", "Point d'accès" : "192.168.174.2"}
listeEquipements = list(dictionnaireEquipements.keys())
appareil = ttk.Combobox(bloc_gestion, values=listeEquipements, state=DISABLED)
appareil.grid(row=0, column=1)

#Entrée pour hostname par exemple
valeur = ttk.Entry(bloc_gestion, state=DISABLED)
valeur.grid(row=1, column=1)

#Bouton d'envoi
bouton_envoi = ttk.Button(bloc_gestion, text="Envoyer", command=envoi, state=DISABLED)
bouton_envoi.grid(row=1, column=0)


            ####################################################################
            ####################################################################
            ###############        BLOC RESULTAT        ########################
            ####################################################################
            ####################################################################



# Zone de réponse : un Text et les barres de défilement
bloc_resultat.grid_rowconfigure(0, weight=1)      # le texte prend toute la hauteur
bloc_resultat.grid_columnconfigure(0, weight=1)   # et toute la largeur

reponse_Serveur = Text(bloc_resultat, wrap="word", state="disabled")
reponse_Serveur.grid(row=0, column=0, sticky="nsew")

# La barre de défilement vertical et horizontal
barre_verticale = ttk.Scrollbar(bloc_resultat, orient="vertical", command=reponse_Serveur.yview)
barre_verticale.grid(row=0, column=1, sticky="ns")
barre_horizontale = ttk.Scrollbar(bloc_resultat, orient="horizontal", command=reponse_Serveur.xview)
barre_horizontale.grid(row=1, column=0, sticky="ew")

#liaison des défilement à l'action utilisateur
reponse_Serveur.config(yscrollcommand=barre_verticale.set, xscrollcommand=barre_horizontale.set)

#Bouton quitter
bouton_quitter = ttk.Button(bloc_resultat, text="Quitter", command=fermer)
bouton_quitter.grid()


fenetre.mainloop()