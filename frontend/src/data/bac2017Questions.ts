import type { PracticeQuestion } from '../types';

/**
 * BAC 2017 — Informatique
 * Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques
 * Durée : 1h30 | Coefficient : 0.5
 * Parsed from: bac_info_2017_qa.md
 */
export const BAC_2017_QUESTIONS: PracticeQuestion[] = [
    // ──────────────────────────────────────────────
    // EXERCICE 1 — 2.5 points (Correction de propositions)
    // ──────────────────────────────────────────────

    {
        id: 'ex1-q1',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 1 — Recherche dichotomique',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q1 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire :\n\n'
            + '> "La recherche dichotomique est une méthode de recherche appliquée sur un tableau **quelconque**."',
    },

    {
        id: 'ex1-q2',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 2 — Tableau',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q2 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire :\n\n'
            + '> "Un tableau est une structure de données permettant de regrouper plusieurs éléments de **types différents**."',
    },

    {
        id: 'ex1-q3',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 3 — Paramètres formels',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q3 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire :\n\n'
            + '> "Les paramètres formels sont utilisés lors de **l\'appel** d\'un sous-programme."',
    },

    {
        id: 'ex1-q4',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 4 — Priorité des opérateurs',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q4 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire :\n\n'
            + '> "L\'évaluation d\'une expression formée par des opérateurs ayant la même priorité se fait **de gauche à droite ou de droite à gauche**."',
    },

    {
        id: 'ex1-q5',
        exerciseLabel: 'Exercice 1',
        questionLabel: 'Question 5 — Type scalaire énuméré',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q5 :** La proposition suivante est **erronée**. Réécrire-la en apportant la correction nécessaire :\n\n'
            + '> "Le type scalaire énuméré définit un ensemble ordonné et fini de valeurs **appartenant à un type prédéfini**."',
    },

    // ──────────────────────────────────────────────
    // EXERCICE 2 — 5.5 points (Insertion dans une chaîne)
    // ──────────────────────────────────────────────

    {
        id: 'ex2-q6',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 6 — Tableau de déclaration',
        type: 'text',
        points: 1,
        questionText:
            '**Contexte :** Soit l\'algorithme "Exercice" suivant :\n'
            + '```\n'
            + '0) Début Exercice\n'
            + '1) Lire(ch1)\n'
            + '   Lire(ch2)\n'
            + '   Répéter\n'
            + '     Lire(p)\n'
            + '   Jusqu\'à (p ≤ long(ch1))\n'
            + '2) ch ← ""\n'
            + '   Pour i de 1 à p-1 faire\n'
            + '     ch ← ch + ch1[i]\n'
            + '   Fin pour\n'
            + '3) ch ← ch + ch2\n'
            + '4) Pour i de p à long(ch1) faire\n'
            + '     ch ← ch + ch1[i]\n'
            + '   Fin pour\n'
            + '5) ch1 ← ch\n'
            + '6) Ecrire(ch1)\n'
            + '7) Fin Exercice\n'
            + '```\n'
            + '**ch1, ch2, ch : chaîne | p, i : entier**\n\n'
            + '**Q6 :** Dresser le tableau de déclaration des objets (T.D.O) de cet algorithme.',
    },

    {
        id: 'ex2-q7',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 7 — Modules prédéfinis équivalents',
        type: 'text',
        points: 1.5,
        questionText:
            '**Q7 :** Proposer pour chacun des blocs d\'instructions n°2 et n°4 une expression équivalente utilisant un ou plusieurs modules prédéfinis.\n\n'
            + '- Séquence n°2 (construction de la sous-chaîne de ch1 jusqu\'à p-1) :\n'
            + '- Séquence n°4 (ajout de la fin de ch1 à partir de p) :',
    },

    {
        id: 'ex2-q8',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 8 — Trace pour ch1="BAC 2017", ch2="2016/", p=5',
        type: 'text',
        points: 1.5,
        questionText:
            '**Q8 :** Quel sera le résultat affiché par cet algorithme pour :\n'
            + '- `ch1 = "BAC 2017"`\n'
            + '- `ch2 = "2016/"`\n'
            + '- `p = 5`',
    },

    {
        id: 'ex2-q9',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 9 — Rôle de l\'algorithme',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q9 :** Déduire le rôle de cet algorithme (que fait-il en général ?).',
    },

    {
        id: 'ex2-q10',
        exerciseLabel: 'Exercice 2',
        questionLabel: 'Question 10 — Module prédéfini équivalent',
        type: 'text',
        points: 1,
        questionText:
            '**Q10 :** Quel est le module prédéfini qui peut jouer le même rôle que cet algorithme ? Proposer l\'appel correspondant.',
    },

    // ──────────────────────────────────────────────
    // PROBLÈME — 12 points (Hitparade)
    // ──────────────────────────────────────────────

    {
        id: 'ex3-q11',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 11 — Analyse descendante',
        type: 'text',
        points: 2,
        questionText:
            '**Contexte :** Une station de radio organise un concours "Hitparade" pour classer 5 chansons. Chaque participant choisit son titre préféré, ce qui ajoute 3 points au score correspondant. Le programme doit afficher le classement final (même rang pour les chansons ex-æquo).\n\n'
            + '- T1 : tableau des 5 titres (lettres alphabétiques et espaces uniquement)\n'
            + '- T2 : tableau des scores (initialisés à 0, +3 par vote)\n'
            + '- N : nombre de participants (5 ≤ N ≤ 100)\n\n'
            + '**Q11 :** Analyser le problème principal en le décomposant en modules (analyse descendante). Dresser le TDOG.',
    },

    {
        id: 'ex3-q12',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 12 — Procédure Chanson',
        type: 'text',
        points: 2.5,
        questionText:
            '**Q12 :** Écrire l\'algorithme du module **Chanson** (saisie des 5 titres avec vérification : uniquement lettres alphabétiques et espaces).',
    },

    {
        id: 'ex3-q13',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 13 — Procédure Saisir',
        type: 'text',
        points: 0.5,
        questionText:
            '**Q13 :** Écrire l\'algorithme du module **Saisir** (saisie du nombre de participants N avec contrainte 5 ≤ N ≤ 100).',
    },

    {
        id: 'ex3-q14',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 14 — Procédure Score',
        type: 'text',
        points: 2,
        questionText:
            '**Q14 :** Écrire l\'algorithme du module **Score** (initialiser T2 à 0, puis pour chaque participant saisir son choix (1 à 5) et incrémenter T2[choix] de 3).',
    },

    {
        id: 'ex3-q15',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 15 — Procédure Trier',
        type: 'text',
        points: 2.5,
        questionText:
            '**Q15 :** Écrire l\'algorithme du module **Trier** (tri par sélection du maximum : trier T1 et T2 par ordre décroissant des scores).',
    },

    {
        id: 'ex3-q16',
        exerciseLabel: 'Problème',
        questionLabel: 'Question 16 — Procédure Afficher',
        type: 'text',
        points: 2.5,
        questionText:
            '**Q16 :** Écrire l\'algorithme du module **Afficher** (afficher le classement avec gestion des ex-æquo : même rang si même score, rang incrémenté sinon).\n\n'
            + '**Exemple attendu :**\n'
            + '```\n'
            + 'Rang 1 : Hello\n'
            + 'Rang 2 : Happy\n'
            + 'Rang 3 : Sorry, Rosa\n'
            + 'Rang 4 : Me Quemo\n'
            + '```',
    },
];

export const BAC_2017_META = {
    year: 2017,
    session: 'PRINCIPALE' as const,
    title: 'Informatique — Baccalauréat 2017',
    subtitle: 'Sections : Mathématiques, Sciences Expérimentales, Sciences Techniques',
    duration: '1h 30',
    coefficient: '0.5',
    totalPoints: 20,
};
