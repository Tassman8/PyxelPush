Sokoban

Groupe: ce projet a été réalisé par un groupe de 3 personnes : Nakim Mohamed, Mayira Achouri et Nasser Ali.

Description: notre projet est une version du jeu Sokoban, développée en Python avec la bibliothèque Pyxel. Le joueur doit pousser chaque caisse sur une cible. Il peut seulement pousser les caisses, pas les tirer, et il ne peut en pousser qu'une à la fois. Le jeu contient trois niveaux. Chacun a une limite de coups : si le joueur dépasse de 10 coups le nombre minimum nécessaire pour résoudre le niveau, c'est le game over et le jeu revient au premier niveau.

Démarrage: il faut avoir installé Pyxel (`pip install pyxel`). Il suffit ensuite de placer `sokoban.py` et `sokoban.pyxres` (qui contient les graphismes) dans le même dossier, puis de lancer le fichier `sokoban.py`.

Commandes: les flèches directionnelles déplacent le joueur et poussent les caisses. La touche Retour arrière annule le dernier mouvement, sans rendre le coup au compteur. R recommence le niveau. Entrée passe au niveau suivant après une victoire, ou relance le jeu depuis le premier niveau après un game over.

Représentation interne des niveaux: nous utilisons deux représentations successives.

1. *Le niveau écrit en texte.* Dans la liste `NIVEAUX`, chaque niveau est une liste de chaînes de caractères, où chaque caractère représente une case : `#` mur, `.` cible, `$` caisse, `@` joueur, `*` caisse sur une cible, `+` joueur sur une cible, espace pour le sol. La position d'un caractère dans la chaîne donne ses coordonnées : le numéro de la chaîne est `y` (la ligne) et la place du caractère est `x` (la colonne). Cette forme permet de dessiner un niveau directement dans le code, ce qui le rend facile à lire et à modifier.

2. *Les données du jeu.* Au chargement d'un niveau, la fonction `charger_niveau` parcourt ce texte et le convertit en trois ensembles (`set`) de coordonnées `(x, y)` : `self.murs`, `self.cibles` et `self.caisses`, ainsi qu'un couple `self.joueur`. C'est cette représentation interne que le jeu manipule. Un ensemble permet de vérifier très rapidement si une case contient un mur ou une caisse, ce qui sert à valider les déplacements. Pousser une caisse revient simplement à modifier l'ensemble `self.caisses`, et le niveau est gagné lorsque `self.caisses == self.cibles`.

Pour le rendu, le programme parcourt ensuite la grille et affiche, case par case, des images de 16 × 16 pixels stockées dans `sokoban.pyxres`.
