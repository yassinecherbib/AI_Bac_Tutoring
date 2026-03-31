"""
full_remigrate_v2.py  ─  Complete Pinecone re-migration (Tasks 1–5)
====================================================================
RAG Engineer principles applied:
  - Chunk by meaning: each Q is one semantic unit
  - Context continuity: shared Contexte blocks prepended to every sub-Q
  - Separate retrieval vs generation concerns: answer_text = metadata only
  - Index richness: populated key_concepts improves hybrid filtering

Tasks executed:
  1. Fix bac-2018 answer leak (text must NOT contain "Réponse Officielle:")
  2. Fix topic taxonomy using MD section headers as ground truth
  3. Populate key_concepts from source MD content
  4. Inject shared Contexte block into each sub-question's text field (cap 300 chars)
  5. Strip unclosed markdown code fences (```) from text fields (bac-2019 issue)

Usage (from backend/ directory):
    python scripts/full_remigrate_v2.py           # all years
    python scripts/full_remigrate_v2.py 2018      # single year
"""

import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pinecone import Pinecone
from app.config import settings

# ── Config ────────────────────────────────────────────────────────────────────
INDEX_HOST  = settings.PINECONE_INDEX_HOST
BATCH_SIZE  = 10
CONTEXT_CAP = 300   # max chars of shared context prepended to each sub-question

ROOT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

FILES = {
    2015: os.path.join(ROOT_DIR, "bac_info_2015_qa.md"),
    2016: os.path.join(ROOT_DIR, "bac_info_2016_qa.md"),
    2017: os.path.join(ROOT_DIR, "bac_info_2017_qa.md"),
    2018: os.path.join(ROOT_DIR, "bac_info_2018_qa.md"),
    2019: os.path.join(ROOT_DIR, "bac_info_2019_qa.md"),
}

# ── Task 2: Ground-truth topic taxonomy ──────────────────────────────────────
# Source: MD section headers → exact topic strings
# Keyed by (year, exercise_number) to override topic derived from content.
# Only includes confirmed overrides; fallback to content-detection for others.
TOPIC_OVERRIDES: dict[tuple[int,int], str] = {
    # 2015
    (2015, 1): "Structures itératives",          # Vrai/Faux algorithmes + boucles
    (2015, 2): "Suites numériques",              # Suite de Kaprekar
    (2015, 0): "Nombres premiers",               # Problème — Nombres Premiers Sûrs
    # 2016
    (2016, 1): "Types scalaires",                # Vrai/Faux identificateurs, tableaux, enum
    (2016, 2): "Analyse de fonctions",           # Analyse fonction Inconnue
    (2016, 0): "Algorithmique appliquée",        # Problème bateau SOS
    # 2017
    (2017, 1): "Types et structures de données", # Correction de propositions
    (2017, 2): "Manipulation de chaînes",        # Analyse d'un algo insertion chaîne
    (2017, 0): "Algorithmes de tri",             # Problème Hitparade + tri
    # 2018
    (2018, 1): "Manipulation de chaînes",        # Task 2 confirmed: Ex1 → chaînes
    (2018, 2): "Analyse de fonctions algorithmiques",  # Task 2 confirmed: Ex2 → F1-F5
    (2018, 0): "Algorithmique et tableaux",      # Problème groupe social + tableaux
    # 2019
    (2019, 1): "Algorithme et types",            # Ex1 — Vrai/Faux + suite récurrente
    (2019, 2): "Structures itératives",          # Ex2 — séquence itérative nombre chiffres
    (2019, 0): "Manipulation de chaînes",        # Problème — cartes à puces (chaînes + dates)
}

# ── Task 3: key_concepts extraction rules ────────────────────────────────────
# These are hardcoded from deep reading of all 5 source files.
# Format: (year, exercise_number, sub_question_num) → concept string
# For coverage, we also use content-based extraction as fallback.
KC_OVERRIDES: dict[tuple[int,int,int], str] = {
    # ── 2015 ──
    (2015,1,1): "algorithme, suite finie, déterminisme",
    (2015,1,2): "identificateur, règles de nommage",
    (2015,1,3): "tableau, type homogène, indice",
    (2015,1,4): "type scalaire intervalle, type de base, héritage",
    (2015,1,5): "enregistrement, champs hétérogènes",
    (2015,2,6): "procédure MaxMin, paramètres formels, tableau de réels",
    (2015,2,7): "passage par valeur, passage par variable",
    (2015,2,8): "rôle de procédure, maximum et minimum",
    (2015,0,9): "analyse descendante, décomposition modulaire",
    (2015,0,10): "procédure Saisie, Répéter...Jusqu'à, contrôle de saisie",
    (2015,0,11): "procédure Calcul, calcul de moyenne",
    (2015,0,12): "tri par sélection, complexité O(n²)",
    (2015,0,13): "tri, gestion ex-æquo, rang",
    (2015,0,14): "tri à bulles optimisé, flag d'échange",
    # ── 2016 ──
    (2016,1,1): "identificateur, règles de nommage, V/F",
    (2016,1,2): "fonction Aléa, intervalle aléatoire, V/F",
    (2016,1,3): "tableau, type homogène, taille fixe, V/F",
    (2016,1,4): "type scalaire énuméré, opérateurs relationnels, V/F",
    (2016,2,5): "expression booléenne, procédure prédéfinie, paramètre formel/effectif",
    (2016,2,6): "entête fonction, type Chaîne, type Booléen",
    (2016,2,7): "objets locaux, TDOL, Valeur(), position d'erreur",
    (2016,2,8): "visibilité des variables, portée, variables locales",
    (2016,2,9): "trace d'algorithme, résultat d'exécution, Valeur(), Efface()",
    (2016,2,10): "rôle de fonction, vérification chaîne numérique",
    (2016,0,11): "analyse descendante, décomposition modulaire, SOS",
    (2016,0,12): "procédure Saisie, unicité des coordonnées, Répéter...Jusqu'à",
    (2016,0,13): "procédure Distance, Racine_carrée, formule distance",
    (2016,0,14): "tri à bulles, tri simultané de 3 tableaux, permutation",
    (2016,0,15): "procédure Afficher, boucle Pour, affichage coordonnées",
    # ── 2017 ──
    (2017,1,1): "recherche dichotomique, tableau trié, proposition erronée",
    (2017,1,2): "tableau, type homogène, proposition erronée",
    (2017,1,3): "paramètres formels vs effectifs, définition vs appel",
    (2017,1,4): "priorité des opérateurs, évaluation gauche à droite",
    (2017,1,5): "type scalaire énuméré, identificateurs, type intervalle",
    (2017,2,6): "TDOG, objets locaux, types chaîne et entier",
    (2017,2,7): "Sous-chaine(), Concat(), modules prédéfinis équivalents",
    (2017,2,8): "trace d'algorithme, insertion de chaîne, résultat",
    (2017,2,9): "rôle d'algorithme, insertion de chaîne, ch2 dans ch1 à position p",
    (2017,2,10): "module prédéfini Insère(), appel de procédure",
    (2017,0,11): "analyse descendante, Hitparade, modules",
    (2017,0,12): "procédure Chanson, Répéter...Jusqu'à, vérification titre",
    (2017,0,13): "procédure Saisir, contrainte N dans [5..100]",
    (2017,0,14): "procédure Score, comptabilisation des votes, +3 par vote",
    (2017,0,15): "tri par sélection du maximum, Posmax, tri décroissant",
    (2017,0,16): "procédure Afficher, gestion des ex-æquo, rang",
    # ── 2018 ──
    (2018,1,1): "Concat(), concaténation de chaînes",
    (2018,1,2): "Tronc(), partie entière, réel vers entier",
    (2018,1,3): "Valeur(), Sous-chaine(), extraction et conversion",
    (2018,1,4): "Effacer(), suppression dans une chaîne, position",
    (2018,2,5): "F1, produit a×b, addition répétée",
    (2018,2,6): "F2, puissance a^b, multiplication répétée",
    (2018,2,7): "F4 PGCD soustractions, F5 PGCD algorithme d'Euclide modulo",
    (2018,2,8): "F3, somme intervalle [a..b], somme des entiers",
    (2018,0,9): "analyse descendante, groupe fermé, RemplirA, RemplirM, Inactifs, Recherche",
    (2018,0,10): "procédure RemplirA, contraintes adhérents, FN Existe, unicité",
    (2018,0,11): "procédure RemplirM, format NumE#commentaire, Occ, occurrences",
    (2018,0,12): "procédure Inactifs, Occ[i]=0, adhérents inactifs",
    (2018,0,13): "procédure Recherche, pos(), Sous-chaine(), extraction NumE",
    # ── 2019 ──
    (2019,1,1): "TDOG, type Caractère vs Chaîne, Majus(), indexation C2[i]",
    (2019,1,2): "Ecrire(), message significatif, occurrences d'un caractère",
    (2019,1,3): "suite récurrente, U₀=1, Uₙ=1+1/Uₙ₋₁, séquences algorithmiques",
    (2019,1,4): "entête fonction Suite, type entier vs réel, DEF FN",
    (2019,2,5): "trace, nombre de chiffres, Div entier",
    (2019,2,6): "rôle séquence, nombre de chiffres d'un entier",
    (2019,2,7): "Convch(), Long(), équivalent sans boucle",
    (2019,0,8): "analyse descendante, cartes à puces, Remplir, Coder, Afficher",
    (2019,0,9): "procédure Remplir, identifiant 8 chiffres, FN Verifnum, date J/M",
    (2019,0,10): "procédure Coder, Effacer(), Valeur(), Aléa(), déplacement chiffre",
    (2019,0,11): "procédure Afficher, affichage IDENT DATE CODE",
}


# ── Helper functions ──────────────────────────────────────────────────────────

def strip_code_fences(text: str) -> str:
    """Task 5: Remove bare ``` fences that have no semantic value in embedded text."""
    # Remove ```language lines and bare ``` lines
    text = re.sub(r'```[a-zA-Z]*\n', '', text)
    text = re.sub(r'```', '', text)
    # Collapse excess blank lines left behind
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def extract_key_concepts_from_text(answer_body: str) -> str:
    """Fallback: extract bold terms from answer as key concepts."""
    bold_terms = re.findall(r'\*\*(.*?)\*\*', answer_body)
    if bold_terms:
        # Filter out single letters (V, F) or very short standalone answers
        filtered = [t for t in bold_terms[:6] if len(t) > 1]
        if filtered:
            return ", ".join(filtered)
    return ""


def get_topic(year: int, exercise_number: int, question_body: str, header_hint: str) -> str:
    """Task 2: Return topic from override map first, then content-based fallback."""
    key = (year, exercise_number)
    if key in TOPIC_OVERRIDES:
        return TOPIC_OVERRIDES[key]
    # Content-based fallback
    TOPIC_MAP = {
        "tri":              "Algorithmes de tri",
        "itérat":           "Structures itératives",
        "boucle":           "Structures itératives",
        "répéter":          "Structures itératives",
        "récur":            "Récursivité",
        "tableau":          "Tableaux",
        "chaîne":           "Manipulation de chaînes",
        "fichier":          "Fichiers",
        "enregistrement":   "Enregistrements",
        "arbre":            "Arbres",
        "pile":             "Piles",
        "file d'attente":   "Files",
        "base de données":  "Bases de données",
        "suite":            "Suites numériques",
        "matrice":          "Matrices",
        "premier":          "Nombres premiers",
    }
    combined = (question_body + " " + header_hint).lower()
    for keyword, topic in TOPIC_MAP.items():
        if keyword in combined:
            return topic
    return "Informatique générale"


def get_key_concepts(year: int, exercise_number: int, sub_q_num: int, answer_body: str) -> str:
    """Task 3: Return hardcoded key concepts first, then extraction fallback."""
    key = (year, exercise_number, sub_q_num)
    if key in KC_OVERRIDES:
        return KC_OVERRIDES[key]
    return extract_key_concepts_from_text(answer_body)


def build_text_field(
    topic: str,
    key_concepts: str,
    exercise_number: int,
    sub_question: str,
    question_body: str,
    context_block: str,
) -> str:
    """
    Task 1 (fix), 4 (context injection), 5 (fence stripping).
    - text = theme + key_concepts + [context snippet] + question  (NO answer)
    - context prepended if present, capped at CONTEXT_CAP chars
    """
    # Task 4: Inject shared context (capped at CONTEXT_CAP chars)
    context_snippet = ""
    if context_block.strip():
        cleaned_ctx = strip_code_fences(context_block).strip()
        if len(cleaned_ctx) > CONTEXT_CAP:
            cleaned_ctx = cleaned_ctx[:CONTEXT_CAP].rstrip() + " [...]"
        context_snippet = f"Contexte :\n{cleaned_ctx}\n\n"

    # Task 5: Strip code fences from question body too
    clean_question = strip_code_fences(question_body)

    # Task 1: Build text WITHOUT answer
    text = (
        f"Thème: {topic}\n"
        f"Concepts clés: {key_concepts}\n"
        f"{context_snippet}"
        f"Question (Exercice {exercise_number} {sub_question}):\n"
        f"{clean_question}"
    )
    return text


def parse_and_build_records(content: str, year: int, session: str = "PRINCIPALE") -> list[dict]:
    """
    Parse a bac_info_YYYY_qa.md file into fully corrected records.
    Applies Tasks 1–5 during construction.
    """
    records = []

    # Split into exercise/problem blocks on ## headers
    exercise_blocks = re.split(r'(?=^## (?:Exercice|Problème))', content, flags=re.MULTILINE)

    for block in exercise_blocks:
        block = block.strip()
        if not block:
            continue
        if not (block.startswith("## Exercice") or block.startswith("## Problème")):
            continue

        # ── Parse header ──
        header_line = block.split("\n", 1)[0]

        # Exercise number extraction
        ex_match = re.search(r'(?:Exercice|Problème)\s*(\d+)', header_line, re.IGNORECASE)
        # Problème → exercise_number = 0 (canonical for "problem" section)
        if "Problème" in header_line or "Probleme" in header_line:
            exercise_number = 0
        else:
            exercise_number = int(ex_match.group(1)) if ex_match and ex_match.group(1) else 0

        pts_match = re.search(r'([\d.]+)\s*points?', header_line, re.IGNORECASE)
        max_points = float(pts_match.group(1)) if pts_match else 5.0

        dash_match = re.search(
            r'(?:Exercice|Problème)\s*\d*\s*(?:\([^)]*\))?\s*[—–-]\s*(.+?)(?:\(|$)',
            header_line
        )
        header_hint = dash_match.group(1).strip() if dash_match else ""

        # ── Extract shared Contexte block (Task 4) ──
        context_match = re.search(
            r'\*\*Contexte\s*:\*\*\s*([\s\S]*?)(?=\*\*[QA]\d+\s*:|^\*\*Q\d|\Z)',
            block,
            re.MULTILINE,
        )
        context_block = context_match.group(1).strip() if context_match else ""

        # ── Extract Q/A pairs ──
        qa_pattern = re.compile(
            r'\*\*([QA])(\d+)\s*:\*\*\s*([\s\S]*?)(?=\*\*[QA]\d+\s*:|^#{2,}|\Z)',
            re.MULTILINE,
        )

        questions: dict[str, str] = {}
        answers:   dict[str, str] = {}

        for m in qa_pattern.finditer(block):
            qtype, num, body = m.group(1), m.group(2), m.group(3).strip()
            body = re.sub(r'\n---+\s*$', '', body).strip()
            if qtype == 'Q':
                questions[num] = body
            else:
                answers[num] = body

        # ── Build records ──
        for num, question_body in questions.items():
            answer_body = answers.get(num, "")
            sub_q_num   = int(num)
            sub_question = f"Q{num}"
            record_id   = f"bac-{year}-{session.lower()}-ex{exercise_number}-{sub_question.lower()}"

            topic        = get_topic(year, exercise_number, question_body, header_hint)
            key_concepts = get_key_concepts(year, exercise_number, sub_q_num, answer_body)

            text = build_text_field(
                topic=topic,
                key_concepts=key_concepts,
                exercise_number=exercise_number,
                sub_question=sub_question,
                question_body=question_body,
                context_block=context_block,
            )

            # Strip fences from answer_text too (cleaner metadata)
            clean_answer = strip_code_fences(answer_body)

            records.append({
                "_id":             record_id,
                "text":            text,              # embedded field — question + context ONLY
                "answer_text":     clean_answer,      # metadata only — verifier agent
                "year":            year,
                "session":         session,
                "exercise_number": exercise_number,
                "sub_question":    sub_question,
                "topic":           topic,
                "question_text":   strip_code_fences(question_body),
                "key_concepts":    key_concepts,
                "max_points":      max_points,
            })

    return records


# ── Verification functions ────────────────────────────────────────────────────

def verify_records(records: list[dict], year: int) -> dict:
    """Run post-build verification checks on the records list."""
    total = len(records)
    leak_count  = sum(1 for r in records if "réponse officielle" in r["text"].lower())
    fence_count = sum(1 for r in records if "```" in r["text"])
    kc_empty    = sum(1 for r in records if not r["key_concepts"].strip())
    kc_coverage = round((total - kc_empty) / total * 100, 1) if total else 0

    # Sample: first record
    sample = records[0] if records else {}
    sample_text = sample.get("text", "")[:200].replace("\n", " ") if sample else ""

    return {
        "year":         year,
        "total":        total,
        "answer_leak":  leak_count,
        "open_fences":  fence_count,
        "kc_empty":     kc_empty,
        "kc_coverage":  kc_coverage,
        "sample_id":    sample.get("_id", ""),
        "sample_text":  sample_text,
    }


# ── Main ──────────────────────────────────────────────────────────────────────

def run_migration(years: list[int] | None = None):
    pc    = Pinecone(api_key=settings.PINECONE_API_KEY)
    index = pc.Index(host=INDEX_HOST)

    targets = {y: p for y, p in FILES.items() if years is None or y in years}
    if not targets:
        print("❌ No matching years. Valid: 2015–2019")
        return

    all_verifications = []
    grand_total = 0

    for year, path in sorted(targets.items()):
        print(f"\n{'═'*56}")
        print(f"  BAC {year}  →  {os.path.basename(path)}")
        print(f"{'═'*56}")

        if not os.path.exists(path):
            print(f"  [SKIP] Not found: {path}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        records = parse_and_build_records(content, year)
        vr = verify_records(records, year)

        print(f"  Parsed     : {vr['total']} records")
        print(f"  Answer leak: {vr['answer_leak']} records  {'✅' if vr['answer_leak']==0 else '❌ FAIL'}")
        print(f"  Open fences: {vr['open_fences']} records  {'✅' if vr['open_fences']==0 else '⚠️'}")
        print(f"  KC coverage: {vr['kc_coverage']}%  {'✅' if vr['kc_coverage']>=80 else '⚠️ below 80%'}")
        print(f"  Sample ID  : {vr['sample_id']}")
        print(f"  Sample text: {vr['sample_text']!r}")

        if vr['answer_leak'] > 0:
            print(f"\n  ❌ STOPPING — answer leak detected in built records. Fix the parser.")
            continue

        # Upsert in batches
        namespace = f"bac-{year}"
        upserted  = 0
        errors    = []

        for i in range(0, len(records), BATCH_SIZE):
            batch = records[i : i + BATCH_SIZE]
            try:
                index.upsert_records(namespace=namespace, records=batch)
                upserted += len(batch)
                print(f"  Batch {i//BATCH_SIZE+1}: {len(batch)} records ✓", flush=True)
            except Exception as e:
                errors.append(f"Batch {i//BATCH_SIZE+1}: {e}")
                print(f"  Batch {i//BATCH_SIZE+1}: ERROR — {e}")
            time.sleep(0.3)

        grand_total += upserted
        status = "✅ success" if not errors else f"⚠️  partial ({len(errors)} errors)"
        print(f"  Upserted   : {upserted}/{len(records)}  [{status}]")

        all_verifications.append(vr)

    # ── Final verification summary ────────────────────────────────────────────
    print(f"\n\n{'═'*56}")
    print("  VERIFICATION SUMMARY (per namespace)")
    print(f"{'═'*56}")
    print(f"{'Year':<8} {'Records':<10} {'Leak':<8} {'Fences':<10} {'KC%':<10} {'Status'}")
    print(f"{'─'*56}")
    for vr in all_verifications:
        leak_ok  = "✅" if vr["answer_leak"] == 0 else "❌"
        fence_ok = "✅" if vr["open_fences"] == 0 else "⚠️"
        kc_ok    = "✅" if vr["kc_coverage"] >= 80 else "⚠️"
        print(
            f"  {vr['year']:<6} {vr['total']:<10} {leak_ok} {vr['answer_leak']:<6} "
            f"{fence_ok} {vr['open_fences']:<7} {kc_ok} {vr['kc_coverage']}%"
        )
    print(f"{'─'*56}")
    print(f"  Total upserted: {grand_total} records")
    print(f"{'═'*56}\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        requested = [int(a) for a in sys.argv[1:]]
        run_migration(requested)
    else:
        run_migration()
