"""
TP Le Labyrinthe hanté — algorithmes de plus court chemin.
=========================================================

C'EST LE SEUL FICHIER QUE VOUS DEVEZ MODIFIER.
Remplacez chaque « raise NotImplementedError » par votre code.
Vérifiez votre travail avec :   python tests_algos.py
Puis jouez :                    python jeu.py

La carte est une grille : grille[ligne][colonne] contient un caractère.
Une case est repérée par un tuple (ligne, colonne).

    '#'  mur (infranchissable)
    '.'  sol        coût 1
    'h'  herbe      coût 2
    'b'  boue       coût 5
    '~'  eau        coût 10

Le coût d'un déplacement est le coût de la case dans laquelle on ENTRE.
Le coût d'un chemin [c0, c1, ..., cn] vaut donc cout(c1) + ... + cout(cn).
"""

import heapq
from collections import deque, namedtuple

MUR = '#'

COUTS = {
    '.': 1,
    'h': 2,
    'b': 5,
    '~': 10,
    'P': 1,
    'F': 1,
    'S': 1,
    'o': 1,
}

# Les 4 directions : haut, bas, gauche, droite.
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

# Résultat renvoyé par chaque algorithme :
#   chemin   : liste de cases de depart à arrivee (incluses), [] si aucun chemin
#   explores : liste des cases dans l'ordre où l'algorithme les a TRAITÉES
#              (sorties de la file / du tas). Sert à l'animation et aux statistiques.
#   cout     : coût total du chemin (float('inf') si aucun chemin)
# Exemple : return Resultat(chemin, explores, 12)
Resultat = namedtuple('Resultat', ['chemin', 'explores', 'cout'])


# ---------------------------------------------------------------------------
# Fonctions fournies
# ---------------------------------------------------------------------------

def cout_chemin(grille, chemin):
    """Coût total d'un chemin (fourni)."""
    if not chemin:
        return float('inf')
    return sum(cout(grille, c) for c in chemin[1:])


def dans_grille(grille, case):
    """Vrai si la case est à l'intérieur de la grille (fourni)."""
    l, c = case
    return 0 <= l < len(grille) and 0 <= c < len(grille[0])


# ---------------------------------------------------------------------------
# Partie 1 — la grille vue comme un graphe
# ---------------------------------------------------------------------------

def cout(grille, case):
    """Renvoie le coût pour ENTRER dans la case (utilisez le dictionnaire COUTS)."""
    # Une case est un tuple (ligne, colonne).
    l, c = case
    # On lit le caractère du terrain dans la grille ('.', 'h', 'b', '~', etc.)
    # puis on renvoie son coût d'entrée depuis le dictionnaire COUTS.
    return COUTS[grille[l][c]]


def voisins(grille, case):
    """Renvoie la liste des cases voisines franchissables (haut, bas, gauche, droite).

    Une voisine doit être dans la grille et ne pas être un mur.
    """
    l, c = case
    resultat = []
    # On teste les 4 déplacements autorisés (pas de diagonales).
    for dl, dc in DIRECTIONS:
        v = (l + dl, c + dc)
        # On vérifie que la case reste dans les bornes de la grille
        # avant d'accéder à grille[v[0]][v[1]], et qu'elle n'est pas un mur.
        if dans_grille(grille, v) and grille[v[0]][v[1]] != MUR:
            resultat.append(v)
    return resultat


def reconstruire_chemin(parents, depart, arrivee):
    """Reconstruit le chemin depart -> arrivee.

    parents[v] = la case d'où l'on vient quand on a atteint v.
    Renvoie [depart, ..., arrivee], ou [] si arrivee n'a jamais été atteinte.
    Indice : partez de arrivee, remontez les parents, puis inversez la liste.
    """
    # Si l'arrivée est différente du départ et n'apparaît pas dans `parents`,
    # aucun chemin ne mène jusqu'à elle.
    if arrivee != depart and arrivee not in parents:
        return []

    # On part de l'arrivée et on remonte de parent en parent jusqu'au départ.
    chemin = [arrivee]
    deja_vus = {arrivee}
    courant = arrivee
    while courant != depart:
        if courant not in parents:
            # Sécurité si la chaîne des parents est incomplète.
            return []
        courant = parents[courant]
        if courant in deja_vus:
            # Sécurité : un cycle dans `parents` provoquerait une boucle infinie.
            return []
        deja_vus.add(courant)
        chemin.append(courant)

    # La liste a été construite de arrivee vers depart : on l'inverse.
    chemin.reverse()
    return chemin


# ---------------------------------------------------------------------------
# Partie 2 — BFS et Dijkstra
# ---------------------------------------------------------------------------

def bfs(grille, depart, arrivee):
    """Parcours en largeur : trouve le chemin avec le moins de CASES (ignore les coûts).

    Utilisez une deque (file) : file.append(x) / file.popleft().
    Ajoutez chaque case à `explores` au moment où vous la sortez de la file.
    Le coût du chemin trouvé se calcule avec cout_chemin(grille, chemin).
    """
    # File FIFO (First In, First Out) : les cases sont explorées couche par couche
    # selon leur distance en nombre de pas depuis `depart`.
    file = deque([depart])
    # Ensemble des cases déjà découvertes : on marque dès l'ajout dans la file
    # pour éviter d'enfiler plusieurs fois la même case.
    visites = {depart}
    # parents[v] mémorise la case précédente permettant d'atteindre v.
    parents = {}
    # Ordre dans lequel les cases sont effectivement sorties et traitées.
    explores = []

    while file:
        # On retire la case la plus ancienne de la file.
        courant = file.popleft()
        explores.append(courant)

        # Arrêt dès qu'on atteint la cible : en BFS, le premier chemin trouvé
        # est garanti minimal en nombre de cases.
        if courant == arrivee:
            break

        for v in voisins(grille, courant):
            if v not in visites:
                visites.add(v)
                parents[v] = courant
                file.append(v)

    chemin = reconstruire_chemin(parents, depart, arrivee)
    # BFS ignore les coûts pendant la recherche, mais on calcule le coût réel
    # du chemin obtenu pour pouvoir le comparer à Dijkstra et A*.
    return Resultat(chemin, explores, cout_chemin(grille, chemin))


def dijkstra(grille, depart, arrivee):
    """Dijkstra : trouve le chemin de coût total minimal.

    Utilisez un tas binaire : heapq.heappush(tas, (distance, case)) et
    distance, case = heapq.heappop(tas).
    Attention : une même case peut être plusieurs fois dans le tas ;
    ignorez-la si elle a déjà été traitée.
    Arrêtez-vous dès que l'arrivée sort du tas.
    """
    # Tas binaire (file de priorité) trié par coût cumulé croissant : (distance, case).
    tas = [(0, depart)]
    # Meilleur coût connu depuis `depart` jusqu'à chaque case découverte.
    dist = {depart: 0}
    parents = {}
    # Cases déjà définitivement traitées (leur distance minimale est fixée).
    traites = set()
    explores = []

    while tas:
        # On extrait la case non encore traitée ayant la plus petite distance connue.
        d, courant = heapq.heappop(tas)

        # Comme heapq ne permet pas de modifier une priorité en place, une case
        # peut rester plusieurs fois dans le tas avec d'anciennes distances : on l'ignore.
        if courant in traites:
            continue

        traites.add(courant)
        explores.append(courant)

        # Dès que `arrivee` sort du tas, son coût minimal est garanti (tous les coûts > 0).
        if courant == arrivee:
            break

        # Relaxation des arêtes sortantes vers chaque voisin franchissable.
        for v in voisins(grille, courant):
            if v in traites:
                continue
            # Coût du chemin passant par `courant` pour entrer dans `v`.
            nd = d + cout(grille, v)
            if nd < dist.get(v, float('inf')):
                # On a trouvé un chemin strictement moins cher vers `v`.
                dist[v] = nd
                parents[v] = courant
                heapq.heappush(tas, (nd, v))

    chemin = reconstruire_chemin(parents, depart, arrivee)
    cout_total = dist[arrivee] if chemin else float('inf')
    return Resultat(chemin, explores, cout_total)


# ---------------------------------------------------------------------------
# Partie 3 — A*
# ---------------------------------------------------------------------------

def manhattan(a, b):
    """Distance de Manhattan entre deux cases."""
    # Somme des écarts absolus en ligne et en colonne (déplacements en 4 directions).
    # Comme le coût minimal d'une case est 1, cette heuristique ne surestime jamais
    # le coût réel restant : elle est admissible (et cohérente).
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grille, depart, arrivee, h=manhattan, poids=1.0):
    """A* : comme Dijkstra, mais le tas est trié par f(n) = g(n) + poids * h(n, arrivee).

    g(n) = coût du meilleur chemin connu de depart à n (comme dist dans Dijkstra).
    poids = 1 : heuristique normale ; poids = 3 : heuristique « gonflée » (partie bonus).
    """
    # Estimation initiale de la distance entre `depart` et `arrivee`.
    h0 = h(depart, arrivee)
    # Le tas stocke des triplets (f, h_val, case) :
    #   - f = g + poids * h_val : priorité principale de A*
    #   - h_val : critère de départage en cas d'égalité sur f (on privilégie la case
    #     la plus proche de l'arrivée, ce qui réduit fortement les nœuds explorés).
    tas = [(poids * h0, h0, depart)]
    # g[n] = coût réel du meilleur chemin connu de `depart` à `n`.
    g = {depart: 0}
    parents = {}
    traites = set()
    explores = []

    while tas:
        # On extrait la case de plus petit f(n) (et de plus petit h(n) en cas d'égalité).
        _, _, courant = heapq.heappop(tas)

        # Ignore les entrées obsolètes déjà présentes dans le tas.
        if courant in traites:
            continue

        traites.add(courant)
        explores.append(courant)

        # Arrêt dès que l'arrivée sort du tas (optimal garanti lorsque poids == 1
        # et que l'heuristique h est admissible).
        if courant == arrivee:
            break

        gc = g[courant]
        for v in voisins(grille, courant):
            if v in traites:
                continue
            # Nouveau coût réel depuis `depart` en passant par `courant`.
            ng = gc + cout(grille, v)
            if ng < g.get(v, float('inf')):
                g[v] = ng
                parents[v] = courant
                hv = h(v, arrivee)
                # Priorité f(v) = g(v) + poids * h(v, arrivee).
                # Avec poids > 1 (ex: 3), A* privilégie la direction de l'arrivée :
                # il explore moins de nœuds mais peut perdre l'optimalité.
                heapq.heappush(tas, (ng + poids * hv, hv, v))

    chemin = reconstruire_chemin(parents, depart, arrivee)
    # Important : on renvoie le coût RÉEL g[arrivee] (et non f), ou +inf si aucun chemin.
    cout_total = g[arrivee] if chemin else float('inf')
    return Resultat(chemin, explores, cout_total)


# Table utilisée par le jeu et le banc d'essai (ne pas modifier).
ALGORITHMES = {
    'BFS': bfs,
    'Dijkstra': dijkstra,
    'A*': astar,
}
