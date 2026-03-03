import type { PracticeQuestion } from '../types';

/**
 * BAC 2019 — Informatique (Sections: Math, Sciences expérimentales, Sciences techniques)
 * Parsed from the official markdown: "# Informatique – Bac 2019.md"
 *
 * Each question is structured for interactive rendering:
 * - vrai_faux → user clicks V or F for each proposition
 * - fill_table → user fills in values
 * - text → free text / algorithm answer
 * - code → code/algorithm writing
 */
export const BAC_2019_QUESTIONS: PracticeQuestion[] = [
    // ──────────────────────────────────────────────
    // EXERCICE 1 — 4 points
    // ──────────────────────────────────────────────

    {
        id: 'ex1-q1a',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 1a — Déclaration des objets',
        type: 'vrai_faux',
        points: 1,
        codeBlock: `0) Début Inconnu
1) Lire (C1)
2) Lire (C2)
3) C3 ← 0
   Pour i de 1 à Long(C2) faire
     Si (Majus(C2[i]) = Majus(C1))
       Alors C3 ← C3 + 1
     Fin si
   Fin pour
4) Ecrire (C3)
5) Fin Inconnu`,
        questionText:
            'Ci-dessous des extraits de propositions de tableaux de déclaration des objets utilisés. La déclaration correspondante à l\'algorithme **Inconnu** est (V ou F) :',
        options: [
            { id: 'prop1', label: 'Proposition 1 : C1: Chaîne, C2: Chaîne, C3: Entier' },
            { id: 'prop2', label: 'Proposition 2 : C1: Caractère, C2: Caractère, C3: Entier' },
            { id: 'prop3', label: 'Proposition 3 : C1: Chaîne, C2: Caractère, C3: Réel' },
            { id: 'prop4', label: 'Proposition 4 : C1: Caractère, C2: Chaîne, C3: Entier' },
        ],
        correctAnswers: { prop1: 'F', prop2: 'F', prop3: 'F', prop4: 'V' },
    },

    {
        id: 'ex1-q1b',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 1b — Message d\'affichage',
        type: 'vrai_faux',
        points: 1,
        questionText:
            'Afin d\'améliorer le message d\'affichage du résultat de l\'algorithme précédent, l\'instruction numéro 4 sera remplacée par l\'instruction suivante (V ou F) :',
        options: [
            {
                id: 'inst1',
                label:
                    'Ecrire ("Le nombre de caractères majuscules de ",C1," et ",C2," est : ",C3)',
            },
            {
                id: 'inst2',
                label: 'Ecrire ("Le nombre d\'occurrences de ",C1," dans ",C2," est : ",C3)',
            },
            {
                id: 'inst3',
                label: 'Ecrire ("Le nombre de chiffres dans ",C2," est : ",C3)',
            },
            {
                id: 'inst4',
                label:
                    'Ecrire ("Le nombre de caractères communs entre ",C1," et ",C2," est : ",C3)',
            },
        ],
        correctAnswers: { inst1: 'F', inst2: 'V', inst3: 'F', inst4: 'F' },
    },

    {
        id: 'ex1-q2a',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 2a — Séquence algorithmique de la suite U',
        type: 'vrai_faux',
        points: 1,
        questionText:
            'Soit la suite U définie par : U₀ = 1, Uₙ = 1 + 1/Uₙ₋₁ pour tout n > 0.\n\nLa séquence algorithmique qui permet de déterminer le terme Uₙ avec n ≥ 0 est (V ou F) :',
        options: [
            {
                id: 'seq1',
                label: 'Séquence 1',
                contentHtml: `T[1] ← 1\nPour i de 2 à n+1 faire\n  T[i] ← 1+1/T[i-1]\nFin pour\nUn ← T[n+1]`,
            },
            {
                id: 'seq2',
                label: 'Séquence 2',
                contentHtml: `U0 ← 1\nPour i de 1 à n faire\n  Un ← 1+1/U0\nFin pour`,
            },
            {
                id: 'seq3',
                label: 'Séquence 3',
                contentHtml: `Un ← 1\nPour i de 1 à n faire\n  Un ← 1+1/Un\nFin pour`,
            },
            {
                id: 'seq4',
                label: 'Séquence 4',
                contentHtml: `U0 ← 1\nPour i de 1 à n faire\n  Un ← 1+1/U0\n  U0 ← Un\nFin pour\nUn ← U0`,
            },
        ],
        correctAnswers: { seq1: 'V', seq2: 'F', seq3: 'V', seq4: 'V' },
    },

    {
        id: 'ex1-q2b',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 2b — Entête de la fonction',
        type: 'vrai_faux',
        points: 1,
        questionText:
            'L\'entête de la fonction qui permet de déterminer le terme Uₙ avec n ≥ 0 est (V ou F) :',
        options: [
            { id: 'hdr1', label: 'DEF FN Suite (n : Réel) : Réel' },
            { id: 'hdr2', label: 'DEF FN Suite (n : Entier) : Réel' },
            { id: 'hdr3', label: 'DEF FN Suite (n : Entier) : Entier' },
            { id: 'hdr4', label: 'DEF FN Suite (n : Réel) : Entier' },
        ],
        correctAnswers: { hdr1: 'F', hdr2: 'V', hdr3: 'F', hdr4: 'F' },
    },

    // ──────────────────────────────────────────────
    // EXERCICE 2 — 3 points
    // ──────────────────────────────────────────────

    {
        id: 'ex2-q1',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 1 — Valeur finale de nb',
        type: 'fill_table',
        points: 1,
        codeBlock: `nb ← 1
Tant que (x Div 10 ≠ 0) faire
  nb ← nb + 1
  x ← x Div 10
Fin tant que`,
        questionText:
            'Compléter le tableau ci-contre par la valeur finale de **nb** suite à l\'exécution de cette séquence pour chacune des valeurs de x :',
        options: [
            { id: 'x5403', label: 'x = 5403 → nb = ?' },
            { id: 'x176', label: 'x = 176 → nb = ?' },
            { id: 'x3', label: 'x = 3 → nb = ?' },
        ],
        correctAnswers: { x5403: '4', x176: '3', x3: '1' },
    },

    {
        id: 'ex2-q2',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 2 — Rôle de la séquence',
        type: 'text',
        points: 1,
        questionText: 'Donner le rôle de la séquence algorithmique précédente.',
    },

    {
        id: 'ex2-q3',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 3 — Séquence équivalente sans boucle',
        type: 'code',
        points: 1,
        questionText:
            'Écrire une séquence algorithmique équivalente à celle donnée précédemment **sans utiliser une structure itérative**.',
    },

    // ──────────────────────────────────────────────
    // PROBLÈME — 13 points
    // ──────────────────────────────────────────────

    {
        id: 'probleme',
        exerciseLabel: 'Problème',
        questionLabel: 'Problème — Cartes à puces (13 pts)',
        type: 'code',
        points: 13,
        questionText: `Une société commerciale cherche à automatiser l'accès à ses services via des cartes à puces. Chaque carte est caractérisée par un identifiant unique, une date de création et un code d'accès. Pour cela, on propose d'écrire un programme permettant de :

1) Stocker les identifiants de N cartes dans un tableau IDENT (avec 3 ≤ N ≤ 50), sachant que l'identifiant est une chaîne formée de 8 chiffres.

2) Stocker les dates de création de ces N cartes d'accès dans un tableau DATE, sachant qu'une date de création est une chaîne de caractères formée de deux parties : le jour J et le mois M séparés par le caractère "/" (J ∈ [1..31], M ∈ [1..12]).

3) Déterminer dans un tableau CODE les N codes à partir du tableau DATE en utilisant le principe ci-après, sachant qu'un code est une chaîne de 4 chiffres :
   • Concaténer J et M pour former un nombre de 2, 3 ou 4 chiffres.
   • Multiplier ce nombre par un entier aléatoire X ∈ [5..64] → Y.
   • Si Y a 4 chiffres : déplacer le chiffre des milliers vers la droite.
   • Si Y < 1000 : ajouter des zéros à droite jusqu'à longueur 4.
   • Si Y > 9999 : additionner les 4 chiffres de gauche au reste jusqu'à longueur 4.

4) Afficher les informations de chaque carte : Identifiant : Date : Code

Travail demandé :
1. Analyser le problème en le décomposant en modules.
2. Écrire les algorithmes et les tableaux de déclaration des objets relatifs aux modules envisagés.`,
    },
];

/** Metadata for the exam */
export const BAC_2019_META = {
    year: 2019,
    session: 'PRINCIPALE' as const,
    title: 'Informatique — Baccalauréat 2019',
    subtitle: 'Sections : Mathématiques, Sciences expérimentales et Sciences techniques',
    duration: '1h 30',
    coefficient: '0.5',
    totalPoints: 20,
};
