import socket
from tkinter import ttk, messagebox
from tkinter import *


def connexion():
    # connexion au serveur
    HOST = ip.get()
    
    try :
        PORT = int(port.get())
    except ValueError:
        messagebox.showerror(title="Erreur", message="Le port doit être un nombre entier.")
        return


    try:
        client.connect((HOST, PORT))
    except OSError as e:
        messagebox.showerror(title="Erreur", message= f"Impossible d'établir la connexion : {e}")
    else:
        connexionMessage.config(text=f"Connecté à {HOST}")


#envoi d'un message et reception du message serveur
def envoi():
    client.sendall(entree.get().encode())
    reponse()
    

def reponse():
    data = client.recv(1024).decode()
    reponse_Serveur.config(text=data)


#fermer la connexion
def fermer():
    client.close()
    fenetre.destroy()






fenetre = Tk()
fenetre.title ("Application Client")
fenetre.geometry ("800x800")
cadre = ttk.Frame(fenetre, padding=10)
cadre.grid()

# creation du socket TCP
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#Cadre adresse ip
ip_var = StringVar()
ip_var.set("127.0.0.1")
ip = ttk.Entry(cadre, textvariable=ip_var)
ip.grid(column=0, row=1)

#Cadre port
port_var = StringVar()
port_var.set(5000)
port = ttk.Entry(cadre, textvariable=port_var)
port.grid(column=1, row=1)


bouton_connexion = ttk.Button(cadre, text="Connexion", command=connexion)
bouton_connexion.grid()

connexionMessage = ttk.Label(cadre)
connexionMessage.grid()

entree = ttk.Entry(cadre)
entree.grid()

bouton_envoi = ttk.Button(cadre, text="Envoyer", command=envoi)
bouton_envoi.grid()

reponse_Serveur = ttk.Label(cadre)
reponse_Serveur.grid()

bouton_quitter = ttk.Button(cadre, text="Quitter", command=fermer)
bouton_quitter.grid()


fenetre.mainloop()
