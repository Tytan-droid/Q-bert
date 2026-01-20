import numpy as np
import numpy.random as rd
import pygame as pg
import sys
import math as m
import time
from astar import parc_to_dir


LVL3=3
LVL2=2
nb_ligne=7
temp_animation_mort_serpent=7
DISTANCE_MORT = 20
VIES_DEPART = 3
NB_FRAME_ANIMATION=5
NB_IMAGE=5
NB_CHGT_TOUCHE=0
SOUND =True
PLAT_ANIM=50
IA_Active=True
IA_type=0
L_IA_type=["Algo Simpliste","Astar"]

liste_positions=[]
for i in range(nb_ligne):
    for j in range(i+1):
        liste_positions.append([i,j])

### Fonctions utilitaires ###

def matrice_sur_ecran(i0,j0):
    for i in range(nb_ligne):
        ecart_y=hauteur_ecran/8+y_entre_boite*i
        nb_cubes = i + 1
        largeur_ligne = nb_cubes * x_entre_boite
        marge_gauche = (largeur_ecran - largeur_ligne) / 2

        for j in range(nb_cubes):
            ecart_x = marge_gauche + x_entre_boite * j
            if(i==i0 and j==j0):
                return ecart_x+5,ecart_y-50
            
def matrice_sur_menu(i0,j0):
    for i in range(nb_ligne):
        ecart_y=hauteur_ecran/4+y_entre_boite*2*i
        nb_cubes = i + 1
        largeur_ligne = nb_cubes * 2*x_entre_boite
        marge_gauche = (largeur_ecran - largeur_ligne) / 2

        for j in range(nb_cubes):
            ecart_x = marge_gauche + 2*x_entre_boite * j
            if(i==i0 and j==j0):
                return ecart_x+5,ecart_y-100

def saut(debut, fin, t, height=50):
    x1, y1 = debut
    x2, y2 = fin
    x = x1 + (x2 - x1) * t
    y_linear = y1 + (y2 - y1) * t
    parabola = 4 * t * (1 - t)
    y = y_linear - parabola * height
    return x, y

def saut_6_7(debut, fin, t, height=50):
    x1, y1 = debut
    x2, y2 = fin
    y = y1 + (y2 - y1) * t
    x_linear = x1 + (x2 - x1) * t
    parabola = 4 * t * (1 - t)
    x = x_linear - parabola * height
    return x, y

def play_musique(string):
    music=pg.mixer.music.load(string)
    pg.mixer.music.play(-1)

def qbert_distance(i1, j1, i2, j2):
        dx = i2 - i1
        dy = j2 - j1
        ddx = abs(dx)
        ddy = abs(dy)
        if dx == 0 and dy == 0:
            return 0
        sx = 0 if dx==0 else (1 if dx>0 else -1)
        sy = 0 if dy==0 else (1 if dy>0 else -1)
        if sx != 0 and sy != 0 and sx != sy:
            return ddx + 2*ddy
        if sx != 0 and sy == 0:
            return ddx
        if sx == 0 and sy != 0:
            return 2*ddy
        if ddx >= ddy:
            return ddx
        else:
            return 2*ddy - ddx

### Classes ###

class Qbert:
    def __init__(self):
        self.position = [0,0]
        self.position_avant=[0,0]
        self.vies = VIES_DEPART
        self.animation=0 # 0:normal; 1:genoux plier; 2:en l'air déplier; 3: trompe en l'air; 4: trompe en l'air et genoux plier; 0: normal
        self.dernier_mvt=3
        self.x=0
        self.y=0
        self.bouge=False
        self.animation_mort=0
        self.wave=1
        self.lvl=1
        self.on_plateform = False
        self.fin_plateform= False
        self.anime_fin_plateform =0
        self.dernier_temps_fin_plat=0
        self.x_mort=0
        self.y_mort=0

    def deplacement(self, direction):       # O: haut, 1: droite, 2: bas, 3: gauche
        i,j = self.position
        self.animation=0
        self.position_avant=self.position
        match direction:
            case 0:
                self.position = [i-1, j-1]
                self.dernier_mvt=0
            case 1:
                self.position = [i-1, j]
                self.dernier_mvt=1
            case 2:
                self.position = [i+1, j+1]
                self.dernier_mvt=2

            case 3:
                self.position = [i+1, j]
                self.dernier_mvt=3
            
    def meure(self):
        i,j = self.position
        return ((i<0 or j<0 or i>nb_ligne-1 or j>i) and not self.on_plateform)
    
    def game_over(self):
        return self.vies<=0
    
    def gagne_vie(self):
        if self.vies <VIES_DEPART:
            self.vies += 1
        else:
            jeu.score+=500

    def affiche_joueur(self):
        if not jeu.freeze_fin:
            if(not self.bouge and not self.on_plateform and not self.fin_plateform):
                self.x,self.y=matrice_sur_ecran(self.position[0],self.position[1]) # type: ignore
            elif(self.meure() and not self.on_plateform and not self.fin_plateform):
                x1,y1=self.position_avant[0],self.position_avant[1]
                x2,y2=self.position[0],self.position[1]
                e1=matrice_sur_ecran(x1,y1)
                ex,ey=e1 # type: ignore
                if(self.dernier_mvt==3 or self.dernier_mvt==0):
                    ex-=x_entre_boite
                else:
                    ex+=x_entre_boite
                e2=ex,hauteur_ecran
                t=(self.animation+self.animation_mort)/(13+NB_FRAME_ANIMATION)
                self.x,self.y=saut(e1,e2, t,200)

            elif(self.on_plateform):
                self.x,self.y=self.coordonees_plat_du_joueur() # type: ignore
                self.y-=25

            elif(self.fin_plateform):
                t=self.anime_fin_plateform/(NB_FRAME_ANIMATION**2)
                e1=self.x,self.y
                e2=matrice_sur_ecran(0,0)
                self.x,self.y=saut(e1,e2,t,10)

            else:
                x1,y1=self.position_avant[0],self.position_avant[1]
                x2,y2=self.position[0],self.position[1]
                e1=matrice_sur_ecran(x1,y1)
                e2=matrice_sur_ecran(x2,y2)
                t=self.animation/(NB_FRAME_ANIMATION-1)
                self.x,self.y=saut(e1,e2, t)
        else:
            self.x,self.y=self.x_mort,self.y_mort
        screen.blit(Sprite_joueur[self.dernier_mvt][self.animation], (self.x,self.y)) # type: ignore
    
    def affiche_qbert_menu(self):
        if(not self.bouge and not self.on_plateform and not self.fin_plateform):
            self.x,self.y=matrice_sur_menu(self.position[0],self.position[1]) # type: ignore
        elif(self.meure() and not self.on_plateform and not self.fin_plateform):
            x1,y1=self.position_avant[0],self.position_avant[1]
            x2,y2=self.position[0],self.position[1]
            e1=matrice_sur_menu(x1,y1)
            ex,ey=e1 # type: ignore
            if(self.dernier_mvt==3 or self.dernier_mvt==0):
                ex-=x_entre_boite
            else:
                ex+=x_entre_boite
            e2=ex,hauteur_ecran
            t=(self.animation+self.animation_mort)/(13+NB_FRAME_ANIMATION)
            self.x,self.y=saut(e1,e2, t,100)
        else:
            x1,y1=self.position_avant[0],self.position_avant[1]
            x2,y2=self.position[0],self.position[1]
            e1=matrice_sur_menu(x1,y1)
            e2=matrice_sur_menu(x2,y2)
            t=self.animation/(NB_FRAME_ANIMATION-1)
            self.x,self.y=saut(e1,e2, t,90)
        screen.blit(joueur_menu[self.dernier_mvt][self.animation], (self.x,self.y))

    def coordonees_plat_du_joueur(self ):
        for plat in jeu.L_plat:
            if plat.joueur_dessus:
                return plat.x,plat.y
    
    def jump_sound(self):
        n=rd.randint(0,2)
        if SOUND and n==0:
            pg.mixer.Sound.play(jump_player)
        elif SOUND and n==1:
            pg.mixer.Sound.play(jump_player2)
    
    def fall_sound(self):
        if SOUND:
            pg.mixer.Sound.play(fall)
    
    def death_sound(self):
        if SOUND:
            pg.mixer.Sound.play(death_sound)

class Ennemi:
    def __init__(self, type, qbert: Qbert):
        self.type = type        # 0 : Boule rouge, 1 : Boule violette, 2 : Serpent, 3 : Slick, 4 : Sam, 5 : Boule verte : Wrong_way : 6 : Ugg : 7
        self.position = [1,rd.randint(0,2)]
        if(type==7):
            self.position=[nb_ligne-1,nb_ligne-1]
        elif(type==6):
            self.position=[nb_ligne-1,0]
        self.position_avant=self.position
        self.animation=0
        self.dernier_mvt=3-3*self.position[1]
        self.x=0
        self.y=0
        self.bouge=True
        self.dernier_temps_animation=0
        self.spawn=100
        self.direction=0 #0:gauche  1:droite
        self.bouge =True
        self.dernier_temps_saut=0 #pour slick et sam
        self.animation_mort=0
        self.x_mort=0
        self.y_mort=0

    def calculer_distance(self, qbert: Qbert):
        i1=self.position[0]
        j1=self.position[1]
        i2=qbert.position[0]
        j2=qbert.position[1]
        return qbert_distance(i1, j1, i2, j2)

    def meure(self):
        i,j = self.position
        return (i<0 or j<0 or i>nb_ligne-1 or j>i)

    def deplacement(self, qbert: Qbert):
        if(self.spawn==0 and not jeu.freeze):
            self.jump_sound()
            i,j = self.position[0],self.position[1]
            if not(i<0 or j<0 or i>nb_ligne-1 or j>i):
                self.position_avant=self.position

                match self.type:
                    case 0 | 5 | 3 | 4 | 6 | 7:
                        if (temps_actuel - self.dernier_temps_saut > delai_action*5 or self.type not in [3,4]):
                            dir = rd.randint(2,4)
                            if dir == 2:
                                self.position = [i+1, j+1]
                                self.direction=1

                                if(self.type==6):
                                    self.position = [i-1, j]
                                elif(self.type==7):
                                    self.position = [i,j-1]

                            else:
                                self.position = [i+1, j]
                                self.direction=0

                                if(self.type==6):
                                    self.position = [i, j+1]
                                elif(self.type==7):
                                    self.position = [i-1, j-1]


                            self.dernier_temps_saut=temps_actuel
                            self.bouge=True
                        elif(self.type in [3,4] ):
                            if self.bouge:
                                jeu.decolorie(self.position[0],self.position[1])
                            self.bouge=False

                    case 2 :
                        self.position = [i-1, j-1]
                        dist_min = self.calculer_distance(qbert)
                        dir = 0
                        self.position = [i-1, j]
                        dist = self.calculer_distance(qbert)
                        if dist < dist_min:
                            dist_min = dist
                            dir = 1
                        self.position = [i+1, j+1]
                        dist = self.calculer_distance(qbert)
                        if dist < dist_min:
                            dist_min = dist
                            dir = 2
                        self.position = [i+1, j]
                        dist = self.calculer_distance(qbert)
                        if dist < dist_min:
                            dist_min = dist
                            dir = 3
                        self.position_avant = [i,j]
                        match dir:
                            case 0:
                                self.position = [i-1, j-1]
                                self.direction=0
                            case 1:
                                self.position = [i-1, j]
                                self.direction=1
                            case 2:
                                self.position = [i+1, j+1]
                                self.direction=1
                            case 3:
                                self.position = [i+1, j]
                                self.direction=0
                            
                    case 1:
                        if self.position[0]==nb_ligne-1:
                            self.type = 2
                            self.animation=(NB_FRAME_ANIMATION-1)
                        else:
                            dir = rd.randint(2,4)
                            if dir == 2:
                                self.position = [i+1, j+1]
                            else:
                                self.position = [i+1, j]
                

    def afficher_ennemi(self):
        if(self.type==0):
            sprite=boule_rouge
        elif(self.type==1):
            sprite=boule_serpent
        elif(self.type==2):
            if(self.direction==0):
                sprite=serpent_g
            else:
                sprite=serpent_d
        elif(self.type==3):
            sprite=slick[self.direction]
        elif(self.type==4):
            sprite=sam[self.direction]
        elif(self.type==5):
            sprite=freeze_ball
        elif(self.type==7):
            sprite=Ugg[self.direction]
        elif(self.type==6):
            sprite=Ww[self.direction]
        if(self.bouge):
            if(self.spawn==0):
                x1,y1=self.position_avant[0],self.position_avant[1]
                x2,y2=self.position[0],self.position[1]

                if((self.type==6) and x2<y2) or ((self.type==7) and y2<0):
                    e1=matrice_sur_ecran(x1,y1)
                    if(self.type==7):
                        h=-1
                    else:
                        h=1
                    ex,ey=e1 # type: ignore
                    e2=ex+largeur_boite*4*h,ey+hauteur_boite*0.9
                    x1,y1=e1 # type: ignore
                    e1=x1-h*largeur_boite*0.7,y1+hauteur_boite*0.9
                    t=self.animation/(NB_FRAME_ANIMATION-1)
                    self.x,self.y=saut_6_7(e1,e2, t,20*h)
                    screen.blit(sprite[self.animation], (self.x,self.y))
                    if self.animation==(NB_FRAME_ANIMATION-1):
                        jeu.L_ennemies.remove(self)
                    return
                
                elif(self.type==2 and self.meure()):
                    e1=matrice_sur_ecran(x1,y1)
                    ex,ey=e1 # type: ignore
                    if(self.dernier_mvt==3 or self.dernier_mvt==0):
                        ex-=x_entre_boite
                    else:
                        ex+=x_entre_boite
                    e2=ex,hauteur_ecran
                    t=(self.animation+self.animation_mort)/(temp_animation_mort_serpent+3)
                    self.x,self.y=saut(e1,e2, t,200)
                    screen.blit(sprite[self.animation], (self.x,self.y))
                    if self.animation_mort>=temp_animation_mort_serpent:
                        jeu.L_ennemies.remove(self)
                        jeu.serpent=0
                    return

                elif(x2>nb_ligne-1 and not self.type in [2,6,7]):
                    e1=matrice_sur_ecran(x1,y1)
                    ex,ey=e1 # type: ignore
                    e2=ex,ey+200
                    t=self.animation/(NB_FRAME_ANIMATION-1)
                    self.x,self.y=saut(e1,e2, t)
                    screen.blit(sprite[self.animation], (self.x,self.y))
                    if self.animation==(NB_FRAME_ANIMATION-1):
                        if(self.type==5):
                            jeu.freeze_ball=0
                        elif(self.type==3):
                            jeu.slick=0
                        elif(self.type==4):
                            jeu.sam=0
                        elif(self.type==1 or self.type==2):
                            jeu.serpent=0
                        jeu.L_ennemies.remove(self)
                    return
                elif(self.position!=self.position_avant):
                    e1=matrice_sur_ecran(x1,y1)
                    e2=matrice_sur_ecran(x2,y2)
                    t=self.animation/(NB_FRAME_ANIMATION-1)
                    if(self.type==6):
                        self.x,self.y=saut_6_7(e1,e2, t,20)
                    elif(self.type==7):
                        self.x,self.y=saut_6_7(e1,e2, t,-20)
                    else:
                        self.x,self.y=saut(e1,e2, t)
                    if(self.type==6):
                        self.x-=largeur_boite*0.7
                        self.y+=hauteur_boite*0.9
                    elif(self.type==7):
                        self.x+=largeur_boite*0.7
                        self.y+=hauteur_boite*0.9
                    else:
                        self.y+=10
            else:
                self.spawn-=4
                if(self.spawn<=0):
                    self.spawn=0
                    if(self.type in [3,4]):
                        jeu.decolorie(self.position[0],self.position[1])
                x2,y2=self.position[0],self.position[1]
                x,y=matrice_sur_ecran(x2,y2) # type: ignore
                if(self.type==6):
                    self.x,self.y=x-20-self.spawn-30,y+hauteur_boite*0.9
                elif(self.type==7):
                    self.x,self.y=x+20+self.spawn+30,y+hauteur_boite*0.9
                else:
                    self.x,self.y=x,y-self.spawn-30
            if(self.type in [3,4]):
                self.y-=10
        else:
            self.x,self.y=matrice_sur_ecran(self.position[0],self.position[1]) # type: ignore
        if(self.touche_qbert(jeu.joueur) and self.spawn==0 and jeu.freeze_fin):
            self.x, self.y=self.x_mort,self.y_mort
        screen.blit(sprite[self.animation], (self.x,self.y))

    def tue_qbert(self,qbert:Qbert):
        b1=(qbert.position==self.position)
        b2=(qbert.position==self.position_avant and qbert.position_avant==self.position and qbert.bouge )
        b3=((qbert.position==self.position_avant and qbert.animation>2) or (qbert.position_avant==self.position and qbert.animation<2)) and qbert.bouge
        return (self.spawn==0 and (b1 or b2 or b3) and self.touche_qbert(qbert)) and not qbert.on_plateform
    
    def touche_qbert(self, qbert: Qbert):
        i,j=self.x,self.y
        i_q,j_q=qbert.x,qbert.y
        return (i-i_q + (j-j_q)/4)**2 <= DISTANCE_MORT
    
    def jump_sound(self):
        if SOUND and self.type in [0,1,5]:
            pg.mixer.Sound.play(jump_boule)
        elif SOUND and self.type==2:
            pg.mixer.Sound.play(jump_serpent)
        elif SOUND and self.type in [3,4]:
            jeu.joueur.jump_sound()

    def fall_sound(self):
        if SOUND and self.type==2:
            pg.mixer.Sound.play(snake_fall)

    def ugg_tue(self,qbert: Qbert):
        return self.y>=0 and (self.position[1]==qbert.position[1]-1) and (self.position[0]==qbert.position[0]-1) and self.spawn==0 and self.animation ==3 and not qbert.on_plateform
    
    def ww_tue(self,qbert: Qbert):
        return self.y>=self.x and (self.position[1]==qbert.position[1]) and (self.position[0]==qbert.position[0]-1) and self.spawn==0 and self.animation ==3 and not qbert.on_plateform
    
class Jeu:
    def __init__(self):
        self.plateau = []
        for i in range(nb_ligne):
            self.plateau.append([0]*(i+1))
        self.joueur = Qbert()
        self.L_ennemies=[]
        self.cases_parc = []
        self.score = 0
        self.L_plat = self.construit_L_plat()
        self.freeze_ball=0
        self.slick=0
        self.sam=0
        self.freeze = False
        self.debut_freeze=0
        self.debut_freeze_fin=0
        self.serpent=0
        self.freeze_fin=False
        self.L_cases_safes=liste_positions

    def construit_L_plat(self):
        if (self.joueur.lvl<LVL3):
            return [Plateforme(nb_ligne-4, -1), Plateforme(nb_ligne-4, nb_ligne-3)]
        else:
            return [Plateforme(nb_ligne-2, -1), Plateforme(nb_ligne-2, nb_ligne-1),Plateforme(nb_ligne-5, -1), Plateforme(nb_ligne-5, nb_ligne-4)]

    def affiche_jeu(self):
        for i in range(nb_ligne):
            ecart_y=hauteur_ecran/8+y_entre_boite*i
            nb_cubes = i + 1
            largeur_ligne = nb_cubes * x_entre_boite
            marge_gauche = (largeur_ecran - largeur_ligne) / 2

            for j in range(nb_cubes):
                ecart_x = marge_gauche + x_entre_boite * j
                if(self.plateau[i][j]==0):
                    screen.blit(boite, (ecart_x, ecart_y))
                elif(self.plateau[i][j]==1):
                    screen.blit(boite_rouge, (ecart_x, ecart_y))
                elif(self.plateau[i][j]==2):
                    screen.blit(boite_violette, (ecart_x, ecart_y))
                else:
                    screen.blit(boite_jaune, (ecart_x, ecart_y))
    
    def tout_jaune(self):
        for i in range (len(self.plateau)):
            for j in range (i+1):
                self.plateau[i][j]=-1

    def tout_rouge(self):
        for i in range (len(self.plateau)):
            for j in range (i+1):
                self.plateau[i][j]=1

    def tout_violet(self):
        for i in range (len(self.plateau)):
            for j in range (i+1):
                self.plateau[i][j]=2

    def tout_blanc(self):
        for i in range (len(self.plateau)):
            for j in range (i+1):
                self.plateau[i][j]=0

    def colorie(self, i, j):
        if [i,j] not in self.cases_parc:
            self.plateau[i][j] += 1
            if((self.joueur.lvl<LVL3 and self.plateau [i][j]==1)or(self.joueur.lvl>=LVL3 and self.plateau[i][j] == 2)):
                self.cases_parc.append([i,j])
            self.score += 25

    def decolorie(self,i,j):
        self.plateau[i][j]-=1
        if(self.plateau[i][j]<=0):
            self.plateau[i][j]=0
        if[i,j] in self.cases_parc:
            if((self.joueur.lvl<LVL3 and self.plateau [i][j] !=1)or(self.joueur.lvl>=LVL3 and self.plateau[i][j] != 2)):
                self.cases_parc.remove([i,j])

    def colorie_j(self):
        if not jeu.joueur.meure():
            jeu.colorie(jeu.joueur.position[0], jeu.joueur.position[1])

    def gagne(self):
        l=0
        for i in range(nb_ligne):
            l=l+i+1
        return len(self.cases_parc)==l

    def reset(self):
        self.plateau = []
        for i in range(nb_ligne):
            self.plateau.append([0]*(i+1))
        self.joueur.position = [0,0]
        self.joueur.position_avant=[0,0]
        self.L_ennemies=[]
        self.cases_parc = []
        self.joueur.wave+=1
        jeu.joueur.on_plateform =False
        jeu.joueur.fin_plateform =False
        if(self.joueur.wave==3):
            self.joueur.gagne_vie()
            self.joueur.wave=1
            self.joueur.lvl+=1
        self.L_plat = self.construit_L_plat()
        self.freeze_ball=0
        self.serpent=0
        self.slick=0
        self.sam=0
        self.freeze=False
        self.L_cases_safes=liste_positions
        play_musique("sounds/music.mp3")


    def mort(self):
        self.joueur.x_mort,self.joueur.y_mort=self.joueur.x,self.joueur.y # type: ignore
        if not self.freeze_fin:
            self.joueur.death_sound()
        self.freeze_fin=True
        self.debut_freeze_fin=temps_actuel

    def fin(self):
        if not self.joueur.meure():
            self.affiche_tout()
            screen.blit(bulle, (self.joueur.x, self.joueur.y-30))
            pg.display.flip()
            time.sleep(1)
        jeu.joueur.animation=(NB_FRAME_ANIMATION-1)
        self.joueur.vies-=1
        self.L_ennemies = []
        self.freeze_ball=0
        self.serpent=0
        self.slick=0
        self.sam=0
        self.freeze=False
        self.joueur.animation_mort=0
        if self.joueur.meure():
            self.joueur.position = [0,0]
            self.joueur.position_avant=[0,0]
        else:
            if self.joueur.bouge:
                self.joueur.position = self.joueur.position_avant

    def affiche_vie_restantes(self):
        ecart=80
        for i in range(VIES_DEPART-1):
            if(i<self.joueur.vies-1):
                screen.blit(joueur[1], (35+ecart*i,155))
            else:
                screen.blit(cercueil, (35+ecart*i,160))


    def affiche_tout(self):
        screen.fill((0, 0, 0))
        for plat in self.L_plat:
            plat.afficher_plat()
        self.affiche_jeu()
        self.joueur.affiche_joueur()
        self.affiche_all_ennemi()
        self.affiche_vie_restantes()
        screen.blit(score_render, (10, 80))
        screen.blit(manche_render, (largeur_ecran-220, 120))
        screen.blit(niveau_render, (largeur_ecran-250, 80))
        screen.blit(str_player_renderer, (10, 20))
        pg.display.flip()

    def check_plat(self):
        for plat in self.L_plat:
            if self.joueur.position[0] == plat.position[0] and self.joueur.position[1] == plat.position[1]:
                plat.utiliser(self)
                return True

    def affiche_all_ennemi(self):
        for ennemi in self.L_ennemies:
            if ((temps_actuel - ennemi.dernier_temps_animation > 2*delai_action/NB_FRAME_ANIMATION-20)and not self.freeze):
                ennemi.animation+=1
                ennemi.dernier_temps_animation=temps_actuel

                if(ennemi.animation==NB_FRAME_ANIMATION):
                    ennemi.animation=0
                    ennemi.deplacement(self.joueur)

            if(ennemi.tue_qbert(self.joueur)) or (ennemi.type==7 and ennemi.ugg_tue(self.joueur))or (ennemi.type==6 and ennemi.ww_tue(self.joueur)):
                if(ennemi.type in [0,1,2,6,7]):
                    ennemi.x_mort,ennemi.y_mort=ennemi.x,ennemi.y
                    self.mort()
                elif(ennemi.type in [3,4]):
                    self.L_ennemies.remove(ennemi)
                    if(ennemi.type ==3):
                        self.slick=0
                    else:
                        self.sam=0
                elif(ennemi.type ==5):
                    self.L_ennemies.remove(ennemi)
                    self.freeze_ball=0
                    self.freeze=True
                    self.debut_freeze=temps_actuel

            if(not(ennemi.type==2 and ennemi.meure())or ennemi.animation<2 or ennemi.position[0]>=nb_ligne-1):
                ennemi.afficher_ennemi()

    def victory_sound(self):
        if SOUND:
            pg.mixer.Sound.play(victory)
            pg.mixer.music.stop()

    def liste_cases_non_explorées(self):
        l=[]
        for i in range(nb_ligne):
            for j in range(i+1):
                if [i,j] not in self.cases_parc and [i,j]!=self.joueur.position:
                    i1=jeu.joueur.position[0]
                    j1=jeu.joueur.position[1]
                    i2=i
                    j2=j
                    dist = qbert_distance(i1,j1,i2,j2)
                    l.append([[i,j],dist])
        return l
    
    def plus_petite_distance(self):
        l=self.liste_cases_non_explorées()
        min_d = m.inf
        case_proche=self.joueur.position
        for elt in l:
            if(min_d>elt[1]):    
                min_d = elt[1]
                case_proche=elt[0]
        return case_proche,min_d

    def aller_plus_proche(self,case_proche):
        self.restet_liste_des_cases_safes()
        i,j = self.joueur.position[0],self.joueur.position[1]
        i2,j2=case_proche[0],case_proche[1]
        dir=-1
        dist_min=m.inf

        dist = qbert_distance(i-1,j-1,i2,j2)

        self.joueur.position[0]=i-1
        self.joueur.position[1]=j-1
        if dist < dist_min and self.case_safe2():
            dist_min = dist
            dir = 0

        dist= qbert_distance(i-1,j,i2,j2)
        self.joueur.position[0]=i-1
        self.joueur.position[1]=j
        if dist < dist_min and self.case_safe2():
            dist_min = dist
            dir = 1

        dist = qbert_distance(i+1,j+1,i2,j2)
        self.joueur.position[0]=i+1
        self.joueur.position[1]=j+1
        if dist < dist_min and self.case_safe2():
            dist_min = dist
            dir = 2

        dist= qbert_distance(i+1,j,i2,j2)
        self.joueur.position[0]=i+1
        self.joueur.position[1]=j
        if dist < dist_min and self.case_safe2():
            dist_min = dist
            dir = 3
        self.joueur.position[0]=i
        self.joueur.position[1]=j


        return dir

    def case_safe(self):
        if(self.joueur.meure() and not self.joueur.on_plateform):
            return False
        for ennemi in self.L_ennemies:
            t=ennemi.type
            match t:
                case 0 | 1 | 2:
                    b1=(self.joueur.position==ennemi.position)
                    b3=(self.joueur.position==ennemi.position_avant or self.joueur.position_avant==ennemi.position ) and self.joueur.bouge
                    return not((b1 or b3 ) and not self.joueur.on_plateform)
                case 6:
                    return not (ennemi.y>=ennemi.x and (ennemi.position[1]==jeu.joueur.position[1]) and (ennemi.position[0]==jeu.joueur.position[0]-1) and not jeu.joueur.on_plateform)
                case 7:
                    return not (ennemi.y>=0 and (ennemi.position[1]==jeu.joueur.position[1]-1) and (ennemi.position[0]==jeu.joueur.position[0]-1) and not jeu.joueur.on_plateform)
        return True
    
    def case_safe2(self):
        return self.joueur.position in self.L_cases_safes
    
    def restet_liste_des_cases_safes(self):
        l=liste_positions.copy()
        for ennemi in self.L_ennemies:
            ia,ja=ennemi.position_avant[0],ennemi.position_avant[1]
            i,j=ennemi.position[0],ennemi.position[1]
            t=ennemi.type
            match t:
                case 0 | 1 :
                    if([i,j]in l):l.remove([i,j])
                    if([i+1,j]in l):l.remove([i+1,j])
                    if([i+1,j+1]in l):l.remove([i+1,j+1])
                    if([ia,ja]in l):l.remove([ia,ja])
                case 2:
                    if([i,j]in l):l.remove([i,j])
                    if([ia,ja]in l):l.remove([ia,ja])
                    if([i+1,j]in l):l.remove([i+1,j])
                    if([i+1,j+1]in l):l.remove([i+1,j+1])
                    if([i-1,j]in l):l.remove([i-1,j])
                    if([i-1,j+1]in l):l.remove([i-1,j+1])
                case 6:
                    if([i+1,j]in l):l.remove([i+1,j])
                    if([ia+1,ja]in l):l.remove([ia+1,ja])
                    if([i-1,j]in l):l.remove([i-1,j])
                    if([i,j-1]in l):l.remove([i,j-1])

                case 7:
                    if([i+1,j+1]in l):l.remove([i+1,j+1])
                    if([ia+1,ja+1]in l):l.remove([ia+1,ja+1])
                    if([i,j+1]in l):l.remove([i,j+1])
                    if([i+1,j+1]in l):l.remove([i+1,j+1])

        for plat in self.L_plat:
            l.append(plat.position)
        self.L_cases_safes=l

class Plateforme:
    def __init__(self, i, j):
        self.position = [i,j]
        self.animation = 0
        self.flotte =1
        self.dernier_flotte = 0
        self.movement = 1 # 1 : monte -1 : descent
        self.joueur_dessus =False
        self.x=0
        self.y=0
        self.dernier_temps_animation=0


    def utiliser(self, jeu: Jeu):
        jeu.joueur.on_plateform =True
        self.joueur_dessus=True

    def plat_sur_matrice(self):
        i,j=self.position[0],self.position[1]
        ecart_y=hauteur_ecran/8+y_entre_boite*i
        nb_cubes = i + 1
        largeur_ligne = nb_cubes * x_entre_boite
        marge_gauche = (largeur_ecran - largeur_ligne) / 2
        ecart_x = marge_gauche + x_entre_boite * j
        return ecart_x,ecart_y
        
    def afficher_plat(self):
        if(self.position[1]<0):
            plat=plateforme_gauche
        else:
            plat=plateforme_droite
        if not self.joueur_dessus:
            if(self.flotte==5):
                self.movement=-1
            if(self.flotte==0):
                self.movement=1
            if (temps_actuel - self.dernier_flotte > 2*delai_action/5-20):
                self.flotte+=self.movement
                self.dernier_flotte = temps_actuel
            self.x,self.y=self.plat_sur_matrice()
            self.y+=self.flotte*5-5
        elif(self.animation<PLAT_ANIM):
            e1=self.plat_sur_matrice()
            e2=matrice_sur_ecran(0,0)
            x,y=e2 # type: ignore
            e2=x+(plat==plateforme_gauche)*18-(plat==plateforme_droite)*18,y-5
            t=self.animation/PLAT_ANIM
            self.x,self.y=saut(e1,e2, t,80)

        screen.blit(plat, (self.x,self.y))
    
    def plateforme_sound(self):
        if SOUND:
            pg.mixer.Sound.play(plateforme) 

#### Initialisation du jeu et des textures ###

if True:
    jeu=Jeu()
    en_jeu=False
    Menu=True

    pg.init()

    clock = pg.time.Clock()
    dernier_temps_action = 0
    derniere_tentative_spawn=3000
    dernier_temps_animation=0
    delai_action = 300 #ms

    hauteur_ecran=600
    largeur_ecran=800
    screen = pg.display.set_mode((largeur_ecran, hauteur_ecran))
    pg.display.set_caption("Q_bert")


    hauteur_boite=hauteur_ecran/8
    largeur_boite=hauteur_boite
    x_entre_boite=hauteur_boite/1.05
    y_entre_boite=hauteur_boite/1.3
    boite = pg.image.load("images/boite.png")
    boite = pg.transform.scale(boite, (largeur_boite, hauteur_boite))
    boite_menu = pg.transform.scale(boite, (largeur_boite*2, hauteur_boite*2))

    cercueil = pg.image.load("images/cercueil.png")
    cercueil = pg.transform.scale(cercueil, (hauteur_boite*0.9, hauteur_boite*0.9))
    boite_rouge = pg.image.load("images/boite_rouge.png")
    boite_rouge = pg.transform.scale(boite_rouge, (largeur_boite, hauteur_boite))
    boite_jaune = pg.image.load("images/boite_jaune.png")
    boite_jaune = pg.transform.scale(boite_jaune, (largeur_boite, hauteur_boite))
    boite_violette = pg.image.load("images/boite_violette.png")
    boite_violette = pg.transform.scale(boite_violette, (largeur_boite, hauteur_boite))

    boite_menu_jaune = pg.transform.scale(boite_jaune, (largeur_boite*2, hauteur_boite*2))


    bulle = pg.image.load("images/bulle_mort.png")
    bulle = pg.transform.scale(bulle, (largeur_boite, hauteur_boite/1.5))

    joueur_droite=[]
    joueur=[]
    joueur_menu=[[],[],[],[]]
    Sprite_joueur=[0,1,2,3]
    Sprite_joueur[0]=joueur # type: ignore
    Sprite_joueur[1]=joueur_droite # type: ignore
    Sprite_joueur[2]=joueur_droite # type: ignore
    Sprite_joueur[3]=joueur # type: ignore

    boule_rouge=[]

    freeze_ball=[]
                                ####faire boule serpent
    slick_d=[]
    slick_g=[]
    slick=[slick_g,slick_d]

    sam_g=[]
    sam_d=[]
    sam=[sam_g,sam_d]

    serpent_d=[]
    serpent_g=[]
    serpent=[serpent_g,serpent_d]

    boule_serpent=[]

    Ugg_g=[]
    Ugg_d=[]
    Ugg=[Ugg_g,Ugg_d]

    Ww_g=[]
    Ww_d=[]
    Ww=[Ww_g,Ww_d]

    for i in range (NB_IMAGE):
        for j in range (NB_FRAME_ANIMATION//NB_IMAGE):
            joueur_droite.append(pg.image.load(f"images/joueur_droite_{i}.png"))
            joueur.append(pg.image.load(f"images/joueur_gauche_{i}.png"))
            boule_rouge.append(pg.image.load(f"images/boule_rouge_{i}.png"))
            freeze_ball.append(pg.image.load(f"images/freeze_ball_{i}.png"))
            slick_d.append(pg.image.load(f"images/slick_droite_{i}.png"))
            slick_g.append(pg.image.load(f"images/slick_gauche_{i}.png"))
            sam_d.append(pg.image.load(f"images/sam_droite_{i}.png"))
            sam_g.append(pg.image.load(f"images/sam_gauche_{i}.png"))
            serpent_d.append(pg.image.load(f"images/serpent_droite_{i}.png"))
            serpent_g.append(pg.image.load(f"images/serpent_gauche_{i}.png"))
            boule_serpent.append(pg.image.load(f"images/boule_serpent_{i}.png"))
            Ugg_d.append(pg.image.load(f"images/ugg_d_{i}.png"))
            Ugg_g.append(pg.image.load(f"images/ugg_g_{i}.png"))
            Ww_d.append(pg.image.load(f"images/ww_d_{i}.png"))
            Ww_g.append(pg.image.load(f"images/ww_g_{i}.png"))

    for j in range (NB_FRAME_ANIMATION):
            joueur_menu[0].append(pg.transform.scale(joueur[j], (2*hauteur_boite*0.9, 2*hauteur_boite*0.9)))
            joueur_menu[3].append(pg.transform.scale(joueur[j], (2*hauteur_boite*0.9, 2*hauteur_boite*0.9)))
            joueur_menu[1].append(pg.transform.scale(joueur_droite[j], (2*hauteur_boite*0.9, 2*hauteur_boite*0.9)))
            joueur_menu[2].append(pg.transform.scale(joueur_droite[j], (2*hauteur_boite*0.9, 2*hauteur_boite*0.9)))
            joueur_droite[j] = pg.transform.scale(joueur_droite[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            joueur[j] = pg.transform.scale(joueur[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            boule_rouge[j] = pg.transform.scale(boule_rouge[j],(hauteur_boite*0.9, hauteur_boite*0.9))
            freeze_ball[j] = pg.transform.scale(freeze_ball[j],(hauteur_boite*0.9, hauteur_boite*0.9))
            slick_d[j] = pg.transform.scale(slick_d[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            slick_g[j] = pg.transform.scale(slick_g[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            sam_d[j] = pg.transform.scale(sam_d[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            sam_g[j] = pg.transform.scale(sam_g[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            serpent_d[j] = pg.transform.scale(serpent_d[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            serpent_g[j] = pg.transform.scale(serpent_g[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            boule_serpent[j] = pg.transform.scale(boule_serpent[j],(hauteur_boite*0.9, hauteur_boite*0.9))
            Ugg_d[j] = pg.transform.scale(Ugg_d[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            Ugg_g[j] = pg.transform.scale(Ugg_g[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            Ww_d[j] = pg.transform.scale(Ww_d[j], (hauteur_boite*0.9, hauteur_boite*0.9))
            Ww_g[j] = pg.transform.scale(Ww_g[j], (hauteur_boite*0.9, hauteur_boite*0.9))


    plateforme_droite = pg.image.load("images/plateforme.png")
    plateforme_droite = pg.transform.scale(plateforme_droite, (largeur_boite, hauteur_boite))
    plateforme_gauche = pg.image.load("images/plateforme_gauche.png")
    plateforme_gauche = pg.transform.scale(plateforme_gauche, (largeur_boite, hauteur_boite))

    score = pg.font.Font("fonts/02398_ArcadeClassic.ttf", 20)
    str_player = pg.font.Font("fonts/02398_ArcadeClassic.ttf", 36)

    jump_player = pg.mixer.Sound("sounds/jump_player.mp3")
    jump_player2 = pg.mixer.Sound("sounds/jump_player2.mp3")
    death_sound = pg.mixer.Sound("sounds/death_sound.mp3")
    fall= pg.mixer.Sound("sounds/fall.mp3")
    jump_boule= pg.mixer.Sound("sounds/jump_boule.mp3")
    jump_serpent= pg.mixer.Sound("sounds/jump_serpent.mp3")
    plateforme= pg.mixer.Sound("sounds/plateforme.mp3")
    snake_fall= pg.mixer.Sound("sounds/snake_fall.mp3")
    victory= pg.mixer.Sound("sounds/victory.mp3")

qbert_menu=Qbert()
plateau_menu=[[1],[0,0]]
play_musique("sounds/main_menu.mp3")

while(Menu):
    ### Boucle principale du jeu ###
    if(en_jeu):
        play_musique("sounds/music.mp3")
        while(en_jeu):
            screen.fill((0, 0, 0))

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()

            temps_actuel = pg.time.get_ticks()


            if(IA_Active):
                if(IA_type==0):
                    L_case=[]
                    case_proche,min_dist=jeu.plus_petite_distance()
                    L_case.append(case_proche)
                    for ennemi in jeu.L_ennemies:
                        if ennemi.type in [3,4,5] and ennemi.position in jeu.L_cases_safes:
                            L_case.append(ennemi.position)
                        if(ennemi.type==2):
                            L_case.append(case_proche)
                            dist_min=m.inf
                            for plat in jeu.L_plat:
                                dist=qbert_distance(jeu.joueur.position[0],jeu.joueur.position[1],plat.position[0],plat.position[1])
                                if(dist<dist_min):
                                    dist_min=dist
                                    L_case[len(L_case)-1]=plat.position
                    dir=jeu.aller_plus_proche(L_case[rd.randint(0,len(L_case))])
                else:
                    dir = parc_to_dir(jeu.joueur.position, jeu)

            touches = pg.key.get_pressed()
            if ((temps_actuel - dernier_temps_action > delai_action) and not jeu.joueur.meure())and not jeu.freeze_fin and not jeu.joueur.bouge:
                                
                if(IA_Active and dir>-1 and not jeu.joueur.on_plateform): # type: ignore
                    jeu.joueur.deplacement((dir+NB_CHGT_TOUCHE)%4) # type: ignore
                    jeu.joueur.bouge=True
                    dernier_temps_action = temps_actuel
                    jeu.joueur.jump_sound()

                elif touches[pg.K_LEFT]:
                    jeu.joueur.deplacement((3+NB_CHGT_TOUCHE)%4)
                    dernier_temps_action = temps_actuel
                    jeu.joueur.bouge=True
                    jeu.joueur.jump_sound()

                elif touches[pg.K_RIGHT]:
                    jeu.joueur.deplacement((1+NB_CHGT_TOUCHE)%4)
                    dernier_temps_action = temps_actuel
                    jeu.joueur.bouge=True
                    jeu.joueur.jump_sound()

                elif touches[pg.K_UP]:
                    jeu.joueur.deplacement((0+NB_CHGT_TOUCHE)%4)
                    dernier_temps_action = temps_actuel
                    jeu.joueur.bouge=True
                    jeu.joueur.jump_sound()

                elif touches[pg.K_DOWN]:
                    jeu.joueur.deplacement((2+NB_CHGT_TOUCHE)%4)
                    dernier_temps_action = temps_actuel
                    jeu.joueur.bouge=True
                    jeu.joueur.jump_sound()
            if touches[pg.K_ESCAPE]:
                en_jeu=False
                Menu=True
                play_musique("sounds/main_menu.mp3")
                dernier_temps_action=temps_actuel

            for plat in jeu.L_plat:
                plat.afficher_plat()

                if ((temps_actuel - plat.dernier_temps_animation > delai_action/NB_FRAME_ANIMATION-20)and plat.joueur_dessus and plat.animation<PLAT_ANIM):
                    if(plat.animation==1):
                        plat.plateforme_sound()
                    plat.animation+=1
                    plat.dernier_temps_animation=temps_actuel
                if(plat.animation>=PLAT_ANIM and (temps_actuel - plat.dernier_temps_animation > delai_action)):
                    plat.joueur_dessus=False
                    jeu.joueur.on_plateform=False
                    jeu.joueur.fin_plateform=True
                    jeu.L_plat.remove(plat)

            for ennemi in jeu.L_ennemies:
                if(ennemi.type==2 and ennemi.meure()and ennemi.position[0]<nb_ligne-1):
                    if ennemi.animation==3:
                        if(ennemi.animation_mort<temp_animation_mort_serpent):
                            if(ennemi.animation_mort<1):
                                ennemi.fall_sound()
                            ennemi.animation=2
                            ennemi.animation_mort+=1
                    ennemi.afficher_ennemi()

            jeu.affiche_jeu()
            jeu.joueur.affiche_joueur()
            if(not jeu.joueur.on_plateform and jeu.joueur.meure() and jeu.joueur.position[0]<nb_ligne-1):
                jeu.affiche_jeu()
            if(jeu.joueur.animation_mort<2):
                jeu.joueur.affiche_joueur()

            jeu.affiche_all_ennemi()

            if ((temps_actuel - dernier_temps_animation > delai_action/NB_FRAME_ANIMATION-20)and jeu.joueur.bouge and not jeu.freeze_fin):
                jeu.joueur.animation+=1
                dernier_temps_animation=temps_actuel

                if(jeu.joueur.meure()and jeu.joueur.animation==3):
                    if(jeu.joueur.animation_mort<10+NB_FRAME_ANIMATION):
                        if(jeu.joueur.animation_mort<1):
                            jeu.joueur.fall_sound()
                        jeu.joueur.animation=2
                        jeu.joueur.animation_mort+=1

                if(jeu.joueur.animation==NB_FRAME_ANIMATION ):
                    jeu.joueur.animation=0
                    if(not jeu.freeze_fin or jeu.joueur.meure()):
                        jeu.joueur.bouge=False
                    if(not jeu.joueur.on_plateform and not jeu.freeze_fin):
                        jeu.colorie_j()

            elif((temps_actuel - dernier_temps_animation > delai_action*2)and not jeu.joueur.bouge ):
                jeu.joueur.animation+=1
                dernier_temps_animation=temps_actuel
                if(jeu.joueur.animation==NB_FRAME_ANIMATION):
                    jeu.joueur.animation=0
            if( jeu.joueur.fin_plateform and temps_actuel - jeu.joueur.dernier_temps_fin_plat > delai_action/NB_FRAME_ANIMATION**2):
                jeu.joueur.anime_fin_plateform+=1
                jeu.joueur.dernier_temps_fin_plat = temps_actuel
                if(jeu.joueur.anime_fin_plateform==NB_FRAME_ANIMATION**2):
                    jeu.joueur.anime_fin_plateform=0
                    jeu.joueur.fin_plateform=False
                    jeu.joueur.position = [0,0]
                    jeu.joueur.position_avant=[0,0]
                    jeu.colorie(0,0)

            if(temps_actuel > derniere_tentative_spawn and not jeu.freeze and not jeu.freeze_fin):
                derniere_tentative_spawn=temps_actuel+rd.randint(1500,2500)
                nb=rd.randint(1,101)
                if(nb>95 and jeu.joueur.lvl>=LVL2):
                    jeu.L_ennemies.append(Ennemi(6,jeu.joueur))
                elif(nb>90 and jeu.joueur.lvl>=LVL2):
                    jeu.L_ennemies.append(Ennemi(7,jeu.joueur))
                elif(nb<5 and jeu.joueur.lvl>=LVL2 and jeu.slick==0):
                    jeu.L_ennemies.append(Ennemi(3,jeu.joueur))
                    jeu.slick=1
                elif(nb<10 and jeu.joueur.lvl>=LVL2 and jeu.sam==0):
                    jeu.L_ennemies.append(Ennemi(4,jeu.joueur))
                    jeu.sam=1
                elif(nb<20 and jeu.freeze_ball==0):
                    jeu.L_ennemies.append(Ennemi(5,jeu.joueur))
                    jeu.freeze_ball=1
                elif(nb<30 and jeu.serpent==0):
                    jeu.L_ennemies.append(Ennemi(1,jeu.joueur))
                    jeu.serpent=1
                elif(nb<100):
                    jeu.L_ennemies.append(Ennemi(0,jeu.joueur))

            bool_g = jeu.gagne()
            if bool_g:
                score_render = score.render("Score : "+str(jeu.score), True, (255, 60, 0))
                jeu.score += 1000 +len(jeu.L_plat)*500
                clock.tick(60)
                jeu.affiche_tout()
                jeu.victory_sound()
                for i in range(10):
                    jeu.tout_jaune()
                    jeu.affiche_tout()
                    time.sleep(0.1)
                    jeu.tout_rouge()
                    jeu.affiche_tout()
                    time.sleep(0.1)
                clock.tick(40)
                jeu.reset()

            elif jeu.joueur.meure():
                if jeu.check_plat():
                    jeu.joueur.on_plateform = True
                elif not jeu.joueur.fin_plateform and jeu.joueur.animation==(NB_FRAME_ANIMATION-1):
                    jeu.mort()
                    jeu.joueur.animation=3

            elif jeu.joueur.game_over():
                print("LOSER ! big 🄻")
                en_jeu=False
            
            if(jeu.freeze and temps_actuel-jeu.debut_freeze>3000):
                jeu.freeze=False
            if(jeu.freeze_fin and temps_actuel-jeu.debut_freeze_fin>50):
                jeu.freeze_fin=False
                jeu.fin()

            jeu.affiche_vie_restantes()
            score_render = score.render("Score : "+str(jeu.score), True, (255, 60, 0))
            str_player_renderer = str_player.render("PLAYER 1", True, (255, 60, 250))
            manche_render = score.render("Round : "+str(jeu.joueur.wave)+" / 2", True, (255, 255, 255))
            niveau_render = str_player.render("Level : "+str(jeu.joueur.lvl), True, (255, 255, 255))
            screen.blit(score_render, (10, 80))
            screen.blit(manche_render, (largeur_ecran-220, 120))
            screen.blit(niveau_render, (largeur_ecran-250, 80))
            screen.blit(str_player_renderer, (10, 20))
            pg.display.flip()
            clock.tick(60)


    ###     menu    ###
    temps_actuel = pg.time.get_ticks()
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

    touches = pg.key.get_pressed()
    if ((temps_actuel - dernier_temps_action > delai_action))and not qbert_menu.bouge:
        if touches[pg.K_LEFT] and qbert_menu.position==[0,0]:
            plateau_menu[0][0]=0       
            qbert_menu.deplacement((3+NB_CHGT_TOUCHE)%4)
            dernier_temps_action = temps_actuel
            qbert_menu.bouge=True
            qbert_menu.jump_sound()

        elif touches[pg.K_RIGHT]and qbert_menu.position==[1,0]:
            plateau_menu[1][0]=0             
            qbert_menu.deplacement((1+NB_CHGT_TOUCHE)%4)
            dernier_temps_action = temps_actuel
            qbert_menu.bouge=True
            qbert_menu.jump_sound()

        elif touches[pg.K_UP]and qbert_menu.position==[1,1]:
            plateau_menu[1][1]=0             
            qbert_menu.deplacement((0+NB_CHGT_TOUCHE)%4)
            dernier_temps_action = temps_actuel
            qbert_menu.bouge=True
            qbert_menu.jump_sound()

        elif touches[pg.K_DOWN]and qbert_menu.position==[0,0]:
            plateau_menu[0][0]=0       
            qbert_menu.deplacement((2+NB_CHGT_TOUCHE)%4)
            dernier_temps_action = temps_actuel
            qbert_menu.bouge=True
            qbert_menu.jump_sound()
        elif (touches[pg.K_SPACE] or touches[pg.K_RETURN])and qbert_menu.position==[0,0]:
            jeu.reset()
            jeu.joueur.lvl=1
            jeu.joueur.wave=1
            jeu.joueur.vies=VIES_DEPART
            jeu.score=0
            en_jeu=True
            IA_Active=False
        elif (touches[pg.K_SPACE] or touches[pg.K_RETURN])and qbert_menu.position==[1,0]:
            IA_type=(IA_type+1)%2
            dernier_temps_action = temps_actuel
        elif (touches[pg.K_SPACE] or touches[pg.K_RETURN])and qbert_menu.position==[1,1]:
            jeu.reset()
            jeu.joueur.lvl=1
            jeu.joueur.wave=1
            jeu.joueur.vies=VIES_DEPART
            jeu.score=0
            en_jeu=True
            IA_Active=True
        if touches[pg.K_ESCAPE]:
            en_jeu=False
            Menu=False
        
    screen.fill((0, 0, 0))
    str_player_renderer = str_player.render("PLAYER 1", True, (255, 60, 250))
    screen.blit(str_player_renderer, (10, 20))
    if(qbert_menu.position==[0,0]):
        choix_menu_renderer = str_player.render(">>LANCER UNE PARTIE", True, (200, 200, 0))
        screen.blit(choix_menu_renderer, (largeur_ecran-550, hauteur_ecran-50))
    elif(qbert_menu.position==[1,0]):
        choix_menu_renderer = str_player.render(">>IA : "+L_IA_type[IA_type], True, (200, 200, 0))
        screen.blit(choix_menu_renderer, (largeur_ecran-550, hauteur_ecran-50))
    elif(qbert_menu.position==[1,1]):
        choix_menu_renderer = str_player.render(">>TESTER UNE IA", True, (200, 200, 0))
        screen.blit(choix_menu_renderer, (largeur_ecran-550, hauteur_ecran-50))

    for i in range(2):
        ecart_y=hauteur_ecran/4+y_entre_boite*2*i
        nb_cubes = i + 1
        largeur_ligne = nb_cubes * x_entre_boite*2
        marge_gauche = (largeur_ecran - largeur_ligne) / 2

        for j in range(nb_cubes):
            ecart_x = marge_gauche + x_entre_boite*2 * j
            ecart_y-=j*5-5
            if(plateau_menu[i][j]==0):
                screen.blit(boite_menu, (ecart_x, ecart_y))
            else:
                screen.blit(boite_menu_jaune, (ecart_x, ecart_y))


    qbert_menu.affiche_qbert_menu()

    if ((temps_actuel - dernier_temps_animation > delai_action/NB_FRAME_ANIMATION-20)and qbert_menu.bouge):
        qbert_menu.animation+=1
        dernier_temps_animation=temps_actuel
    elif((temps_actuel - dernier_temps_animation > delai_action*2)and not qbert_menu.bouge ):
                qbert_menu.animation+=1
                dernier_temps_animation=temps_actuel
    if(qbert_menu.animation==NB_FRAME_ANIMATION ):
            qbert_menu.animation=0
            qbert_menu.bouge=False 
            plateau_menu[qbert_menu.position[0]][qbert_menu.position[1]] = 1             
    pg.display.flip()
    clock.tick(60)


