import pyxel

TAILLE = 16    # Côté d'une case, en pixels
LARGEUR = 160  # Largeur de la fenêtre
HAUTEUR = 144  # Hauteur de la fenêtre

# Couleurs : bleu nuit, rose, bleu ciel, jaune
FOND, ROSE, BLEU, JAUNE = 1, 8, 12, 10

NIVEAUX = [
    [   # Niveau 1
        "#######",
        "#     #",
        "# @$. #",
        "#     #",
        "#######",
    ],
    [   # Niveau 2
        "##########",
        "#         #",
        "# .$ $.   #",
        "#   @     #",
        "#         #",
        "##########",
    ],
    [   # Niveau 3
        "#########",
        "#   $.  #",
        "#  ###  #",
        "# .$    #",
        "#   ### #",
        "#   @   #",
        "#########",
    ],
]

COUPS_MIN = [1, 4, 18]
MARGE = 10


class Sokoban: #on créer une classe Sokoban qui regroupe les données et les actions du jeu
    def __init__(self): #on définit la méthode d'initialisation de la classe, qui est exécutée une fois à la création du jeu
        pyxel.init(LARGEUR, HAUTEUR, title="Sokoban") #on initialise la fenêtre du jeu avec les dimensions spécifiées et le titre "Sokoban"
        self.numero = 0
        self.charger_niveau()
        pyxel.run(self.update, self.draw)

    def charger_niveau(self):
        plan = NIVEAUX[self.numero]
        self.murs = set()
        self.cibles = set()
        self.caisses = set()
        for y, ligne in enumerate(plan):
            for x, car in enumerate(ligne):
                if car == "#":
                    self.murs.add((x, y))
                if car in ".*+":
                    self.cibles.add((x, y))
                if car in "$*":
                    self.caisses.add((x, y))
                if car in "@+":
                    self.joueur = (x, y)
        self.largeur = max(len(ligne) for ligne in plan)
        self.hauteur = len(plan)
        self.historique = []
        self.coups = 0
        self.gagne = False
        self.limite = COUPS_MIN[self.numero] + MARGE
        self.perdu = False

    def deplacer(self, dx, dy):
        x, y = self.joueur
        devant = (x + dx, y + dy)
        if devant in self.murs:
            return
        caisses_avant = set(self.caisses)
        if devant in self.caisses:
            derriere = (x + 2 * dx, y + 2 * dy)
            if derriere in self.murs or derriere in self.caisses:
                return
            self.caisses.remove(devant)
            self.caisses.add(derriere)
        self.historique.append((self.joueur, caisses_avant))
        self.joueur = devant
        self.coups += 1
        self.gagne = self.caisses == self.cibles
        self.perdu = not self.gagne and self.coups >= self.limite

    def annuler(self):
        if self.historique:
            self.joueur, self.caisses = self.historique.pop()
            self.coups -= 1

    def appui(self, touche):
        return pyxel.btnp(touche, hold=12, repeat=6)

    def update(self):
        if self.perdu:
            if pyxel.btnp(pyxel.KEY_RETURN):
                self.numero = 0
                self.charger_niveau()
            return
        if pyxel.btnp(pyxel.KEY_R):
            self.charger_niveau()
        if self.gagne:
            if pyxel.btnp(pyxel.KEY_RETURN):
                self.numero = (self.numero + 1) % len(NIVEAUX)
                self.charger_niveau()
            return
        if pyxel.btnp(pyxel.KEY_BACKSPACE):
            self.annuler()
        elif self.appui(pyxel.KEY_UP):
            self.deplacer(0, -1)
        elif self.appui(pyxel.KEY_DOWN):
            self.deplacer(0, 1)
        elif self.appui(pyxel.KEY_LEFT):
            self.deplacer(-1, 0)
        elif self.appui(pyxel.KEY_RIGHT):
            self.deplacer(1, 0)

    def draw(self):
        pyxel.cls(FOND)
        ox = (LARGEUR - self.largeur * TAILLE) // 2
        oy = (HAUTEUR - self.hauteur * TAILLE) // 2
        for y in range(self.hauteur):
            for x in range(self.largeur):
                px = ox + x * TAILLE
                py = oy + y * TAILLE
                case = (x, y)
                if case in self.murs:
                    pyxel.rect(px, py, TAILLE, TAILLE, BLEU)
                    continue
                if case in self.cibles:
                    pyxel.circ(px + 8, py + 8, 2, ROSE)
                if case in self.caisses:
                    couleur = ROSE if case in self.cibles else JAUNE
                    pyxel.rect(px + 2, py + 2, TAILLE - 4, TAILLE - 4, couleur)
                if case == self.joueur:
                    pyxel.circ(px + 8, py + 8, 6, BLEU)

        pyxel.text(4, 4, f"NIVEAU {self.numero + 1}  COUPS {self.coups}/{self.limite}", JAUNE)
        pyxel.text(4, HAUTEUR - 9, "R:RECOMMENCER RETOUR:ANNULER", BLEU)
        if self.perdu:
            pyxel.text(28, 14, "GAME OVER ! APPUIE SUR ENTREE", ROSE)
        if self.gagne:
            pyxel.text(36, 14, "BRAVO ! APPUIE SUR ENTREE", JAUNE)

Sokoban()
