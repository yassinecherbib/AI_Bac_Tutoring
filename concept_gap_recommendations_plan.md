# Implementation Plan: Concept Gap Analysis + Exercise Recommendation Engine
**Branch:** `feature/concept-gap-recommendations`
**DO NOT merge into main until full end-to-end verification is complete.**

---

## Overview

This branch implements two linked features:

1. **Concept Gap Dashboard** — aggregates `missing_concepts` and `prerequisite_topics` already stored in `ai_corrections` across all of a student's submissions, and surfaces them as a ranked visual list of weak concepts.
2. **Exercise Recommendation Engine** — for each identified weak concept, retrieves relevant unfinished exercises from the database (backed by Pinecone RAG for semantic fallback), deduplicates against the student's submission history, and presents 3–5 targeted exercises per concept.

The AI already writes gap data on every submission. This feature makes that data visible and actionable.

---

## Stack Context

- **Backend:** FastAPI + Supabase (PostgreSQL) + Cerebras `llama3.1-8b` + Pinecone
- **Frontend:** Vite + React + TypeScript + Tailwind CSS v4
- **Auth:** Supabase Auth
- **ORM/DB client:** Supabase Python client (backend), Axios (frontend)

---

## Existing Schema (Do Not Modify These)

### `ai_corrections`
| Column | Type | Notes |
|---|---|---|
| id | text | PK |
| submission_id | text | FK → submissions.id |
| missing_concepts | jsonb | Array of concept strings — PRIMARY gap signal |
| prerequisite_topics | jsonb | Array of concept strings — SECONDARY gap signal |
| score_estimate | double precision | |
| detected_errors | jsonb | |
| step_correct / step_break / etc. | text | Structured feedback steps |
| created_at | timestamptz | |

### `submissions`
| Column | Type | Notes |
|---|---|---|
| id | text | PK |
| user_id | text | FK → users.id |
| exercise_id | text | FK → exercises.id |
| answer_text | text | |
| status | USER-DEFINED | |
| submitted_at | timestamptz | |

### `exercises`
| Column | Type | Notes |
|---|---|---|
| id | text | PK |
| exam_id | text | FK → exams.id |
| exercise_number | integer | |
| title | text | |
| topic | text | Coarse category (e.g. "Récursivité") |
| question_text | text | |
| question_image_url | text | |
| max_points | double precision | |
| created_at | timestamptz | |

### `exams`
| Column | Type | Notes |
|---|---|---|
| id | text | PK |
| year | integer | e.g. 2019, 2020 |
| session | USER-DEFINED | e.g. "Principal", "Contrôle" |
| pdf_url | text | |
| description | text | |
| created_by_id | text | FK → users.id |

### `official_corrections`
| Column | Type | Notes |
|---|---|---|
| id | text | PK |
| exercise_id | text | FK → exercises.id |
| content | text | Full correction text |
| key_steps | jsonb | Step-by-step solution breakdown |
| key_concepts | jsonb | **Currently sparse — the classification pass will populate this** |
| created_at / updated_at | timestamptz | |

---

## Database Changes (1 Migration Required)

Create and run this in the Supabase SQL editor. This is the only migration for this branch.

```sql
-- Migration: 001_concept_gap_recommendations.sql
-- Branch: feature/concept-gap-recommendations

-- 1. Track whether a submission came from exam mode or practice mode
ALTER TABLE submissions
ADD COLUMN mode TEXT NOT NULL DEFAULT 'exam'
CHECK (mode IN ('exam', 'practice'));

-- 2. New table to cache AI-generated concept classifications per exercise
--    Keeps classification results separate from official_corrections to avoid
--    mutating existing data. UNIQUE on exercise_id prevents duplicate classification.
CREATE TABLE exercise_concepts (
  id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  exercise_id  TEXT NOT NULL REFERENCES exercises(id) ON DELETE CASCADE,
  concepts     JSONB NOT NULL DEFAULT '[]',
  classified_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  model_used   TEXT,
  UNIQUE(exercise_id)
);

-- 3. GIN index for fast concept containment queries on exercise_concepts
CREATE INDEX idx_exercise_concepts_gin
ON exercise_concepts USING GIN (concepts);

-- 4. GIN indexes for fast aggregation queries on ai_corrections
CREATE INDEX idx_ai_corrections_missing
ON ai_corrections USING GIN (missing_concepts);

CREATE INDEX idx_ai_corrections_prereq
ON ai_corrections USING GIN (prerequisite_topics);

-- 5. Composite index for fast deduplication queries (user's completed exercises)
CREATE INDEX idx_submissions_user_exercise
ON submissions(user_id, exercise_id);
```

---

## Part 1: AI Classification Pass (One-Time Batch Script)

### Purpose
Populates the new `exercise_concepts` table by calling Cerebras `llama3.1-8b` on each exercise that has not yet been classified. This is a one-time script that should be re-run every time new Bac exercises are added to the database.

### File
`backend/scripts/classify_exercise_concepts.py`

### What It Does
1. Fetches all exercises from Supabase, joined with their `official_corrections` (for `key_steps` context)
2. Checks which exercise IDs already exist in `exercise_concepts` — skips those
3. For each unclassified exercise, builds a prompt and calls Cerebras `llama3.1-8b`
4. Parses the JSON array response and upserts into `exercise_concepts`
5. Logs progress to stdout

### Prompt Design
The prompt must instruct the model to:
- Analyze the exercise `topic`, `question_text`, and `key_steps` from the official correction
- Return ONLY a valid JSON array of concept strings in French
- Be specific (e.g. `"Boucle for"`, `"Tableaux 1D"`, `"Récursivité terminale"`) not vague (e.g. `"Programmation"`)
- Return a maximum of 5 concepts per exercise
- Return nothing outside the JSON array (no preamble, no explanation)

### Example Prompt Template
```
Analyze this Tunisian Baccalaureate Informatique exercise and extract the specific programming concepts it tests.

Exercise topic: {topic}
Exercise text: {question_text}
Official correction key steps: {key_steps}

Return ONLY a JSON array of concept strings in French. Be specific and granular.
Good examples: ["Boucle for", "Tableaux 1D", "Passage par référence", "Tri par sélection", "Récursivité"]
Bad examples: ["Programmation", "Algorithmes"] — too vague, do not use these.

Maximum 5 concepts. Return only the JSON array. No explanation. No markdown.
```

### Error Handling Requirements
- Wrap each Cerebras call in try/except — if the model returns malformed JSON, log the exercise ID and skip it (do not crash the script)
- Add a small sleep between calls (100–200ms) to avoid rate limiting
- Print a summary at the end: `X classified, Y skipped (errors), Z already done`

### How to Run
```bash
cd backend
python -m scripts.classify_exercise_concepts
```

Re-run this script every time you add new Bac exercises to the database.

---

## Part 2: Backend — Two New Routers

### 2a. Analytics Router

**File:** `backend/app/routers/analytics.py`

**Endpoint:** `GET /api/v1/analytics/concept-gaps`

**Auth:** Required — uses `current_user` from existing auth dependency

**Query Parameters:**
- `limit` (optional, int, default=20) — max number of gap concepts to return

**Logic:**
1. Query `submissions` for `user_id = current_user.id`
2. For each submission, join `ai_corrections` and collect `missing_concepts` and `prerequisite_topics` arrays
3. Flatten all arrays and count occurrences of each concept string using a Counter
4. Build the response:
   - `missing_concepts` counts become `category: "missing"`
   - `prerequisite_topics` counts become `category: "prerequisite"`
   - If a concept appears in both, keep it as `"missing"` only (higher severity)
5. Sort all gaps by count descending
6. Return top N (limit)

**Response Shape:**
```json
{
  "total_submissions": 12,
  "total_corrections": 9,
  "gaps": [
    { "concept": "Boucle for", "count": 4, "category": "missing" },
    { "concept": "Tableaux", "count": 3, "category": "prerequisite" },
    { "concept": "Récursivité", "count": 2, "category": "missing" }
  ]
}
```

**Empty State:** If the student has no submissions or no corrections yet, return:
```json
{ "total_submissions": 0, "total_corrections": 0, "gaps": [] }
```

---

### 2b. Recommendations Router

**File:** `backend/app/routers/recommendations.py`

**Endpoint:** `GET /api/v1/recommendations/exercises`

**Auth:** Required — uses `current_user` from existing auth dependency

**Query Parameters:**
- `concept` (required, string) — the weak concept to find exercises for (e.g. `"Boucle for"`)
- `year` (optional, int) — filter by Bac year (e.g. `2019`)
- `limit` (optional, int, default=4, max=5) — exercises to return

**Logic (in this exact order):**

**Step 1 — Get completed exercises**
Query `submissions` for `user_id = current_user.id` and collect all `exercise_id` values into a set called `done_ids`.

**Step 2 — Tag-based lookup**
Query `exercise_concepts` where `concepts` array contains the requested `concept` string (use Supabase `contains` filter). Exclude any exercise IDs in `done_ids`. Collect remaining IDs as `candidate_ids`.

**Step 3 — Pinecone semantic fallback**
If `len(candidate_ids) < 3`, call the existing Pinecone search service with:
- Query text: the concept string
- `top_k`: 10
- Metadata filter: `{"year": year}` if year is provided, otherwise no filter
Add any returned exercise IDs not in `done_ids` and not already in `candidate_ids` to `candidate_ids`.

**Step 4 — Fetch exercise details**
Query `exercises` joined with `exams` (for year and session) for all IDs in `candidate_ids` (cap at first 20 to avoid oversized queries).

**Step 5 — Year filter**
If `year` was provided and Pinecone did not filter it already, filter the results in Python to only include exercises where `exams.year == year`.

**Step 6 — Return**
Return the first `limit` results.

**Response Shape:**
```json
{
  "concept": "Boucle for",
  "exercises": [
    {
      "id": "exercise_id_1",
      "title": "Exercice 2 — Traitement de tableau",
      "topic": "Tableaux",
      "question_text": "Écrire un algorithme qui...",
      "max_points": 4.0,
      "exam": { "year": 2019, "session": "Principal" }
    }
  ]
}
```

**Empty State:** If no exercises found after all steps:
```json
{ "concept": "Boucle for", "exercises": [] }
```

---

### 2c. Register Routers in `main.py`

Import both new routers and register them under `/api/v1/`:
- `analytics.router` → prefix `/api/v1/analytics`
- `recommendations.router` → prefix `/api/v1/recommendations`

---

### 2d. Update Practice Mode Submission Flow

In whichever route/service currently handles practice mode submissions (identified by the `practice-` prefix path), update the submission insert to pass `mode='practice'` instead of the default `mode='exam'`.

All existing exam submission inserts should pass `mode='exam'` explicitly (even though it is the default) for clarity.

---

## Part 3: Frontend

### New File Structure
```
frontend/src/
├── pages/
│   └── ConceptGapPage.tsx          ← NEW
├── api/
│   ├── analytics.ts                ← NEW
│   └── recommendations.ts          ← NEW
├── components/
│   └── ConceptPill.tsx             ← NEW
├── App.tsx                         ← MODIFY: add /concept-gaps route
└── pages/HomePage.tsx              ← MODIFY: add "Mes lacunes" nav card
```

---

### 3a. `frontend/src/api/analytics.ts`

Typed Axios call to `GET /api/v1/analytics/concept-gaps`.

**Types to define:**
```typescript
export interface ConceptGap {
  concept: string;
  count: number;
  category: 'missing' | 'prerequisite';
}

export interface ConceptGapsResponse {
  total_submissions: number;
  total_corrections: number;
  gaps: ConceptGap[];
}
```

Function signature:
```typescript
export async function fetchConceptGaps(limit?: number): Promise<ConceptGapsResponse>
```

Use the existing Axios instance with auth headers (same pattern as other API files in the project).

---

### 3b. `frontend/src/api/recommendations.ts`

Typed Axios call to `GET /api/v1/recommendations/exercises`.

**Types to define:**
```typescript
export interface RecommendedExercise {
  id: string;
  title: string | null;
  topic: string;
  question_text: string;
  max_points: number;
  exam: {
    year: number;
    session: string;
  };
}

export interface RecommendationsResponse {
  concept: string;
  exercises: RecommendedExercise[];
}
```

Function signature:
```typescript
export async function fetchRecommendations(
  concept: string,
  year?: number,
  limit?: number
): Promise<RecommendationsResponse>
```

---

### 3c. `frontend/src/components/ConceptPill.tsx`

A small badge/pill component used in the concept gap list.

**Props:**
```typescript
interface ConceptPillProps {
  concept: string;
  count: number;
  category: 'missing' | 'prerequisite';
  selected?: boolean;
  onClick?: () => void;
}
```

**Visual spec:**
- `category === 'missing'` → red/rose color scheme (e.g. `bg-rose-500/20 text-rose-300 border-rose-500/40`)
- `category === 'prerequisite'` → amber/yellow color scheme (e.g. `bg-amber-500/20 text-amber-300 border-amber-500/40`)
- Show concept name + count badge (e.g. `×4`)
- `selected` state: brighter border + slight scale up
- Clickable — calls `onClick` when clicked
- Use existing CSS variables and glass-card patterns from the project

---

### 3d. `frontend/src/pages/ConceptGapPage.tsx`

The main page. Route: `/concept-gaps`.

**State:**
- `gaps: ConceptGap[]` — loaded from analytics endpoint
- `selectedConcept: string | null` — which concept pill is currently selected
- `recommendations: RecommendedExercise[]` — loaded when a concept is selected
- `yearFilter: number | null` — optional year filter (show a dropdown of available years)
- `loadingGaps: boolean`
- `loadingRecs: boolean`

**Layout (top to bottom):**

1. **Page header**
   - Title: `"Mes Lacunes"` or `"Analyse des Lacunes"`
   - Subtitle: `"X lacunes identifiées sur Y corrections"` (from API response)

2. **Summary card** (glass-card style)
   - Total submissions, total corrections, number of distinct gap concepts
   - Year filter dropdown (optional — allows student to filter recommendations by Bac year)

3. **Concept pills section**
   - Heading: `"Concepts à renforcer"`
   - Render all `gaps` as `<ConceptPill>` components, sorted by count descending
   - Clicking a pill sets `selectedConcept` and triggers recommendation fetch
   - Auto-select the top concept on page load (fetch its recommendations automatically)

4. **Recommendations section** (appears when a concept is selected)
   - Heading: `"Exercices recommandés — {selectedConcept}"`
   - Show 3–5 exercise cards
   - Each card shows: Bac year + session, exercise title/topic, max points, first ~150 chars of question text (truncated with ellipsis)
   - A `"Commencer"` button on each card → navigates to the existing `ExamPracticePage` with the `exercise_id` as a route/query param (use whatever param format `ExamPracticePage` already expects)
   - Loading skeleton while fetching
   - Empty state: `"Aucun exercice disponible pour ce concept pour l'instant."`

5. **Empty state (no submissions yet)**
   - If `gaps.length === 0` and not loading: show a friendly message explaining the student needs to complete exercises first before gap analysis is available

**Behavior:**
- On mount: call `fetchConceptGaps()` → populate pills → auto-select top concept → call `fetchRecommendations(topConcept)`
- On pill click: set selected concept → call `fetchRecommendations(concept, yearFilter)`
- On year filter change: if concept is selected, re-fetch recommendations with new year

**Loading states:**
- While `loadingGaps`: show a skeleton for the pills section (3–4 placeholder pills)
- While `loadingRecs`: show a skeleton for the exercise cards (3 placeholder cards)

---

### 3e. Modify `frontend/src/App.tsx`

Add a new route:
```tsx
<Route path="/concept-gaps" element={<ConceptGapPage />} />
```

Import `ConceptGapPage` at the top of the file.

---

### 3f. Modify `frontend/src/pages/HomePage.tsx`

Add a new nav card alongside the existing cards (Examens, Exercices, etc.):

**Card spec:**
- Icon: a brain or chart icon (use whatever icon library is already in the project)
- Title: `"Mes Lacunes"`
- Subtitle: `"Analysez vos points faibles"`
- Navigates to `/concept-gaps` on click
- Use the same card component/class pattern as existing nav cards on the page

---

## Execution Order

Execute these steps in order. Do not skip ahead.

```
Step 1.  git checkout -b feature/concept-gap-recommendations

Step 2.  Run Migration 001 in Supabase SQL editor (copy-paste the full SQL block above)
         Verify: exercise_concepts table exists, submissions.mode column exists

Step 3.  backend — create backend/scripts/classify_exercise_concepts.py
         Run it: cd backend && python -m scripts.classify_exercise_concepts
         Verify: rows appear in exercise_concepts table with non-empty concepts arrays
         Fix any JSON parse errors before continuing

Step 4.  backend — create backend/app/routers/analytics.py

Step 5.  backend — create backend/app/routers/recommendations.py

Step 6.  backend — modify main.py to register both routers

Step 7.  backend — modify practice mode submission handler to pass mode='practice'
         Modify exam submission handler to pass mode='exam' explicitly

Step 8.  Test backend endpoints manually:
         - Start server: uvicorn app.main:app --reload
         - Login as a student who has submissions with ai_corrections
         - GET /api/v1/analytics/concept-gaps → verify 200, correct shape, non-empty gaps
         - GET /api/v1/recommendations/exercises?concept=<concept_from_gaps> → verify 200, exercises returned
         - GET /api/v1/recommendations/exercises?concept=<concept>&year=2019 → verify year filter works
         - Cross-check: counts in gaps response must match the actual missing_concepts arrays in ai_corrections table
         - Verify: no exercises the student already submitted appear in recommendations

Step 9.  frontend — create frontend/src/api/analytics.ts

Step 10. frontend — create frontend/src/api/recommendations.ts

Step 11. frontend — create frontend/src/components/ConceptPill.tsx

Step 12. frontend — create frontend/src/pages/ConceptGapPage.tsx

Step 13. frontend — modify App.tsx to add /concept-gaps route

Step 14. frontend — modify HomePage.tsx to add "Mes lacunes" nav card

Step 15. Full browser verification:
         - Navigate to /concept-gaps → pills render, top concept auto-selected, exercises appear
         - Click different pills → recommendations update
         - Apply year filter → exercise list filters correctly
         - Student with no submissions → empty state renders without errors
         - "Commencer" button → navigates correctly to ExamPracticePage with correct exercise

Step 16. PR into main only after all verification passes
```

---

## Key Design Decisions

| Decision | Reasoning |
|---|---|
| Separate `exercise_concepts` table instead of mutating `official_corrections.key_concepts` | Keeps classification results isolated. Easy to re-classify by truncating one table without touching source data |
| Pinecone as fallback, not primary | Tag lookup is faster and cheaper. Pinecone fills gaps when the DB has sparse coverage (you currently have only one Bac loaded — this will improve as you add more) |
| Classification as a batch script, not real-time | Zero latency impact on student-facing requests. Run once per batch of new exercises |
| Practice mode persisted to DB | More signal = better recommendations over time. The `mode` column keeps exam vs practice data queryable and separated |
| Auto-select top concept on page load | Reduces friction — student lands on the page and immediately sees relevant exercises without having to click |
| 3–5 exercises per concept | Enough to practice without overwhelming. Configurable via `limit` param if you want to adjust later |
| Deduplication done in Python after DB fetch | Simpler than a complex SQL NOT IN subquery. At the scale of a single student's submissions this is negligible |

---

## Important Notes

- **Practice mode gap analysis:** Practice submissions will now be persisted to DB with `mode='practice'`, so the gap analysis will include practice session data. This gives the recommendation engine more signal.
- **Re-run classification script** every time you load a new Bac year's exercises into the database. The script is idempotent — it skips already-classified exercises.
- **Pinecone metadata:** For the year filter fallback to work in Pinecone, your exercise vectors need a `year` metadata field. Verify this exists when you add new Bac exercises to Pinecone. If it doesn't exist yet, the year filter will only apply at the DB layer (Step 5 of the recommendations logic), which is acceptable.
- **This is a git branch.** Do not merge into main until Step 16 verification is fully complete.
