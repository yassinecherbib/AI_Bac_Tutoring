# Bac Informatique 2015 — Q&A Format
**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Correction de structures itératives (3.75 points)

**Contexte :** Pour chaque tâche, une proposition erronée est donnée. Corriger en choisissant la structure itérative la plus adéquate.

---

**Q1 :** La proposition suivante est utilisée pour saisir un entier positif `n`. Corriger la structure itérative.

```
n ← [n ← donnée("Saisir un entier positif :")]
Tant que (n ≤ 0) Faire
  n ← donnée("Saisir un entier positif :")
Fin tant que
```

**A1 :**
```
n ← [ ]
Répéter
  n ← donnée("Saisir un entier positif :")
Jusqu'à (n ≥ 0)
```

*Note : La structure `Répéter...Jusqu'à` est plus adéquate ici car la saisie doit se faire au moins une fois avant toute vérification. La `Tant que` impose une initialisation préalable redondante.*

---

**Q2 :** La proposition suivante est utilisée pour chercher la valeur maximale dans un tableau T de taille n. Corriger la structure itérative.

```
Max ← [i ← 1, Max ← T[1]]
Répéter
  [ ] Si (T[i] > Max) Alors
    Max ← T[i]
  Fin Si
  i ← i + 1
Jusqu'à (i > n)
```

**A2 :**
```
Max ← [Max ← T[1]]
Pour i de 2 à n Faire
  Si (T[i] > Max) Alors
    Max ← T[i]
  Fin Si
Fin Pour
```

*Note : La structure `Pour` est plus adéquate car le nombre d'itérations est connu à l'avance (n-1 itérations de i=2 à n). La `Répéter` est réservée aux cas où la condition d'arrêt n'est pas connue à l'avance. L'initialisation de i disparaît car le `Pour` le gère implicitement.*

---

**Q3 :** La proposition suivante est utilisée pour vérifier l'existence d'un caractère C dans un tableau T de n caractères. Corriger la structure itérative.

```
Trouve ← [Trouve ← faux]
Pour i de 1 à n Faire
  [ ] Si (T[i] = C)
    Alors Trouve ← Vrai
  Fin Si
Fin Pour
```

**A3 :**
```
Trouve ← [i ← 0]
Répéter
  i ← i + 1
  Trouve ← T[i] = C
Jusqu'à (Trouve) OU (i = n)
```

*Note : La structure `Répéter` avec condition d'arrêt composée est plus adéquate car elle permet de court-circuiter la boucle dès que le caractère est trouvé, sans parcourir inutilement tout le tableau.*

---

## Exercice 2 — Analyse d'un algorithme : Suite de Kaprekar (5.25 points)

**Contexte :** Soit U0 un entier naturel à quatre chiffres. On compose à partir de ses chiffres le plus grand entier (Max) et le plus petit entier (Min) possibles. Leur différence donne U1, soumis au même traitement pour donner U2, etc., jusqu'à ce que la suite devienne stationnaire. Soit l'algorithme `Suite` :

```
0) Début Suite
1) Répéter
     Lire(U0)
   Jusqu'à (U0 ≥ 1000) ET (U0 ≤ 9999)
2) i ← 1, T[1] ← U0
   Répéter
     i ← i + 1
     T[i] ← FN Max(U0) – FN Min(U0)
     U0 ← T[i]
   Jusqu'à (T[i] = T[i-1])
3) PROC Afficher(T, i)
4) Fin Suite
```

**Max et Min : fonctions retournant respectivement le plus grand et le plus petit entier formés par les chiffres de Ui.**

---

**Q4 :** Par quel appel peut-on remplacer la séquence 1 de l'algorithme Suite ?

**A4 :**
```
Proc Saisir(U0)
```

*Note : L'appel correct utilise le paramètre effectif `U0` (la variable de l'algorithme), pas `N`. La syntaxe `Procédure Saisir(Var N : entier)` est une définition, pas un appel. `U0 ← Proc Saisir(N)` est syntaxiquement invalide car une procédure ne retourne pas de valeur.*

---

**Q5 :** Quels sont les en-têtes qui correspondent à la déclaration de la procédure `Afficher` ?

**A5 :**
```
DEF Proc Afficher(T : tab ; N : entier)
```

*Note : `Afficher` reçoit le tableau T (en lecture seule, donc sans `Var`) et la taille i (entier). L'en-tête avec `Var T` est incorrect car `Afficher` ne modifie pas T. `T[i] : entier` est invalide comme paramètre formel.*

---

**Q6 :** L'en-tête suivant de la fonction Max est erroné : `DEF FN Max(X : entier)`. Quelle est l'origine de l'erreur ?

**A6 :**
Le **type du résultat est manquant**.

*Note : Une fonction doit spécifier le type de la valeur qu'elle retourne. L'en-tête correct serait `DEF FN Max(X : entier) : entier`.*

---

**Q7 :** Si on veut remplacer la séquence 2 par l'appel d'un module :

**a.** Quelle sera sa nature ?

**b.** Quels seront les paramètres effectifs à utiliser ?

**A7 :**

**a.** Une **procédure** — car la séquence 2 modifie plusieurs variables (T, i, U0) et ne retourne pas une valeur unique.

**b.** Les paramètres effectifs : **T, i et U0** — T et i sont modifiés (remplis/incrémentés), U0 est utilisé en entrée et mis à jour à chaque itération.

---

**Q8 :** Quel sera le tableau de déclaration des objets de l'algorithme Suite ?

**A8 :**
```
T.D.O.G
Objet    | Type        | Rôle
T        | Tab         | Tableau des termes de la suite U
i, U0    | Entier      | Indice courant / terme courant de la suite
Max, Min | Fonction    | Calculent le plus grand / plus petit entier formé par les chiffres de Ui
Afficher | Procédure   | Affiche le tableau T jusqu'à l'indice i
```

---

**Q9 :** Pour U0 = 5360, quel sera le résultat de l'affichage de l'algorithme Suite ?

**A9 :**
```
T : 5360 | 6174 | 6174
```

*Déroulement :*
- *U0 = 5360 → Max(5360) = 6530, Min(5360) = 0356 = 356 → T[2] = 6530 - 356 = 6174*
- *U0 = 6174 → Max(6174) = 7641, Min(6174) = 1467 → T[3] = 7641 - 1467 = 6174*
- *T[3] = T[2] → condition stationnaire atteinte. Arrêt.*

*Note : 6174 est le célèbre attracteur de Kaprekar pour les entiers à 4 chiffres.*

---

## Problème — Nombres Premiers Sûrs (11 points)

**Contexte :** Un nombre M est dit **premier sûr** s'il est premier ET de la forme 2×p+1 où p est également premier.

Exemples : M = 11 est premier sûr (11 premier, p = 5 premier). M = 31 n'est pas premier sûr (31 premier, mais p = 15 non premier).

Le programme doit :
1. Remplir un tableau T par N entiers strictement supérieurs à 1 (10 ≤ N < 45).
2. Trier dans l'ordre croissant les éléments premiers sûrs, suivis du reste des éléments sans tri.
3. Afficher le tableau T résultant.

**Exemple :**

| Entrée T | 5 | 25 | 59 | 23 | 13 | 47 | 31 | 100 | 7 | 107 |
|----------|---|----|----|----|----|----|----|-----|---|-----|

| Sortie T | 5 | 7 | 23 | 47 | 59 | 107 | 25 | 13 | 31 | 100 |
|----------|---|---|----|----|----|----|----|----|----|----|

*(Premiers sûrs triés : 5, 7, 23, 47, 59, 107 — reste sans tri : 25, 13, 31, 100)*

---

**Q10 :** Analyser le problème en le décomposant en modules (analyse descendante).

**A10 :**
```
Nom : PremiersSurs
  Résultat ← PROC Afficher(T, n)
  T ← PROC Trier(T, nb)
  (T, nb) ← PROC Ranger(T, n, nb)
  (T, n) ← PROC Remplir(T, n)
Fin PremiersSurs

TDNT :
  Vect = Tableau de 44 entiers

TDOG :
  Objet    | Type/Nature | Rôle
  T        | Vect        | Tableau des entiers saisis
  n, nb    | Entier      | Nombre d'éléments / nombre de premiers sûrs
  Remplir  | Procédure   | Saisit les N entiers dans T
  Ranger   | Procédure   | Déplace les premiers sûrs en tête de T et compte nb
  Trier    | Procédure   | Trie les nb premiers sûrs dans l'ordre croissant
  Afficher | Procédure   | Affiche le tableau T résultant
```

---

**Q11 :** Analyser la procédure **Remplir** (saisie des N entiers avec contraintes).

**A11 :**
```
0) DEF PROC Remplir(Var T : Vect ; Var n : entier)
1) Répéter
     n ← donnée("Saisir un entier :")
   Jusqu'à (n dans [10..44])
2) Pour i de 1 à n Faire
     Répéter
       T[i] ← donnée("Saisir un entier :")
     Jusqu'à (T[i] > 1)
   FinPour
3) Fin Remplir

TDOL :
  i | Entier | Compteur
```

---

**Q12 :** Analyser la procédure **Ranger** (déplacement des premiers sûrs en tête du tableau).

**A12 :**
```
0) DEF PROC Ranger(Var T : Vect ; n : entier ; Var nb : entier)
1) nb ← 0
2) Pour i de 1 à n Faire
     Si (FN Premier(T[i]) ET FN Premier((T[i] - 1) DIV 2)) Alors
       nb ← nb + 1
       aux ← T[i]
       T[i] ← T[nb]
       T[nb] ← aux
     FinSi
   FinPour
3) Fin Ranger

TDOL :
  i, aux | Entier | Compteur / variable intermédiaire d'échange
  Premier | Fonction | Vérifie si un entier est premier
```

*Note : Lorsqu'un élément premier sûr est trouvé à la position i, on l'échange avec T[nb] pour le placer en tête. Cela garantit que les nb premiers éléments sont tous premiers sûrs à la fin de la procédure.*

---

**Q13 :** Analyser la fonction **Premier** (vérification qu'un entier r est premier).

**A13 :**
```
0) DEF FN Premier(r : entier) : booléen
1) d ← 1
   Répéter
     d ← d + 1
   Jusqu'à (r MOD d = 0) OU (d > racine_carrée(r))
2) Premier ← (r MOD d ≠ 0)
3) Fin Premier

TDOL :
  d | Entier | Diviseur testé courant
```

*Note : On cherche le premier diviseur de r à partir de 2. Si on atteint √r sans en trouver (r MOD d ≠ 0 à la sortie), r est premier. Si r MOD d = 0 avant √r, r n'est pas premier.*

---

**Q14 :** Analyser la procédure **Trier** (tri à bulles des nb premiers sûrs dans l'ordre croissant).

**A14 :**
```
0) DEF PROC Trier(Var T : Vect ; n : entier)
1) Répéter
     Echange ← faux
     Pour i de 1 à n-1 Faire
       Si (T[i] > T[i+1]) Alors
         Aux ← T[i]
         T[i] ← T[i+1]
         T[i+1] ← Aux
         Echange ← vrai
       FinSi
     FinPour
     n ← n - 1
   Jusqu'à (n = 1) OU (Echange = faux)
2) Fin Trier

TDOL :
  i        | Entier  | Compteur
  Aux      | Entier  | Variable intermédiaire d'échange
  Echange  | Booléen | Indique si un échange a eu lieu dans le passage courant
```

*Note : Il s'agit d'un tri à bulles optimisé avec deux conditions d'arrêt : soit le tableau est trié (aucun échange effectué), soit on a terminé toutes les passes nécessaires (n = 1). La variable n est décrémentée à chaque passe car le plus grand élément restant est déjà en place.*

---

*Source : Épreuve officielle du Baccalauréat Tunisien — Informatique, Session 2015, Sections Scientifiques.*
