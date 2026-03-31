# Bac Informatique 2016 — Q&A Format
**Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques**
**Durée : 1h30 | Coefficient : 0.5**

---

## Exercice 1 — Validation de propositions V/F (3 points)

**Contexte :** Valider chaque proposition par (V) si elle est correcte ou (F) dans le cas contraire.

---

**Q1 :** L'identificateur d'une variable :
- ne doit pas commencer par un chiffre.
- peut contenir un espace.
- peut contenir le caractère souligné (tiret bas "_").

**A1 :**
- **V** — ne doit pas commencer par un chiffre.
- **F** — peut contenir un espace. *(Un identificateur ne peut pas contenir d'espace.)*
- **V** — peut contenir le caractère souligné (tiret bas "_").

---

**Q2 :** L'instruction qui permet d'affecter à une variable X une valeur aléatoire de l'intervalle [2, 10] est :
- `X ← 2 + Aléa(10)`
- `X ← 2 + Aléa(9)`
- `X ← Aléa(2 + 10)`

**A2 :**
- **F** — `X ← 2 + Aléa(10)` génère un entier dans [2, 11], pas [2, 10].
- **V** — `X ← 2 + Aléa(9)` génère un entier dans [0, 8] puis ajoute 2, soit [2, 10]. ✓
- **F** — `X ← Aléa(2 + 10)` génère un entier dans [0, 11], pas [2, 10].

*Note : `Aléa(n)` retourne un entier aléatoire dans [0, n-1]. Donc pour [2, 10] (9 valeurs), on utilise `2 + Aléa(9)`.*

---

**Q3 :** Une structure de données tableau peut :
- contenir des éléments de types différents.
- être déclarée avec une taille maximale variable.
- avoir des indices de cases de type caractère.

**A3 :**
- **F** — Un tableau regroupe des éléments de **même type** uniquement.
- **F** — La taille maximale d'un tableau est **fixe** à la déclaration.
- **V** — Un tableau peut avoir des indices de type caractère. ✓

---

**Q4 :** Pour le type scalaire énuméré :
- les valeurs énumérées peuvent appartenir à un type prédéfini.
- une valeur énumérée peut être affectée à une variable du même type.
- les opérateurs relationnels "<", ">" et "=" peuvent être appliqués.

**A4 :**
- **F** — Les valeurs énumérées **n'appartiennent pas** à un type prédéfini ; ce sont des identificateurs définis par le programmeur.
- **V** — Une valeur énumérée peut être affectée à une variable du même type. ✓
- **V** — Les opérateurs relationnels peuvent être appliqués (l'ordre est celui de la déclaration). ✓

---

## Exercice 2 — Analyse de la fonction Inconnue (5 points)

**Contexte :** Soient les algorithmes suivants correspondant à un programme principal `Exercice` et à une fonction `Inconnue` appelée par celui-ci :

```
0) Début Exercice
1) Lire(A)
2) Si FN Inconnue(A) Alors
     Ecrire(A, " Vérifie la propriété.")
   Sinon
     Ecrire(A, " Ne vérifie pas la propriété.")
   Fin Si
3) Fin Exercice

0) Def FN Inconnue(C : .............) : .................
1) Répéter
     Valeur(C[1], X, E)
     Efface(C, 1, 1)
   Jusqu'à (C = "") ou (E ≠ 0)
2) Inconnue ← E = 0
3) Fin Inconnue
```

---

**Q5 :** À partir des algorithmes ci-dessus, donner un exemple de chaque élément du tableau suivant.

**A5 :**
```
Elément              | Exemple
Expression booléenne | (C = "") ou (E ≠ 0)
Procédure prédéfinie | Valeur(C[1], X, E) ou Efface(C, 1, 1)
Paramètre formel     | C
Paramètre effectif   | A
```

*Note : `FN Inconnue(A)` est aussi accepté comme exemple d'expression booléenne.*

---

**Q6 :** Compléter l'entête de la fonction `Inconnue` par les types appropriés.

**A6 :**
```
Def FN Inconnue(C : Chaîne) : Booléen
```

*Note : C est une chaîne de caractères (on y applique `C[1]`, `Efface`, `C = ""`). La fonction retourne un booléen car son résultat est `E = 0`, une expression booléenne.*

---

**Q7 :** Compléter le tableau de déclaration des objets locaux de la fonction `Inconnue`.

**A7 :**
```
TDOL :
  Objet | Type / Nature | Rôle
  X     | Entier / Réel | Valeur numérique extraite du caractère C[1]
  E     | Entier        | Position d'erreur retournée par Valeur() (0 si conversion réussie)
```

---

**Q8 :** Parmi les variables A, C, X et E, lesquelles ne sont pas visibles par le programme principal ?

**A8 :**
```
Variables non visibles par le programme principal : C, X, E
```

*Note : C, X et E sont des variables locales à la fonction `Inconnue`. Seule A est déclarée dans le programme principal `Exercice` et donc visible par lui.*

---

**Q9 :** Donner le résultat affiché par le programme `Exercice` pour chacune des valeurs suivantes de A.

**A9 :**

- `A = "523"` → **523 Vérifie la propriété.**
- `A = "-523"` → **-523 Ne vérifie pas la propriété.**
- `A = "5.23"` → **5.23 Ne vérifie pas la propriété.**
- `A = "A5B3"` → **A5B3 Ne vérifie pas la propriété.**

*Déroulement pour `A = "523"` : Valeur("5", X, E) → E=0 ; Efface → C="23". Valeur("2", X, E) → E=0 ; Efface → C="3". Valeur("3", X, E) → E=0 ; Efface → C="". Condition C="" atteinte. Inconnue ← (E=0) = Vrai.*

*Pour "-523" : Valeur("-", X, E) → E≠0. Condition E≠0 atteinte. Inconnue ← (E=0) = Faux.*

---

**Q10 :** En déduire le rôle de la fonction `Inconnue`.

**A10 :**
La fonction `Inconnue` permet de **vérifier si une chaîne est formée uniquement de chiffres** (entiers positifs). Elle retourne Vrai si tous les caractères sont des chiffres, Faux sinon.

---

## Problème — Localisation de bateaux (12 points)

**Contexte :** Un bateau en détresse a lancé un SOS. Le commandant dispose des coordonnées (X, Y) de N bateaux proches via radar. Le programme doit :
1. Saisir les coordonnées du bateau en détresse (Xd, Yd).
2. Saisir les coordonnées de N autres bateaux dans deux tableaux Tx (abscisses) et Ty (ordonnées), avec 1 ≤ N ≤ 50 et aucune coordonnée identique entre bateaux.
3. Remplir un tableau Td par les distances séparant chaque bateau du bateau en détresse.
4. Afficher les coordonnées des bateaux du plus proche au plus loin.

**Formule de distance :** `dAB = √((Xb-Xa)² + (Yb-Ya)²)`

**Exemple :** Pour (Xd, Yd) = (500, 300), N = 5 :

| Tx | 1000 | 500 | 100.25 | -350 | 1200 |
|----|------|-----|--------|------|------|
| Ty | -300 | 400 | -90 | 75 | 358.14 |
| Td | 781.02 | 100 | 558.48 | 879.28 | 702.41 |

Affichage : `(500, 400) (100.25, -90) (1200, 358.14) (1000, -300) (-350, 75)`

---

**Q11 :** Analyser le problème en le décomposant en modules (analyse descendante).

**A11 :**
```
Nom : SOS
  Résultat ← PROC Affiche(N, Tx, Ty)
  (Tx, Ty) ← PROC Tri(N, Tx, Ty, Td)
  Td ← PROC Distance(N, Xd, Yd, Tx, Ty, Td)
  (N, Xd, Yd, Tx, Ty) ← PROC Saisie(N, Xd, Yd, Tx, Ty)
Fin SOS

TDNT :
  Tab = Tableau de 50 réels

TDOG :
  Objet    | Type/Nature | Rôle
  N        | Entier      | Nombre de bateaux proches
  Xd, Yd   | Réel        | Coordonnées du bateau en détresse
  Tx       | Tab         | Tableau des abscisses des bateaux
  Ty       | Tab         | Tableau des ordonnées des bateaux
  Td       | Tab         | Tableau des distances au bateau en détresse
  Saisie   | Procédure   | Saisit N, Xd, Yd, Tx et Ty
  Distance | Procédure   | Remplit le tableau des distances Td
  Tri      | Procédure   | Trie Tx, Ty et Td par ordre croissant des distances
  Affiche  | Procédure   | Affiche les coordonnées des bateaux triés
```

---

**Q12 :** Analyser la procédure **Saisie** (saisie des coordonnées avec contrôle d'unicité).

**A12 :**
```
0) DEF PROC Saisie(Var N : entier ; Var Xd, Yd : réel ; Var Tx, Ty : Tab)
1) Xd, Yd ← Donnée("Introduire les coordonnées du bateau en détresse : ")
2) Répéter
     N ← Donnée("Donner le nombre de bateaux les plus proches : ")
   Jusqu'à (N dans [1..50])
3) Répéter
     Tx[1], Ty[1] ← Donnée("Introduire les coordonnées du bateau proche n°1 : ")
   Jusqu'à ((Tx[1] ≠ Xd) OU (Ty[1] ≠ Yd))
   Pour i de 2 à N Faire
     Répéter
       Tx[i], Ty[i] ← Donnée("Introduire les coordonnées du bateau proche n°", i, " : ")
     Jusqu'à (NON(FN Existe(Tx[i], Ty[i], Tx, Ty, i))) ET ((Tx[i] ≠ Xd) OU (Ty[i] ≠ Yd))
   FinPour
4) Fin Saisie

TDOL :
  i      | Entier   | Compteur
  Existe | Fonction | Vérifie l'unicité des coordonnées parmi les bateaux déjà saisis
```

*Fonction auxiliaire Existe :*
```
0) DEF FN Existe(x, y : réel ; T1, T2 : Tab ; p : entier) : booléen
1) i ← 0
   Répéter
     i ← i + 1
     test ← (T1[i] = x) ET (T2[i] = y)
   Jusqu'à (i = p-1) OU (test = Vrai)
2) Existe ← test
3) Fin Existe

TDOL :
  i    | Entier  | Compteur
  test | Booléen | Résultat du test de correspondance
```

---

**Q13 :** Analyser la procédure **Distance** (calcul des distances).

**A13 :**
```
0) DEF PROC Distance(N : entier ; Xd, Yd : réel ; Tx, Ty : Tab ; Var Td : Tab)
1) Pour i de 1 à N Faire
     Td[i] ← Racine_carrée(Carré(Tx[i] - Xd) + Carré(Ty[i] - Yd))
   FinPour
2) Fin Distance

TDOL :
  i | Entier | Compteur
```

---

**Q14 :** Analyser la procédure **Tri** (tri à bulles simultané de Tx, Ty et Td par ordre croissant de Td).

**A14 :**
```
0) DEF PROC Tri(N : entier ; Var Tx, Ty, Td : Tab)
1) Répéter
     Test ← Faux
     Pour i de 1 à N-1 Faire
       Si (Td[i] > Td[i+1]) Alors
         PROC Permut(Td[i], Td[i+1])
         PROC Permut(Tx[i], Tx[i+1])
         PROC Permut(Ty[i], Ty[i+1])
         Test ← Vrai
       FinSi
     FinPour
     N ← N - 1
   Jusqu'à (Test = Faux) OU (N = 1)
2) Fin Tri

TDOL :
  i      | Entier    | Compteur
  Test   | Booléen   | Indique si une permutation a eu lieu dans la passe courante
  Permut | Procédure | Permute deux valeurs réelles
```

*Procédure auxiliaire Permut :*
```
0) DEF PROC Permut(Var x, y : réel)
1) aux ← x
   x ← y
   y ← aux
2) Fin Permut

TDOL :
  aux | Réel | Variable auxiliaire d'échange
```

*Note : Les trois tableaux Tx, Ty et Td sont permutés simultanément pour maintenir la cohérence entre coordonnées et distances.*

---

**Q15 :** Analyser la procédure **Affiche** (affichage des coordonnées dans l'ordre trié).

**A15 :**
```
0) DEF PROC Affiche(N : entier ; Tx, Ty : Tab)
1) Pour i de 1 à N Faire
     Ecrire("(", Tx[i], ", ", Ty[i], ")")
   FinPour
2) Fin Affiche

TDOL :
  i | Entier | Compteur
```

---

*Source : Épreuve officielle du Baccalauréat Tunisien — Informatique, Session 2016, Sections Scientifiques.*
