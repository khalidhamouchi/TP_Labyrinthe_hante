"""
TP Le Labyrinthe hanté — banc d'essai « course entre algorithmes » (fichier fourni).
===================================================================================

Lance chaque algorithme sur les mêmes paires (départ, arrivée) tirées au hasard,
sur les cartes du jeu et sur de grandes cartes générées, puis affiche un tableau.

    python course.py              # toutes les tailles
    python course.py 50           # seulement 50 paires par carte (plus rapide)
"""

import random
import sys
import time

import algos
from carte import charger_carte, generer_carte, cases_libres

CONCURRENTS = [
    ('BFS', lambda g, d, a: algos.bfs(g, d, a)),
    ('Dijkstra', lambda g, d, a: algos.dijkstra(g, d, a)),
    ('A* (poids 1)', lambda g, d, a: algos.astar(g, d, a, poids=1.0)),
    ('A* (poids 3)', lambda g, d, a: algos.astar(g, d, a, poids=3.0)),
]


def paires_aleatoires(grille, n, graine):
    rnd = random.Random(graine)
    libres = cases_libres(grille)
    paires = []
    while len(paires) < n:
        d, a = rnd.choice(libres), rnd.choice(libres)
        if d != a and algos.bfs(grille, d, a).chemin:   # on garde les paires reliées
            paires.append((d, a))
    return paires


def evaluer(nom_carte, grille, n):
    paires = paires_aleatoires(grille, n, graine=42)
    optimum = [algos.dijkstra(grille, d, a).cout for d, a in paires]
    print(f"\n=== {nom_carte} ({len(grille)}x{len(grille[0])}), {n} trajets ===")
    print(f"{'Algorithme':<14}{'nœuds moy.':>12}{'coût moy.':>12}{'% optimal':>12}{'temps moy.':>14}")
    for nom, f in CONCURRENTS:
        noeuds = couts = optimaux = 0
        debut = time.perf_counter()
        try:
            for (d, a), opt in zip(paires, optimum):
                r = f(grille, d, a)
                noeuds += len(r.explores)
                couts += r.cout
                optimaux += abs(r.cout - opt) < 1e-9
        except NotImplementedError as e:
            print(f"{nom:<14}  {e}")
            continue
        ms = (time.perf_counter() - debut) * 1000 / n
        print(f"{nom:<14}{noeuds / n:>12.0f}{couts / n:>12.1f}{100 * optimaux / n:>11.0f}%{ms:>11.2f} ms")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    try:
        g = generer_carte(10, 10)
        algos.bfs(g, (1, 1), (8, 8))
        algos.dijkstra(g, (1, 1), (8, 8))
    except NotImplementedError:
        print("La course a besoin de bfs() et dijkstra() : terminez d'abord les parties 1 et 2.")
        return
    for fichier in ('cartes/manoir.txt', 'cartes/marais.txt'):
        grille, _ = charger_carte(fichier)
        evaluer(fichier, grille, n)
    for taille in (50, 150):
        evaluer(f"carte générée {taille}x{taille}", generer_carte(taille, taille, graine=7), max(20, n // 4))


if __name__ == '__main__':
    main()
