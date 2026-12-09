import pyxel  # Bibliothèque de jeu rétro : fenêtre, dessin, clavier

TAILLE = 16    # Côté d'une case, en pixels
LARGEUR = 160  # Largeur de la fenêtre
HAUTEUR = 144  # Hauteur de la fenêtre

# Position horizontale (u) de chaque dessin dans la banque d'images 0
SOL, MUR, CIBLE, CAISSE, CAISSE_PLACEE, JOUEUR = 0, 16, 32, 48, 64, 80

# Les niveaux sont dessinés avec des caractères :
#   # mur      . cible      $ caisse      @ joueur
#   * caisse sur cible      + joueur sur cible      espace = sol
NIVEAUX = [
    [   # Niveau 1
        "#######",
        "#     #",
        "# .$@ #",
        "#     #",
        "#######",
    ],
    [   # Niveau 2
        "#########",
        "#       #",
        "# .$ $. #",
        "#   @   #",
        "#########",
    ],
    [   # Niveau 3
        "########",
        "#  .   #",
        "# $##  #",
        "# .$ @ #",
        "#   $. #",
        "########",
    ],
]

# Nombre minimal de coups pour résoudre chaque niveau (même ordre)
COUPS_MIN = [1, 4, 18]
MARGE = 10  # Game over au 10e coup au-delà du minimum, si pas résolu


class Sokoban:  # Regroupe les données et les actions du jeu
    def __init__(self):  # Exécuté une fois, à la création du jeu
        pyxel.init(LARGEUR, HAUTEUR, title="Sokoban")  # Crée la fenêtre
        pyxel.load("sokobanned.pyxres")  # Charge les dessins
        self.numero = 0               # Indice du niveau actuel (0 = premier)
        self.charger_niveau()         # Prépare ce niveau
        pyxel.run(self.update, self.draw)  # Lance la boucle de jeu

    def charger_niveau(self):  # Transforme le dessin texte en données
        plan = NIVEAUX[self.numero]   # Liste des lignes du niveau
        self.murs = set()             # Positions des murs
        self.cibles = set()           # Positions des cibles
        self.caisses = set()          # Positions des caisses
        for y, ligne in enumerate(plan):       # y = numéro de ligne
            for x, car in enumerate(ligne):    # x = numéro de colonne
                if car == "#":                 # C'est un mur
                    self.murs.add((x, y))
                if car in ".*+":               # Il y a une cible ici
                    self.cibles.add((x, y))
                if car in "$*":                # Il y a une caisse ici
                    self.caisses.add((x, y))
                if car in "@+":                # Le joueur est ici
                    self.joueur = (x, y)
        self.largeur = max(len(ligne) for ligne in plan)  # Nombre de colonnes
        self.hauteur = len(plan)                          # Nombre de lignes
        self.historique = []          # États précédents, pour annuler
        self.coups = 0                # Compteur de déplacements
        self.gagne = False            # Le niveau n'est pas encore réussi
        self.limite = COUPS_MIN[self.numero] + MARGE  # Limite de coups
        self.perdu = False            # Pas encore de game over

    def deplacer(self, dx, dy):  # dx, dy = direction (-1, 0 ou 1)
        x, y = self.joueur                  # Position actuelle
        devant = (x + dx, y + dy)           # Case visée
        if devant in self.murs:             # Un mur bloque
            return                          # On ne fait rien
        caisses_avant = set(self.caisses)   # Copie, pour pouvoir annuler
        if devant in self.caisses:          # Une caisse est devant nous
            derriere = (x + 2 * dx, y + 2 * dy)  # Case après la caisse
            if derriere in self.murs or derriere in self.caisses:
                return                      # Impossible de la pousser
            self.caisses.remove(devant)     # La caisse quitte sa case
            self.caisses.add(derriere)      # et arrive sur la suivante
        self.historique.append((self.joueur, caisses_avant))  # Mémorise
        self.joueur = devant                # Le joueur avance
        self.coups += 1                     # Un coup de plus
        self.gagne = self.caisses == self.cibles  # Toutes les caisses placées ?
        # Perdu si la limite est atteinte sans avoir gagné
        self.perdu = not self.gagne and self.coups >= self.limite

    def annuler(self):  # Revient un coup en arrière
        if self.historique:                 # S'il y a quelque chose à annuler
            self.joueur, self.caisses = self.historique.pop()  # Restaure
            # Le compteur ne baisse pas : un coup joué reste compté

    def appui(self, touche):  # Vrai à l'appui, puis répété si maintenu
        return pyxel.btnp(touche, hold=12, repeat=6)

    def update(self):  # Logique : appelée environ 30 fois par seconde
        if self.perdu:                      # Game over
            if pyxel.btnp(pyxel.KEY_RETURN):  # Entrée : retour au début
                self.numero = 0             # Premier niveau
                self.charger_niveau()
            return                          # Tout le reste est bloqué
        if pyxel.btnp(pyxel.KEY_R):         # R : recommencer le niveau
            self.charger_niveau()
        if self.gagne:                      # Niveau terminé
            if pyxel.btnp(pyxel.KEY_RETURN):  # Entrée : niveau suivant
                self.numero = (self.numero + 1) % len(NIVEAUX)  # % = boucle
                self.charger_niveau()
            return                          # On bloque les déplacements
        if pyxel.btnp(pyxel.KEY_BACKSPACE):  # Retour arrière : annuler
            self.annuler()
            self.coups -= 1
        elif self.appui(pyxel.KEY_UP):      # Haut : y diminue
            self.deplacer(0, -1)
        elif self.appui(pyxel.KEY_DOWN):    # Bas : y augmente
            self.deplacer(0, 1)
        elif self.appui(pyxel.KEY_LEFT):    # Gauche : x diminue
            self.deplacer(-1, 0)
        elif self.appui(pyxel.KEY_RIGHT):   # Droite : x augmente
            self.deplacer(1, 0)

    def dessiner(self, px, py, u):  # Copie un dessin à l'écran
        # position écran, banque 0, position (u, 0) dans la banque,
        # taille 16 x 16, couleur 14 transparente
        pyxel.blt(px, py, 0, u, 0, TAILLE, TAILLE, 14)

    def draw(self):  # Affichage : redessine tout l'écran
        pyxel.cls(0)                        # Efface l'écran en noir
        # Marges pour centrer le niveau
        ox = (LARGEUR - self.largeur * TAILLE) // 2
        oy = (HAUTEUR - self.hauteur * TAILLE) // 2
        for y in range(self.hauteur):       # Parcourt les lignes
            for x in range(self.largeur):   # Parcourt les colonnes
                px = ox + x * TAILLE        # Case -> pixels (horizontal)
                py = oy + y * TAILLE        # Case -> pixels (vertical)
                case = (x, y)
                if case in self.murs:       # Mur
                    self.dessiner(px, py, MUR)
                    continue                # Rien d'autre sur un mur
                self.dessiner(px, py, SOL)  # Le sol d'abord
                if case in self.cibles:     # Puis la cible
                    self.dessiner(px, py, CIBLE)
                if case in self.caisses:    # Puis la caisse
                    image = CAISSE_PLACEE if case in self.cibles else CAISSE
                    self.dessiner(px, py, image)
                if case == self.joueur:     # Puis le joueur
                    self.dessiner(px, py, JOUEUR)
        # Texte sans accents : la police de Pyxel ne les affiche pas
        pyxel.text(4, 4, f"NIVEAU {self.numero + 1}  COUPS {self.coups}/{self.limite}", 7)
        pyxel.text(4, HAUTEUR - 9, "R:RECOMMENCER RETOUR:ANNULER", 6)
        if self.perdu:                      # Message de défaite
            pyxel.text(34, 14, "GAME OVER ! APPUIE SUR ENTREE", 8)
        if self.gagne:                      # Message de victoire
            pyxel.text(42, 14, "BRAVO ! APPUIE SUR ENTREE", pyxel.frame_count % 15 + 1)

Sokoban() 
