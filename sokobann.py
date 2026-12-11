import pyxel

TAILLE = 16
LARGEUR = 160
HAUTEUR = 144

SOL, MUR, CIBLE, CAISSE, CAISSE_PLACEE, JOUEUR = 0, 16, 32, 48, 64, 80

NIVEAUX = [
    [
        "#######",
        "#     #",
        "# .$@ #",
        "#     #",
        "#######",
    ],
    [
        "#########",
        "#       #",
        "# .$ $. #",
        "#   @   #",
        "#########",
    ],
    [
        "########",
        "#  .   #",
        "# $##  #",
        "# .$ @ #",
        "#   $. #",
        "########",
    ],
]

COUPS_MIN = [1, 4, 18]
MARGE = 10


class Sokoban:
    def __init__(self):
        pyxel.init(LARGEUR, HAUTEUR, title="Sokoban")
        pyxel.load("sokobanned.pyxres")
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
            self.coups -= 1
        elif self.appui(pyxel.KEY_UP):
            self.deplacer(0, -1)
        elif self.appui(pyxel.KEY_DOWN):
            self.deplacer(0, 1)
        elif self.appui(pyxel.KEY_LEFT):
            self.deplacer(-1, 0)
        elif self.appui(pyxel.KEY_RIGHT):
            self.deplacer(1, 0)

    def dessiner(self, px, py, u):
        pyxel.blt(px, py, 0, u, 0, TAILLE, TAILLE, 14)

    def draw(self):
        pyxel.cls(0)
        ox = (LARGEUR - self.largeur * TAILLE) // 2
        oy = (HAUTEUR - self.hauteur * TAILLE) // 2
        for y in range(self.hauteur):
            for x in range(self.largeur):
                px = ox + x * TAILLE
                py = oy + y * TAILLE
                case = (x, y)
                if case in self.murs:
                    self.dessiner(px, py, MUR)
                    continue
                self.dessiner(px, py, SOL)
                if case in self.cibles:
                    self.dessiner(px, py, CIBLE)
                if case in self.caisses:
                    image = CAISSE_PLACEE if case in self.cibles else CAISSE
                    self.dessiner(px, py, image)
                if case == self.joueur:
                    self.dessiner(px, py, JOUEUR)
        pyxel.text(4, 4, f"NIVEAU {self.numero + 1}  COUPS {self.coups}/{self.limite}", 7)
        pyxel.text(4, HAUTEUR - 9, "R:RECOMMENCER RETOUR:ANNULER", 6)
        if self.perdu:
            pyxel.text(34, 14, "GAME OVER ! APPUIE SUR ENTREE", 8)
        if self.gagne:
            pyxel.text(42, 14, "BRAVO ! APPUIE SUR ENTREE", pyxel.frame_count % 15 + 1)

Sokoban()