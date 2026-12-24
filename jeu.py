"""
TP Le Labyrinthe hanté — le jeu (fichier fourni, rien à modifier).
=================================================================

Lancer :   python jeu.py                     (carte par défaut : cartes/manoir.txt)
           python jeu.py cartes/marais.txt

But : ramasser toutes les pièces puis atteindre la sortie sans être attrapé.
Chaque fantôme utilise un algorithme différent de algos.py :
    rouge  = BFS      (ignore les coûts du terrain)
    orange = Dijkstra
    violet = A*

Touches :
    Flèches / ZQSD   se déplacer (la boue et l'eau ralentissent tout le monde)
    E                afficher / masquer les cases explorées par les fantômes
    C                MODE COURSE : les 3 algorithmes cherchent le joueur côte à côte
    Espace           (mode course) relancer l'animation
    H                A* avec heuristique gonflée (poids 3) ou normale (poids 1)
    P                pause
    R                recommencer
    Échap            quitter
"""

import sys
import time
import pygame

import algos
from carte import charger_carte

TAILLE = 32                 # taille d'une case en pixels
HAUTEUR_HUD = 84
DELAI_JOUEUR = 110          # ms par unité de coût de terrain
DELAI_FANTOME = 230
ATTENTE_DEPART = 2000       # ms avant que les fantômes ne bougent
VITESSE_COURSE = 2          # cases explorées affichées par image en mode course

COULEURS_TERRAIN = {
    '#': (40, 38, 60),
    '.': (205, 200, 185),
    'h': (140, 190, 110),
    'b': (140, 105, 70),
    '~': (80, 140, 210),
}
COULEURS_ALGO = {
    'BFS': (220, 50, 50),
    'Dijkstra': (240, 150, 30),
    'A*': (150, 70, 210),
}
ORDRE_ALGOS = ['BFS', 'Dijkstra', 'A*']


class Fantome:
    def __init__(self, case, nom_algo):
        self.case = case
        self.nom_algo = nom_algo
        self.chemin = []
        self.explores = []
        self.prochain_pas = 0
        self.stats = None            # (noeuds explorés, coût, temps en ms)
        self.erreur = None


class Jeu:
    def __init__(self, fichier):
        self.fichier = fichier
        pygame.init()
        pygame.display.set_caption("Le Labyrinthe hanté — Dijkstra & A*")
        grille, _ = charger_carte(fichier)
        self.lignes, self.colonnes = len(grille), len(grille[0])
        self.ecran = pygame.display.set_mode(
            (self.colonnes * TAILLE, self.lignes * TAILLE + HAUTEUR_HUD))
        self.police = pygame.font.SysFont(None, 22)
        self.grande_police = pygame.font.SysFont(None, 56)
        self.horloge = pygame.time.Clock()
        self.poids_astar = 1.0
        self.voir_explores = False
        self.reinitialiser()

    # ------------------------------------------------------------------ état
    def reinitialiser(self):
        self.grille, infos = charger_carte(self.fichier)
        self.joueur = infos['joueur']
        self.sortie = infos['sortie']
        self.pieces = set(infos['pieces'])
        self.nb_pieces = len(self.pieces)
        self.fantomes = [Fantome(c, ORDRE_ALGOS[i % 3])
                         for i, c in enumerate(infos['fantomes'])]
        self.t0 = pygame.time.get_ticks()
        self.prochain_mvt_joueur = 0
        self.etat = 'jeu'            # 'jeu', 'gagne', 'perdu', 'pause', 'course'
        self.course = None
        self.derniere_case_joueur = None

    def lancer_algo(self, nom, depart, arrivee):
        """Appelle l'algorithme de l'étudiant et mesure son temps."""
        fonction = algos.ALGORITHMES[nom]
        debut = time.perf_counter()
        if nom == 'A*':
            res = fonction(self.grille, depart, arrivee, poids=self.poids_astar)
        else:
            res = fonction(self.grille, depart, arrivee)
        ms = (time.perf_counter() - debut) * 1000
        return res, ms

    # -------------------------------------------------------------- fantômes
    def recalculer(self, f):
        try:
            res, ms = self.lancer_algo(f.nom_algo, f.case, self.joueur)
            f.chemin = list(res.chemin)
            f.explores = list(res.explores)
            f.stats = (len(res.explores), res.cout, ms)
            f.erreur = None
        except NotImplementedError as e:
            f.chemin, f.explores, f.stats = [], [], None
            f.erreur = str(e) or f"{f.nom_algo} à implémenter"

    def mettre_a_jour_fantomes(self, maintenant):
        changement = self.joueur != self.derniere_case_joueur
        self.derniere_case_joueur = self.joueur
        for f in self.fantomes:
            if changement or not f.chemin:
                self.recalculer(f)
            if maintenant - self.t0 < ATTENTE_DEPART or maintenant < f.prochain_pas:
                continue
            if len(f.chemin) >= 2 and f.chemin[0] == f.case:
                f.case = f.chemin[1]
                f.chemin = f.chemin[1:]
                f.prochain_pas = maintenant + DELAI_FANTOME * algos.COUTS[
                    self.grille[f.case[0]][f.case[1]]]
            if f.case == self.joueur:
                self.etat = 'perdu'

    # ---------------------------------------------------------------- joueur
    def mettre_a_jour_joueur(self, maintenant):
        if maintenant < self.prochain_mvt_joueur:
            return
        touches = pygame.key.get_pressed()
        dl = dc = 0
        if touches[pygame.K_UP] or touches[pygame.K_z] or touches[pygame.K_w]:
            dl = -1
        elif touches[pygame.K_DOWN] or touches[pygame.K_s]:
            dl = 1
        elif touches[pygame.K_LEFT] or touches[pygame.K_q] or touches[pygame.K_a]:
            dc = -1
        elif touches[pygame.K_RIGHT] or touches[pygame.K_d]:
            dc = 1
        if dl == dc == 0:
            return
        l, c = self.joueur[0] + dl, self.joueur[1] + dc
        if self.grille[l][c] == '#':
            return
        self.joueur = (l, c)
        self.prochain_mvt_joueur = maintenant + DELAI_JOUEUR * algos.COUTS[self.grille[l][c]]
        self.pieces.discard(self.joueur)
        if self.joueur == self.sortie and not self.pieces:
            self.etat = 'gagne'
        if any(f.case == self.joueur for f in self.fantomes):
            self.etat = 'perdu'

    # ---------------------------------------------------------- mode course
    def demarrer_course(self):
        depart = self.fantomes[0].case if self.fantomes else self.sortie
        resultats = []
        for nom in ORDRE_ALGOS:
            try:
                res, ms = self.lancer_algo(nom, depart, self.joueur)
                resultats.append((nom, res, ms, None))
            except NotImplementedError as e:
                resultats.append((nom, None, 0, str(e) or "à implémenter"))
        self.course = {'depart': depart, 'arrivee': self.joueur,
                       'resultats': resultats, 'k': 0}
        self.etat = 'course'

    # -------------------------------------------------------------- dessin
    def dessiner_grille(self, x0, y0, t, explores=None, chemins=None, entites=True):
        for i in range(self.lignes):
            for j in range(self.colonnes):
                couleur = COULEURS_TERRAIN[self.grille[i][j]]
                pygame.draw.rect(self.ecran, couleur, (x0 + j * t, y0 + i * t, t, t))
        if explores:
            voile = pygame.Surface((t, t), pygame.SRCALPHA)
            for couleur, cases in explores:
                voile.fill((*couleur, 90))
                for (i, j) in cases:
                    self.ecran.blit(voile, (x0 + j * t, y0 + i * t))
        if chemins:
            for couleur, chemin in chemins:
                if len(chemin) >= 2:
                    pts = [(x0 + j * t + t // 2, y0 + i * t + t // 2) for i, j in chemin]
                    pygame.draw.lines(self.ecran, couleur, False, pts, max(2, t // 6))
        if not entites:
            return
        for (i, j) in self.pieces:
            pygame.draw.circle(self.ecran, (250, 210, 40),
                               (x0 + j * t + t // 2, y0 + i * t + t // 2), t // 4)
        si, sj = self.sortie
        couleur_sortie = (40, 200, 90) if not self.pieces else (90, 90, 90)
        pygame.draw.rect(self.ecran, couleur_sortie, (x0 + sj * t + 3, y0 + si * t + 3, t - 6, t - 6), 4)
        for f in self.fantomes:
            self.dessiner_fantome(x0, y0, t, f.case, COULEURS_ALGO[f.nom_algo])
        pi, pj = self.joueur
        pygame.draw.circle(self.ecran, (30, 90, 230),
                           (x0 + pj * t + t // 2, y0 + pi * t + t // 2), t // 2 - 3)

    def dessiner_fantome(self, x0, y0, t, case, couleur):
        i, j = case
        x, y = x0 + j * t, y0 + i * t
        pygame.draw.circle(self.ecran, couleur, (x + t // 2, y + t // 2 - 2), t // 2 - 4)
        pygame.draw.rect(self.ecran, couleur, (x + 4, y + t // 2 - 2, t - 8, t // 2 - 2))
        for k in range(3):
            pygame.draw.circle(self.ecran, (0, 0, 0), (x + 4 + (t - 8) * (2 * k + 1) // 6, y + t - 4), 2)
        pygame.draw.circle(self.ecran, (255, 255, 255), (x + t // 3, y + t // 2 - 4), 3)
        pygame.draw.circle(self.ecran, (255, 255, 255), (x + 2 * t // 3, y + t // 2 - 4), 3)

    def texte(self, s, x, y, couleur=(235, 235, 235), police=None):
        img = (police or self.police).render(s, True, couleur)
        self.ecran.blit(img, (x, y))

    def dessiner_hud(self):
        y = self.lignes * TAILLE
        pygame.draw.rect(self.ecran, (20, 20, 30), (0, y, self.ecran.get_width(), HAUTEUR_HUD))
        self.texte(f"Pièces : {self.nb_pieces - len(self.pieces)}/{self.nb_pieces}   "
                   f"A* poids : {self.poids_astar:g} (H)   E : explorations   C : course   R : rejouer",
                   8, y + 6)
        x = 8
        for f in self.fantomes:
            couleur = COULEURS_ALGO[f.nom_algo]
            if f.erreur:
                s = f"{f.nom_algo} : {f.erreur}"
            elif f.stats:
                n, c, ms = f.stats
                s = f"{f.nom_algo} : {n} nœuds, coût {c:g}, {ms:.2f} ms"
            else:
                s = f"{f.nom_algo} : -"
            self.texte(s, x, y + 32, couleur)
            x += self.ecran.get_width() // 3
        if self.etat == 'pause':
            self.texte("PAUSE (P)", 8, y + 58, (250, 210, 40))

    def dessiner_course(self):
        self.ecran.fill((20, 20, 30))
        c = self.course
        marge = 12
        t = max(4, (self.ecran.get_width() - 4 * marge) // (3 * self.colonnes))
        largeur = t * self.colonnes
        termines = []
        for idx, (nom, res, ms, err) in enumerate(c['resultats']):
            x0 = marge + idx * (largeur + marge)
            y0 = 50
            couleur = COULEURS_ALGO[nom]
            self.texte(nom if nom != 'A*' else f"A* (poids {self.poids_astar:g})", x0, 20, couleur,
                       pygame.font.SysFont(None, 30))
            if err:
                self.dessiner_grille(x0, y0, t, entites=False)
                self.texte(err, x0, y0 + t * self.lignes + 10, (250, 120, 120))
                continue
            k = min(c['k'], len(res.explores))
            fini = k >= len(res.explores)
            chemins = [(couleur, res.chemin)] if fini else None
            self.dessiner_grille(x0, y0, t, explores=[(couleur, res.explores[:k])],
                                 chemins=chemins, entites=False)
            for case, coul in ((c['depart'], couleur), (c['arrivee'], (30, 90, 230))):
                pygame.draw.circle(self.ecran, coul,
                                   (x0 + case[1] * t + t // 2, y0 + case[0] * t + t // 2), t)
            yt = y0 + t * self.lignes + 10
            self.texte(f"Nœuds explorés : {k}", x0, yt)
            if fini:
                termines.append((len(res.explores), nom))
                self.texte(f"Coût du chemin : {res.cout:g}", x0, yt + 22)
                self.texte(f"Longueur : {len(res.chemin)} cases", x0, yt + 44)
                self.texte(f"Temps : {ms:.2f} ms", x0, yt + 66)
        if termines:
            n, nom = min(termines)
            self.texte(f"Premier arrivé : {nom} ({n} nœuds)", marge,
                       self.ecran.get_height() - 70, (250, 210, 40), pygame.font.SysFont(None, 36))
        self.texte("Espace : relancer    C : retour au jeu    H : poids de A*", marge,
                   self.ecran.get_height() - 30)

    def dessiner(self):
        if self.etat == 'course':
            self.dessiner_course()
            return
        self.ecran.fill((0, 0, 0))
        explores = None
        if self.voir_explores:
            explores = [(COULEURS_ALGO[f.nom_algo], f.explores) for f in self.fantomes]
        chemins = [(COULEURS_ALGO[f.nom_algo], f.chemin) for f in self.fantomes] if self.voir_explores else None
        self.dessiner_grille(0, 0, TAILLE, explores, chemins)
        self.dessiner_hud()
        if self.etat in ('gagne', 'perdu'):
            msg = "GAGNÉ !" if self.etat == 'gagne' else "ATTRAPÉ !"
            img = self.grande_police.render(msg + "  (R pour rejouer)", True, (255, 255, 255))
            fond = pygame.Surface((img.get_width() + 40, img.get_height() + 30), pygame.SRCALPHA)
            fond.fill((0, 0, 0, 180))
            cx = (self.ecran.get_width() - fond.get_width()) // 2
            cy = (self.lignes * TAILLE - fond.get_height()) // 2
            self.ecran.blit(fond, (cx, cy))
            self.ecran.blit(img, (cx + 20, cy + 15))

    # -------------------------------------------------------------- boucle
    def gerer_evenement(self, ev):
        if ev.type == pygame.QUIT:
            return False
        if ev.type != pygame.KEYDOWN:
            return True
        if ev.key == pygame.K_ESCAPE:
            return False
        if ev.key == pygame.K_r:
            self.reinitialiser()
        elif ev.key == pygame.K_e:
            self.voir_explores = not self.voir_explores
        elif ev.key == pygame.K_h:
            self.poids_astar = 3.0 if self.poids_astar == 1.0 else 1.0
            for f in self.fantomes:
                self.recalculer(f)
            if self.etat == 'course':
                self.demarrer_course()
        elif ev.key == pygame.K_c:
            if self.etat == 'course':
                self.etat = 'jeu'
                self.prochain_mvt_joueur = pygame.time.get_ticks() + 300
            elif self.etat in ('jeu', 'pause'):
                self.demarrer_course()
        elif ev.key == pygame.K_SPACE and self.etat == 'course':
            self.course['k'] = 0
        elif ev.key == pygame.K_p and self.etat in ('jeu', 'pause'):
            self.etat = 'pause' if self.etat == 'jeu' else 'jeu'
        return True

    def tour(self):
        maintenant = pygame.time.get_ticks()
        if self.etat == 'jeu':
            self.mettre_a_jour_joueur(maintenant)
            if self.etat == 'jeu':
                self.mettre_a_jour_fantomes(maintenant)
        elif self.etat == 'course':
            self.course['k'] += VITESSE_COURSE
        self.dessiner()
        pygame.display.flip()

    def lancer(self):
        continuer = True
        while continuer:
            for ev in pygame.event.get():
                continuer = self.gerer_evenement(ev) and continuer
            self.tour()
            self.horloge.tick(60)
        pygame.quit()


if __name__ == '__main__':
    fichier = sys.argv[1] if len(sys.argv) > 1 else 'cartes/manoir.txt'
    Jeu(fichier).lancer()
