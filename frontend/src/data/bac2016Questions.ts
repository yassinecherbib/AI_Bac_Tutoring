import type { PracticeQuestion } from '../types';

/**
 * BAC 2016 — Informatique
 * Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques
 * Durée : 1h30 | Coefficient : 0.5
 * Parsed from: bac_info_2016_qa.md
 */
export const BAC_2016_QUESTIONS: PracticeQuestion[] = [
    // ──────────────────────────────────────────────
    // EXERCICE 1 — 3 points (Vrai / Faux)
    // ──────────────────────────────────────────────

    {
        id: 'ex1-q1',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 1 — Identificateur',
        type: 'vrai_faux',
        points: 0.75,
        questionText:
            '**Q1 :** Valider chaque proposition par (V) si elle est correcte ou (F) dans le cas contraire.\n\n'
            + 'L\'identificateur d\'une variable :',
        options: [
            { id: 'q1-a', label: 'ne doit pas commencer par un chiffre.' },
            { id: 'q1-b', label: 'peut contenir un espace.' },
            { id: 'q1-c', label: 'peut contenir le caractère souligné (tiret bas "_").' },
        ],
        correctAnswers: {
            'q1-a': 'V',
            'q1-b': 'F',
            'q1-c': 'V',
        },
    },

    {
        id: 'ex1-q2',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 2 — Instruction Aléa',
        type: 'vrai_faux',
        points: 0.75,
        questionText:
            '**Q2 :** Valider chaque proposition par (V) ou (F).\n\n'
            + 'L\'instruction qui permet d\'affecter à une variable X une valeur aléatoire de l\'intervalle [2, 10] est :',
        options: [
            { id: 'q2-a', label: 'X ← 2 + Aléa(10)' },
            { id: 'q2-b', label: 'X ← 2 + Aléa(9)' },
            { id: 'q2-c', label: 'X ← Aléa(2 + 10)' },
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
        points: 0.75,
        questionText:
            '**Q3 :** Valider chaque proposition par (V) ou (F).\n\n'
            + 'Une structure de données tableau peut :',
        options: [
            { id: 'q3-a', label: 'contenir des éléments de types différents.' },
            { id: 'q3-b', label: 'être déclarée avec une taille maximale variable.' },
            { id: 'q3-c', label: 'avoir des indices de cases de type caractère.' },
        ],
        correctAnswers: {
            'q3-a': 'F',
            'q3-b': 'F',
            'q3-c': 'V',
        },
    },

    {
        id: 'ex1-q4',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 4 — Type scalaire énuméré',
        type: 'vrai_faux',
        points: 0.75,
        questionText:
            '**Q4 :** Valider chaque proposition par (V) ou (F).\n\n'
            + 'Pour le type scalaire énuméré :',
        options: [
            { id: 'q4-a', label: 'les valeurs énumérées peuvent appartenir à un type prédéfini.' },
            { id: 'q4-b', label: 'une valeur énumérée peut être affectée à une variable du même type.' },
            { id: 'q4-c', label: 'les opérateurs relationnels "<", ">" et "=" peuvent être appliqués.' },
        ],
        correctAnswers: {
            'q4-a': 'F',
            'q4-b': 'V',
            'q4-c': 'V',
        },
    },

    // ──────────────────────────────────────────────
    // EXERCICE 2 — 5 points (Fonction Inconnue)
    // ──────────────────────────────────────────────

    {
        id: 'ex2-q5',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 5 — Éléments de l\'algorithme',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Soient les algorithmes suivants :\n'
            + '```\n'
            + '0) Début Exercice\n'
            + '1) Lire(A)\n'
            + '2) Si FN Inconnue(A) Alors\n'
            + '     Ecrire(A, " Vérifie la propriété.")\n'
            + '   Sinon\n'
            + '     Ecrire(A, " Ne vérifie pas la propriété.")\n'
            + '   Fin Si\n'
            + '3) Fin Exercice\n'
            + '\n'
            + '0) Def FN Inconnue(C : ...) : ...\n'
            + '1) Répéter\n'
            + '     Valeur(C[1], X, E)\n'
            + '     Efface(C, 1, 1)\n'
            + '   Jusqu\'à (C = "") ou (E ≠ 0)\n'
            + '2) Inconnue ← E = 0\n'
            + '3) Fin Inconnue\n'
            + '```\n\n'
            + '**Q5 :** Donner un exemple de chacun des éléments suivants : expression booléenne, procédure prédéfinie, paramètre formel, paramètre effectif.',
    },

    {
        id: 'ex2-q6',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 6 — Entête de Inconnue',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** La fonction `Inconnue` prend une chaîne `C` et retourne un résultat booléen. Elle extrait chaque caractère et tente de le convertir en nombre.\n\n'
            + '**Q6 :** Compléter l\'entête de la fonction `Inconnue` par les types appropriés :\n'
            + '`Def FN Inconnue(C : .............) : .............`',
    },

    {
        id: 'ex2-q7',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 7 — Objets locaux de Inconnue',
        type: 'text',
        points: 1,
        questionText:
            '**Q7 :** Compléter le tableau de déclaration des objets locaux (TDOL) de la fonction `Inconnue` (variables X et E).',
    },

    {
        id: 'ex2-q8',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 8 — Visibilité des variables',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q8 :** Parmi les variables A, C, X et E, lesquelles ne sont pas visibles par le programme principal `Exercice` ? Justifier.',
    },

    {
        id: 'ex2-q9',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 9 — Traces d\'exécution',
        type: 'text',
        points: 1,
        questionText:
            '**Q9 :** Donner le résultat affiché par le programme `Exercice` pour :\n'
            + '- A = "523"\n'
            + '- A = "-523"\n'
            + '- A = "5.23"\n'
            + '- A = "A5B3"',
    },

    {
        id: 'ex2-q10',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 10 — Rôle de Inconnue',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q10 :** En déduire le rôle de la fonction `Inconnue`.',
    },

    // ──────────────────────────────────────────────
    // PROBLÈME — 12 points (Localisation de bateaux)
    // ──────────────────────────────────────────────

    {
        id: 'ex3-q11',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 11 — Analyse descendante',
        type: 'text',
        points: 2,
        questionText:
            '**Contexte :** Un bateau en détresse a lancé un SOS. Le commandant dispose des coordonnées (X, Y) de N bateaux proches (1 ≤ N ≤ 50). Le programme doit :\n'
            + '1. Saisir les coordonnées du bateau en détresse (Xd, Yd).\n'
            + '2. Saisir N paires de coordonnées dans Tx et Ty (aucune identique entre bateaux).\n'
            + '3. Calculer les distances dans Td : `d = √((Xb-Xa)² + (Yb-Ya)²)`.\n'
            + '4. Afficher les coordonnées du plus proche au plus loin.\n\n'
            + '**Q11 :** Analyser le problème en le décomposant en modules (analyse descendante).',
    },

    {
        id: 'ex3-q12',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 12 — Procédure Saisie',
        type: 'text',
        points: 3,
        questionText:
            '**Q12 :** Analyser la procédure **Saisie** (saisie de N, Xd, Yd et des N paires de coordonnées avec contrôle d\'unicité).',
    },

    {
        id: 'ex3-q13',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 13 — Procédure Distance',
        type: 'text',
        points: 2,
        questionText:
            '**Q13 :** Analyser la procédure **Distance** (calcul des distances séparant chaque bateau du bateau en détresse ; remplir le tableau Td).',
    },

    {
        id: 'ex3-q14',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 14 — Procédure Tri',
        type: 'text',
        points: 3,
        questionText:
            '**Q14 :** Analyser la procédure **Tri** (tri à bulles simultané de Tx, Ty et Td par ordre croissant des distances).',
    },

    {
        id: 'ex3-q15',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 15 — Procédure Affiche',
        type: 'text',
        points: 2,
        questionText:
            '**Q15 :** Analyser la procédure **Affiche** (affichage des coordonnées (Tx[i], Ty[i]) dans l\'ordre trié).',
    },
];

export const BAC_2016_META = {
    year: 2016,
    session: 'PRINCIPALE' as const,
    title: 'Informatique — Baccalauréat 2016',
    subtitle: 'Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques',
    duration: '1h 30',
    coefficient: '0.5',
    totalPoints: 20,
};
