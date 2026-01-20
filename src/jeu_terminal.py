import numpy as np
import numpy.random as rd


class Qbert:
    def __init__(self):
        self.position = [0,0]
        self.vies = 3

    def deplacement(self, direction):       # O: haut, 1: droite, 2: bas, 3: gauche
        i,j = self.position
        match direction:
            case 0:
                self.position = [i-1, j-1]
            case 1:
                self.position = [i-1, j]
            case 2:
                self.position = [i+1, j+1]
            case 3:
                self.position = [i+1, j]

    def meure(self):
        i,j = self.position
        return (i<0 or j<0 or i>6 or j>i)
    
    def game_over(self):
        return self.vies==0
    
    def gagne_vie(self):
        if self.vies <3:
            self.vies += 1




class Ennemi:
    def __init__(self, type, qbert: Qbert):
        self.type = type        # 0 : Boule rouge, 1 : Boule violette, 2 : Serpent
        self.position = [1,rd.randint(0,2)]
        self.dist = self.calculer_distance(qbert)

    def calculer_distance(self, qbert: Qbert):
        self.dist = 2*abs(qbert.position[0]-self.position[0]) + abs(qbert.position[1]-self.position[1])

    def deplacement(self, qbert: Qbert):
        i,j = self.position
        match self.type:
            case 0, 1:
                dir = rd.randint(2,4)
                if dir == 2:
                    self.position = [i+1, j+1]
                else:
                    self.position = [i+1, j]
            case 2:
                pass

class Jeu:
    def __init__(self):
        self.plateau = []
        for i in range(7):
            self.plateau.append([0]*(i+1))
        self.joueur = Qbert()
        self.L_ennemies=[]
        self.cases_parc = []
        self.score = 0

    def affiche_terminal(self):
        i0,j0=self.joueur.position
        for i in range(7):
            ligne=" "*(6-i)
            for j in range(i+1):
                if(i==i0 and j==j0):
                    ligne+='🦖'
                elif(self.plateau[i][j]==0):
                    ligne+='⬜️'
                else:
                    ligne+='🟥'
            print(ligne)
        print('')
    
    def colorie(self, i, j):
        self.plateau[i][j] = 1
        if [i,j] not in self.cases_parc:
            self.cases_parc.append([i,j])
            self.score += 25

    def colorie_j(self):
        if not jeu.joueur.meure():
            jeu.colorie(jeu.joueur.position[0], jeu.joueur.position[1])

    def gagne(self):
        return len(self.cases_parc)==28

    def reset(self):
        self.plateau = []
        for i in range(7):
            self.plateau.append([0]*(i+1))
        self.joueur.position = [0,0]
        self.joueur.gagne_vie()
        self.L_ennemies=[]
        self.cases_parc = []

    def mort(self):
        self.joueur.vies-=1
        self.L_ennemies = []
        if self.joueur.meure():
            self.joueur.position = [0,0]



jeu=Jeu()
while(True):
    jeu.affiche_terminal()
    while(True):
        touche=str(input("Appuyez sur une touche : "))
        match touche:
            case "z":
                jeu.joueur.deplacement(0)
                jeu.colorie_j()
            case "d":
                jeu.joueur.deplacement(1)
                jeu.colorie_j()
            case "s":
                jeu.joueur.deplacement(2)
                jeu.colorie_j()
            case "q":
                jeu.joueur.deplacement(3)
                jeu.colorie_j()
            case _ :
                print("Les touches sont Q, Z, S, D.")
        jeu.affiche_terminal()
        bool = jeu.gagne()
        if bool:
            jeu.score += 1000
            print("Yay ! 🎉")
            break
        elif jeu.joueur.meure():
            jeu.mort()
        elif jeu.joueur.game_over():
            print("LOSER ! big 🄻")
            break

    print("Score :", jeu.score)
    rejouer = str(input("\nRejouer ? Y/N "))
    match rejouer:
        case "Y":
            print("let's a goooo 🤌\n")
            jeu.reset()
            if not bool:
                jeu.score = 0 
        case "N":
            print("Bye bye 👋")
            break
