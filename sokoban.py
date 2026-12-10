import pyxel

# Constantes : taille d'une case (16 px) et vecteurs de direction
CASE = 16
NIVEAUX = ["niveau1.txt", "niveau2.txt", "niveau3.txt"]
DIRECTIONS = {pyxel.KEY_UP: (-1, 0), pyxel.KEY_DOWN: (1, 0), pyxel.KEY_LEFT: (0, -1), pyxel.KEY_RIGHT: (0, 1)}
etat = {"niv": 0, "grille": [], "coups": 0, "gagne": False, "fini": False}

def charger():  # Charge le fichier .txt du niveau dans une grille 2D
    try:
        with open(NIVEAUX[etat["niv"]], "r", encoding="utf-8") as f:
            etat["grille"] = [list(l) for l in f.read().splitlines()]
    except FileNotFoundError:
        etat["grille"] = [["#"]]
    etat["coups"], etat["gagne"] = 0, False

def dans_grille(g, y, x):  # Vérifie que (y, x) reste dans les limites
    return 0 <= y < len(g) and 0 <= x < len(g[y])

def trouver_joueur():  # Renvoie la position (y, x) du joueur (@ ou +)
    for y in range(len(etat["grille"])):
        for x in range(len(etat["grille"][y])):
            if etat["grille"][y][x] in "@+":
                return y, x
    return 0, 0

def est_gagne():  # Vrai quand toutes les cibles sont couvertes (*)
    for ligne in etat["grille"]:
        if "." in ligne or "+" in ligne:
            return False
    return True

def deplacer(dy, dx):  # Gère le déplacement et la poussée d'une caisse
    g = etat["grille"]
    y, x = trouver_joueur()
    ny, nx = y + dy, x + dx
    if not dans_grille(g, ny, nx) or g[ny][nx] == "#":
        return
    if g[ny][nx] in "$*":
        by, bx = ny + dy, nx + dx
        if not dans_grille(g, by, bx) or g[by][bx] not in " .":
            return
        g[by][bx] = "*" if g[by][bx] == "." else "$"
        g[ny][nx] = "." if g[ny][nx] == "*" else " "
    g[ny][nx] = "+" if g[ny][nx] == "." else "@"
    g[y][x] = "." if g[y][x] == "+" else " "
    etat["coups"] += 1

def update():  # Logique du jeu : clavier, règles et niveaux
    if pyxel.btnp(pyxel.KEY_ESCAPE):
        pyxel.quit()
    if etat["fini"]:
        return
    if etat["gagne"]:
        if pyxel.btnp(pyxel.KEY_SPACE):
            etat["niv"] += 1
            if etat["niv"] < len(NIVEAUX):
                charger()
            else:
                etat["fini"] = True
        return
    if pyxel.btnp(pyxel.KEY_R):
        charger()
    for touche in DIRECTIONS:
        if pyxel.btnp(touche):
            deplacer(*DIRECTIONS[touche])
    etat["gagne"] = est_gagne()

def draw():  # Affichage graphique : HUD et grille convertie en pixels
    pyxel.cls(pyxel.COLOR_NAVY)
    if etat["fini"]:
        pyxel.text(45, 75, "BRAVO ! JEU TERMINE !", pyxel.COLOR_YELLOW)
        return
    pyxel.text(5, 6, f"Niv {etat['niv'] + 1}/3 | Coups:{etat['coups']} | R:Reset Echap:Quit", pyxel.COLOR_WHITE)
    for y in range(len(etat["grille"])):
        for x in range(len(etat["grille"][y])):
            px, py, c = 16 + x * CASE, 24 + y * CASE, etat["grille"][y][x]
            pyxel.rect(px, py, CASE, CASE, pyxel.COLOR_BROWN if c == "#" else pyxel.COLOR_LIGHT_BLUE)
            if c in ".+*":
                pyxel.circ(px + 8, py + 8, 3, pyxel.COLOR_RED)
            if c in "$*":
                pyxel.rect(px + 2, py + 2, 12, 12, pyxel.COLOR_GREEN if c == "*" else pyxel.COLOR_YELLOW)
            elif c in "@+":
                pyxel.circ(px + 8, py + 8, 5, pyxel.COLOR_WHITE)
    if etat["gagne"]:
        pyxel.text(28, 145, "NIVEAU REUSSI ! Appuie sur ESPACE", pyxel.COLOR_LIME)

charger()
pyxel.init(220, 160, title="Pyxel Push")
pyxel.run(update, draw)