import numpy as np
import numpy.random as rd
import pygame as pg
import sys
import math as m
import time
from copy import deepcopy
import heapq as hp
from copy import deepcopy

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from jeu_pygame import Jeu

nb_ligne = 7

def qbert_distance(i1, j1, i2, j2):
    dx = i2 - i1
    dy = j2 - j1
    ddx = abs(dx)
    ddy = abs(dy)

    if dx == 0 and dy == 0:
        return 0

    sx = 0 if dx==0 else (1 if dx>0 else -1)
    sy = 0 if dy==0 else (1 if dy>0 else -1)

    # directions opposées (impossible de corriger j dans la même direction que i)
    if sx != 0 and sy != 0 and sx != sy:
        return ddx + 2*ddy

    # cas où l'une des composantes est nulle : on peut avancer/reculer en i librement
    if sx != 0 and sy == 0:
        return ddx
    if sx == 0 and sy != 0:
        # pour changer j il faut faire des diagonales et corriger i ensuite
        # si dx == 0 et dy != 0: faire e diagonales puis e actions pour corriger i => 2e
        return 2*ddy

    # sx == sy (même direction)
    if ddx >= ddy:
        return ddx
    else:
        return 2*ddy - ddx

def h(plateau, pos, jeu):
    l=jeu.liste_cases_non_explorées()
    min_d = m.inf
    case_proche = pos
    for elt in l:
        if(min_d>elt[1]):    
            min_d = elt[1]
            case_proche=elt[0]
    case = plateau[pos[0]][pos[1]]
    proba_ennemi_mechant = case[0] + case[1] + case[2] + case[6] + case[7]
    proba_ennemi_gentil = case[3] + case[4] + case[5]
    return min_d + proba_ennemi_mechant*10000 - proba_ennemi_gentil*5

def const_sol(s, pere, si):
    l = [s]
    temp = s
    si_tuple = (si[0], si[1])
    while temp != si_tuple:
        temp = pere[temp]
        l.append(temp)
    l.reverse()
    return l

def is_case(pos):
    return not (pos[0]<0 or pos[1]<0 or pos[0]>6 or pos[1]>pos[0])

def evolution_jeu(plateau, liste_pos):
    for pos in liste_pos:
        case = plateau[pos[0]][pos[1]]
        if case[0]>0:
            case[0] = 0.1
            if is_case([pos[0]+1, pos[1]+1]):
                plateau[pos[0]+1][pos[1]+1][0] = case[0]/2
            if is_case([pos[0]+1, pos[1]]):
                plateau[pos[0]+1][pos[1]][0] = case[0]/2
        if case[1]>0:
            case[1] = 0.1
            if is_case([pos[0]+1, pos[1]+1]):
                plateau[pos[0]+1][pos[1]+1][1] = case[1]/2
            if is_case([pos[0]+1, pos[1]]):
                plateau[pos[0]+1][pos[1]][1] = case[1]/2
        if case[2]>0:
            case[2] = 0.1
            if is_case([pos[0]+1, pos[1]+1]):
                plateau[pos[0]+1][pos[1]+1][0] = case[2]
            if is_case([pos[0]+1, pos[1]]):
                plateau[pos[0]+1][pos[1]][0] = case[2]
            if is_case([pos[0]-1, pos[1]-1]):
                plateau[pos[0]-1][pos[1]-1][0] = case[2]
            if is_case([pos[0]-1, pos[1]]):
                plateau[pos[0]-1][pos[1]][0] = case[2]
        if case[3]>0:
            case[3] = 0.1
            if is_case([pos[0]+1, pos[1]+1]):
                plateau[pos[0]+1][pos[1]+1][3] = case[3]/2
            if is_case([pos[0]+1, pos[1]]):
                plateau[pos[0]+1][pos[1]][3] = case[3]/2
        if case[4]>0:
            case[4] = 0.1
            if is_case([pos[0]+1, pos[1]+1]):
                plateau[pos[0]+1][pos[1]+1][4] = case[4]/2
            if is_case([pos[0]+1, pos[1]]):
                plateau[pos[0]+1][pos[1]][4] = case[4]/2
        if case[5]>0:
            case[5] = 0.1
            if is_case([pos[0]+1, pos[1]+1]):
                plateau[pos[0]+1][pos[1]+1][5] = case[5]/2
            if is_case([pos[0]+1, pos[1]]):
                plateau[pos[0]+1][pos[1]][5] = case[5]/2
        if case[6]>0:
            case[6] = 0.1
            if is_case([pos[0]-1, pos[1]]):
                plateau[pos[0]-1][pos[1]][6] = case[6]/2
            if is_case([pos[0], pos[1]+1]):
                plateau[pos[0]][pos[1]+1][6] = case[6]/2
        if case[7]>0:
            case[7] = 0.1
            if is_case([pos[0], pos[1]-1]):
                plateau[pos[0]][pos[1]-1][7] = case[7]/2
            if is_case([pos[0]-1, pos[1]-1]):
                plateau[pos[0]-1][pos[1]-1][7] = case[7]/2
        


def rechA(si, jeu:"Jeu"):
    traites = []
    g = dict()
    f = dict()
    pere = dict()

    # Création du plateau et des cases
    plat = []
    for i in range(nb_ligne):
        plat.append([[0, 0, 0, 0, 0, 0, 0, 0] for _ in range(i+1)])
        # 0 : Boule rouge, 1 : Boule violette, 2 : Serpent, 3 : Slick, 4 : Sam, 5 : Boule verte : Wrong_way : 6 : Ugg : 7
    liste_positions=[]
    for i in range(nb_ligne):
        for j in range(i+1):
            liste_positions.append([i,j])
    for en in jeu.L_ennemies:
        if en.type in [0, 1, 2, 3, 4, 5]:
            if is_case(en.position or en.tue_qbert(jeu.joueur)):
                plat[en.position[0]][en.position[1]][en.type] = 1
        elif en.type == 6:
            if is_case([en.position[0]+1, en.position[1]] or en.tue_qbert(jeu.joueur)):
                plat[en.position[0]+1][en.position[1]][en.type] = 1
        elif en.type == 7:
            if is_case([en.position[0]+1, en.position[1]+1] or en.tue_qbert(jeu.joueur)):
                plat[en.position[0]+1][en.position[1]+1][en.type] = 1


    g[(si[0], si[1])] = 0
    f[(si[0], si[1])] = h(plat, si, jeu)
    pere[(si[0], si[1])] = (-1, -1)
    filePrio = [(0, (si[0], si[1]), deepcopy(plat))]
    hp.heapify(filePrio)

    while len(filePrio)>0:
        noeud = hp.heappop(filePrio)
        s = noeud[1]
        plateau = noeud[2]

        evolution_jeu(plateau, liste_positions)

        if [s[0], s[1]] not in jeu.cases_parc and not (s[0]==si[0] and s[1]==si[1]):    # Arrivée sur une case à colorier
            return const_sol(s, pere, si)
        
        # Traitement de s
        traites.append(s)
        voisins = [(s[0]-1, s[1]-1),(s[0]-1, s[1]),(s[0]+1, s[1]+1),(s[0]+1, s[1]), (s[0], s[1])]
        voisinsDeS = [vois for vois in voisins if not (vois[0]<0 or vois[1]<0 or vois[0]>6 or vois[1]>vois[0])]
        for vois in voisinsDeS:
            if vois in traites:
                continue

            # Calcul du coût réel
            case = plateau[vois[0]][vois[1]]
            proba_ennemi_mechant = case[0] + case[1] + case[2] + case[6] + case[7]
            cout_reel = g[s] + 1 + proba_ennemi_mechant*10000
            f_vois = cout_reel + h(plateau, [vois[0], vois[1]], jeu)

            if vois not in pere:
                g[vois] = cout_reel
                f[vois] = f_vois
                pere[vois] = s
                hp.heappush(filePrio, (f_vois, vois, deepcopy(plateau)))
            elif cout_reel < g[vois]:
                g[vois] = cout_reel
                f[vois] = f_vois
                pere[vois] = s
                hp.heappush(filePrio, (f_vois, vois, deepcopy(plateau)))
    return []

def parc_to_dir(si, jeu:"Jeu"):
    l_coups = rechA(si, jeu)
    if len(l_coups) <= 1:
        return -1
    case_suiv = l_coups[1]
    if case_suiv[0] == si[0] and case_suiv[1] == si[1]:
        return -1
    elif case_suiv[0]+1 == si[0]:
        if case_suiv[1]+1 == si[1]:
            return 0
        return 1
    else:
        if case_suiv[1]-1 == si[1]:
            return 2
        return 3



