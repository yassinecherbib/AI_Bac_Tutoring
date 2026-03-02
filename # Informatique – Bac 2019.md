# Informatique – Baccalauréat Session 2019
*Épreuve : INFORMATIQUE — Sections : Mathématiques, Sciences expérimentales et Sciences techniques*
*Durée : 1h 30 — Coefficient : 0.5*

> Le sujet comporte 4 pages numérotées de 1/4 à 4/4.
> Les pages 1/4 et 2/4 sont à remplir par le candidat et à rendre avec sa copie.

---

## Exercice 1 (4 points)

Dans un contexte informatique et pour chacune des propositions ci-dessous, mettre dans la case correspondante la lettre "V" si la proposition est correcte ou la lettre "F" dans le cas contraire.

---

### 🔵 QUESTION — Exercice 1 — Q1a

**1) Soit l'algorithme suivant :**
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

**a)** Ci-dessous des extraits de propositions de tableaux de déclaration des objets utilisés. La déclaration correspondante à l'algorithme **Inconnu** est (V ou F) :

| Proposition 1 | Proposition 2 | Proposition 3 | Proposition 4 |
|---|---|---|---|
| C1 : Chaîne | C1 : Caractère | C1 : Chaîne | C1 : Caractère |
| C2 : Chaîne | C2 : Caractère | C2 : Caractère | C2 : Chaîne |
| C3 : Entier | C3 : Entier | C3 : Réel | C3 : Entier |
| ☐ | ☐ | ☐ | ☐ |

---

### ✅ ANSWER — Exercice 1 — Q1a

| Prop. 1 | Prop. 2 | Prop. 3 | Prop. 4 |
|:---:|:---:|:---:|:---:|
| **F** | **F** | **F** | **V** |

**Explication :**
- `Majus(C2[i])` accède à C2 par indice → C2 doit être de type **Chaîne** → élimine la proposition 2.
- `Majus(C1)` est appliqué directement sur C1 sans indice → C1 doit être de type **Caractère** → élimine les propositions 1 et 3.
- C3 est initialisée à 0 et sert de compteur → type **Entier**.
- **La proposition 4 (C1:Caractère, C2:Chaîne, C3:Entier) est correcte.**

---

### 🔵 QUESTION — Exercice 1 — Q1b

**b)** Afin d'améliorer le message d'affichage du résultat de l'algorithme précédent et de le rendre significatif relativement au traitement effectué, l'instruction numéro 4 sera remplacée par l'instruction suivante (V ou F) :

| | Instruction |
|--|-------------|
| ☐ | `Ecrire ("Le nombre de caractères majuscules de ",C1," et ",C2," est : ",C3)` |
| ☐ | `Ecrire ("Le nombre d'occurrences de ",C1," dans ",C2," est : ",C3)` |
| ☐ | `Ecrire ("Le nombre de chiffres dans ",C2," est : ",C3)` |
| ☐ | `Ecrire ("Le nombre de caractères communs entre ",C1," et ",C2," est : ",C3)` |

---

### ✅ ANSWER — Exercice 1 — Q1b

| Instruction 1 | Instruction 2 | Instruction 3 | Instruction 4 |
|:---:|:---:|:---:|:---:|
| **F** | **V** | **F** | **F** |

**Explication :**
- C3 est incrémenté chaque fois que `Majus(C2[i]) = Majus(C1)` → l'algorithme compte le nombre de fois où le **caractère** C1 apparaît dans la chaîne C2, sans distinction majuscule/minuscule → c'est le **nombre d'occurrences** de C1 dans C2.
- Instruction 1 fausse : `Majus()` transforme déjà tout en majuscule, on ne compte pas les majuscules existantes.
- Instruction 3 fausse : aucune vérification sur les chiffres dans l'algorithme.
- Instruction 4 fausse : C1 est un seul caractère, pas une chaîne ; on ne compare pas deux chaînes caractère par caractère.

---

### 🔵 QUESTION — Exercice 1 — Q2a

**2) Soit la suite U définie par :**
- U₀ = 1
- Uₙ = 1 + 1/Uₙ₋₁ pour tout n > 0

**a)** La séquence algorithmique qui permet de déterminer le terme **Un** avec **n ≥ 0** est (V ou F) :

**Séquence 1 :**
```
T[1] ← 1
Pour i de 2 à n+1 faire
  T[i] ← 1+1/T[i-1]
Fin pour
Un ← T[n+1]
```
☐

**Séquence 2 :**
```
U0 ← 1
Pour i de 1 à n faire
  Un ← 1+1/U0
Fin pour
```
☐

**Séquence 3 :**
```
Un ← 1
Pour i de 1 à n faire
  Un ← 1+1/Un
Fin pour
```
☐

**Séquence 4 :**
```
U0 ← 1
Pour i de 1 à n faire
  Un ← 1+1/U0
  U0 ← Un
Fin pour
Un ← U0
```
☐

---

### ✅ ANSWER — Exercice 1 — Q2a

| Séquence 1 | Séquence 2 | Séquence 3 | Séquence 4 |
|:---:|:---:|:---:|:---:|
| **V** | **F** | **V** | **V** |

**Explication :**
- **Séquence 1 (V) :** U₀ est placé dans T[1], U₁ dans T[2], …, Uₙ dans T[n+1]. Chaque terme est calculé depuis le précédent → correct.
- **Séquence 2 (F) :** U0 ne change jamais dans la boucle → Uₙ vaut toujours 1+1/1 = 2 quel que soit n → incorrect.
- **Séquence 3 (V) :** Uₙ est mis à jour à chaque itération depuis sa propre valeur précédente (i=1 : Un=2 ; i=2 : Un=1+1/2 ; …) → correct.
- **Séquence 4 (V) :** U0 joue le rôle du terme précédent, mis à jour à chaque tour de boucle → correct.

---

### 🔵 QUESTION — Exercice 1 — Q2b

**b)** L'entête de la fonction qui permet de déterminer le terme **Un** avec **n ≥ 0** est (V ou F) :

| | Entête | |
|--|--------|--|
| ☐ | `DEF FN Suite (n : Réel) : Réel` | ☐ `DEF FN Suite (n : Entier) : Entier` |
| ☐ | `DEF FN Suite (n : Entier) : Réel` | ☐ `DEF FN Suite (n : Réel) : Entier` |

---

### ✅ ANSWER — Exercice 1 — Q2b

| `Suite (n:Réel):Réel` | `Suite (n:Entier):Réel` | `Suite (n:Entier):Entier` | `Suite (n:Réel):Entier` |
|:---:|:---:|:---:|:---:|
| **F** | **V** | **F** | **F** |

**Explication :** n est un rang/indice → type **Entier**. Le résultat Uₙ implique une division (1/Uₙ₋₁) → type **Réel**. La seule entête correcte est `DEF FN Suite (n : Entier) : Réel`.

---

## Exercice 2 (3 points)

---

### 🔵 QUESTION — Exercice 2 — Q1, Q2, Q3

Soit la séquence algorithmique ci-dessous, où **x** est un entier naturel :
```
nb ← 1
Tant que (x Div 10 ≠ 0) faire
  nb ← nb + 1
  x ← x Div 10
Fin tant que
```

**1)** Compléter le tableau ci-contre par la valeur finale de **nb** suite à l'exécution de cette séquence pour chacune des valeurs de x :

| x | nb |
|---|----|
| 5403 | |
| 176 | |
| 3 | |

**2)** Donner le rôle de cette séquence.

**3)** Écrire une séquence algorithmique équivalente à celle donnée précédemment **sans utiliser une structure itérative**.

---

### ✅ ANSWER — Exercice 2 — Q1

**1) Tableau complété :**

| x | nb |
|---|----|
| 5403 | **4** |
| 176 | **3** |
| 3 | **1** |

**Détail pour x = 5403 :**
- 5403 Div 10 = 540 ≠ 0 → nb=2, x=540
- 540 Div 10 = 54 ≠ 0 → nb=3, x=54
- 54 Div 10 = 5 ≠ 0 → nb=4, x=5
- 5 Div 10 = 0 → arrêt. Résultat : nb = **4**

---

### ✅ ANSWER — Exercice 2 — Q2

**2) Rôle de la séquence :**

Cette séquence permet de **déterminer le nombre de chiffres (digits) d'un entier naturel x donné**.

À chaque itération, on supprime le chiffre des unités par division entière par 10 et on incrémente le compteur nb. La boucle s'arrête quand le quotient vaut 0, c'est-à-dire quand tous les chiffres ont été comptés.

---

### ✅ ANSWER — Exercice 2 — Q3

**3) Séquence équivalente sans structure itérative :**
```
Convch(x, xch)
nb ← Long(xch)
```

**Explication :** On convertit l'entier x en chaîne de caractères (`Convch`), puis la longueur de cette chaîne (`Long`) donne directement le nombre de chiffres de x.

---

## Problème (13 points)

---

### 🔵 QUESTION — Problème

Une société commerciale cherche à automatiser l'accès à ses services via des cartes à puces. Chaque carte est caractérisée par un identifiant unique, une date de création et un code d'accès. Pour cela, on propose d'écrire un programme permettant de :

**1)** Stocker les identifiants de N cartes dans un tableau **IDENT** (avec 3 ≤ N ≤ 50), sachant que l'identifiant est une chaîne formée de 8 chiffres.

**2)** Stocker les dates de création de ces N cartes d'accès dans un tableau **DATE**, sachant qu'une date de création est une chaîne de caractères formée de deux parties : le jour J et le mois M séparés par le caractère "/" (On ne tiendra compte que des contrôles suivants : J est un entier compris entre 1 et 31 et M est un entier compris entre 1 et 12).

**3)** Déterminer dans un tableau **CODE** les N codes à partir du tableau DATE en utilisant le principe ci-après, sachant qu'un code est une chaîne de 4 chiffres :
- Concaténer J et M pour former un nombre de 2, 3 ou 4 chiffres.
- Multiplier ce nombre par un entier aléatoire X compris entre 5 et 64 afin d'obtenir un nouveau nombre Y.
- Former le code de quatre chiffres comme suit :
  - Si Y est un entier de **4 chiffres** : déplacer le chiffre des milliers vers la droite de ce nombre.
  - Si Y est **inférieur à 1000** : ajouter des zéros (0) à droite de ce nombre pour que sa longueur soit égale à 4.
  - Si Y est **supérieur à 9999** : additionner le nombre formé des 4 chiffres de gauche au nombre formé des chiffres restants à droite jusqu'à ce que sa longueur soit égale à 4.

**4)** Afficher les informations relatives à chacune des cartes sous la forme suivante :

> *Identifiant de la carte : Date de sa création correspondante : Code correspondant*

**NB :** Le candidat n'est pas appelé à vérifier l'unicité des identifiants dans le tableau IDENT.

---

#### Exemple illustratif (fourni dans le sujet)

Pour N=3 :

| IDENT | 12345678 | 23456789 | 34567891 |
|-------|----------|----------|----------|

| DATE | 8/11 | 2/1 | 24/12 |
|------|------|-----|-------|

| CODE obtenu | 1108 | 6720 | 1314 |
|-------------|------|------|------|

- **Carte N°1 :** J=8, M=11 → concat = 811. X=10 → Y=8110 (4 chiffres). Déplacer millier (8) vers droite → **1108**.
- **Carte N°2 :** J=2, M=1 → concat = 21. X=32 → Y=672 (< 1000). Ajouter 0 à droite → **6720**.
- **Carte N°3 :** J=24, M=12 → concat = 2412. X=53 → Y=127836 (> 9999). 4 chiffres gauche=1278, reste=36 → 1278+36 = **1314**.

Affichage :
```
12345678 : 8/11  : 1108
23456789 : 2/1   : 6720
34567891 : 24/12 : 1314
```

**Travail demandé :**
1. Analyser le problème en le décomposant en modules.
2. Écrire les algorithmes et les tableaux de déclaration des objets relatifs aux modules envisagés.

---

### ✅ ANSWER — Problème — Q1 : Analyse et décomposition en modules

**Nom du programme principal : Validation**
```
Résultat = PROC Afficher (IDENT, DATE, CODE, n)
(IDENT, DATE, CODE, n) = PROC Remplir (IDENT, DATE, n)
                          PROC Coder (CODE, DATE, n)
Fin Validation
```

**TDNT :**
```
tab = tableau de 50 chaînes
```

**TDOG :**

| Objet | Type/Nature | Rôle |
|-------|-------------|------|
| IDENT | tab | Contient les identifiants des cartes |
| DATE | tab | Contient les dates de création des cartes |
| CODE | tab | Contient les codes des cartes |
| n | Entier | Le nombre de cartes |
| Remplir | Procédure | Saisir n et remplir les tableaux IDENT et DATE |
| Coder | Procédure | Déterminer les codes des différentes cartes |
| Afficher | Procédure | Afficher les éléments des trois tableaux |

---

### ✅ ANSWER — Problème — Q2 : Algorithmes des modules

#### Procédure REMPLIR
```
0) DEF PROC Remplir (var Id, D : tab ; var n : entier)
1) Répéter
     Ecrire ("Donner le nombre de cartes : ")
     Lire(n)
   Jusqu'à (n dans [3..50])
2) Pour i de 1 à n faire
     Répéter
       Ecrire ("Donner l'identifiant de la carte n° ", i, " : ")
       Lire(Id[i])
     Jusqu'à (Long(Id[i]) = 8) et (FN Verifnum(Id[i]))
     Ecrire ("Donner la date en jour et en mois de la carte n° ", i, " : ")
     Répéter
       Ecrire ("Donner J : ")
       Lire(j)
     Jusqu'à (j dans [1..31])
     Répéter
       Ecrire ("Donner M : ")
       Lire(m)
     Jusqu'à (m dans [1..12])
     Convch(j, jch)
     Convch(m, mch)
     D[i] ← jch + "/" + mch
   Fin pour
3) Fin Remplir
```

**TDOL de Remplir :**

| Objet | Type/Nature | Rôle |
|-------|-------------|------|
| i | Entier | Compteur |
| m | Entier | Contient le mois |
| j | Entier | Contient le jour |
| jch | Chaîne | Résultat de la conversion du jour en chaîne |
| mch | Chaîne | Résultat de la conversion du mois en chaîne |
| Verifnum | Fonction | Vérifier si une chaîne est numérique |

---

#### Fonction VERIFNUM
```
DEF FN Verifnum (ch : chaîne) : booléen
0) k ← 0
   Répéter
     k ← k + 1
   Jusqu'à (non ch[k] dans ["0".."9"]) ou (k = Long(ch))
1) Verifnum ← ch[k] dans ["0".."9"]
2) Fin Verifnum
```

**TDOL de Verifnum :**

| Objet | Type/Nature | Rôle |
|-------|-------------|------|
| k | Entier | Compteur |

---

#### Procédure CODER
```
0) DEF PROC Coder (var C : tab ; D : tab ; n : entier)
1) Pour i de 1 à n faire
     ch ← D[i]
     Efface(ch, Pos("/", ch), 1)
     Valeur(ch, r, e)
     x ← 5 + Aléa(60)
     nb ← r * x
     Convch(nb, nbch)
     Si (Long(nbch) = 4)
       Alors C[i] ← Sous_chaine(nbch, 2, 4) + nbch[1]
       Sinon
         Si (Long(nbch) < 4)
           Alors
             Répéter
               nbch ← nbch + "0"
             Jusqu'à (Long(nbch) = 4)
             C[i] ← nbch
           Sinon
             Valeur(Sous_chaine(nbch, 1, 4), nb1)
             Valeur(Sous_chaine(nbch, 5, Long(nbch)), nb2)
             Convch(nb1 + nb2, C[i])
         Fin si
     Fin si
   Fin pour
2) Fin Coder
```

**TDOL de Coder :**

| Objet | Type/Nature | Rôle |
|-------|-------------|------|
| i | Entier | Compteur |
| r | Entier | Contient les chiffres relatifs à la date |
| x | Entier | Entier aléatoire |
| e | Entier | Position de l'erreur |
| nb | Entier long | Résultat de la multiplication de r par x |
| nb1 | Entier | Les quatre chiffres de gauche de nb |
| nb2 | Entier | Le reste des chiffres de nb |
| ch | Chaîne | Une date du tableau D |
| nbch | Chaîne | Résultat de la conversion de nb en chaîne |

---

#### Procédure AFFICHER
```
0) DEF PROC Afficher (Id, D, C : tab ; n : entier)
1) Pour i de 1 à n faire
     Ecrire(Id[i], " : ", D[i], " : ", C[i])
   Fin pour
2) Fin Afficher
```

**TDOL de Afficher :**

| Objet | Type/Nature | Rôle |
|-------|-------------|------|
| i | Entier | Compteur |

---

