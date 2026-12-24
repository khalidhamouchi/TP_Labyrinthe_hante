# Rapport de TP — Le Labyrinthe hanté (Dijkstra & A\*)

**Auteur :** `khalidhamouchi`  
**Dépôt GitHub :** https://github.com/khalidhamouchi/TP_Labyrinthe_hante  
**Langage :** Python 3.8+ (testé avec Python 3.15.0 et `pygame-ce 2.5.9`)

---

## 1. Objectif et respect des consignes

Le but de ce TP est d'implémenter trois algorithmes de plus court chemin — **BFS**, **Dijkstra** et **A\*** — dans une grille pondérée représentant un labyrinthe hanté :

| Symbole | Terrain | Coût d'entrée |
| :---: | :--- | :---: |
| `#` | Mur | Infranchissable |
| `.` | Sol (et `P`, `F`, `S`, `o`) | 1 |
| `h` | Herbe | 2 |
| `b` | Boue | 5 |
| `~` | Eau | 10 |

Le coût d'un chemin `[c0, c1, ..., cn]` correspond à la somme des coûts des cases dans lesquelles on entre : `cout(c1) + ... + cout(cn)`.

**Conformité aux consignes :** parmi les fichiers de code fournis, **seul [`algos.py`](algos.py) a été modifié**. Les fichiers `carte.py`, `course.py`, `jeu.py`, `tests_algos.py`, `LISEZMOI.txt` et le dossier `cartes/` sont restés inchangés, de même que la table `ALGORITHMES`.  
*(Les fichiers `.gitignore` et `README.md` ont été ajoutés uniquement pour la présentation du dépôt GitHub.)*

---

## 2. Structure du dépôt

```text
TP_Labyrinthe_hante/
├── algos.py          # Seul fichier de code modifié (Parties 1, 2 et 3)
├── carte.py          # Chargement et génération des cartes (fourni)
├── course.py         # Banc d'essai comparatif (fourni)
├── jeu.py            # Interface graphique Pygame (fourni)
├── tests_algos.py    # Tests automatiques (fourni)
├── LISEZMOI.txt      # Consignes d'origine (fourni)
├── cartes/
│   ├── manoir.txt    # Carte 17×25 (fournie)
│   └── marais.txt    # Carte 17×25 (fournie)
├── .gitignore
└── README.md         # Ce rapport de travail
```

---

## 3. Travail réalisé dans `algos.py`

Toutes les fonctions sont documentées et commentées en français.

### Partie 1 — Modélisation de la grille en graphe

| Fonction | Rôle et choix d'implémentation | Complexité |
| :--- | :--- | :---: |
| `cout(grille, case)` | Renvoie le coût d'entrée dans la case via le dictionnaire `COUTS`. | $O(1)$ |
| `voisins(grille, case)` | Parcourt les 4 directions cardinales (`DIRECTIONS`), vérifie `dans_grille` avant d'indexer la grille et exclut les murs (`MUR`). | $O(1)$ |
| `reconstruire_chemin(parents, depart, arrivee)` | Remonte le dictionnaire `parents` de `arrivee` vers `depart` puis inverse la liste. Gère les cas limites (`depart == arrivee`, cible non atteinte, chaîne brisée) et détecte un éventuel cycle grâce à l'ensemble `deja_vus` (renvoie `[]`). | $O(L)$ |

### Partie 2 — Parcours en largeur (BFS) et Dijkstra

- **`bfs(grille, depart, arrivee)`** — *Temps : $O(V + E)$, Espace : $O(V)$*
  - Utilise une file FIFO (`collections.deque` : `append` / `popleft`).
  - Marque chaque case dans `visites` dès son ajout dans la file pour éviter les doublons.
  - Enregistre chaque case dans `explores` à sa sortie de la file et s'arrête dès que `arrivee` est atteinte.
  - Ignore les coûts pendant la recherche (minimise le **nombre de cases**), puis calcule le coût réel du chemin obtenu via `cout_chemin`.

- **`dijkstra(grille, depart, arrivee)`** — *Temps : $O((V + E)\log V)$, Espace : $O(V)$*
  - Utilise un tas binaire (`heapq`) stockant `(distance, case)`.
  - Maintient `dist` (meilleur coût connu depuis `depart`) et `traites` (cases définitivement fixées) afin d'ignorer les entrées obsolètes restées dans le tas.
  - S'arrête dès que `arrivee` sort du tas, garantissant le chemin de **coût minimal**.
  - Renvoie `Resultat([], explores, float('inf'))` si aucun chemin n'existe.

### Partie 3 — Heuristique et A\*

- **`manhattan(a, b)`** — *Temps : $O(1)$*
  - Calcule $|a_0 - b_0| + |a_1 - b_1|$.
  - Comme les déplacements sont en 4 directions et que le coût minimal d'une case vaut `1`, cette heuristique est **admissible** et **cohérente** (elle ne surestime jamais le coût réel restant).

- **`astar(grille, depart, arrivee, h=manhattan, poids=1.0)`** — *Temps : $O((V + E)\log V)$, Espace : $O(V)$*
  - Reprend la structure de Dijkstra avec la priorité $f(n) = g(n) + \text{poids} \times h(n, \text{arrivee})$.
  - Le tas stocke des triplets `(f, h_val, case)` : en cas d'égalité sur `f`, on privilégie la case ayant la plus petite heuristique `h_val`, ce qui réduit nettement le nombre de nœuds explorés sur les zones dégagées.
  - Renvoie bien le **coût réel** `g[arrivee]` (et non `f`), ou `float('inf')` si aucun chemin n'existe.
  - Supporte le paramètre `poids` (bonus) et une heuristique `h` personnalisée.

---

## 4. Validation et tests

### Tests unitaires officiels (`python tests_algos.py`)

```text
Partie 1 — grille et graphe
  OK      cout
  OK      voisins
  OK      reconstruire_chemin
Partie 2 — BFS et Dijkstra
  OK      bfs
  OK      dijkstra
  OK      dijkstra sans chemin
Partie 3 — A*
  OK      manhattan
  OK      astar
  OK      astar explore moins

9 OK, 0 échec(s), 0 à faire
```

### Audit complémentaire

Une batterie de 9 vérifications supplémentaires a également été validée (**9/9 réussis**) :
- `COUTS` vérifié sur tous les symboles (`.`, `h`, `b`, `~`, `P`, `F`, `S`, `o`).
- `voisins` sur une grille sans bordure de murs (bords et coins).
- Cas limites `reconstruire_chemin` (`depart == arrivee`, chaîne brisée, cycle détecté via `deja_vus` → `[]`).
- `depart == arrivee` et graphe déconnecté pour les 4 variantes (`BFS`, `Dijkstra`, `A*` poids 1 et poids 3).
- `astar` avec heuristique nulle, `poids = 0.0` et distance euclidienne (retrouve l'optimum de Dijkstra).
- Invariants vérifiés sur **150 trajets aléatoires** (`manoir`, `marais`, grille générée `35×35`) : absence de doublons dans `explores`, contiguïté des chemins, cohérence `r.cout == cout_chemin(grille, r.chemin)`, longueur `BFS ≤ Dijkstra/A*`, coût `Dijkstra == A*(1) ≤ BFS/A*(3)`.
- Intégration vérifiée dans `jeu.py` sur `cartes/manoir.txt` et `cartes/marais.txt` (mode jeu, explorations, mode course, changement de poids `H`, relance `R` et `Espace`).

---

## 5. Partie 4 — Banc d'essai et analyse (`python course.py`)

Résultats mesurés sur les 4 configurations du banc d'essai :

### `cartes/manoir.txt` (17×25, 200 trajets)
| Algorithme | Nœuds moy. | Coût moy. | % optimal | Temps moy. |
| :--- | :---: | :---: | :---: | :---: |
| BFS | 105 | 35.9 | 50 % | 0.08 ms |
| Dijkstra | 102 | 28.0 | 100 % | 0.14 ms |
| A\* (poids 1) | 62 | 28.0 | 100 % | 0.09 ms |
| A\* (poids 3) | 39 | 29.4 | 74 % | 0.06 ms |

### `cartes/marais.txt` (17×25, 200 trajets)
| Algorithme | Nœuds moy. | Coût moy. | % optimal | Temps moy. |
| :--- | :---: | :---: | :---: | :---: |
| BFS | 164 | 40.5 | 30 % | 0.13 ms |
| Dijkstra | 163 | 20.1 | 100 % | 0.25 ms |
| A\* (poids 1) | 63 | 20.1 | 100 % | 0.11 ms |
| A\* (poids 3) | 29 | 23.7 | 56 % | 0.06 ms |

### Carte générée 50×50 (50 trajets)
| Algorithme | Nœuds moy. | Coût moy. | % optimal | Temps moy. |
| :--- | :---: | :---: | :---: | :---: |
| BFS | 1055 | 143.2 | 6 % | 0.85 ms |
| Dijkstra | 991 | 59.5 | 100 % | 1.50 ms |
| A\* (poids 1) | 386 | 59.5 | 100 % | 0.65 ms |
| A\* (poids 3) | 104 | 67.9 | 26 % | 0.18 ms |

### Carte générée 150×150 (50 trajets)
| Algorithme | Nœuds moy. | Coût moy. | % optimal | Temps moy. |
| :--- | :---: | :---: | :---: | :---: |
| BFS | 9615 | 827.4 | 8 % | 10.33 ms |
| Dijkstra | 9721 | 506.1 | 100 % | 22.65 ms |
| A\* (poids 1) | 8113 | 506.1 | 100 % | 21.75 ms |
| A\* (poids 3) | 4604 | 517.5 | 34 % | 13.68 ms |

### Analyse comparative

- **BFS** est rapide et minimise le nombre de pas, mais ignore les coûts de terrain (`b` = 5, `~` = 10) : il traverse la boue et l'eau, ce qui entraîne des chemins nettement plus coûteux (seulement 6 % à 50 % d'optimalité).
- **Dijkstra** garantit **100 % d'optimalité** sur toutes les cartes, mais explore uniformément dans toutes les directions sans être guidé vers la cible.
- **A\* (`poids = 1`)** conserve **100 % d'optimalité** grâce à l'admissibilité de Manhattan tout en réduisant nettement le nombre de nœuds explorés (−39 % sur `manoir`, −61 % sur `marais` et `50×50`). Sur `150×150`, l'heuristique (basée sur un coût minimal de `1`) sous-estime fortement les larges zones de boue et d'eau, ce qui explique un gain plus modéré (−17 %).
- **A\* (`poids = 3`)** (*Weighted A\**) sacrifie la garantie d'optimalité (26 % à 74 % de trajets optimaux, avec un léger surcoût moyen) mais divise encore fortement le nombre de nœuds explorés et le temps de calcul.

---

## 6. Installation et exécution

```bash
# Installer pygame (ou pygame-ce sur Python 3.15+)
pip install pygame
# Alternative compatible Python 3.15 :
pip install pygame-ce

# Vérifier les tests automatiques
python tests_algos.py

# Lancer le jeu interactif
python jeu.py
python jeu.py cartes/marais.txt

# Lancer le banc d'essai comparatif
python course.py        # 200 trajets (manoir/marais), 50 trajets (50x50/150x150)
python course.py 50     # version plus rapide
```

### Commandes du jeu (`jeu.py`)

| Touche | Action |
| :---: | :--- |
| Flèches / `ZQSD` | Déplacer le joueur (le fantôme rouge utilise BFS, l'orange Dijkstra, le violet A\*) |
| `E` | Afficher / masquer les cases explorées et les chemins |
| `C` | Basculer vers le **mode course** (les 3 algorithmes partent du même point) ou revenir au jeu *(actif en jeu ou en pause)* |
| `Espace` | Relancer l'animation en mode course |
| `H` | Basculer le poids de A\* entre `1` (optimal) et `3` (heuristique gonflée) |
| `P` | Mettre en pause / reprendre |
| `R` | Recommencer la partie |
| `Échap` | Quitter |
