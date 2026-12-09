import pyxel  # Importe la bibliothèque de jeu Pyxel

CASE = 16  # Constante : taille d'une case en pixels (16 conseillé dans le sujet)
NIVEAUX = ["niveau1.txt", "niveau2.txt", "niveau3.txt"]  # Liste des 3 fichiers niveaux

# Dictionnaire qui regroupe tout l'état du jeu au même endroit
jeu = {"niv": 0, "grille": [], "coups": 0, "gagne": False, "fini": False}


def charger():  # Charge le fichier texte du niveau actuel en mémoire
    with open(NIVEAUX[jeu["niv"]], "r") as fichier:  # Ouvre le fichier .txt du niveau
        lignes = fichier.read().splitlines()  # Découpe le texte en liste de lignes
    grille = []  # Crée une liste vide qui va contenir toute la carte
    for ligne in lignes:  # Parcourt chaque ligne du texte
        grille.append(list(ligne))  # Transforme la ligne en liste de caractères
    jeu["grille"] = grille  # Enregistre la grille 2D dans l'état du jeu
    jeu["coups"] = 0  # Remet le compteur de coups à zéro
    jeu["gagne"] = False  # Réinitialise l'état de victoire


def pos_joueur():  # Trouve les coordonnées (y, x) du joueur dans la grille
    for y in range(len(jeu["grille"])):  # Parcourt les indices des lignes (y)
        for x in range(len(jeu["grille"][y])):  # Parcourt les indices des colonnes (x)
            if jeu["grille"][y][x] in "@+":  # Si la case contient @ (sol) ou + (cible)
                return y, x  # Renvoie la ligne y et la colonne x du joueur


def est_gagne():  # Vérifie si toutes les cibles sont couvertes par une caisse
    for ligne in jeu["grille"]:  # Parcourt chaque ligne de la grille
        if "." in ligne or "+" in ligne:  # S'il reste une cible vide ou sous le joueur
            return False  # Le niveau n'est pas encore terminé
    return True  # Aucune cible libre : toutes ont une caisse (*), c'est gagné


def bouger(dy, dx):  # Déplace le joueur selon le vecteur (dy, dx)
    g = jeu["grille"]  # Raccourci pour écrire g au lieu de jeu["grille"]
    y, x = pos_joueur()  # Récupère la position actuelle du joueur
    ny, nx = y + dy, x + dx  # Calcule la position de la case devant le joueur

    if ny < 0 or ny >= len(g) or nx < 0 or nx >= len(g[ny]) or g[ny][nx] == "#":  # Hors grille ou mur
        return  # Bloque le déplacement et quitte la fonction sans compter de coup

    if g[ny][nx] in "$*":  # Si le joueur avance vers une caisse ($ ou *)
        by, bx = ny + dy, nx + dx  # Calcule la case juste derrière la caisse
        if by < 0 or by >= len(g) or bx < 0 or bx >= len(g[by]) or g[by][bx] not in " .":  # Derrière bloqué
            return  # Impossible de pousser deux caisses ou contre un mur
        g[by][bx] = "*" if g[by][bx] == "." else "$"  # Pose la caisse (* si cible, sinon $)
        g[ny][nx] = "." if g[ny][nx] == "*" else " "  # Libère l'ancienne case de la caisse

    g[ny][nx] = "+" if g[ny][nx] == "." else "@"  # Place le joueur (+ si cible, sinon @)
    g[y][x] = "." if g[y][x] == "+" else " "  # Libère l'ancienne case du joueur
    jeu["coups"] += 1  # Ajoute 1 coup car le déplacement a réussi


def update():  # Logique du jeu exécutée 30 fois par seconde par Pyxel
    if pyxel.btnp(pyxel.KEY_ESCAPE):  # Si la touche Échap est pressée
        pyxel.quit()  # Ferme la fenêtre et quitte le jeu
    if jeu["fini"]:  # Si tous les niveaux sont terminés
        return  # Ne fait plus rien

    if jeu["gagne"]:  # Si le niveau en cours est gagné
        if pyxel.btnp(pyxel.KEY_SPACE):  # Attend l'appui sur Espace pour continuer
            if jeu["niv"] + 1 < len(NIVEAUX):  # S'il reste un niveau après celui-ci
                jeu["niv"] += 1  # Passe au numéro de niveau suivant
                charger()  # Charge le nouveau niveau
            else:  # Sinon, c'était le dernier niveau
                jeu["fini"] = True  # Active l'écran de fin du jeu
        return  # Bloque les déplacements tant qu'on est sur le message de victoire

    if pyxel.btnp(pyxel.KEY_R):  # Si la touche R est pressée
        charger()  # Recharge le niveau actuel à zéro
    elif pyxel.btnp(pyxel.KEY_UP):  # Flèche haut
        bouger(-1, 0)  # Monte d'une ligne (-1 en y)
    elif pyxel.btnp(pyxel.KEY_DOWN):  # Flèche bas
        bouger(1, 0)  # Descend d'une ligne (+1 en y)
    elif pyxel.btnp(pyxel.KEY_LEFT):  # Flèche gauche
        bouger(0, -1)  # Va à gauche (-1 en x)
    elif pyxel.btnp(pyxel.KEY_RIGHT):  # Flèche droite
        bouger(0, 1)  # Va à droite (+1 en x)

    if est_gagne():  # Vérifie après chaque mouvement si le niveau est réussi
        jeu["gagne"] = True  # Passe l'état du niveau à gagné


def draw():  # Affichage graphique exécuté à chaque image
    pyxel.cls(0)  # Efface tout l'écran en noir (couleur 0)
    if jeu["fini"]:  # Si le joueur a fini les 3 niveaux
        pyxel.text(45, 75, "BRAVO ! JEU TERMINE !", 11)  # Affiche l'écran de fin en vert
        return  # Arrête le dessin ici

    # Affiche le HUD permanent (niveau, coups et rappel des touches)
    pyxel.text(5, 5, f"Niveau {jeu['niv'] + 1}/3 | Coups: {jeu['coups']}", 7)
    pyxel.text(5, 14, "Fleches: Bouger | R: Reset | Echap: Quitter", 6)

    for y in range(len(jeu["grille"])):  # Parcourt chaque ligne de la grille
        for x in range(len(jeu["grille"][y])):  # Parcourt chaque colonne de la grille
            px, py = 16 + x * CASE, 30 + y * CASE  # Convertit les indices (x, y) en pixels
            c = jeu["grille"][y][x]  # Récupère le caractère de la case
            pyxel.rect(px, py, CASE, CASE, 5)  # Dessine le sol par défaut (couleur 5)
            if c == "#":  # Si la case est un mur
                pyxel.rect(px, py, CASE, CASE, 13)  # Dessine un carré gris clair
            elif c in ".+*":  # Si la case contient une cible
                pyxel.circ(px + 8, py + 8, 3, 8)  # Dessine un point rouge au centre
            if c == "$":  # Si c'est une caisse normale
                pyxel.rect(px + 2, py + 2, 12, 12, 9)  # Dessine un carré orange
            elif c == "*":  # Si c'est une caisse posée sur une cible
                pyxel.rect(px + 2, py + 2, 12, 12, 11)  # Dessine un carré vert (bien distinct)
            elif c in "@+":  # Si c'est le joueur
                pyxel.circ(px + 8, py + 8, 5, 10)  # Dessine un rond jaune

    if jeu["gagne"]:  # Si le niveau actuel est réussi
        pyxel.text(30, 145, "NIVEAU REUSSI ! Appuie sur ESPACE", 11)  # Message de victoire


charger()  # Charge le premier niveau avant de lancer la fenêtre
pyxel.init(220, 160, title="Pyxel Push")  # Crée la fenêtre de jeu de 220x160 pixels
pyxel.run(update, draw)  # Lance la boucle infinie du jeu (logique + affichage)