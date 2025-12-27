#!/bin/env python3
# -*- coding: utf-8 -*-
"""
-----------------------------------------------------------------------------
i11_XXXX_YYYY_projet.py : CR projet « srabble », groupe ZZZ

XXXX <prenom.nom@etu-univ-grenoble-alpes.fr>
YYYY <prenom.nom@univ-grenoble-alpes.fr>
-----------------------------------------------------------------------------
"""

# IMPORTS ######################################################################

from pathlib import Path  # gestion fichiers
import matplotlib.pyplot as plt
import numpy as np
import random


# CONSTANTES ###################################################################

TAILLE_PLATEAU = 15  # taille du plateau de jeu

TAILLE_MARGE = 4  # taille marge gauche (qui contient les numéros de ligne)

JOKER = '?'  # jeton joker

# ⚠ pas de variable globales, sauf cas exceptionnel


# PARTIE 1 : LE PLATEAU ########################################################

def symetrise_liste(lst) :
    """
    Auxilliaire pour Q1 : symétrise en place la liste lst.
    EB : modification de lst.

    >>> essai = [1,2] ; symetrise_liste(essai) ; essai
    [1, 2, 1]
    >>> essai = [1,2,3] ; symetrise_liste(essai) ; essai
    [1, 2, 3, 2, 1]
    """
    copie_lst = list(lst)
    for i in range(2, len(copie_lst)+1) : lst.append(copie_lst[-i])


def init_bonus() :
    """
    Q1) Initialise le plateau des bonus.
    """
    # Compte-tenu  de  la  double   symétrie  axiale  du  plateau,  on
    # a  7  demi-lignes  dans  le  quart  supérieur  gauche,  puis  la
    # (demi-)ligne centrale,  et finalement  le centre. Tout  le reste
    # s'en déduit par symétrie.
    plt_bonus = [  # quart-supérieur gauche + ligne et colonne centrales
        ['MT', ''  , ''  , 'LD', ''  , ''  , ''  , 'MT'],
        [''  , 'MD', ''  , ''  , ''  , 'LT', ''  , ''],
        [''  , ''  , 'MD', ''  , ''  , ''  , 'LD', ''],
        ['LD', ''  , ''  , 'MD', ''  , ''  , ''  , 'LD'],
        [''  , ''  , ''  , ''  , 'MD', ''  , ''  , ''],
        [''  , 'LT', ''  , ''  , ''  , 'LT', ''  , ''],
        [''  , ''  , 'LD', ''  , ''  , ''  , 'LD', ''],
        ['MT', ''  , ''  , 'LD', ''  , ''  , ''  , 'MD']
    ]
    # On transforme les demi-lignes du plateau en lignes :
    for ligne in plt_bonus : symetrise_liste(ligne)
    # On transforme le demi-plateau en plateau :
    symetrise_liste(plt_bonus)

    return plt_bonus


# PARTIE 3 : CONSTRUCTIONS DE MOTS #############################################

def generer_dictfr(nf='littre.txt') :
    """Liste des mots Français en majuscules sans accent.

    >>> len(generer_dictfr())
    73085
    """
    mots = []
    with Path(nf).open(encoding='utf_8') as fich_mots :
        for line in fich_mots : mots.append(line.strip().upper())
    return mots


# PARTIE 4 : VALEUR D'UN MOT ###################################################

def generer_dico() :
    """Dictionnaire des jetons.

    >>> jetons = generer_dico()
    >>> jetons['A'] == {'occ': 9, 'val': 1}
    True
    >>> jetons['B'] == jetons['C']
    True
    >>> jetons['?']['val'] == 0
    True
    >>> jetons['!']
    Traceback (most recent call last):
    KeyError: '!'
    """
    jetons = {}
    with Path('lettres.txt').open(encoding='utf_8') as lettres :
        for ligne in lettres :
            l, v, o = ligne.strip().split(';')
            jetons[l] = {'occ': int(o), 'val': int(v)}
    return jetons

def init_jetons():
    """
    Initialise une grille de 15x15 cases vides (chaînes vides).

    Retourne :
        list : Une liste de listes représentant le plateau vide.
    """
    return [["" for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]

def affiche_jetons(j):
    """
    Affiche le plateau des jetons dans un format textuel.

    Args:
        j (list): Liste de listes représentant les positions des jetons.
    """
    # Affichage des numéros de colonnes
    print("   " + " ".join(f"{col+1:02}" for col in range(TAILLE_PLATEAU)))
    print("   " + "|---" * TAILLE_PLATEAU + "|")

    for i, ligne in enumerate(j):
        # Affichage du numéro de ligne
        print(f"{i+1:02} |" + "|".join(f" {cell or ' '} " for cell in ligne) + "|")
        print("   " + "|---" * TAILLE_PLATEAU + "|")

def affiche_jetons_et_bonus(j, b):
    """
    Affiche le plateau des jetons avec les bonus.

    Args:
        j (list): Liste de listes représentant les positions des jetons.
        b (list): Liste de listes représentant les bonus des cases.
    """
    # Affichage des numéros de colonnes
    print("   " + " ".join(f"{col+1:02}" for col in range(TAILLE_PLATEAU)))
    print("   " + "|---" * TAILLE_PLATEAU + "|")

    for i, (ligne_jetons, ligne_bonus) in enumerate(zip(j, b)):
        # Affichage du numéro de ligne
        ligne_affichee = []
        for jeton, bonus in zip(ligne_jetons, ligne_bonus):
            if jeton:  # Si un jeton est présent
                ligne_affichee.append(f"{jeton}{'*' if bonus else ' '}")
            else:  # Sinon, afficher le bonus ou un espace
                ligne_affichee.append(f" {bonus or ' '} ")
        print(f"{i+1:02} |" + "|".join(ligne_affichee) + "|")
        print("   " + "|---" * TAILLE_PLATEAU + "|")

def affiche_graphique(j, b):
    """
    Affiche le plateau de Scrabble de manière graphique avec des couleurs pour les bonus.

    Args:
        j (list): Liste de listes représentant les positions des jetons.
        b (list): Liste de listes représentant les bonus des cases.
    """
    # Définir les couleurs pour les bonus
    couleurs_bonus = {
        'MT': 'red',    # Mot compte triple
        'MD': 'orange', # Mot compte double
        'LT': 'blue',   # Lettre compte triple
        'LD': 'cyan',   # Lettre compte double
        '': 'green'     # Pas de bonus
    }

    # Créer une figure
    fig, ax = plt.subplots(figsize=(10, 10))

    # Parcourir les cases pour les afficher
    for i in range(TAILLE_PLATEAU):
        for j_col in range(TAILLE_PLATEAU):
            # Couleur de fond selon le bonus
            couleur = couleurs_bonus[b[i][j_col]]
            rect = plt.Rectangle((j_col, TAILLE_PLATEAU - i - 1), 1, 1, color=couleur, ec='black')
            ax.add_patch(rect)

            # Ajouter le jeton s'il existe
            if j[i][j_col]:
                ax.text(j_col + 0.5, TAILLE_PLATEAU - i - 1 + 0.5, j[i][j_col],
                        ha='center', va='center', fontsize=12, color='white', weight='bold')

    # Configurer les axes
    ax.set_xlim(0, TAILLE_PLATEAU)
    ax.set_ylim(0, TAILLE_PLATEAU)
    ax.set_xticks(np.arange(0, TAILLE_PLATEAU, 1))
    ax.set_yticks(np.arange(0, TAILLE_PLATEAU, 1))
    ax.set_xticklabels(range(1, TAILLE_PLATEAU + 1))
    ax.set_yticklabels(range(1, TAILLE_PLATEAU + 1)[::-1])
    ax.grid(which='both', color='black', linestyle='-', linewidth=1)

    # Masquer les axes
    ax.tick_params(left=False, bottom=False, labelleft=True, labelbottom=True)

    # Afficher le plateau
    plt.title("Plateau de Scrabble", fontsize=16, weight='bold')
    plt.show()

def init_pioche_alea():
    """
    Génère une liste aléatoire de 100 lettres majuscules et 2 jokers.
    Chaque lettre est présente au moins une fois.

    Retourne :
        list : Une liste représentant le sac de jetons.
    """
    lettres = [chr(i) for i in range(65, 91)]  # Lettres A à Z
    sac = lettres + [JOKER, JOKER]  # Ajouter 2 jokers
    while len(sac) < 102:
        sac.append(random.choice(lettres))
    random.shuffle(sac)
    return sac

def init_pioche(dico):
    """
    Initialise la pioche avec le bon nombre de jetons pour chaque lettre.

    Args:
        dico (dict): Dictionnaire des jetons avec leurs occurrences et valeurs.

    Retourne :
        list : Liste représentant la pioche.
    """
    sac = []
    for lettre, infos in dico.items():
        sac.extend([lettre] * infos['occ'])
    return sac

def piocher(x, sac):
    """
    Pioche x jetons dans le sac.

    Args:
        x (int): Nombre de jetons à piocher.
        sac (list): Liste représentant le sac de jetons.

    Retourne :
        list : Liste des jetons piochés.
    """
    jetons_pioches = []
    for _ in range(min(x, len(sac))):
        jeton = sac.pop(random.randint(0, len(sac) - 1))
        jetons_pioches.append(jeton)
    return jetons_pioches

def completer_main(main, sac):
    """
    Complète la main d'un joueur pour qu'elle contienne 7 jetons.

    Args:
        main (list): Liste représentant la main du joueur.
        sac (list): Liste représentant le sac de jetons.
    """
    while len(main) < 7 and sac:
        main.append(sac.pop(random.randint(0, len(sac) - 1)))

def echanger(jetons, main, sac):
    """
    Échange des jetons de la main avec des jetons du sac.

    Args:
        jetons (list): Liste des jetons à échanger.
        main (list): Liste représentant la main du joueur.
        sac (list): Liste représentant le sac de jetons.

    Retourne :
        bool : True si l'échange a réussi, False sinon.
    """
    if not all(j in main for j in jetons):
        return False  # Les jetons à échanger ne sont pas tous dans la main
    if len(sac) < len(jetons):
        return False  # Pas assez de jetons dans le sac pour échanger

    # Retirer les jetons de la main et les ajouter au sac
    for j in jetons:
        main.remove(j)
        sac.append(j)

    # Piocher de nouveaux jetons
    nouveaux_jetons = piocher(len(jetons), sac)
    main.extend(nouveaux_jetons)

    return True

def select_mot_initiale(motsfr, let):
    """
    Renvoie une liste contenant tous les mots de motsfr commençant par la lettre let.

    Args:
        motsfr (list): Liste des mots français.
        let (str): Lettre initiale.

    Retourne :
        list : Liste des mots commençant par let.
    """
    return [mot for mot in motsfr if mot.startswith(let)]

def select_mot_longueur(motsfr, lgr):
    """
    Renvoie une liste contenant tous les mots de motsfr ayant exactement lgr lettres.

    Args:
        motsfr (list): Liste des mots français.
        lgr (int): Longueur des mots.

    Retourne :
        list : Liste des mots ayant exactement lgr lettres.
    """
    return [mot for mot in motsfr if len(mot) == lgr]

def mot_jouable(mot, ll):
    """
    Vérifie si un mot peut être construit avec les lettres disponibles dans une liste donnée.

    Args:
        mot (str): Mot à vérifier.
        ll (list): Liste des lettres disponibles.

    Retourne :
        bool : True si le mot est jouable, False sinon.
    """
    lettres_disponibles = ll.copy()
    for lettre in mot:
        if lettre in lettres_disponibles:
            lettres_disponibles.remove(lettre)
        elif JOKER in lettres_disponibles:
            lettres_disponibles.remove(JOKER)
        else:
            return False
    return True

def mots_jouables(motsfr, ll):
    """
    Génère une liste des mots jouables avec les lettres disponibles.

    Args:
        motsfr (list): Liste des mots français autorisés.
        ll (list): Liste des lettres disponibles.

    Retourne :
        list : Liste des mots jouables.
    """
    return [mot for mot in motsfr if mot_jouable(mot, ll)]

def valeur_mot(mot, dico):
    """
    Calcule la valeur d'un mot en points.

    Args:
        mot (str): Mot à évaluer.
        dico (dict): Dictionnaire des jetons avec leurs valeurs.

    Retourne :
        int : Valeur du mot en points, incluant un bonus de 50 points pour un Scrabble.
    """
    valeur = sum(dico[lettre]['val'] for lettre in mot if lettre in dico)
    if len(mot) == 7:  # Bonus Scrabble
        valeur += 50
    return valeur

def meilleur_mot(motsfr, ll, dico):
    """
    Trouve le meilleur mot jouable avec la plus haute valeur.

    Args:
        motsfr (list): Liste des mots autorisés.
        ll (list): Liste des lettres disponibles.
        dico (dict): Dictionnaire des jetons avec leurs valeurs.

    Retourne :
        str : Le meilleur mot jouable, ou une chaîne vide si aucun mot n'est jouable.
    """
    mots_possibles = mots_jouables(motsfr, ll)
    if not mots_possibles:
        return ""
    return max(mots_possibles, key=lambda mot: valeur_mot(mot, dico))

def meilleurs_mots(motsfr, ll, dico):
    """
    Trouve tous les mots ayant la valeur maximale parmi les mots jouables.

    Args:
        motsfr (list): Liste des mots autorisés.
        ll (list): Liste des lettres disponibles.
        dico (dict): Dictionnaire des jetons avec leurs valeurs.

    Retourne :
        list : Liste des mots ayant la valeur maximale, ou une liste vide si aucun mot n'est jouable.
    """
    mots_possibles = mots_jouables(motsfr, ll)
    if not mots_possibles:
        return []
    valeur_max = max(valeur_mot(mot, dico) for mot in mots_possibles)
    return [mot for mot in mots_possibles if valeur_mot(mot, dico) == valeur_max]

def tour_joueur(joueur, sac, dico, mots_fr, plateau):
    """
    Gère le tour d'un joueur : passer, échanger, ou proposer un mot.

    Args:
        joueur (dict): Dictionnaire contenant les informations du joueur (nom, main, score).
        sac (list): Liste représentant le sac de jetons.
        dico (dict): Dictionnaire des jetons avec leurs valeurs.
        mots_fr (list): Liste des mots français autorisés.
        plateau (list): Plateau de jeu.
    """
    print(f"Tour de {joueur['nom']} (Score: {joueur['score']})")
    print(f"Main actuelle : {joueur['main']}")

    choix = input("Que voulez-vous faire ? (passer, echanger, proposer) : ").strip().lower()

    if choix == "passer":
        print(f"{joueur['nom']} passe son tour.")

    elif choix == "echanger":
        jetons_a_echanger = input("Entrez les jetons à échanger (séparés par des espaces) : ").split()
        if echanger(jetons_a_echanger, joueur['main'], sac):
            print("Échange réussi.")
        else:
            print("Échange échoué.")

    elif choix == "proposer":
        mot = input("Entrez le mot que vous voulez proposer : ").strip().upper()
        i, j = lire_coords(plateau)
        direction = input("Entrez la direction (horizontal/vertical) : ").strip().lower()

        if mot_jouable(mot, joueur['main']):
            lettres_necessaires = tester_placement(plateau, i, j, direction, mot)
            if lettres_necessaires:
                if placer_mot(plateau, joueur['main'], mot, i, j, direction):
                    valeur = valeur_mot(mot, dico)
                    joueur['score'] += valeur
                    print(f"Mot accepté ! Valeur : {valeur} points.")
                    completer_main(joueur['main'], sac)
                    affiche_jetons(plateau)
                else:
                    print("Échec du placement du mot.")
            else:
                print("Placement impossible.")
        else:
            print("Mot non jouable avec votre main.")

    else:
        print("Choix invalide. Vous passez votre tour.")


def detecter_fin_partie(sac):
    """
    Vérifie si la partie doit se terminer (plus assez de jetons dans le sac).

    Args:
        sac (list): Liste représentant le sac de jetons.

    Retourne :
        bool : True si la partie doit se terminer, False sinon.
    """
    return len(sac) == 0

def prochain_joueur(joueurs, joueur_actuel):
    """
    Détermine le joueur suivant dans l'ordre.

    Args:
        joueurs (list): Liste des joueurs.
        joueur_actuel (int): Index du joueur actuel.

    Retourne :
        int : Index du joueur suivant.
    """
    return (joueur_actuel + 1) % len(joueurs)

def lire_coords(plateau):
    """
    Demande au joueur des coordonnées pour placer un mot.

    Args:
        plateau (list): Plateau de jeu.

    Retourne :
        tuple : Coordonnées (i, j) correspondant à une case vide.
    """
    while True:
        try:
            i = int(input("Entrez le numéro de ligne (1-15) : ")) - 1
            j = int(input("Entrez le numéro de colonne (1-15) : ")) - 1
            if 0 <= i < len(plateau) and 0 <= j < len(plateau[i]) and plateau[i][j] == "":
                return i, j
            else:
                print("Coordonnées invalides ou case occupée. Réessayez.")
        except ValueError:
            print("Entrée invalide. Veuillez entrer des nombres.")

def tester_placement(plateau, i, j, dir, mot):
    """
    Vérifie si un mot peut être placé à partir des coordonnées données.

    Args:
        plateau (list): Plateau de jeu.
        i (int): Ligne de départ.
        j (int): Colonne de départ.
        dir (str): Direction ('horizontal' ou 'vertical').
        mot (str): Mot à placer.

    Retourne :
        list : Lettres nécessaires pour compléter le mot, ou liste vide si placement impossible.
    """
    lettres_necessaires = []
    for k, lettre in enumerate(mot):
        x, y = (i, j + k) if dir == "horizontal" else (i + k, j)
        if x >= len(plateau) or y >= len(plateau[0]):
            return []  # Le mot dépasse les limites du plateau
        if plateau[x][y] == "":
            lettres_necessaires.append(lettre)
        elif plateau[x][y] != lettre:
            return []  # Conflit avec une lettre déjà placée
    return lettres_necessaires

def placer_mot(plateau, lm, mot, i, j, dir):
    """
    Place un mot sur le plateau si possible.

    Args:
        plateau (list): Plateau de jeu.
        lm (list): Lettres en main du joueur.
        mot (str): Mot à placer.
        i (int): Ligne de départ.
        j (int): Colonne de départ.
        dir (str): Direction ('horizontal' ou 'vertical').

    Retourne :
        bool : True si le mot a été placé, False sinon.
    """
    lettres_necessaires = tester_placement(plateau, i, j, dir, mot)
    if not lettres_necessaires:
        return False  # Placement impossible

    # Vérifier si les lettres nécessaires sont dans la main
    main_temp = lm.copy()
    for lettre in lettres_necessaires:
        if lettre in main_temp:
            main_temp.remove(lettre)
        elif JOKER in main_temp:
            main_temp.remove(JOKER)
        else:
            return False  # Lettres manquantes

    # Placer le mot sur le plateau
    for k, lettre in enumerate(mot):
        x, y = (i, j + k) if dir == "horizontal" else (i + k, j)
        plateau[x][y] = lettre

    # Mettre à jour la main
    for lettre in lettres_necessaires:
        lm.remove(lettre if lettre in lm else JOKER)

    return True

if __name__ == "__main__":
    # Initialisation
    mots_fr = generer_dictfr()
    dico_jetons = generer_dico()
    sac = init_pioche(dico_jetons)

    # Création des joueurs
    nb_joueurs = int(input("Entrez le nombre de joueurs : "))
    joueurs = []
    for i in range(nb_joueurs):
        nom = input(f"Entrez le nom du joueur {i + 1} : ")
        main = piocher(7, sac)
        joueurs.append({"nom": nom, "main": main, "score": 0})

    # Initialiser un plateau vide
    plateau = [["" for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]

    # Boucle de jeu
    joueur_actuel = 0
    while not detecter_fin_partie(sac):
        tour_joueur(joueurs[joueur_actuel], sac, dico_jetons, mots_fr, plateau)
        joueur_actuel = prochain_joueur(joueurs, joueur_actuel)

    # Fin de partie
    print("Fin de la partie !")
    for joueur in joueurs:
        malus = sum(dico_jetons[lettre]['val'] for lettre in joueur['main'] if lettre in dico_jetons)
        joueur['score'] -= malus
        print(f"{joueur['nom']} a un score final de {joueur['score']} points.")

    gagnant = max(joueurs, key=lambda j: j['score'])
    print(f"Le gagnant est {gagnant['nom']} avec {gagnant['score']} points !")

    # Tester les fonctions de placement de mot
    print("\n--- Test Placement de Mot ---")

    # Initialiser un plateau vide
    plateau = [["" for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]

    # Exemple de main et mot
    main_test = ['C', 'A', 'T', 'S', 'D', 'O', 'G']
    mot_test = "CAT"

    # Lire les coordonnées
    print("Plateau initial :")
    for ligne in plateau:
        print(" ".join(cell or '.' for cell in ligne))

    i, j = lire_coords(plateau)
    direction = input("Entrez la direction (horizontal/vertical) : ").strip().lower()

    # Tester le placement
    lettres_necessaires = tester_placement(plateau, i, j, direction, mot_test)
    if lettres_necessaires:
        print(f"Placement possible. Lettres nécessaires : {lettres_necessaires}")
        if placer_mot(plateau, main_test, mot_test, i, j, direction):
            print("Mot placé avec succès !")
        else:
            print("Échec du placement du mot.")
    else:
        print("Placement impossible.")

    # Afficher le plateau après tentative de placement
    print("Plateau après placement :")
    for ligne in plateau:
        print(" ".join(cell or '.' for cell in ligne))

    print("Main restante :", main_test)

