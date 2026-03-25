# Bac Informatique 2019 — Pinecone ingestion (Q/A pairs)

**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Déclaration et analyse d'algorithme (4 points)

**Q1 :** Ci-dessous des extraits de propositions de tableaux de déclaration des objets utilisés. La déclaration correspondant à l'algorithme **Inconnu** est (V ou F) ?

```
0) Début Inconnu
1) Lire (C1)
2) Lire (C2)
3) C3 ← 0
   Pour i de 1 à Long(C2) faire
     Si (Majus(C2[i]) = Majus(C1))
       Alors C3 ← C3 + 1
     Fin si
   Fin pour
4) Ecrire (C3)
5) Fin Inconnu
```

- Proposition 1 : C1: Chaîne, C2: Chaîne, C3: Entier
- Proposition 2 : C1: Caractère, C2: Caractère, C3: Entier
- Proposition 3 : C1: Chaîne, C2: Caractère, C3: Réel
- Proposition 4 : C1: Caractère, C2: Chaîne, C3: Entier

**A1 :**

- Proposition 1 : F — C1 est un Caractère, pas une Chaîne.
- Proposition 2 : F — C2 est une Chaîne (on boucle sur Long(C2)), pas un Caractère.
- Proposition 3 : F — C1 est Caractère, C3 est Entier (compteur), pas Réel.
- Proposition 4 : V — C1: Caractère, C2: Chaîne, C3: Entier est la déclaration correcte.

---

**Q2 :** Quel est le rôle de l'algorithme **Inconnu** ?

**A2 :**
L'algorithme **Inconnu** compte le nombre d'occurrences du caractère C1 (sans distinction de casse) dans la chaîne C2 et affiche ce nombre.

---

**Q3 :** Donner la trace d'exécution de l'algorithme **Inconnu** pour C1 = 'b' et C2 = "Bac BAC bac".

**A3 :**

| i | C2[i] | Majus(C2[i]) | Majus(C1) | Condition | C3 |
|---|-------|----------------|-----------|-----------|-----|
| 1 | 'B'   | 'B'            | 'B'       | Vrai      | 1   |
| 2 | 'a'   | 'A'            | 'B'       | Faux      | 1   |
| 3 | 'c'   | 'C'            | 'B'       | Faux      | 1   |
| 4 | ' '   | ' '            | 'B'       | Faux      | 1   |
| 5 | 'B'   | 'B'            | 'B'       | Vrai      | 2   |
| 6 | 'A'   | 'A'            | 'B'       | Faux      | 2   |
| 7 | 'C'   | 'C'            | 'B'       | Faux      | 2   |
| 8 | ' '   | ' '            | 'B'       | Faux      | 2   |
| 9 | 'b'   | 'B'            | 'B'       | Vrai      | 3   |
| 10| 'a'   | 'A'            | 'B'       | Faux      | 3   |
| 11| 'c'   | 'C'            | 'B'       | Faux      | 3   |

Résultat affiché : **3**

---

**Q4 :** Transformer l'algorithme **Inconnu** en une fonction **FNInconnu** qui retourne C3.

**A4 :**

```
0) Def FN FNInconnu(C1 : Caractère ; C2 : Chaîne) : Entier
   | C3 : Entier
   | i  : Entier
1) C3 ← 0
2) Pour i de 1 à Long(C2) faire
     Si (Majus(C2[i]) = Majus(C1))
       Alors C3 ← C3 + 1
     Fin si
   Fin pour
3) FNInconnu ← C3
4) Fin FNInconnu
```

---

## Exercice 2 — Tableaux et tri (4 points)

**Q5 :** Soient T un tableau d'entiers déclaré : `T : Tableau[1..8] d'Entier` et l'algorithme de tri suivant. Donner la valeur du tableau T après chaque passage de la boucle externe.

```
Pour i de 1 à 7 faire
  Pour j de i+1 à 8 faire
    Si T[j] < T[i]
      Alors
        Tmp ← T[i]
        T[i] ← T[j]
        T[j] ← Tmp
    Fin Si
  Fin Pour
Fin Pour
```

T initial : [5, 3, 8, 1, 9, 2, 7, 4]

**A5 :**

| Passage i | Tableau T après le passage |
|-----------|---------------------------|
| i=1       | [1, 5, 8, 3, 9, 2, 7, 4] |
| i=2       | [1, 2, 8, 5, 9, 3, 7, 4] |
| i=3       | [1, 2, 3, 8, 9, 5, 7, 4] |
| i=4       | [1, 2, 3, 4, 9, 8, 7, 5] |
| i=5       | [1, 2, 3, 4, 5, 9, 8, 7] |
| i=6       | [1, 2, 3, 4, 5, 7, 9, 8] |
| i=7       | [1, 2, 3, 4, 5, 7, 8, 9] |

Il s'agit d'un tri par **sélection du minimum** (tri par insertion directe). Tableau final trié par ordre croissant.

---

**Q6 :** Quel est le nom de cet algorithme de tri ? Quelle est sa complexité en nombre de comparaisons pour n éléments ?

**A6 :**
Il s'agit du **tri par sélection** (tri par sélection du minimum). Sa complexité est de **n(n-1)/2** comparaisons, soit **O(n²)**.

---

**Q7 :** Modifier l'algorithme pour trier par ordre **décroissant**.

**A7 :**
Changer `Si T[j] < T[i]` en `Si T[j] > T[i]` :

```
Pour i de 1 à 7 faire
  Pour j de i+1 à 8 faire
    Si T[j] > T[i]
      Alors
        Tmp ← T[i]
        T[i] ← T[j]
        T[j] ← Tmp
    Fin Si
  Fin Pour
Fin Pour
```

---

## Problème — Gestion d'un tournoi (12 points)

**Q8 :** Le programme doit gérer un tournoi de N joueurs (5 ≤ N ≤ 20). Saisir les noms et les scores, calculer le classement et afficher les résultats. Analyser le problème en décomposant en modules (analyse descendante). Dresser le TDOG.

**A8 :**

**Analyse descendante :**

```
Tournoi
├── Saisie(N, TNoms, TScores)       : saisir N, noms et scores
├── Classement(N, TNoms, TScores)   : trier par scores décroissants
└── Affichage(N, TNoms, TScores)    : afficher le classement
```

**TDOG (Tableau de Description des Objets Globaux) :**

| Objet    | Type                        | Rôle                             |
|----------|-----------------------------|----------------------------------|
| N        | Entier                      | Nombre de joueurs                |
| TNoms    | Tableau[1..20] de Chaîne   | Noms des joueurs                 |
| TScores  | Tableau[1..20] de Réel     | Scores des joueurs               |

---

**Q9 :** Écrire l'algorithme du module **Saisie** (saisir N avec 5 ≤ N ≤ 20, puis les noms et scores de chaque joueur ; score dans [0..100]).

**A9 :**

```
0) Def Proc Saisie(Var N : Entier ; Var TNoms : Tableau[1..20] de Chaîne ;
                   Var TScores : Tableau[1..20] de Réel)
   | i : Entier
1) Répéter
     Ecrire("Entrer le nombre de joueurs (5 à 20) : ")
     Lire(N)
   Jusqu'à (N >= 5) et (N <= 20)
2) Pour i de 1 à N faire
     Ecrire("Nom du joueur ", i, " : ")
     Lire(TNoms[i])
     Répéter
       Ecrire("Score du joueur ", i, " (0 à 100) : ")
       Lire(TScores[i])
     Jusqu'à (TScores[i] >= 0) et (TScores[i] <= 100)
   Fin pour
3) Fin Saisie
```

---

**Q10 :** Écrire l'algorithme du module **Classement** (tri par sélection du maximum sur TScores, avec permutation simultanée de TNoms).

**A10 :**

```
0) Def Proc Classement(N : Entier ; Var TNoms : Tableau[1..20] de Chaîne ;
                        Var TScores : Tableau[1..20] de Réel)
   | i, j, PosMax : Entier
   | TmpScore : Réel
   | TmpNom   : Chaîne
1) Pour i de 1 à N-1 faire
     PosMax ← i
     Pour j de i+1 à N faire
       Si TScores[j] > TScores[PosMax]
         Alors PosMax ← j
       Fin Si
     Fin Pour
     Si PosMax ≠ i Alors
       TmpScore       ← TScores[i]
       TScores[i]     ← TScores[PosMax]
       TScores[PosMax] ← TmpScore
       TmpNom         ← TNoms[i]
       TNoms[i]       ← TNoms[PosMax]
       TNoms[PosMax]  ← TmpNom
     Fin Si
   Fin Pour
2) Fin Classement
```

---

**Q11 :** Écrire l'algorithme du module **Affichage** (afficher le classement avec gestion des ex-æquo : même rang si même score).

**A11 :**

```
0) Def Proc Affichage(N : Entier ; TNoms : Tableau[1..20] de Chaîne ;
                      TScores : Tableau[1..20] de Réel)
   | i, Rang : Entier
1) Rang ← 1
   Pour i de 1 à N faire
     Si (i > 1) et (TScores[i] < TScores[i-1])
       Alors Rang ← i
     Fin Si
     Ecrire("Rang ", Rang, " : ", TNoms[i], " — ", TScores[i], " pts")
   Fin Pour
2) Fin Affichage
```

---

**Q12 :** Écrire le programme principal **Tournoi** qui appelle les trois modules.

**A12 :**

```
0) Début Tournoi
   | N : Entier
   | TNoms   : Tableau[1..20] de Chaîne
   | TScores : Tableau[1..20] de Réel
1) Saisie(N, TNoms, TScores)
2) Classement(N, TNoms, TScores)
3) Affichage(N, TNoms, TScores)
4) Fin Tournoi
```
