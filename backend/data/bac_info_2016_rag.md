# Bac Informatique 2016 — Pinecone ingestion (Q/A pairs)

**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Vrai / Faux (3 points)

**Q1 :** Valider chaque proposition par (V) si elle est correcte ou (F) dans le cas contraire. L'identificateur d'une variable :
- a) ne doit pas commencer par un chiffre.
- b) peut contenir un espace.
- c) peut contenir le caractère souligné (tiret bas "_").

**A1 :**
- a) **V** — Un identificateur ne peut pas commencer par un chiffre (commence obligatoirement par une lettre).
- b) **F** — Un identificateur ne peut pas contenir d'espace.
- c) **V** — Un identificateur peut contenir le caractère tiret bas "_".

---

**Q2 :** Valider chaque proposition par (V) ou (F). L'instruction qui permet d'affecter à une variable X une valeur aléatoire de l'intervalle [2, 10] est :
- a) X ← 2 + Aléa(10)
- b) X ← 2 + Aléa(9)
- c) X ← Aléa(2 + 10)

**A2 :**
- a) **F** — Aléa(10) génère une valeur dans [0..9], donc 2 + Aléa(10) donne [2..11], pas [2..10].
- b) **V** — Aléa(9) génère [0..8], donc 2 + Aléa(9) donne [2..10]. ✓
- c) **F** — Aléa(12) génère [0..11], pas ce qui est attendu.

---

**Q3 :** Valider chaque proposition par (V) ou (F). Une structure de données tableau peut :
- a) contenir des éléments de types différents.
- b) être déclarée avec une taille maximale variable.
- c) avoir des indices de cases de type caractère.

**A3 :**
- a) **F** — Un tableau contient des éléments du **même type**.
- b) **F** — La taille maximale d'un tableau est **fixée à la déclaration** (constante).
- c) **V** — Les indices peuvent être de type caractère (type scalaire ordinal) dans certaines notations algorithmiques.

---

**Q4 :** Valider chaque proposition par (V) ou (F). Pour le type scalaire énuméré :
- a) les valeurs énumérées peuvent appartenir à un type prédéfini.
- b) une valeur énumérée peut être affectée à une variable du même type.
- c) les opérateurs relationnels "<", ">" et "=" peuvent être appliqués.

**A4 :**
- a) **F** — Les valeurs d'un type énuméré sont définies par le programmeur, elles n'appartiennent pas à un type prédéfini.
- b) **V** — On peut affecter une valeur énumérée à une variable de ce type.
- c) **V** — Le type scalaire énuméré est ordonné, donc les opérateurs de comparaison s'appliquent.

---

## Exercice 2 — Fonction Inconnue (5 points)

**Q5 :** Donner un exemple de chacun des éléments suivants dans l'algorithme Exercice / FN Inconnue : expression booléenne, procédure prédéfinie, paramètre formel, paramètre effectif.

```
0) Début Exercice
1) Lire(A)
2) Si FN Inconnue(A) Alors Ecrire(A, " Vérifie la propriété.") Sinon ... Fin Si
3) Fin Exercice

0) Def FN Inconnue(C : ...) : ...
1) Répéter
     Valeur(C[1], X, E)
     Efface(C, 1, 1)
   Jusqu'à (C = "") ou (E ≠ 0)
2) Inconnue ← E = 0
3) Fin Inconnue
```

**A5 :**
- **Expression booléenne :** `(C = "") ou (E ≠ 0)` (ou `FN Inconnue(A)`, ou `E = 0`)
- **Procédure prédéfinie :** `Valeur(C[1], X, E)` ou `Efface(C, 1, 1)`
- **Paramètre formel :** `C` (dans la définition de FN Inconnue)
- **Paramètre effectif :** `A` (dans l'appel `FN Inconnue(A)`)

---

**Q6 :** Compléter l'entête de la fonction `Inconnue` par les types appropriés : `Def FN Inconnue(C : .............) : .............`

**A6 :**

```
Def FN Inconnue(C : Chaîne) : Booléen
```

- C est de type **Chaîne** (on accède à C[1] et on applique Efface et Valeur sur une chaîne)
- Le résultat est de type **Booléen** (retourne `E = 0`, une expression booléenne)

---

**Q7 :** Compléter le tableau de déclaration des objets locaux (TDOL) de la fonction `Inconnue` (variables X et E).

**A7 :**

**TDOL de FN Inconnue :**

| Objet | Type   | Rôle                                              |
|-------|--------|---------------------------------------------------|
| X     | Réel   | Valeur numérique convertie depuis le caractère   |
| E     | Entier | Code d'erreur (0 si conversion réussie, ≠ 0 sinon)|

---

**Q8 :** Parmi les variables A, C, X et E, lesquelles ne sont pas visibles par le programme principal `Exercice` ? Justifier.

**A8 :**
Les variables **C**, **X** et **E** ne sont pas visibles par le programme principal `Exercice`.
- **C** est un paramètre formel de la fonction `Inconnue` — sa portée est limitée à la fonction.
- **X** et **E** sont des objets locaux déclarés dans `Inconnue` — invisibles à l'extérieur.
- **A** est déclaré dans `Exercice` et est visible dans le programme principal.

---

**Q9 :** Donner le résultat affiché par le programme `Exercice` pour : A = "523", A = "-523", A = "5.23", A = "A5B3".

**A9 :**

La fonction `Inconnue` tente de convertir chaque caractère de C en nombre via `Valeur`. Elle retourne `Vrai` si tous les caractères sont des chiffres valides.

- **A = "523"** → tous les caractères sont des chiffres → `Inconnue` retourne `Vrai` → affiche : **"523 Vérifie la propriété."**
- **A = "-523"** → le premier caractère '-' n'est pas un chiffre valide → E ≠ 0 → `Inconnue` retourne `Faux` → affiche : **"-523 Ne vérifie pas la propriété."**
- **A = "5.23"** → le caractère '.' provoque E ≠ 0 → `Inconnue` retourne `Faux` → affiche : **"5.23 Ne vérifie pas la propriété."**
- **A = "A5B3"** → 'A' n'est pas un chiffre → E ≠ 0 → `Inconnue` retourne `Faux` → affiche : **"A5B3 Ne vérifie pas la propriété."**

---

**Q10 :** En déduire le rôle de la fonction `Inconnue`.

**A10 :**
La fonction `Inconnue` **vérifie si une chaîne de caractères représente un entier naturel** (composée uniquement de chiffres 0–9). Elle retourne `Vrai` si tous les caractères sont des chiffres, `Faux` sinon.

---

## Problème — Localisation de bateaux (12 points)

**Q11 :** Analyser le problème en le décomposant en modules (analyse descendante). Un bateau en détresse a lancé un SOS. N bateaux proches ont des coordonnées (X, Y). Le programme doit afficher les bateaux proches du plus proche au plus loin.

**A11 :**

**Analyse descendante :**

```
Principal
├── Saisie(N, Xd, Yd, Tx, Ty)     : saisir N, coord. détresse, coord. N bateaux
├── Distance(N, Xd, Yd, Tx, Ty, Td) : calculer les distances dans Td
├── Tri(N, Tx, Ty, Td)              : tri croissant des 3 tableaux par Td
└── Affiche(N, Tx, Ty)              : afficher coord. triées
```

**TDOG :**

| Objet | Type                      | Rôle                                     |
|-------|---------------------------|------------------------------------------|
| N     | Entier                    | Nombre de bateaux (1 ≤ N ≤ 50)          |
| Xd, Yd| Réel                    | Coordonnées du bateau en détresse        |
| Tx    | Tableau[1..50] de Réel   | Coordonnées X des N bateaux              |
| Ty    | Tableau[1..50] de Réel   | Coordonnées Y des N bateaux              |
| Td    | Tableau[1..50] de Réel   | Distances calculées                      |

---

**Q12 :** Analyser la procédure **Saisie** (saisie de N, Xd, Yd et des N paires de coordonnées avec contrôle d'unicité).

**A12 :**

```
0) Def Proc Saisie(Var N : Entier ; Var Xd, Yd : Réel ;
                   Var Tx, Ty : Tableau[1..50] de Réel)
   | i, j : Entier
   | Unique : Booléen
1) Répéter
     Ecrire("Nombre de bateaux (1 à 50) : ")
     Lire(N)
   Jusqu'à (N >= 1) et (N <= 50)
2) Ecrire("Coordonnées du bateau en détresse (X Y) : ")
   Lire(Xd, Yd)
3) Pour i de 1 à N faire
     Répéter
       Ecrire("Coordonnées du bateau ", i, " (X Y) : ")
       Lire(Tx[i], Ty[i])
       Unique ← Vrai
       Pour j de 1 à i-1 faire
         Si (Tx[i] = Tx[j]) et (Ty[i] = Ty[j])
           Alors Unique ← Faux
         Fin Si
       Fin Pour
     Jusqu'à Unique
   Fin Pour
4) Fin Saisie
```

---

**Q13 :** Analyser la procédure **Distance** (calcul des distances séparant chaque bateau du bateau en détresse dans le tableau Td).

**A13 :**

```
0) Def Proc Distance(N : Entier ; Xd, Yd : Réel ;
                     Tx, Ty : Tableau[1..50] de Réel ;
                     Var Td : Tableau[1..50] de Réel)
   | i : Entier
1) Pour i de 1 à N faire
     Td[i] ← Racine((Tx[i] - Xd)² + (Ty[i] - Yd)²)
   Fin Pour
2) Fin Distance
```

La distance euclidienne : `d = √((Xb−Xa)² + (Yb−Ya)²)`.

---

**Q14 :** Analyser la procédure **Tri** (tri à bulles simultané de Tx, Ty et Td par ordre croissant des distances).

**A14 :**

```
0) Def Proc Tri(N : Entier ; Var Tx, Ty, Td : Tableau[1..50] de Réel)
   | i, j : Entier
   | TmpX, TmpY, TmpD : Réel
1) Pour i de 1 à N-1 faire
     Pour j de 1 à N-i faire
       Si Td[j] > Td[j+1] Alors
         TmpD    ← Td[j]   : Td[j]   ← Td[j+1]   : Td[j+1]   ← TmpD
         TmpX    ← Tx[j]   : Tx[j]   ← Tx[j+1]   : Tx[j+1]   ← TmpX
         TmpY    ← Ty[j]   : Ty[j]   ← Ty[j+1]   : Ty[j+1]   ← TmpY
       Fin Si
     Fin Pour
   Fin Pour
2) Fin Tri
```

---

**Q15 :** Analyser la procédure **Affiche** (affichage des coordonnées (Tx[i], Ty[i]) dans l'ordre trié).

**A15 :**

```
0) Def Proc Affiche(N : Entier ; Tx, Ty : Tableau[1..50] de Réel)
   | i : Entier
1) Ecrire("Bateaux proches par ordre de distance :")
   Pour i de 1 à N faire
     Ecrire("Bateau ", i, " : X = ", Tx[i], " Y = ", Ty[i])
   Fin Pour
2) Fin Affiche
```
