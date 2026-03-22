# Bac Informatique 2018 — Pinecone ingestion (Q/A pairs)

**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

### 🔵 QUESTION — Exercice 1 — Q1

**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.
Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58.

**Q1 :** Quelle instruction algorithmique permet d'obtenir Ch contenant "Bac 2017/2018" ?

### ✅ ANSWER — Exercice 1 — Q1

```
Ch ← Concat(Ch1, " ", Ch2)
```

---

### 🔵 QUESTION — Exercice 1 — Q2

**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.
Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58.

**Q2 :** Quelle instruction algorithmique permet d'obtenir Q contenant 19 ?

### ✅ ANSWER — Exercice 1 — Q2

```
Q ← Tronc(P)
```

---

### 🔵 QUESTION — Exercice 1 — Q3

**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.
Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58.

**Q3 :** Quelle instruction algorithmique permet d'obtenir R contenant 2017 ?

### ✅ ANSWER — Exercice 1 — Q3

```
Valeur(Sous-chaine(Ch2, 1, 4), R, e)
```

*Note : on extrait les 4 premiers caractères de Ch2 ("2017") puis on les convertit en entier.*

---

### 🔵 QUESTION — Exercice 1 — Q4

**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.
Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58. Ch contient "Bac 2017/2018" (après Q1).

**Q4 :** Quelle instruction algorithmique permet d'obtenir Ch contenant "Bac 2018" (en supprimant "2017/") ?

### ✅ ANSWER — Exercice 1 — Q4

```
Effacer(Ch, 5, 5)
```

*Note : on efface 5 caractères à partir de la position 5 dans Ch (qui contient "Bac 2017/2018").*

---

### 🔵 QUESTION — Exercice 2 — Q5

Les 5 fonctions suivantes prennent deux entiers strictement positifs a et b en paramètres :

```
FN F1(a,b : entier) : entier       | FN F2(a,b : entier) : entier
  R ← 0                             |   R ← 1
  Pour i de 1 à b Faire             |   Pour i de 1 à b Faire
    R ← R + a                       |     R ← R * a
  FinPour                           |   FinPour
  F1 ← R                            |   F2 ← R
Fin F1                              | Fin F2

FN F3(a,b : entier) : entier       | FN F5(a,b : entier) : entier
  P ← 0                             |   TantQue (a*b ≠ 0) Faire
  Pour i de a à b Faire             |     Si (a > b) Alors
    P ← P + i                       |       a ← a MOD b
  FinPour                           |     Sinon
  F3 ← P                            |       b ← b MOD a
Fin F3                              |     FinSi
                                    |   FinTantQue
FN F4(a,b : entier) : entier       |   Si (a = 0) Alors
  TantQue (a ≠ b) Faire             |     F5 ← b
    Si (a > b) Alors                |   Sinon
      a ← a - b                     |     F5 ← a
    Sinon                           |   FinSi
      b ← b - a                     | Fin F5
    FinSi
  FinTantQue
  F4 ← a
Fin F4
```

**Q5 :** Pour calculer le **produit de a par b**, quelle(s) fonction(s) peut-on utiliser parmi F1 à F5 ? (V ou F pour chaque fonction)

### ✅ ANSWER — Exercice 2 — Q5

- **F1 : V** — F1 additionne a, b fois → calcule a × b.
- F2 : F — F2 calcule a^b (multiplication répétée de R par a).
- F3 : F — F3 calcule la somme des entiers de a à b.
- F4 : F — F4 calcule le PGCD par soustractions successives.
- F5 : F — F5 calcule le PGCD par l'algorithme d'Euclide (MOD).

---

### 🔵 QUESTION — Exercice 2 — Q6

(Même définitions F1 à F5 que pour Q5.)

**Q6 :** Pour calculer **a^b**, quelle(s) fonction(s) peut-on utiliser ?

### ✅ ANSWER — Exercice 2 — Q6

- F1 : F
- **F2 : V** — F2 multiplie R par a, b fois → calcule a^b.
- F3 : F
- F4 : F
- F5 : F

---

### 🔵 QUESTION — Exercice 2 — Q7

(Même définitions F1 à F5 que pour Q5.)

**Q7 :** Pour calculer le **PGCD de a et b**, quelle(s) fonction(s) peut-on utiliser ?

### ✅ ANSWER — Exercice 2 — Q7

- F1 : F
- F2 : F
- F3 : F
- **F4 : V** — Algorithme d'Euclide par soustractions successives.
- **F5 : V** — Algorithme d'Euclide par modulo.

---

### 🔵 QUESTION — Exercice 2 — Q8

(Même définitions F1 à F5 que pour Q5.)

**Q8 :** Pour calculer la **somme des entiers de l'intervalle [a..b]**, quelle(s) fonction(s) peut-on utiliser ?

### ✅ ANSWER — Exercice 2 — Q8

- F1 : F
- F2 : F
- **F3 : V** — F3 somme les entiers de a à b → calcule exactement Σi pour i de a à b.
- F4 : F
- F5 : F

---

### 🔵 QUESTION — Exercice 3 — Q9

**Problème — Gestion d'un groupe social fermé (12 points)**

**Contexte :** On veut réaliser une application permettant à l'administrateur d'un groupe fermé d'afficher :
1. La liste des adhérents ayant envoyé un commentaire donné.
2. La liste des adhérents inactifs (n'ayant envoyé aucun commentaire).

**Structures de données :**
- Tableau A : noms des Na adhérents (5 ≤ Na ≤ 50), noms uniques, ≥ 3 caractères, commençant par une majuscule.
- Tableau M : les Nm commentaires (2 < Nm ≤ 100), format `NumE#commentaire`.
- Tableau Occ : nombre de commentaires envoyés par chaque adhérent.

**Q9 :** Analyser le problème principal en le décomposant en modules (analyse descendante).

### ✅ ANSWER — Exercice 3 — Q9

```
Nom : Groupe
  A, na       ← PROC RemplirA(A, na)
  M, nm, Occ  ← PROC RemplirM(M, Occ, na, nm)
  PROC Inactifs(Occ, A, na)
  PROC Recherche(M, A, na, nm)
Fin Groupe

TDNT :
  Tab1 = Tableau [1..100] de chaîne de caractères
  Tab2 = Tableau [1..100] d'entiers

TDOG :
  Objet     | Type/Nature | Rôle
  M         | Tab1        | Contient les messages
  A         | Tab1        | Contient les noms des adhérents
  Occ       | Tab2        | Nombre de messages par adhérent
  nm        | Entier      | Nombre de messages
  na        | Entier      | Nombre d'adhérents
  Inactifs  | Procédure   | Affiche les membres inactifs
  Recherche | Procédure   | Affiche l'adhérent ayant envoyé un message donné
  RemplirM  | Procédure   | Remplit M et calcule Occ
  RemplirA  | Procédure   | Saisit les noms des membres
```

---

### 🔵 QUESTION — Exercice 3 — Q10

**Q10 :** Écrire l'algorithme de la procédure **RemplirA** (saisie des noms des adhérents avec respect des contraintes).

### ✅ ANSWER — Exercice 3 — Q10

```
0) DEF PROC RemplirA(var A : Tab1 ; var na : entier)
1) Répéter
     Ecrire("Donner le nombre d'adhérents du groupe :")
     Lire(na)
   Jusqu'à (na dans [5..50])
2) Pour i de 1 à na Faire
     Répéter
       Ecrire("Donner le nom de l'adhérent numéro", i, " : ")
       Lire(A[i])
     Jusqu'à ((A[i][1] dans ["A".."Z"])
              ET (long(A[i]) ≥ 3)
              ET ((i = 1) OU NON(FN Existe(A[i], A, i-1))))
   FinPour
3) Fin RemplirA

TDOL :
  i      | entier   | compteur
  Existe | fonction | vérifie l'existence d'un adhérent dans A
```

*Fonction auxiliaire Existe :*
```
0) DEF FN Existe(ch : chaine ; t : Tab1 ; indice : entier) : booléen
1) i ← 0
2) Répéter
     i ← i + 1
   Jusqu'à ((t[i] = ch) OU (i = indice))
3) Existe ← (t[i] = ch)
4) Fin Existe
```

---

### 🔵 QUESTION — Exercice 3 — Q11

**Q11 :** Écrire l'algorithme de la procédure **RemplirM** (saisie des commentaires et calcul des occurrences).

### ✅ ANSWER — Exercice 3 — Q11

```
0) DEF PROC RemplirM(A : Tab1 ; var M : Tab1 ; var Occ : Tab2 ; na : entier ; var nm : entier)
1) Répéter
     Ecrire("Donner le nombre de commentaires : ")
     Lire(nm)
   Jusqu'à (nm dans [3..100])
2) Pour i de 1 à na Faire
     Occ[i] ← 0
   FinPour
3) Pour i de 1 à nm Faire
     Ecrire("Donner le commentaire")
     Lire(message)
     Répéter
       Ecrire("Donner le numéro de l'émetteur")
       Lire(NumE)
     Jusqu'à (NumE dans [1..na])
     Convch(NumE, ch)
     M[i] ← Concat(ch, "#", message)
     Occ[NumE] ← Occ[NumE] + 1
   FinPour
4) Fin RemplirM

TDOL :
  NumE    | entier | Numéro de l'émetteur
  i       | entier | compteur
  message | chaîne | Message à envoyer
  ch      | chaîne | Conversion de NumE en chaîne
```

---

### 🔵 QUESTION — Exercice 3 — Q12

**Q12 :** Écrire l'algorithme de la procédure **Inactifs** (affichage des adhérents n'ayant envoyé aucun commentaire).

### ✅ ANSWER — Exercice 3 — Q12

```
0) DEF PROC Inactifs(Occ : Tab2 ; A : Tab1 ; na : entier)
1) Ecrire("La liste des adhérents inactifs est : ")
2) Pour i de 1 à na Faire
     Si (Occ[i] = 0) Alors
       Ecrire(A[i])
     FinSi
   FinPour
3) Fin Inactifs

TDOL :
  i | entier | compteur
```

---

### 🔵 QUESTION — Exercice 3 — Q13

**Q13 :** Écrire l'algorithme de la procédure **Recherche** (affichage des adhérents ayant envoyé un commentaire donné).

### ✅ ANSWER — Exercice 3 — Q13

```
0) DEF PROC Recherche(M, A : Tab1 ; na, nm : entier)
1) Ecrire("Donner le commentaire à chercher :"), Lire(msg)
2) Pour i de 1 à nm Faire
     Si (Sous-chaine(M[i], pos("#", M[i]) + 1, long(M[i]) - pos("#", M[i])) = msg) Alors
       Valeur(Sous-chaine(M[i], 1, pos("#", M[i]) - 1), Nume, e)
       Ecrire(A[Nume])
     FinSi
   FinPour
3) Fin PROC Recherche

TDOL :
  i    | entier | compteur
  Nume | entier | Numéro émetteur extrait de M[i]
  e    | entier | Position de l'erreur (Valeur)
  msg  | chaîne | Message à chercher
```

*Logique d'extraction :* le format de M[i] est `NumE#commentaire`. `pos("#", M[i])` donne la position du séparateur. On extrait le commentaire (après le `#`) et on le compare à msg. Si match, on extrait NumE (avant le `#`), on le convertit en entier avec Valeur(), et on affiche A[Nume].

---

*Source : Épreuve officielle du Baccalauréat Tunisien — Informatique, Session 2018, Sections Scientifiques.*
