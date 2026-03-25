# Bac Informatique 2015 — Pinecone ingestion (Q/A pairs)

**Sections : Sciences de l'informatique, Mathématiques, Sciences expérimentales, Technique**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Vrai / Faux (5 points)

**Q1 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F). Un algorithme :
- a) est une suite finie d'actions permettant de résoudre un problème donné.
- b) doit obligatoirement contenir une action de boucle.
- c) peut avoir plusieurs résultats pour les mêmes données.

**A1 :**
- a) **V** — Un algorithme est par définition une suite finie et ordonnée d'actions qui permet de résoudre un problème donné.
- b) **F** — Un algorithme peut ne pas contenir de boucle (séquence linéaire simple).
- c) **F** — Pour un même jeu de données, un algorithme correct produit toujours le **même résultat** (déterminisme).

---

**Q2 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F). Un identificateur :
- a) peut commencer par le chiffre 0.
- b) peut contenir le caractère tiret bas « _ ».
- c) peut contenir des espaces.

**A2 :**
- a) **F** — Un identificateur ne peut pas commencer par un chiffre ; il doit commencer par une lettre.
- b) **V** — Le caractère tiret bas (underscore) « _ » est autorisé dans un identificateur.
- c) **F** — Un identificateur ne peut pas contenir d'espaces.

---

**Q3 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F). Un tableau :
- a) peut contenir des éléments de types différents.
- b) est caractérisé par un nom, un type et une taille maximale.
- c) est indicé à partir de 1.

**A3 :**
- a) **F** — Un tableau contient des éléments du **même type**.
- b) **V** — Un tableau est caractérisé par son nom, le type de ses éléments, et sa taille maximale.
- c) **V** — En algorithmique (notation tunisienne BAC), les indices commencent à **1**.

---

**Q4 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F). Pour le type scalaire intervalle :
- a) le type de base peut être entier, réel ou caractère.
- b) le type de base peut être énuméré.
- c) il hérite des opérations du type de base.

**A4 :**
- a) **F** — Le type de base d'un intervalle peut être entier, caractère ou **énuméré**, mais **pas réel** (car les réels ne sont pas ordonnés de façon discrète).
- b) **V** — Le type de base peut être un type scalaire énuméré.
- c) **V** — Un type scalaire intervalle hérite des opérations (comparaisons, successeur, prédécesseur) du type de base.

---

**Q5 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F). Un enregistrement :
- a) regroupe des éléments de même type.
- b) peut avoir un champ de type tableau.
- c) peut avoir un champ de type enregistrement.

**A5 :**
- a) **F** — Un enregistrement regroupe des éléments pouvant être de **types différents** (c'est sa différence avec un tableau).
- b) **V** — Un champ d'enregistrement peut être de type tableau.
- c) **V** — Un champ d'enregistrement peut lui-même être de type enregistrement (enregistrement imbriqué).

---

## Exercice 2 — Analyse de MaxMin (3 points)

**Q6 :** Soit la procédure `MaxMin` dont l'entête est : `DEF PROC MaxMin(N : Entier ; T : Tab ; Var Max, Min : Réel)`. Compléter l'entête en précisant les types des paramètres formels : quel est le type de N, T, Max et Min ?

**A6 :**

| Paramètre | Type               | Mode de passage |
|-----------|--------------------|-----------------|
| N         | Entier             | Par valeur      |
| T         | Tab (Tableau de Réel) | Par valeur   |
| Max       | Réel               | Par variable    |
| Min       | Réel               | Par variable    |

L'entête complète : `DEF PROC MaxMin(N : Entier ; T : Tableau[1..N] de Réel ; Var Max, Min : Réel)`

---

**Q7 :** Préciser le mode de passage de chaque paramètre (par valeur ou par variable) et justifier.

**A7 :**
- **N** : passage **par valeur** — c'est une donnée en entrée, la procédure ne doit pas modifier N.
- **T** : passage **par valeur** — c'est un tableau d'entrée contenant les données à analyser, on ne le modifie pas.
- **Max** : passage **par variable** — c'est un résultat en sortie, la procédure doit modifier Max pour retourner sa valeur.
- **Min** : passage **par variable** — c'est un résultat en sortie, la procédure doit modifier Min pour retourner sa valeur.

---

**Q8 :** Donner le rôle de la procédure `MaxMin`.

**A8 :**
La procédure `MaxMin` **cherche et retourne le maximum et le minimum** d'un tableau T de N réels. Elle prend en entrée le tableau T et son nombre d'éléments N, et retourne par variable les valeurs Max (le plus grand élément) et Min (le plus petit élément) du tableau.

---

## Problème — Gestion des notes (12 points)

**Q9 :** Analyser le problème en le décomposant en modules (analyse descendante). Le programme doit : saisir les noms et notes de N élèves, calculer la moyenne, trier par ordre décroissant, afficher le classement.

**A9 :**

**Analyse descendante :**

```
GestionNotes
├── Saisie(N, TNoms, TNotes)         : saisir N, noms et notes
├── Calcul(N, TNotes, TMoyennes)     : calculer la moyenne de chaque élève
├── Tri(N, TNoms, TMoyennes)         : tri décroissant par moyennes
└── Affiche(N, TNoms, TMoyennes)     : afficher le classement avec ex-æquo
```

**TDOG :**

| Objet      | Type                      | Rôle                                      |
|------------|---------------------------|-------------------------------------------|
| N          | Entier                    | Nombre d'élèves (1 ≤ N ≤ 50)            |
| TNoms      | Tableau[1..50] de Chaîne  | Noms des élèves                          |
| TNotes     | Tableau[1..50, 1..M] de Réel | Notes de chaque élève (M matières)   |
| TMoyennes  | Tableau[1..50] de Réel    | Moyenne calculée de chaque élève         |

---

**Q10 :** Analyser la procédure **Saisie** permettant de saisir les noms et les notes de N élèves avec contrôle de validité (N dans [1..50], notes dans [0..20]).

**A10 :**

```
0) Def Proc Saisie(Var N : Entier ; Var TNoms : Tableau[1..50] de Chaîne ;
                   Var TNotes : Tableau[1..50] de Réel)
   | i : Entier
1) Répéter
     Ecrire("Nombre d'élèves (1 à 50) : ")
     Lire(N)
   Jusqu'à (N >= 1) et (N <= 50)
2) Pour i de 1 à N faire
     Ecrire("Nom de l'élève ", i, " : ")
     Lire(TNoms[i])
     Répéter
       Ecrire("Note de ", TNoms[i], " (0 à 20) : ")
       Lire(TNotes[i])
     Jusqu'à (TNotes[i] >= 0) et (TNotes[i] <= 20)
   Fin Pour
3) Fin Saisie
```

---

**Q11 :** Analyser la procédure **Calcul** permettant de calculer la moyenne de chaque élève à partir de ses notes.

**A11 :**

```
0) Def Proc Calcul(N : Entier ; TNotes : Tableau[1..50] de Réel ;
                   Var TMoyennes : Tableau[1..50] de Réel)
   | i : Entier
1) Pour i de 1 à N faire
     TMoyennes[i] ← TNotes[i]
   Fin Pour
   {Note : si plusieurs notes par élève, calculer la somme / nombre de matières}
2) Fin Calcul
```

Pour plusieurs matières (M notes par élève) :
```
Pour i de 1 à N faire
  Somme ← 0
  Pour j de 1 à M faire
    Somme ← Somme + TNotes[i, j]
  Fin Pour
  TMoyennes[i] ← Somme / M
Fin Pour
```

---

**Q12 :** Analyser la procédure **Tri** permettant de trier les élèves par ordre décroissant de leur moyenne (tri par sélection ou tri à bulles).

**A12 :**

```
0) Def Proc Tri(N : Entier ; Var TNoms : Tableau[1..50] de Chaîne ;
                Var TMoyennes : Tableau[1..50] de Réel)
   | i, j, PosMax : Entier
   | TmpMoy : Réel
   | TmpNom : Chaîne
1) Pour i de 1 à N-1 faire
     PosMax ← i
     Pour j de i+1 à N faire
       Si TMoyennes[j] > TMoyennes[PosMax]
         Alors PosMax ← j
       Fin Si
     Fin Pour
     Si PosMax ≠ i Alors
       TmpMoy           ← TMoyennes[i]
       TMoyennes[i]     ← TMoyennes[PosMax]
       TMoyennes[PosMax] ← TmpMoy
       TmpNom           ← TNoms[i]
       TNoms[i]         ← TNoms[PosMax]
       TNoms[PosMax]    ← TmpNom
     Fin Si
   Fin Pour
2) Fin Tri
```

Il s'agit d'un **tri par sélection du maximum** — sélectionne à chaque itération le maximum des éléments restants et le place à sa position définitive. Complexité O(n²).

---

**Q13 :** Analyser la procédure **Affiche** permettant d'afficher le classement des élèves (avec gestion des ex-æquo : même rang si même moyenne).

**A13 :**

```
0) Def Proc Affiche(N : Entier ; TNoms : Tableau[1..50] de Chaîne ;
                    TMoyennes : Tableau[1..50] de Réel)
   | i, Rang : Entier
1) Rang ← 1
   Pour i de 1 à N faire
     Si (i > 1) et (TMoyennes[i] < TMoyennes[i-1])
       Alors Rang ← i
     Fin Si
     Ecrire("Rang ", Rang, " : ", TNoms[i], " — Moyenne : ", TMoyennes[i])
   Fin Pour
2) Fin Affiche
```

La gestion des ex-æquo : si la moyenne de l'élève i est **strictement inférieure** à celle de l'élève i-1, le rang augmente à i ; sinon le rang reste inchangé (même rang pour les ex-æquo).
