import type { PracticeQuestion } from '../types';

/**
 * BAC 2015 — Informatique
 * Sections : Sciences de l'informatique, Mathématiques, Sciences expérimentales, Technique
 * Durée : 1h30 | Coefficient : 0.5
 * Parsed from: bac_info_2015_qa.md
 */
export const BAC_2015_QUESTIONS: PracticeQuestion[] = [
    // ──────────────────────────────────────────────
    // EXERCICE 1 — 5 points (Vrai / Faux)
    // ──────────────────────────────────────────────

    {
        id: 'ex1-q1',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 1 — Algorithme',
        type: 'vrai_faux',
        points: 1,
        questionText:
            '**Q1 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F).\n\n'
            + 'Un algorithme :',
        options: [
            { id: 'q1-a', label: 'est une suite finie d\'actions permettant de résoudre un problème donné.' },
            { id: 'q1-b', label: 'doit obligatoirement contenir une action de boucle.' },
            { id: 'q1-c', label: 'peut avoir plusieurs résultats pour les mêmes données.' },
        ],
        correctAnswers: {
            'q1-a': 'V',
            'q1-b': 'F',
            'q1-c': 'F',
        },
    },

    {
        id: 'ex1-q2',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 2 — Identificateur',
        type: 'vrai_faux',
        points: 1,
        questionText:
            '**Q2 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F).\n\n'
            + 'Un identificateur :',
        options: [
            { id: 'q2-a', label: 'peut commencer par le chiffre 0.' },
            { id: 'q2-b', label: 'peut contenir le caractère tiret bas « _ ».' },
            { id: 'q2-c', label: 'peut contenir des espaces.' },
        ],
        correctAnswers: {
            'q2-a': 'F',
            'q2-b': 'V',
            'q2-c': 'F',
        },
    },

    {
        id: 'ex1-q3',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 3 — Tableau',
        type: 'vrai_faux',
        points: 1,
        questionText:
            '**Q3 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F).\n\n'
            + 'Un tableau :',
        options: [
            { id: 'q3-a', label: 'peut contenir des éléments de types différents.' },
            { id: 'q3-b', label: 'est caractérisé par un nom, un type et une taille maximale.' },
            { id: 'q3-c', label: 'est indicé à partir de 1.' },
        ],
        correctAnswers: {
            'q3-a': 'F',
            'q3-b': 'V',
            'q3-c': 'V',
        },
    },

    {
        id: 'ex1-q4',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 4 — Type scalaire',
        type: 'vrai_faux',
        points: 1,
        questionText:
            '**Q4 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F).\n\n'
            + 'Pour le type scalaire intervalle :',
        options: [
            { id: 'q4-a', label: 'le type de base peut être entier, réel ou caractère.' },
            { id: 'q4-b', label: 'le type de base peut être énuméré.' },
            { id: 'q4-c', label: 'il hérite des opérations du type de base.' },
        ],
        correctAnswers: {
            'q4-a': 'F',
            'q4-b': 'V',
            'q4-c': 'V',
        },
    },

    {
        id: 'ex1-q5',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 5 — Enregistrement',
        type: 'vrai_faux',
        points: 1,
        questionText:
            '**Q5 :** Pour chaque proposition, indiquer Vrai (V) ou Faux (F).\n\n'
            + 'Un enregistrement :',
        options: [
            { id: 'q5-a', label: 'regroupe des éléments de même type.' },
            { id: 'q5-b', label: 'peut avoir un champ de type tableau.' },
            { id: 'q5-c', label: 'peut avoir un champ de type enregistrement.' },
        ],
        correctAnswers: {
            'q5-a': 'F',
            'q5-b': 'V',
            'q5-c': 'V',
        },
    },

    // ──────────────────────────────────────────────
    // EXERCICE 2 — 3 points (Analyse de MaxMin)
    // ──────────────────────────────────────────────

    {
        id: 'ex2-q6',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 6 — Types des paramètres',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Soit la procédure `MaxMin` dont l\'entête est :\n'
            + '`DEF PROC MaxMin(N : Entier ; T : Tab ; Var Max, Min : Réel)`\n\n'
            + '**Q6 :** Compléter l\'entête en précisant les types des paramètres formels : quel est le type de N, T, Max et Min ?',
    },

    {
        id: 'ex2-q7',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 7 — Mode de passage',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Entête : `DEF PROC MaxMin(N : Entier ; T : Tab ; Var Max, Min : Réel)`\n\n'
            + '**Q7 :** Préciser le mode de passage de chaque paramètre (par valeur ou par variable) et justifier.',
    },

    {
        id: 'ex2-q8',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 8 — Rôle de MaxMin',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** La procédure `MaxMin` cherche le maximum et le minimum dans un tableau T de N réels.\n\n'
            + '**Q8 :** Donner le rôle de la procédure `MaxMin`.',
    },

    // ──────────────────────────────────────────────
    // PROBLÈME — 12 points (Gestion des notes)
    // ──────────────────────────────────────────────

    {
        id: 'ex3-q9',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 9 — Analyse descendante',
        type: 'text',
        points: 2,
        questionText:
            '**Contexte :** Un lycée souhaite gérer les notes de ses élèves. Le programme doit :\n'
            + '1. Saisir les noms et les notes de N élèves (1 ≤ N ≤ 50).\n'
            + '2. Calculer la moyenne de chaque élève.\n'
            + '3. Trier les élèves par ordre décroissant de moyenne.\n'
            + '4. Afficher le classement final.\n\n'
            + '**Q9 :** Analyser le problème en le décomposant en modules (analyse descendante). Dresser le TDOG.',
    },

    {
        id: 'ex3-q10',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 10 — Procédure Saisie',
        type: 'text',
        points: 2,
        questionText:
            '**Q10 :** Analyser la procédure **Saisie** permettant de saisir les noms et les notes de N élèves avec contrôle de validité (N dans [1..50], notes dans [0..20]).',
    },

    {
        id: 'ex3-q11',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 11 — Procédure Calcul',
        type: 'text',
        points: 2,
        questionText:
            '**Q11 :** Analyser la procédure **Calcul** permettant de calculer la moyenne de chaque élève à partir de ses notes.',
    },

    {
        id: 'ex3-q12',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 12 — Procédure Tri',
        type: 'text',
        points: 3,
        questionText:
            '**Q12 :** Analyser la procédure **Tri** permettant de trier les élèves par ordre décroissant de leur moyenne (tri par sélection ou tri à bulles).',
    },

    {
        id: 'ex3-q13',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 13 — Procédure Affiche',
        type: 'text',
        points: 3,
        questionText:
            '**Q13 :** Analyser la procédure **Affiche** permettant d\'afficher le classement des élèves (avec gestion des ex-æquo : même rang si même moyenne).',
    },
];

export const BAC_2015_META = {
    year: 2015,
    session: 'PRINCIPALE' as const,
    title: 'Informatique — Baccalauréat 2015',
    subtitle: 'Sections : SI, Mathématiques, Sciences expérimentales, Technique',
    duration: '1h 30',
    coefficient: '0.5',
    totalPoints: 20,
};
