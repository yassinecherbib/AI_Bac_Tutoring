# Bac Informatique 2017 — Pinecone ingestion (Q/A pairs)

**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Correction de propositions erronées (2.5 points)

**Q1 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire : "La recherche dichotomique est une méthode de recherche appliquée sur un tableau **quelconque**."

**A1 :**
La recherche dichotomique est une méthode de recherche appliquée sur un tableau **trié** (ordonné).

---

**Q2 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire : "Un tableau est une structure de données permettant de regrouper plusieurs éléments de **types différents**."

**A2 :**
Un tableau est une structure de données permettant de regrouper plusieurs éléments du **même type**.

---

**Q3 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire : "Les paramètres formels sont utilisés lors de **l'appel** d'un sous-programme."

**A3 :**
Les paramètres formels sont utilisés lors de la **définition (déclaration)** d'un sous-programme. C'est lors de l'appel qu'on utilise les **paramètres effectifs**.

---

**Q4 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire : "L'évaluation d'une expression formée par des opérateurs ayant la même priorité se fait **de gauche à droite ou de droite à gauche**."

**A4 :**
L'évaluation d'une expression formée par des opérateurs ayant la même priorité se fait **de gauche à droite** (associativité gauche).

---

**Q5 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire : "Le type scalaire énuméré définit un ensemble ordonné et fini de valeurs **appartenant à un type prédéfini**."

**A5 :**
Le type scalaire énuméré définit un ensemble ordonné et fini de valeurs **définies par le programmeur** (nommées explicitement, ne correspondant à aucun type prédéfini).

---

## Exercice 2 — Insertion dans une chaîne (5.5 points)

**Q6 :** Soit l'algorithme "Exercice". Dresser le tableau de déclaration des objets (T.D.O) :

```
0) Début Exercice
1) Lire(ch1), Lire(ch2)
   Répéter Lire(p) Jusqu'à (p ≤ long(ch1))
2) ch ← ""
   Pour i de 1 à p-1 faire ch ← ch + ch1[i] Fin pour
3) ch ← ch + ch2
4) Pour i de p à long(ch1) faire ch ← ch + ch1[i] Fin pour
5) ch1 ← ch
6) Ecrire(ch1)
7) Fin Exercice
```

**A6 :**

**Tableau de Déclaration des Objets (T.D.O) :**

| Objet | Type    | Rôle                                           |
|-------|---------|------------------------------------------------|
| ch1   | Chaîne  | Première chaîne (chaîne modifiée)             |
| ch2   | Chaîne  | Chaîne à insérer                              |
| ch    | Chaîne  | Chaîne résultat (chaîne construite)           |
| p     | Entier  | Position d'insertion dans ch1                 |
| i     | Entier  | Indice de boucle                              |

---

**Q7 :** Proposer pour chacun des blocs d'instructions n°2 et n°4 une expression équivalente utilisant un ou plusieurs modules prédéfinis.

**A7 :**

- **Séquence n°2** (construire la sous-chaîne de ch1 de 1 à p-1) :
  ```
  ch ← Sous-chaine(ch1, 1, p-1)
  ```
- **Séquence n°4** (ajouter la fin de ch1 à partir de p) :
  ```
  ch ← ch + Sous-chaine(ch1, p, Long(ch1) - p + 1)
  ```

---

**Q8 :** Quel sera le résultat affiché par cet algorithme pour ch1 = "BAC 2017", ch2 = "2016/", p = 5 ?

**A8 :**

Trace :
- ch1 = "BAC 2017", long(ch1) = 8, p = 5 (valide car 5 ≤ 8)
- **Séquence 2 :** ch ← "" + "B" + "A" + "C" + " " = "BAC "
- **Séquence 3 :** ch ← "BAC " + "2016/" = "BAC 2016/"
- **Séquence 4 :** ch ← "BAC 2016/" + "2" + "0" + "1" + "7" = "BAC 2016/2017"

Résultat affiché : **"BAC 2016/2017"**

---

**Q9 :** Déduire le rôle de cet algorithme.

**A9 :**
Cet algorithme **insère la chaîne ch2 dans la chaîne ch1 à la position p** et affiche le résultat. Il concatène : la partie gauche de ch1 (positions 1 à p-1), puis ch2, puis la partie droite de ch1 (positions p à fin).

---

**Q10 :** Quel est le module prédéfini qui peut jouer le même rôle que cet algorithme ? Proposer l'appel correspondant.

**A10 :**
Le module prédéfini **Insère** (ou Insérer) joue ce rôle :

```
Insère(ch1, ch2, p)
```
ou selon la notation du cours :
```
ch1 ← Insère(ch2, p, ch1)
```

Cette fonction insère ch2 dans ch1 à la position p et retourne la chaîne résultante.

---

## Problème — Hitparade (12 points)

**Q11 :** Analyser le problème principal en le décomposant en modules (analyse descendante). Dresser le TDOG. (N participants, 5 chansons, score += 3 par vote, afficher classement avec ex-æquo)

**A11 :**

**Analyse descendante :**

```
Hitparade
├── Chanson(T1)              : saisir les 5 titres (lettres et espaces uniquement)
├── Saisir(N)                : saisir le nombre de participants (5 ≤ N ≤ 100)
├── Score(N, T1, T2)         : saisir votes et mettre à jour scores T2
├── Trier(T1, T2)            : tri décroissant des scores avec synchronisation T1
└── Afficher(T1, T2)         : afficher le classement avec gestion ex-æquo
```

**TDOG :**

| Objet | Type                     | Rôle                                      |
|-------|--------------------------|-------------------------------------------|
| T1    | Tableau[1..5] de Chaîne  | Titres des 5 chansons                    |
| T2    | Tableau[1..5] de Entier  | Scores correspondants (multiples de 3)   |
| N     | Entier                   | Nombre de participants (5 ≤ N ≤ 100)    |

---

**Q12 :** Écrire l'algorithme du module **Chanson** (saisie des 5 titres avec vérification : uniquement lettres alphabétiques et espaces).

**A12 :**

```
0) Def Proc Chanson(Var T1 : Tableau[1..5] de Chaîne)
   | i, j : Entier
   | Valide : Booléen
1) Pour i de 1 à 5 faire
     Répéter
       Ecrire("Entrer le titre de la chanson ", i, " : ")
       Lire(T1[i])
       Valide ← Vrai
       Pour j de 1 à Long(T1[i]) faire
         Si NON ((T1[i][j] >= 'A') et (T1[i][j] <= 'Z'))
            et NON ((T1[i][j] >= 'a') et (T1[i][j] <= 'z'))
            et (T1[i][j] ≠ ' ')
           Alors Valide ← Faux
         Fin Si
       Fin Pour
     Jusqu'à Valide et (Long(T1[i]) > 0)
   Fin Pour
2) Fin Chanson
```

---

**Q13 :** Écrire l'algorithme du module **Saisir** (saisie de N avec 5 ≤ N ≤ 100).

**A13 :**

```
0) Def Proc Saisir(Var N : Entier)
1) Répéter
     Ecrire("Entrer le nombre de participants (5 à 100) : ")
     Lire(N)
   Jusqu'à (N >= 5) et (N <= 100)
2) Fin Saisir
```

---

**Q14 :** Écrire l'algorithme du module **Score** (initialiser T2 à 0, puis pour chaque participant saisir son choix (1 à 5) et incrémenter T2[choix] de 3).

**A14 :**

```
0) Def Proc Score(N : Entier ; T1 : Tableau[1..5] de Chaîne ;
                  Var T2 : Tableau[1..5] de Entier)
   | i, Choix : Entier
1) Pour i de 1 à 5 faire T2[i] ← 0 Fin Pour
2) Pour i de 1 à N faire
     Répéter
       Ecrire("Participant ", i, ", choisissez votre chanson préférée (1 à 5) : ")
       Pour j de 1 à 5 faire
         Ecrire(j, ". ", T1[j])
       Fin Pour
       Lire(Choix)
     Jusqu'à (Choix >= 1) et (Choix <= 5)
     T2[Choix] ← T2[Choix] + 3
   Fin Pour
3) Fin Score
```

---

**Q15 :** Écrire l'algorithme du module **Trier** (tri par sélection du maximum : trier T1 et T2 par ordre décroissant des scores).

**A15 :**

```
0) Def Proc Trier(Var T1 : Tableau[1..5] de Chaîne ;
                  Var T2 : Tableau[1..5] de Entier)
   | i, j, PosMax : Entier
   | TmpScore : Entier
   | TmpNom   : Chaîne
1) Pour i de 1 à 4 faire
     PosMax ← i
     Pour j de i+1 à 5 faire
       Si T2[j] > T2[PosMax] Alors PosMax ← j Fin Si
     Fin Pour
     Si PosMax ≠ i Alors
       TmpScore      ← T2[i]
       T2[i]         ← T2[PosMax]
       T2[PosMax]    ← TmpScore
       TmpNom        ← T1[i]
       T1[i]         ← T1[PosMax]
       T1[PosMax]    ← TmpNom
     Fin Si
   Fin Pour
2) Fin Trier
```

---

**Q16 :** Écrire l'algorithme du module **Afficher** (afficher le classement avec gestion des ex-æquo : même rang si même score, rang incrémenté sinon).

**A16 :**

```
0) Def Proc Afficher(T1 : Tableau[1..5] de Chaîne ;
                     T2 : Tableau[1..5] de Entier)
   | i, Rang : Entier
1) Rang ← 1
   Pour i de 1 à 5 faire
     Si (i > 1) et (T2[i] < T2[i-1])
       Alors Rang ← i
     Fin Si
     Ecrire("Rang ", Rang, " : ", T1[i])
   Fin Pour
2) Fin Afficher
```

Exemple de sortie :
```
Rang 1 : Hello
Rang 2 : Happy
Rang 3 : Sorry
Rang 3 : Rosa
Rang 5 : Me Quemo
```
