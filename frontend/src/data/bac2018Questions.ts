import type { PracticeQuestion } from '../types';

/**
 * BAC 2018 — Informatique (Sections: Math, Sciences expérimentales, Sciences techniques)
 * Parsed from: bac_info_2018_qa.md
 */
export const BAC_2018_QUESTIONS: PracticeQuestion[] = [
    // ──────────────────────────────────────────────
    // EXERCICE 1 — 4 points
    // ──────────────────────────────────────────────

    {
        id: 'ex1-q1',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 1 — Concaténation',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.\n'
            + 'Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58.\n\n'
            + '**Q1 :** Quelle instruction algorithmique permet d\'obtenir Ch contenant "Bac 2017/2018" ?',
    },

    {
        id: 'ex1-q2',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 2 — Partie entière',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.\n'
            + 'Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58.\n\n'
            + '**Q2 :** Quelle instruction algorithmique permet d\'obtenir Q contenant 19 ?',
    },

    {
        id: 'ex1-q3',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 3 — Conversion',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.\n'
            + 'Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58.\n\n'
            + '**Q3 :** Quelle instruction algorithmique permet d\'obtenir R contenant 2017 ?',
    },

    {
        id: 'ex1-q4',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 4 — Effacement',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Ch1, Ch2 et Ch sont de type chaîne ; P de type réel ; R et Q de type entier.\n'
            + 'Initialisations : Ch1 = "Bac", Ch2 = "2017/2018", P = 19.58. Ch contient "Bac 2017/2018" (après concaténation).\n\n'
            + '**Q4 :** Quelle instruction algorithmique permet d\'obtenir Ch contenant "Bac 2018" (en supprimant "2017/") ?',
    },

    // ──────────────────────────────────────────────
    // EXERCICE 2 — 4 points
    // ──────────────────────────────────────────────

    {
        id: 'ex2-q5',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 5 — Produit a × b',
        type: 'vrai_faux',
        points: 1,
        codeBlock: `FN F1(a,b : entier) : entier       | FN F2(a,b : entier) : entier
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
Fin F4`,
        questionText:
            'Les 5 fonctions ci-dessus prennent deux entiers strictement positifs a et b en paramètres.\n\n'
            + 'Pour calculer le **produit de a par b**, quelle(s) fonction(s) peut-on utiliser parmi F1 à F5 ? (V ou F pour chaque fonction)',
        options: [
            { id: 'f1', label: 'F1' },
            { id: 'f2', label: 'F2' },
            { id: 'f3', label: 'F3' },
            { id: 'f4', label: 'F4' },
            { id: 'f5', label: 'F5' },
        ],
        correctAnswers: { f1: 'V', f2: 'F', f3: 'F', f4: 'F', f5: 'F' },
    },

    {
        id: 'ex2-q6',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 6 — Puissance a^b',
        type: 'vrai_faux',
        points: 1,
        codeBlock: `FN F1(a,b : entier) : entier       | FN F2(a,b : entier) : entier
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
Fin F4`,
        questionText:
            'Pour calculer **a^b**, quelle(s) fonction(s) peut-on utiliser parmi F1 à F5 ? (V ou F pour chaque fonction)',
        options: [
            { id: 'f1', label: 'F1' },
            { id: 'f2', label: 'F2' },
            { id: 'f3', label: 'F3' },
            { id: 'f4', label: 'F4' },
            { id: 'f5', label: 'F5' },
        ],
        correctAnswers: { f1: 'F', f2: 'V', f3: 'F', f4: 'F', f5: 'F' },
    },

    {
        id: 'ex2-q7',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 7 — PGCD',
        type: 'vrai_faux',
        points: 1,
        codeBlock: `FN F1(a,b : entier) : entier       | FN F2(a,b : entier) : entier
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
Fin F4`,
        questionText:
            'Pour calculer le **PGCD de a et b**, quelle(s) fonction(s) peut-on utiliser parmi F1 à F5 ? (V ou F pour chaque fonction)',
        options: [
            { id: 'f1', label: 'F1' },
            { id: 'f2', label: 'F2' },
            { id: 'f3', label: 'F3' },
            { id: 'f4', label: 'F4' },
            { id: 'f5', label: 'F5' },
        ],
        correctAnswers: { f1: 'F', f2: 'F', f3: 'F', f4: 'V', f5: 'V' },
    },

    {
        id: 'ex2-q8',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 8 — Somme [a..b]',
        type: 'vrai_faux',
        points: 1,
        codeBlock: `FN F1(a,b : entier) : entier       | FN F2(a,b : entier) : entier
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
Fin F4`,
        questionText:
            'Pour calculer la **somme des entiers de l\'intervalle [a..b]**, quelle(s) fonction(s) peut-on utiliser parmi F1 à F5 ? (V ou F pour chaque fonction)',
        options: [
            { id: 'f1', label: 'F1' },
            { id: 'f2', label: 'F2' },
            { id: 'f3', label: 'F3' },
            { id: 'f4', label: 'F4' },
            { id: 'f5', label: 'F5' },
        ],
        correctAnswers: { f1: 'F', f2: 'F', f3: 'V', f4: 'F', f5: 'F' },
    },

    // ──────────────────────────────────────────────
    // PROBLÈME — 12 points
    // ──────────────────────────────────────────────

    {
        id: 'ex3-q9',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 9 — Analyse descendante',
        type: 'text',
        points: 2,
        questionText: `**Problème — Gestion d'un groupe social fermé**

On veut réaliser une application permettant à l'administrateur d'un groupe fermé d'afficher :
1. La liste des adhérents ayant envoyé un commentaire donné.
2. La liste des adhérents inactifs (n'ayant envoyé aucun commentaire).

**Structures de données :**
- Tableau A : noms des Na adhérents (5 ≤ Na ≤ 50), noms uniques, ≥ 3 caractères, commençant par une majuscule.
- Tableau M : les Nm commentaires (2 < Nm ≤ 100), format NumE#commentaire.
- Tableau Occ : nombre de commentaires envoyés par chaque adhérent.

**Q9 :** Analyser le problème principal en le décomposant en modules (analyse descendante).`,
    },

    {
        id: 'ex3-q10',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 10 — RemplirA',
        type: 'code',
        points: 3,
        questionText:
            '**Q10 :** Écrire l\'algorithme de la procédure **RemplirA** (saisie des noms des adhérents avec respect des contraintes).',
    },

    {
        id: 'ex3-q11',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 11 — RemplirM',
        type: 'code',
        points: 3,
        questionText:
            '**Q11 :** Écrire l\'algorithme de la procédure **RemplirM** (saisie des commentaires et calcul des occurrences).',
    },

    {
        id: 'ex3-q12',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 12 — Inactifs',
        type: 'code',
        points: 2,
        questionText:
            '**Q12 :** Écrire l\'algorithme de la procédure **Inactifs** (affichage des adhérents n\'ayant envoyé aucun commentaire).',
    },

    {
        id: 'ex3-q13',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 13 — Recherche',
        type: 'code',
        points: 2,
        questionText:
            '**Q13 :** Écrire l\'algorithme de la procédure **Recherche** (affichage des adhérents ayant envoyé un commentaire donné).',
    },
];

export const BAC_2018_META = {
    year: 2018,
    session: 'PRINCIPALE' as const,
    title: 'Informatique — Baccalauréat 2018',
    subtitle: 'Sections : Mathématiques, Sciences expérimentales et Sciences techniques',
    duration: '1h 30',
    coefficient: '0.5',
    totalPoints: 20,
};
