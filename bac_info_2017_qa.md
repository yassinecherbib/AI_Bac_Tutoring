# Bac Informatique 2017 — Q&A Format
**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Correction de propositions (2.5 points)

**Contexte :** Réécrire les propositions erronées en apportant les corrections nécessaires.

---

**Q1 :** La recherche dichotomique est une méthode de recherche appliquée sur un tableau quelconque. Corriger cette affirmation.

**A1 :**
La recherche dichotomique est une méthode de recherche appliquée sur un **tableau trié**.

*Note : La recherche séquentielle, elle, s'applique sur un tableau quelconque.*

---

**Q2 :** Un tableau est une structure de données permettant de regrouper plusieurs éléments de types différents. Corriger cette affirmation.

**A2 :**
Un tableau est une structure de données permettant de regrouper plusieurs éléments de **même type**.

---

**Q3 :** Les paramètres formels sont utilisés lors de l'appel d'un sous-programme. Corriger cette affirmation.

**A3 :**
Les paramètres formels sont utilisés lors de la **définition** d'un sous-programme (au niveau de l'entête).

*Note : Les paramètres effectifs sont utilisés lors de l'appel d'un sous-programme.*

---

**Q4 :** L'évaluation d'une expression formée par des opérateurs ayant la même priorité se fait de gauche à droite ou de droite à gauche. Corriger cette affirmation.

**A4 :**
L'évaluation d'une expression formée par des opérateurs ayant la même priorité se fait **de gauche à droite**.

---

**Q5 :** Le type scalaire énuméré définit un ensemble ordonné et fini de valeurs appartenant à un type prédéfini. Corriger cette affirmation.

**A5 :**
Le type scalaire énuméré définit un ensemble ordonné et fini de valeurs **n'appartenant pas à un type prédéfini**, dites identificateurs.

*Note : C'est le type intervalle qui définit un ensemble ordonné et fini de valeurs appartenant à un type prédéfini.*

---

## Exercice 2 — Analyse d'un algorithme de manipulation de chaînes (5.5 points)

**Contexte :** Soit l'algorithme "Exercice" suivant :

```
0) Début Exercice
1) Lire(ch1)
   Lire(ch2)
   Répéter
     Lire(p)
   Jusqu'à (p ≤ long(ch1))
2) ch ← ""
   Pour i de 1 à p-1 faire
     ch ← ch + ch1[i]
   Fin pour
3) ch ← ch + ch2
4) Pour i de p à long(ch1) faire
     ch ← ch + ch1[i]
   Fin pour
5) ch1 ← ch
6) Ecrire(ch1)
7) Fin Exercice
```

**ch1, ch2, ch : chaîne | p, i : entier**

---

**Q6 :** Dresser le tableau de déclaration des objets de cet algorithme.

**A6 :**
```
T.D.O
Objet | Type/Nature | Rôle
ch1   | Chaîne      | La première chaîne à saisir
ch2   | Chaîne      | La deuxième chaîne à saisir
p     | Entier      | Position d'insertion
ch    | Chaîne      | Chaîne intermédiaire de construction
i     | Entier      | Compteur
```

---

**Q7 :** Proposer pour chacun des blocs d'instructions n°2 et n°4 une expression équivalente utilisant un ou plusieurs modules prédéfinis.

**A7 :**
```
Séquence n°2 : ch ← Sous-chaine(ch1, 1, p-1)
Séquence n°4 : ch ← Concat(ch, Sous-chaine(ch1, p, Long(ch1) - p + 1))
```

---

**Q8 :** Quel sera le résultat affiché par cet algorithme pour `ch1 = "BAC 2017"`, `ch2 = "2016/"` et `p = 5` ?

**A8 :**
```
BAC 2016/2017
```
*Note : On extrait "BAC " (positions 1 à 4), on insère "2016/", puis on concatène "2017" (positions 5 à 8). Résultat final : "BAC 2016/2017".*

---

**Q9 :** Déduire le rôle de cet algorithme.

**A9 :**
Cet algorithme permet d'**insérer une chaîne `ch2` dans une chaîne `ch1` à une position `p`**.

---

**Q10 :** Quel est le module prédéfini qui peut jouer le même rôle que cet algorithme ? Proposer l'appel correspondant.

**A10 :**
```
Insère(ch2, ch1, p)
```

---

## Problème — Hitparade (12 points)

**Contexte :** Une station de radio organise un concours hebdomadaire "Hitparade" pour classer cinq titres de chansons. Chaque participant choisit son titre préféré, ce qui ajoute 3 points au score de la chanson correspondante. Le programme doit afficher le classement final, avec le même rang pour les chansons à égalité de score.

**Structures de données :**
- Tableau T1 : les 5 titres des chansons (uniquement lettres alphabétiques et espaces).
- Tableau T2 : les scores des 5 chansons (initialisés à 0, incrémentés de 3 par vote).
- N : nombre de participants avec 5 ≤ N ≤ 100.

**Exemple :**

| T1 | Happy | Sorry | Me Quemo | Rosa | Hello |
|----|-------|-------|----------|------|-------|
|    | 1     | 2     | 3        | 4    | 5     |

Pour N = 11 participants, on obtient T2 = [9, 6, 0, 6, 12], et l'affichage :
```
Rang 1 : Hello
Rang 2 : Happy
Rang 3 : Sorry, Rosa
Rang 4 : Me Quemo
```

---

**Q11 :** Analyser le problème principal en le décomposant en modules (analyse descendante).

**A11 :**
```
Nom : Hitparade
  Résultat ← PROC Afficher(T1, T2)
  (T1, T2) ← [PROC Chanson(T1)
               PROC Score(T2, N)]
               PROC Trier(T1, T2)
  N ← PROC Saisir(N)
Fin Hitparade

TDNT :
  Tab1 = Tableau de 5 chaînes
  Tab2 = Tableau de 5 entiers

TDOG :
  Objet    | Type/Nature | Rôle
  T1       | Tab1        | Tableau des titres des chansons
  T2       | Tab2        | Tableau des scores
  N        | Entier      | Nombre de participants
  Saisir   | Procédure   | Saisir le nombre de participants
  Chanson  | Procédure   | Remplir le tableau des titres
  Score    | Procédure   | Comptabiliser les scores
  Trier    | Procédure   | Trier les scores et les chansons par ordre décroissant
  Afficher | Procédure   | Afficher le classement final
```

---

**Q12 :** Écrire l'algorithme du module **Chanson** (saisie des titres avec vérification).

**A12 :**
```
0) DEF PROC Chanson(Var T1 : Tab1)
1) Pour i de 1 à 5 Faire
     Répéter
       Ecrire("Saisir le titre de la chanson n°", i, " :")
       Lire(T1[i])
     Jusqu'à (FN Verif(T1[i]))
   FinPour
2) Fin Chanson

TDOL :
  i     | Entier   | Compteur
  Verif | Fonction | Vérifie si le titre est composé uniquement de lettres et d'espaces
```

*Fonction auxiliaire Verif :*
```
0) DEF FN Verif(ch : chaîne) : booléen
1) j ← 0
   Répéter
     j ← j + 1
   Jusqu'à (NON(Majus(ch[j]) dans ["A".."Z", " "])) OU (j = Long(ch))
2) Verif ← (Majus(ch[j]) dans ["A".."Z", " "])
3) Fin Verif

TDOL :
  j | Entier | Compteur
```

---

**Q13 :** Écrire l'algorithme du module **Saisir** (saisie du nombre de participants avec contrainte).

**A13 :**
```
0) DEF PROC Saisir(Var N : entier)
1) Répéter
     Ecrire("Saisir le nombre de participants : ")
     Lire(N)
   Jusqu'à (N dans [5..100])
2) Fin Saisir
```

---

**Q14 :** Écrire l'algorithme du module **Score** (comptabilisation des votes).

**A14 :**
```
0) DEF PROC Score(Var T2 : Tab2 ; N : entier)
1) Pour i de 1 à 5 Faire
     T2[i] ← 0
   FinPour
2) Pour i de 1 à N Faire
     Répéter
       Ecrire("Saisir le numéro de la chanson :")
       Lire(num)
     Jusqu'à (num dans [1..5])
     T2[num] ← T2[num] + 3
   FinPour
3) Fin Score

TDOL :
  i   | Entier | Compteur
  num | Entier | Numéro de la chanson choisie par le participant
```

---

**Q15 :** Écrire l'algorithme du module **Trier** (tri des tableaux T1 et T2 par ordre décroissant des scores).

**A15 :**
```
0) DEF PROC Trier(Var T2 : Tab2 ; Var T1 : Tab1)
1) Pour i de 1 à 4 Faire
     Pmax ← FN Posmax(T2, i)
     Si (T2[Pmax] ≠ T2[i]) Alors
       Aux1 ← T2[Pmax]
       T2[Pmax] ← T2[i]
       T2[i] ← Aux1
       Aux2 ← T1[Pmax]
       T1[Pmax] ← T1[i]
       T1[i] ← Aux2
     FinSi
   FinPour
2) Fin Trier

TDOL :
  i      | Entier   | Compteur
  Pmax   | Entier   | Position du score maximum dans T2 à partir de i
  Aux1   | Entier   | Variable intermédiaire pour l'échange dans T2
  Aux2   | Chaîne   | Variable intermédiaire pour l'échange dans T1
  Posmax | Fonction | Renvoie la position du maximum dans T2 à partir de l'indice i
```

*Fonction auxiliaire Posmax :*
```
0) DEF FN Posmax(T2 : Tab2 ; i : entier) : entier
1) Pm ← i
2) Pour j de i+1 à 5 Faire
     Si (T2[Pm] < T2[j]) Alors
       Pm ← j
     FinSi
   FinPour
3) Posmax ← Pm
4) Fin Posmax

TDOL :
  j  | Entier | Compteur
  Pm | Entier | Position du maximum courant
```

---

**Q16 :** Écrire l'algorithme du module **Afficher** (affichage du classement avec gestion des ex-æquo).

**A16 :**
```
0) DEF PROC Afficher(T1 : Tab1 ; T2 : Tab2)
1) Ecrire("Le classement est :")
   Rang ← 1
   Ecrire("Rang ", Rang, " : ", T1[1])
2) Pour i de 2 à 5 Faire
     Si (T2[i-1] = T2[i]) Alors
       Ecrire(" , ", T1[i])
     Sinon
       Rang ← Rang + 1
       Ecrire("Rang ", Rang, " : ", T1[i])
     FinSi
   FinPour
3) Fin Afficher

TDOL :
  i    | Entier | Compteur
  Rang | Entier | Rang courant dans le classement
```

*Note : Les chansons ayant le même score obtiennent le même rang. Le rang n'est incrémenté que lorsque le score de la chanson courante diffère du précédent.*

---

*Source : Épreuve officielle du Baccalauréat Tunisien — Informatique, Session 2017, Sections Scientifiques.*
