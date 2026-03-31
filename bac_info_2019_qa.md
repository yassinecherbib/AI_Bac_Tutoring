# Bac Informatique 2019 — Q&A Format
**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Vrai/Faux : Algorithmes et types (4 points)

**Contexte :**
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

---

**Q1 :** Parmi les quatre tableaux de déclaration d'objets proposés, lequel correspond à l'algorithme `Inconnu` ?

| Objet | Type/nature | | Objet | Type/nature | | Objet | Type/nature | | Objet | Type/nature |
|-------|-------------|--|-------|-------------|--|-------|-------------|--|-------|-------------|
| C1 | Chaîne | | C1 | Caractère | | C1 | Chaîne | | C1 | Caractère |
| C2 | Chaîne | | C2 | Caractère | | C2 | Caractère | | C2 | Chaîne |
| C3 | Entier | | C3 | Entier | | C3 | Réel | | C3 | Entier |

**A1 :**
- Proposition 1 (C1: Chaîne, C2: Chaîne, C3: Entier) : **F**
- Proposition 2 (C1: Caractère, C2: Caractère, C3: Entier) : **F**
- Proposition 3 (C1: Chaîne, C2: Caractère, C3: Réel) : **F**
- Proposition 4 (C1: Caractère, C2: Chaîne, C3: Entier) : **V**

*Raisonnement :*
- `C2[i]` est indexé dans une boucle → C2 est de type **chaîne**.
- `Majus(C1)` est appliqué directement sur C1 (sans indice) → C1 est de type **caractère**.
- C3 est initialisé à 0 et incrémenté de 1 → C3 est **entier**.

---

**Q2 :** Pour rendre le message d'affichage significatif, quelle instruction remplace l'instruction numéro 4 ?

```
Ecrire ("Le nombre de caractères majuscules de ",C1," et ",C2," est : ",C3)
Ecrire ("Le nombre d'occurrences de ",C1," dans ",C2," est : ",C3)
Ecrire ("Le nombre de chiffres dans ",C2," est : ",C3)
Ecrire ("Le nombre de caractères communs entre ",C1," et ",C2," est : ",C3)
```

**A2 :**
- Proposition 1 : **F** *(Majus() convertit tout en majuscule avant comparaison, donc on ne compte pas les majuscules existantes)*
- Proposition 2 : **V** *(La boucle compte combien de fois le caractère C1 apparaît dans C2, sans distinction majuscule/minuscule)*
- Proposition 3 : **F** *(Aucune vérification de chiffres dans l'algorithme)*
- Proposition 4 : **F** *(C1 est un seul caractère, pas une chaîne à comparer globalement)*

---

## Exercice 1 (suite) — Suite récurrente (partie 2)

**Contexte :** Soit la suite U définie par :
- U₀ = 1
- Uₙ = 1 + 1/Uₙ₋₁ pour tout n > 0

---

**Q3 :** Parmi les quatre séquences algorithmiques proposées, lesquelles permettent de déterminer le terme Uₙ avec n ≥ 0 ?

```
(1)                          (2)                      (3)                      (4)
T[1] ← 1                    U0 ← 1                   Un ← 1                   U0 ← 1
Pour i de 2 à n+1 faire     Pour i de 1 à n faire    Pour i de 1 à n faire    Pour i de 1 à n faire
  T[i] ← 1+1/T[i-1]           Un ← 1+1/U0              Un ← 1+1/Un              Un ← 1+1/U0
Fin pour                    Fin pour                 Fin pour                   U0 ← Un
Un ← T[n+1]                                                                  Fin pour
                                                                              Un ← U0
```

**A3 :**
- Séquence 1 : **V** — U₀ en T[1], Uₙ en T[n+1]. Chaque terme est calculé à partir du précédent.
- Séquence 2 : **F** — U0 ne se met jamais à jour → Un vaut toujours 1+1/1 = 2 dès la première itération.
- Séquence 3 : **V** — Un se met à jour à chaque itération en fonction de sa propre valeur précédente.
- Séquence 4 : **V** — U0 joue le rôle du terme précédent et est mis à jour à chaque tour.

---

**Q4 :** Quelle est la bonne entête de la fonction qui permet de déterminer le terme Uₙ avec n ≥ 0 ?

```
DEF FN Suite (n : Réel) : Réel
DEF FN Suite (n : Entier) : Entier
DEF FN Suite (n : Entier) : Réel
DEF FN Suite (n : Réel) : Entier
```

**A4 :**
- `DEF FN Suite (n : Réel) : Réel` : **F**
- `DEF FN Suite (n : Entier) : Entier` : **F**
- `DEF FN Suite (n : Entier) : Réel` : **V** — n est un indice entier ; le résultat est un réel (1 + 1/Uₙ₋₁ produit une valeur réelle).
- `DEF FN Suite (n : Réel) : Entier` : **F**

---

## Exercice 2 — Analyse de séquence itérative (3 points)

**Contexte :** Séquence algorithmique où x est un entier naturel :
```
nb ← 1
Tant que (x Div 10 ≠ 0) faire
  nb ← nb + 1
  x ← x Div 10
Fin tant que
```

---

**Q5 :** Compléter le tableau suivant par la valeur finale de `nb` pour chaque valeur de `x`.

**A5 :**

| x | nb |
|---|---|
| 5403 | 4 |
| 176 | 3 |
| 3 | 1 |

*Trace pour x = 5403 : 5403÷10=540 (nb=2) → 540÷10=54 (nb=3) → 54÷10=5 (nb=4) → 5÷10=0, stop.*

---

**Q6 :** Donner le rôle de cette séquence.

**A6 :**
Cette séquence calcule le **nombre de chiffres** (digits) qui composent l'entier naturel x.

---

**Q7 :** Écrire une séquence algorithmique équivalente **sans utiliser de structure itérative**.

**A7 :**
```
Convch(x, xch)
nb ← Long(xch)
```
*On convertit x en chaîne de caractères, puis on prend la longueur de cette chaîne.*

---

## Problème — Gestion de cartes à puces (13 points)

**Contexte :** Une société automatise l'accès via des cartes à puces. Chaque carte a un identifiant unique (8 chiffres), une date de création (format `J/M`) et un code d'accès (4 chiffres).

**Structures de données :**
- Tableau `IDENT` : N identifiants (3 ≤ N ≤ 50), chaînes de 8 chiffres.
- Tableau `DATE` : N dates au format `J/M` (1 ≤ J ≤ 31, 1 ≤ M ≤ 12).
- Tableau `CODE` : N codes de 4 chiffres dérivés des dates.

**Règle de génération du code :**
1. Concaténer J et M → nombre de 2, 3 ou 4 chiffres.
2. Multiplier par un entier aléatoire X (5 ≤ X ≤ 64) → Y.
3. Former le code :
   - Si Long(Y) = 4 : déplacer le chiffre des milliers à droite.
   - Si Y < 1000 : ajouter des zéros à droite jusqu'à longueur 4.
   - Si Y > 9999 : additionner les 4 chiffres de gauche au reste, répéter jusqu'à longueur 4.

---

**Q8 :** Analyser le problème principal en le décomposant en modules (analyse descendante).

**A8 :**
```
Nom : Validation
  Résultat = PROC Afficher (IDENT, DATE, CODE, n)
  (IDENT, DATE, CODE, n) = PROC Remplir (IDENT, DATE, n)
                           PROC Coder (CODE, DATE, n)
Fin Validation

TDNT :
  Type
  tab = Tableau [1..50] de chaîne de caractères

TDOG :
  Objet    | Type/Nature | Rôle
  IDENT    | tab         | Contient les identifiants des cartes
  DATE     | tab         | Contient les dates de création des cartes
  CODE     | tab         | Contient les codes des cartes
  n        | Entier      | Nombre de cartes
  Remplir  | Procédure   | Saisir n et remplir les tableaux IDENT et DATE
  Coder    | Procédure   | Déterminer les codes des différentes cartes
  Afficher | Procédure   | Afficher les éléments des trois tableaux
```

---

**Q9 :** Écrire l'algorithme de la procédure **Remplir** (saisie des identifiants et des dates avec contrôles).

**A9 :**
```
0) DEF PROC Remplir (var Id, D : tab ; var n : entier)
1) Répéter
     Ecrire("Donner le nombre de cartes : ")
     Lire(n)
   Jusqu'à (n dans [3..50])
2) Pour i de 1 à n Faire
     Répéter
       Ecrire("Donner l'identifiant de la carte n°", i, " : ")
       Lire(Id[i])
     Jusqu'à ((Long(Id[i]) = 8) ET (FN Verifnum(Id[i])))
     Répéter
       Ecrire("Donner J : ")
       Lire(j)
     Jusqu'à (j dans [1..31])
     Répéter
       Ecrire("Donner M : ")
       Lire(m)
     Jusqu'à (m dans [1..12])
     Convch(j, jch)
     Convch(m, mch)
     D[i] ← Concat(jch, "/", mch)
   FinPour
3) Fin Remplir

TDOL :
  Objet | Type/Nature | Rôle
  i     | Entier      | Compteur
  j     | Entier      | Valeur du jour
  m     | Entier      | Valeur du mois
  jch   | Chaîne      | Conversion du jour en chaîne
  mch   | Chaîne      | Conversion du mois en chaîne
```

*Fonction auxiliaire Verifnum :*
```
0) DEF FN Verifnum (ch : chaîne) : booléen
1) k ← 0
   Répéter
     k ← k + 1
   Jusqu'à ((NON (ch[k] dans ["0".."9"])) OU (k = Long(ch)))
2) Verifnum ← (ch[k] dans ["0".."9"])
3) Fin Verifnum

TDOL :
  Objet | Type/Nature | Rôle
  k     | Entier      | Compteur
```

---

**Q10 :** Écrire l'algorithme de la procédure **Coder** (génération des codes à partir des dates).

**A10 :**
```
0) DEF PROC Coder (var C : tab ; D : tab ; n : entier)
1) Pour i de 1 à n Faire
     ch ← D[i]
     Effacer(ch, Pos("/", ch), 1)
     Valeur(ch, r, e)
     x ← 5 + Aléa(60)
     nb ← r * x
     Convch(nb, nbch)
     Si (Long(nbch) = 4) Alors
       C[i] ← Concat(Sous-chaine(nbch, 2, 3), nbch[1])
     Sinon
       Si (Long(nbch) < 4) Alors
         Répéter
           nbch ← Concat(nbch, "0")
         Jusqu'à (Long(nbch) = 4)
         C[i] ← nbch
       Sinon
         Valeur(Sous-chaine(nbch, 1, 4), nb1, e)
         Valeur(Sous-chaine(nbch, 5, Long(nbch) - 4), nb2, e)
         Convch(nb1 + nb2, C[i])
       FinSi
     FinSi
   FinPour
2) Fin Coder

TDOL :
  Objet | Type/Nature | Rôle
  i     | Entier      | Compteur
  r     | Entier      | Chiffres de la date concaténés (valeur entière)
  x     | Entier      | Entier aléatoire (5 ≤ x ≤ 64)
  nb    | Entier long | Résultat de r * x
  nb1   | Entier      | Les 4 chiffres de gauche de nb
  nb2   | Entier      | Les chiffres restants à droite de nb
  e     | Entier      | Position d'erreur (Valeur)
  ch    | Chaîne      | Copie de D[i] sans le "/"
  nbch  | Chaîne      | Conversion de nb en chaîne
```

---

**Q11 :** Écrire l'algorithme de la procédure **Afficher** (affichage des trois tableaux).

**A11 :**
```
0) DEF PROC Afficher (Id, D, C : tab ; n : entier)
1) Pour i de 1 à n Faire
     Ecrire(Id[i], " : ", D[i], " : ", C[i])
   FinPour
2) Fin Afficher

TDOL :
  Objet | Type/Nature | Rôle
  i     | Entier      | Compteur
```

---

*Source : Épreuve officielle du Baccalauréat Tunisien — Informatique, Session 2019, Sections Scientifiques.*
