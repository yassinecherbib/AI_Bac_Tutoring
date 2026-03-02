# 🎓 TuniBAC AI
## MVP Architecture & Developer Handoff Document
### AI-Powered Tunisian Baccalaureate — Computer Science Platform

---

## Project Definition & Goals

TuniBAC AI is a web platform designed to help Tunisian BAC students (section Sciences de l'Informatique) practice past exam exercises and receive instant, structured AI corrections. In plain terms: it is the intelligent tutor Tunisia never had — available 24/7, trained on 15 years of official BAC exams, and capable of explaining mistakes the way a top professor would.

### Core Problems It Solves

- BAC students have no way to get personalized feedback on their practice answers.
- Official correction booklets are static — they do not explain *why* a reasoning is wrong.
- No platform aggregates past Tunisian CS BAC exams in a searchable, filterable format.
- Students who misunderstand a concept have no interactive way to ask follow-up questions.

### What the MVP Must Deliver

- A filterable BAC Question Bank (by year, topic, exercise number)
- Admin panel to upload exams, exercises, and official corrections
- Student answer submission with AI-powered structured correction
- 6-step correction format (correct → break → why → principle → solution → recap)
- Follow-up chat box under every correction for student questions
- Authentication (email + password)

---

## Part 0 — Project Goals & Logic Analysis

### Core Logic Flow

```
[Admin uploads PDF exam]
        ↓
[Admin creates Exercise record + Official Correction record]
        ↓
[Student selects Year → selects Exercise → reads question]
        ↓
[Student writes answer → submits]
        ↓
[Backend fetches: Official Correction + Student Answer → AI Engine]
        ↓
[AI returns structured 6-step JSON correction]
        ↓
[Correction stored in DB → rendered step-by-step in UI]
        ↓
[Student asks follow-up question in chat box]
        ↓
[AI re-explains using correction context, no full re-run]
```

### MVP Scope Boundaries

| In Scope | Out of Scope |
|----------|-------------|
| Computer Science subject only | Math, Physics, other BAC subjects |
| Text-based answers | Image/diagram submission |
| Manual admin uploads | Auto PDF parsing / OCR |
| French language (default) | Auto PDF parsing / OCR |
| Darija explanation mode (beta toggle) | Google OAuth (Phase 2) |
| Email/password auth | Full Darija UI translation |
| Per-exercise correction | Full exam simulation / scoring |

---

## Part 1 — High-Level Architecture

### Architecture Overview (Text Diagram)

```
┌──────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
│                  React SPA — Vite (Vercel CDN)                   │
│                                                                  │
│  ┌─────────────┐   ┌──────────────┐   ┌───────────────────────┐ │
│  │  Exam/Year  │   │   Exercise   │   │ Correction + Chat     │ │
│  │  Filter Page│   │  View Page   │   │ Panel                 │ │
│  └──────┬──────┘   └──────┬───────┘   └──────────┬────────────┘ │
│         └─────────────────┼──────────────────────┘              │
│                           │  REST + JSON over HTTPS              │
└───────────────────────────┼──────────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│                         API LAYER                                │
│               FastAPI (Python 3.11) — Railway                    │
│                                                                  │
│  ┌──────────┐  ┌────────────┐  ┌─────────────┐  ┌───────────┐  │
│  │ /exams   │  │ /exercises │  │ /submissions│  │ /chat     │  │
│  │ router   │  │ router     │  │ router      │  │ router    │  │
│  └──────────┘  └────────────┘  └─────────────┘  └───────────┘  │
│                                                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    SERVICES LAYER                         │  │
│  │  ExamService  │  SubmissionService  │  AIService          │  │
│  │  ExerciseService  │  ChatService   │  StorageService      │  │
│  └───────────────────────────────────────────────────────────┘  │
└───────────────────────────┬──────────────────────────────────────┘
                            │  SQLAlchemy ORM
        ┌───────────────────┼─────────────────────┐
        │                   │                     │
┌───────▼────────┐  ┌───────▼────────┐  ┌────────▼───────────┐
│  PostgreSQL    │  │ Google AI API  │  │ Supabase Storage   │
│  (Supabase)    │  │ gemini-1.5-pro │  │                    │
│                │  │                │  │ /exams/YYYY/       │
│  users         │  │ Correction     │  │ exam.pdf           │
│  exams         │  │ Engine +       │  │ exercise images    │
│  exercises     │  │ Chat Engine    │  │                    │
│  corrections   │  │                │  └────────────────────┘
│  submissions   │  │ lang: fr | dz  │
│  ai_corrections│  └────────────────┘
│  chat_messages │
└────────────────┘
```

### Hosting Topology

| Layer | Service | Reason |
|-------|---------|--------|
| Frontend | Vercel | Zero-config, global CDN, free tier |
| Backend | Railway.app | Simple Docker deploy, free tier |
| Database | Supabase (PostgreSQL) | Managed DB + Storage in one |
| AI Inference | Google AI API | gemini-1.5-pro, external |
| File Storage | Supabase Storage | PDF hosting, 1 GB free |

---

## Part 2 — Data Models (Prisma Schema)

### User Model

```prisma
model User {
  id              String   @id @default(cuid())
  email           String   @unique
  passwordHash    String
  fullName        String
  role            Role     @default(STUDENT)  // STUDENT | ADMIN
  preferredLang   Lang     @default(FR)       // FR | DZ (Darija beta)
  createdAt       DateTime @default(now())
  updatedAt       DateTime @updatedAt

  submissions  Submission[]
  chatMessages ChatMessage[]
}

enum Role { STUDENT ADMIN }
enum Lang { FR DZ }
```

### Exam Model

```prisma
model Exam {
  id          String    @id @default(cuid())
  year        Int                          // e.g. 2019
  session     Session   @default(PRINCIPALE)
  pdfUrl      String?                      // Supabase Storage URL
  description String?
  createdAt   DateTime  @default(now())
  createdById String
  createdBy   User      @relation(fields: [createdById], references: [id])

  exercises   Exercise[]
}

enum Session { PRINCIPALE CONTROLE }
```

### Exercise Model

```prisma
model Exercise {
  id               String    @id @default(cuid())
  examId           String
  exam             Exam      @relation(fields: [examId], references: [id], onDelete: Cascade)
  exerciseNumber   Int                          // 1, 2, 3...
  title            String?                      // "Exercice 2 — Récursivité"
  topic            String                       // "Algorithmique", "Base de données"
  questionText     String                       // Full question in French
  questionImageUrl String?                      // Optional diagram
  maxPoints        Float
  createdAt        DateTime  @default(now())

  officialCorrection OfficialCorrection?
  submissions        Submission[]

  @@index([examId])
  @@index([topic])
}
```

### Official Correction Model

```prisma
model OfficialCorrection {
  id          String    @id @default(cuid())
  exerciseId  String    @unique
  exercise    Exercise  @relation(fields: [exerciseId], references: [id], onDelete: Cascade)
  content     String                    // Full correction text
  keySteps    Json?                     // ["step1...", "step2..."]
  keyConcepts Json?                     // ["récursivité", "arbre binaire"]
  createdAt   DateTime  @default(now())
  updatedAt   DateTime  @updatedAt
}
```

### Submission Model

```prisma
model Submission {
  id          String           @id @default(cuid())
  userId      String
  user        User             @relation(fields: [userId], references: [id])
  exerciseId  String
  exercise    Exercise         @relation(fields: [exerciseId], references: [id])
  answerText  String
  status      SubmissionStatus @default(PENDING)
  submittedAt DateTime         @default(now())

  aiCorrection AiCorrection?

  @@index([userId])
  @@index([exerciseId])
}

enum SubmissionStatus { PENDING CORRECTED FAILED }
```

### AI Correction Model

```prisma
model AiCorrection {
  id             String     @id @default(cuid())
  submissionId   String     @unique
  submission     Submission @relation(fields: [submissionId], references: [id], onDelete: Cascade)

  // 6-step structured correction
  stepCorrect    String     // Step 1: What student did correctly
  stepBreak      String     // Step 2: Where reasoning breaks
  stepWhyWrong   String     // Step 3: Why it is incorrect
  stepPrinciple  String     // Step 4: Correct principle/rule
  stepSolution   String     // Step 5: Correct solution step-by-step
  stepRecap      String     // Step 6: Short recap summary

  // Language used for this correction
  language       Lang       @default(FR)   // FR | DZ (Darija beta)

  // Metadata
  detectedErrors    Json?   // [{"type": "logical", "description": "..."}]
  missingConcepts   Json?   // ["récursivité terminale", "tri fusion"]
  prerequisiteTopics Json?  // ["Fonctions récursives — BAC 2017 Ex.2"]
  scoreEstimate     Float?

  // Debug
  rawAiResponse  String?
  tokensUsed     Int?
  modelUsed      String?
  createdAt      DateTime @default(now())

  chatMessages   ChatMessage[]
}
```

### Chat Message Model

```prisma
model ChatMessage {
  id           String       @id @default(cuid())
  correctionId String
  correction   AiCorrection @relation(fields: [correctionId], references: [id], onDelete: Cascade)
  userId       String
  user         User         @relation(fields: [userId], references: [id])
  role         MessageRole                    // USER | ASSISTANT
  content      String
  createdAt    DateTime     @default(now())

  @@index([correctionId])
}

enum MessageRole { USER ASSISTANT }
```

---

## Part 3 — Frontend Component Hierarchy

### Navigation Structure

```
src/app/
├── layout.tsx                    ← Root layout (Navbar, Auth provider)
├── page.tsx                      ← Landing page
├── exams/
│   └── page.tsx                  ← Exam list + filter (main entry point)
├── exams/[examId]/
│   └── page.tsx                  ← Exercise list for a given exam
├── exercises/[exerciseId]/
│   └── page.tsx                  ← Question view + submit + correction + chat
├── auth/
│   ├── login/page.tsx
│   └── register/page.tsx
└── admin/
    ├── layout.tsx                ← Admin sidebar layout
    ├── page.tsx                  ← Admin dashboard
    ├── exams/page.tsx            ← Exam manager table
    ├── exams/new/page.tsx        ← Create exam form
    └── exercises/[id]/page.tsx   ← Exercise + correction editor
```

### Component Tree — Exam List Page

```
ExamListPage
├── FilterBar
│   ├── YearSelect            (2009 – 2024 dropdown)
│   ├── TopicSelect           (Algorithmique, BDD, POO...)
│   ├── SessionToggle         (Principale / Contrôle)
│   └── ResetFiltersButton
├── ExamGrid
│   └── ExamCard ×N
│       ├── YearBadge
│       ├── SessionChip
│       ├── ExerciseCount
│       ├── PdfDownloadLink
│       └── ViewExercisesCTA
└── EmptyState                (if no results)
```

### Component Tree — Exercise Page

```
ExercisePage
├── ExerciseHeader
│   ├── BreadcrumbNav         (Accueil → 2021 → Exercice 2)
│   ├── TopicBadge
│   ├── MaxPointsLabel
│   └── ExamYearTag
├── QuestionViewer
│   ├── QuestionText          (rendered Markdown)
│   └── QuestionImage?        (optional diagram)
├── AnswerSubmitPanel
│   ├── TextEditor            (large textarea)
│   ├── CharacterCount
│   ├── LangToggle            (🇫🇷 Français / 🇹🇳 Darija β)
│   └── SubmitButton
├── CorrectionPanel           (rendered after submission)
│   ├── ScoreEstimate
│   ├── CorrectionStepper
│   │   ├── StepCard #1       "Ce que vous avez bien fait"   (green)
│   │   ├── StepCard #2       "Où le raisonnement casse"     (orange)
│   │   ├── StepCard #3       "Pourquoi c'est incorrect"     (red)
│   │   ├── StepCard #4       "Le principe correct"          (blue)
│   │   ├── StepCard #5       "Solution complète"            (indigo)
│   │   └── StepCard #6       "Récapitulatif"                (purple)
│   ├── ErrorBadges           (detected_errors chips)
│   ├── MissingConceptsRow    (yellow pill tags)
│   └── PrerequisiteAlert     (if prerequisiteTopics populated)
└── FollowUpChat
    ├── ChatMessageList
    │   └── ChatBubble ×N     (role: user | assistant)
    ├── ChatSuggestions       (quick-reply buttons)
    │   ├── "Je ne comprends pas l'étape 3"
    │   ├── "Explique différemment"
    │   ├── "Donne moi un exemple"
    │   └── "Quel est le concept clé ?"
    └── ChatInput             (text field + send button)
```

### Component Tree — Admin

```
AdminLayout
├── AdminSidebar
│   ├── NavItem  "Examens"
│   ├── NavItem  "Exercices"
│   └── NavItem  "Statistiques"
├── AdminExamManager
│   ├── ExamTable             (year, session, exercises count, actions)
│   └── ExamForm
│       ├── YearInput
│       ├── SessionSelect
│       └── PdfUploader       (Supabase Storage)
└── AdminExerciseForm
    ├── ExamSelect
    ├── ExerciseNumberInput
    ├── TopicSelect
    ├── MaxPointsInput
    ├── QuestionEditor        (textarea)
    ├── CorrectionEditor      (textarea)
    └── KeyConceptsInput      (tag input)
```

### State Management

```typescript
// Zustand — authStore.ts
interface AuthStore {
  user:   User | null;
  token:  string | null;
  login:  (email: string, password: string) => Promise<void>;
  logout: () => void;
}

// Zustand — exerciseStore.ts
interface ExerciseStore {
  currentExercise:   Exercise | null;
  currentCorrection: AiCorrection | null;
  chatMessages:      ChatMessage[];
  isLoadingCorrection: boolean;
  lang:              "FR" | "DZ";           // FR = French | DZ = Darija (beta)
  setLang:           (lang: "FR" | "DZ") => void;
  submitAnswer:      (exerciseId: string, answer: string) => Promise<void>;
  sendChatMessage:   (correctionId: string, message: string) => Promise<void>;
}
```

---

## Part 4 — Backend API Endpoints

All endpoints are prefixed with `/api/v1`. Protected routes require `Authorization: Bearer <JWT>`.

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new student |
| POST | `/auth/login` | Returns JWT token |
| POST | `/auth/refresh` | Refresh access token |

### Exams

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/exams` | Public | List all exams. Query: `?year=2020&session=principale` |
| GET | `/exams/:id` | Public | Single exam + exercise list |
| POST | `/exams` | Admin | Create exam |
| PATCH | `/exams/:id` | Admin | Update exam |
| DELETE | `/exams/:id` | Admin | Delete exam |
| POST | `/exams/:id/upload-pdf` | Admin | Upload PDF to Supabase Storage |

### Exercises

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/exercises` | Public | List exercises. Query: `?exam_id=...&topic=Algorithmique&year=2019` |
| GET | `/exercises/:id` | Public | Single exercise (no official correction exposed to students) |
| POST | `/exercises` | Admin | Create exercise |
| PATCH | `/exercises/:id` | Admin | Update exercise |
| DELETE | `/exercises/:id` | Admin | Delete exercise |
| POST | `/exercises/:id/correction` | Admin | Add or update official correction |

### Submissions

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/submissions` | Student | Submit answer + `lang` (`FR`\|`DZ`) → triggers AI correction → returns correction |
| GET | `/submissions` | Student | Student's own submission history |
| GET | `/submissions/:id` | Student | Single submission + correction |

### AI Corrections

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/corrections/:submission_id` | Student | Fetch correction for a submission |
| POST | `/corrections/:id/retry` | Admin | Retry failed AI correction |

### Chat

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/chat/:correction_id` | Student | Get full chat history |
| POST | `/chat/:correction_id/message` | Student | Send message → AI responds → returns assistant message |

### Example: POST /submissions

```
// Request
POST /api/v1/submissions
{
  "exercise_id": "clx123abc",
  "answer_text": "Pour trier un tableau, j'utilise la méthode...",
  "lang": "FR"                              // "FR" | "DZ" — defaults to user.preferredLang
}

// Response 201
{
  "submission_id": "clx456def",
  "status": "corrected",
  "correction": {
    "id": "clx789ghi",
    "stepCorrect":    "Vous avez correctement identifié le besoin d'une boucle.",
    "stepBreak":      "Le raisonnement casse à la condition d'arrêt de la récursion.",
    "stepWhyWrong":   "Sans condition d'arrêt, la fonction s'appelle infiniment.",
    "stepPrinciple":  "Toute fonction récursive doit avoir un cas de base explicite.",
    "stepSolution":   "1. Définir le cas de base (n=0 ou n=1)\n2. Appel récursif sur n-1\n3. ...",
    "stepRecap":      "L'erreur principale est l'absence de cas de base. Revoir le chapitre récursivité.",
    "detectedErrors": [{ "type": "logique", "description": "Condition d'arrêt manquante" }],
    "missingConcepts": ["récursivité terminale"],
    "prerequisiteTopics": ["Fonctions récursives — BAC 2017 Exercice 2"],
    "scoreEstimate": 5.5
  }
}
```

### Example: POST /chat/:correction_id/message

```
// Request
POST /api/v1/chat/clx789ghi/message
{ "content": "Je ne comprends pas l'étape 3, explique différemment" }

// Response 200
{
  "role": "assistant",
  "content": "Bien sûr. Imagine une fonction qui demande à son voisin de faire le travail...",
  "createdAt": "2024-03-15T10:23:00Z"
}
```

---

## Part 5 — AI System Design & Prompt Engineering

### Model Selection

| Task | Model | Max Tokens | Reason |
|------|-------|-----------|--------|
| Correction engine | `gemini-1.5-pro` | 1024 | Structured JSON, deep reasoning |
| Follow-up chat | `gemini-1.5-pro` | 512 | Concise, context-aware replies |

---

### 5.1 — Correction Engine

**System Prompt**

```
Tu es un professeur expert en Informatique pour le Baccalauréat Tunisien
(section Sciences de l'Informatique).

Tu analyses les réponses des élèves et tu fournis des corrections pédagogiques
structurées.

RÈGLES STRICTES :
1. Tu DOIS toujours répondre en JSON valide uniquement. Aucun texte avant ou après.
2. Sois pédagogue, précis et bienveillant.
3. Pour les questions d'algorithmique ou de code, vérifie la syntaxe, la logique
   et la complexité.
4. Si une erreur provient d'un concept prérequis, identifie ce concept explicitement.
5. Ne sors jamais du cadre du programme BAC Informatique tunisien.
6. Si l'élève n'a rien écrit, indique-le clairement dans stepCorrect.
7. LANGUE : Si lang="FR", réponds entièrement en français.
   Si lang="DZ", réponds en Darija tunisienne (écriture latine, ex: "howa", "bech",
   "mafhamtch") — garde les termes techniques en français (ex: "récursivité", "tableau").
   Marque toujours la réponse Darija avec [BETA] au début du champ stepRecap.
```

**Input Structure (User Message)**

```
EXERCICE — {topic}
Points maximum : {maxPoints}
Concepts clés : {keyConcepts}
Langue de correction : {lang}              // "FR" = Français | "DZ" = Darija (beta)

---
ÉNONCÉ :
{questionText}

---
CORRECTION OFFICIELLE :
{officialCorrectionContent}

---
RÉPONSE DE L'ÉLÈVE :
{studentAnswer}

---
TÂCHE :
Analyse la réponse. Retourne UNIQUEMENT ce JSON :

{
  "stepCorrect":         "...",
  "stepBreak":           "...",
  "stepWhyWrong":        "...",
  "stepPrinciple":       "...",
  "stepSolution":        "...",
  "stepRecap":           "...",
  "detectedErrors":      [{ "type": "logique|syntaxe|conceptuel|calcul|incomplet", "description": "..." }],
  "missingConcepts":     ["..."],
  "prerequisiteTopics":  ["..."],
  "scoreEstimate":       0.0
}
```

---

### 5.2 — Follow-Up Chat Engine

**System Prompt**

```
Tu es un professeur d'Informatique BAC tunisien en dialogue direct avec un élève.
L'élève vient de recevoir une correction structurée et pose des questions.

RÈGLES :
1. Réponds en français, simplement et clairement.
2. Si l'élève ne comprend pas, réexplique avec un AUTRE exemple ou une analogie.
3. Sois concis : 3 à 6 phrases maximum.
4. Ne répète pas la correction mot pour mot.
5. Adapte ton langage à un lycéen de terminale (17-18 ans).
6. Si la question sort du cadre de l'exercice, redirige poliment.
7. LANGUE : Si lang="DZ", réponds en Darija tunisienne (écriture latine).
   Garde les termes techniques en français. Commence ta réponse par "⚠️ Darija Beta :".
```

**Message History Structure**

```
[
  // Context injection as fake exchange (saves tokens vs system prompt)
  { "role": "user",      "content": "[CONTEXTE]\nExercice: {questionText[:300]}\nErreur principale: {stepWhyWrong[:200]}\nConcepts manquants: {missingConcepts}\nLangue: {lang}\n[FIN]" },
  { "role": "assistant", "content": "Compris. Prêt à répondre aux questions." },

  // Real chat history — last 6 messages max
  { "role": "user",      "content": "Je ne comprends pas l'étape 3" },
  { "role": "assistant", "content": "..." },

  // New message
  { "role": "user",      "content": "{newUserMessage}" }
]
```

---

### 5.3 — Token Efficiency Strategy

| Component | Estimated Tokens |
|-----------|-----------------|
| System prompt (correction) | ~150 |
| Question text | ~200–400 |
| Official correction | ~300–600 (capped at 600) |
| Student answer | ~100–300 |
| JSON output | ~400–600 |
| **Total per correction** | **~1,150 – 2,050** |

**Rules applied:**
- Official correction truncated to 600 tokens maximum
- Chat history capped at last 6 messages
- Correction context injected as fake history exchange, not in system prompt
- `rawAiResponse` stored for debugging only — never re-sent to AI
- No streaming in MVP — single synchronous request per submission

---

## Part 6 — Tech Stack Recommendation

Selected for maximum developer velocity, free-tier hosting, and Tunisian network conditions (French-first, low-bandwidth tolerance).

| Layer | Technology | Why |
|-------|-----------|-----|
| Frontend | React 18 + Vite | Fast HMR, rich ecosystem, SPA |
| Styling | TailwindCSS + shadcn/ui | Zero-config, accessible components |
| State | Zustand | Simple, no boilerplate |
| Routing | React Router v6 | SPA standard |
| Data Fetching | React Query + Axios | Caching, loading states, retry |
| Forms | React Hook Form + Zod | Type-safe validation |
| Backend | FastAPI (Python 3.11) | Async, auto Swagger docs, fast dev |
| ORM | Prisma (via Prisma Client Python) | Type-safe schema, easy migrations |
| Auth | python-jose + passlib | JWT + bcrypt password hashing |
| AI | Google AI Python SDK (`google-generativeai`) | gemini-1.5-pro, Darija-capable |
| Database | PostgreSQL 15 — Supabase | Managed, free tier, built-in Storage |
| File Storage | Supabase Storage | PDF hosting, S3-compatible, 1 GB free |
| Hosting (FE) | Vercel | Zero-config, CDN edge, free |
| Hosting (BE) | Railway.app | Simple Docker deploy, free tier |
| Email | Resend.com | Transactional email, generous free tier |
| Language | TypeScript (FE) / Python (BE) | Type safety on both ends |

### Environment Variables

```bash
# Backend .env
DATABASE_URL=postgresql://user:pass@host:5432/tunibac
GOOGLE_AI_API_KEY=AIzaSy...
JWT_SECRET=your-256-bit-secret
SUPABASE_URL=https://xxxx.supabase.co
SUPABASE_SERVICE_KEY=eyJ...
ALLOWED_ORIGINS=https://tunibac.vercel.app

# Frontend .env
VITE_API_BASE_URL=https://api.tunibac.railway.app/api/v1
```

---

## Part 7 — File / Folder Structure

### Backend (FastAPI)

```
backend/
├── .env
├── .env.example
├── requirements.txt
├── Dockerfile
├── prisma/
│   └── schema.prisma               ← Full data model
│
└── app/
    ├── main.py                     ← FastAPI factory, CORS, router registration
    ├── config.py                   ← Settings via pydantic BaseSettings
    ├── database.py                 ← Prisma client singleton
    │
    ├── routers/                    ← Route handlers (thin layer)
    │   ├── auth.py
    │   ├── exams.py
    │   ├── exercises.py
    │   ├── submissions.py
    │   ├── corrections.py
    │   ├── chat.py
    │   └── admin.py
    │
    ├── services/                   ← Business logic
    │   ├── auth_service.py
    │   ├── exam_service.py
    │   ├── exercise_service.py
    │   ├── submission_service.py
    │   ├── ai_service.py           ← Correction + chat AI calls
    │   └── storage_service.py      ← Supabase PDF upload
    │
    ├── schemas/                    ← Pydantic request/response models
    │   ├── exam.py
    │   ├── exercise.py
    │   ├── submission.py
    │   ├── correction.py
    │   └── chat.py
    │
    ├── prompts/                    ← AI prompt templates
    │   ├── correction_system.txt
    │   ├── chat_system.txt
    │   └── prompt_builder.py
    │
    └── utils/
        ├── auth.py                 ← JWT encode/decode, password hash
        └── exceptions.py          ← Custom HTTP exceptions
```

### Frontend (React + Vite)

```
frontend/
├── .env
├── .env.example
├── index.html
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.ts
├── package.json
│
└── src/
    ├── main.tsx
    ├── App.tsx
    │
    ├── api/                        ← Axios API clients
    │   ├── client.ts               ← Axios instance + JWT interceptor
    │   ├── exams.ts
    │   ├── exercises.ts
    │   ├── submissions.ts
    │   └── chat.ts
    │
    ├── store/                      ← Zustand stores
    │   ├── authStore.ts
    │   └── exerciseStore.ts
    │
    ├── hooks/                      ← React Query hooks
    │   ├── useExams.ts
    │   ├── useExercise.ts
    │   └── useSubmission.ts
    │
    ├── types/
    │   └── index.ts                ← All TypeScript interfaces
    │
    ├── pages/
    │   ├── HomePage.tsx
    │   ├── ExamListPage.tsx
    │   ├── ExamDetailPage.tsx
    │   ├── ExercisePage.tsx
    │   ├── AuthPage.tsx
    │   └── admin/
    │       ├── AdminDashboard.tsx
    │       ├── AdminExamManager.tsx
    │       └── AdminExerciseForm.tsx
    │
    ├── components/
    │   ├── layout/
    │   │   ├── Navbar.tsx
    │   │   └── AdminSidebar.tsx
    │   │
    │   ├── exam/
    │   │   ├── ExamCard.tsx
    │   │   ├── ExamGrid.tsx
    │   │   └── FilterBar.tsx
    │   │
    │   ├── exercise/
    │   │   ├── ExerciseHeader.tsx
    │   │   ├── QuestionViewer.tsx
    │   │   └── ExerciseListItem.tsx
    │   │
    │   ├── submission/
    │   │   ├── AnswerSubmitPanel.tsx
    │   │   └── TextEditor.tsx
    │   │
    │   ├── correction/
    │   │   ├── CorrectionPanel.tsx
    │   │   ├── CorrectionStepper.tsx
    │   │   ├── StepCard.tsx
    │   │   ├── ErrorBadges.tsx
    │   │   ├── MissingConceptsRow.tsx
    │   │   └── PrerequisiteAlert.tsx
    │   │
    │   └── chat/
    │       ├── FollowUpChat.tsx
    │       ├── ChatMessageList.tsx
    │       ├── ChatBubble.tsx
    │       ├── ChatSuggestions.tsx
    │       └── ChatInput.tsx
    │
    └── lib/
        └── utils.ts                ← cn() helper, date formatters
```

---

## Part 8 — Example Code Snippets

### 1. Submission Flow — Backend Router

```python
# routers/submissions.py
@router.post("/", response_model=SubmissionResponse, status_code=201)
async def submit_answer(
    data: SubmissionCreate,
    db = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # 1. Fetch exercise + official correction
    exercise = await exercise_service.get_or_404(db, data.exercise_id)
    official = await exercise_service.get_correction_or_404(db, data.exercise_id)

    # 2. Create submission record
    submission = await submission_service.create(
        db, user_id=current_user.id,
        exercise_id=data.exercise_id,
        answer_text=data.answer_text
    )

    # 3. Generate AI correction
    try:
        ai_result = await ai_service.generate_correction(
            exercise=exercise,
            official_correction=official,
            student_answer=data.answer_text
        )
    except Exception:
        await submission_service.mark_failed(db, submission.id)
        raise HTTPException(status_code=503, detail="Service IA indisponible")

    # 4. Store + return correction
    correction = await submission_service.save_correction(db, submission.id, ai_result)
    await submission_service.mark_corrected(db, submission.id)

    return { "submission_id": submission.id, "status": "corrected", "correction": correction }
```

### 2. AI Service — Correction Engine

```python
# services/ai_service.py
import google.generativeai as genai
import json, os

genai.configure(api_key=os.environ["GOOGLE_AI_API_KEY"])
model = genai.GenerativeModel("gemini-1.5-pro")

async def generate_correction(exercise, official_correction, student_answer, lang="FR") -> dict:
    prompt = build_correction_prompt(
        question_text=exercise.questionText,
        official_correction=official_correction.content[:2400],  # token cap
        student_answer=student_answer,
        topic=exercise.topic,
        max_points=exercise.maxPoints,
        key_concepts=official_correction.keyConcepts or [],
        lang=lang
    )

    full_prompt = CORRECTION_SYSTEM_PROMPT + "\n\n" + prompt

    response = model.generate_content(
        full_prompt,
        generation_config=genai.GenerationConfig(
            max_output_tokens=1024,
            temperature=0.2,
        )
    )

    raw = response.text
    parsed = json.loads(raw)

    return {
        **parsed,
        "language": lang,
        "rawAiResponse": raw,
        "tokensUsed": response.usage_metadata.total_token_count,
        "modelUsed": "gemini-1.5-pro"
    }
```

### 3. AI Service — Follow-Up Chat

```python
async def generate_chat_response(correction, exercise, chat_history, new_message, lang="FR") -> str:
    context = f"[CONTEXTE]\nExercice: {exercise.questionText[:300]}\nErreur: {correction.stepWhyWrong[:200]}\nConcepts manquants: {correction.missingConcepts}\nLangue: {lang}\n[FIN]"

    # Build conversation history as Gemini multi-turn format
    history = [
        { "role": "user",  "parts": [context] },
        { "role": "model", "parts": ["Compris. Prêt à répondre."] },
        *[{ "role": "user" if m.role == "USER" else "model", "parts": [m.content] }
          for m in chat_history[-6:]],
    ]

    chat = model.start_chat(history=history)
    response = chat.send_message(
        new_message,
        generation_config=genai.GenerationConfig(max_output_tokens=512, temperature=0.4)
    )

    return response.text
```

### 4. CorrectionStepper Component

```tsx
// components/correction/CorrectionStepper.tsx
const STEPS = [
  { key: "stepCorrect",   num: 1, label: "Ce que vous avez bien fait",  color: "green"  },
  { key: "stepBreak",     num: 2, label: "Où le raisonnement casse",    color: "orange" },
  { key: "stepWhyWrong",  num: 3, label: "Pourquoi c'est incorrect",    color: "red"    },
  { key: "stepPrinciple", num: 4, label: "Le principe correct",         color: "blue"   },
  { key: "stepSolution",  num: 5, label: "Solution complète",           color: "indigo" },
  { key: "stepRecap",     num: 6, label: "Récapitulatif",               color: "purple" },
] as const;

export function CorrectionStepper({ correction }: { correction: AiCorrection }) {
  return (
    <div className="space-y-3">
      {STEPS.map(({ key, num, label, color }) => (
        <StepCard
          key={key}
          stepNumber={num}
          label={label}
          content={correction[key]}
          color={color}
        />
      ))}
    </div>
  );
}
```

### 5. FilterBar Component

```tsx
// components/exam/FilterBar.tsx
const YEARS  = Array.from({ length: 16 }, (_, i) => 2009 + i).reverse();
const TOPICS = ["Algorithmique","Récursivité","Base de données",
                "Programmation orientée objet","Structures de données",
                "Complexité","Réseaux","Programmation Web"];

export function FilterBar() {
  const [params, setParams] = useSearchParams();

  const set = (key: string, val: string) => {
    const next = new URLSearchParams(params);
    val ? next.set(key, val) : next.delete(key);
    setParams(next);
  };

  return (
    <div className="flex flex-wrap gap-3 mb-6">
      <select value={params.get("year") || ""} onChange={e => set("year", e.target.value)}
        className="px-3 py-2 border border-gray-300 rounded-lg text-sm bg-white">
        <option value="">Toutes les années</option>
        {YEARS.map(y => <option key={y} value={y}>{y}</option>)}
      </select>
      <select value={params.get("topic") || ""} onChange={e => set("topic", e.target.value)}
        className="px-3 py-2 border border-gray-300 rounded-lg text-sm bg-white">
        <option value="">Tous les sujets</option>
        {TOPICS.map(t => <option key={t} value={t}>{t}</option>)}
      </select>
      {(params.get("year") || params.get("topic")) && (
        <button onClick={() => setParams({})}
          className="text-sm text-gray-500 hover:text-gray-800 underline">
          Réinitialiser
        </button>
      )}
    </div>
  );
}
```

### 6. FollowUpChat Component

```tsx
// components/chat/FollowUpChat.tsx
const SUGGESTIONS = [
  "Je ne comprends pas l'étape 3",
  "Explique différemment",
  "Donne moi un exemple",
  "Quel est le concept clé ?",
];

export function FollowUpChat({ correctionId }: { correctionId: string }) {
  const [input, setInput] = useState("");

  const { data: messages = [], refetch } = useQuery({
    queryKey: ["chat", correctionId],
    queryFn: () => chatApi.getHistory(correctionId),
  });

  const send = useMutation({
    mutationFn: (content: string) => chatApi.sendMessage(correctionId, content),
    onSuccess: () => { refetch(); setInput(""); },
  });

  return (
    <div className="mt-6 border-t pt-6">
      <h3 className="text-lg font-semibold mb-3">💬 Questions sur la correction</h3>
      <div className="space-y-3 max-h-80 overflow-y-auto mb-4">
        {messages.map(m => <ChatBubble key={m.id} role={m.role} content={m.content} />)}
        {send.isPending && <ChatBubble role="assistant" content="..." isLoading />}
      </div>
      <div className="flex flex-wrap gap-2 mb-3">
        {SUGGESTIONS.map(s => (
          <button key={s} onClick={() => send.mutate(s)}
            className="px-3 py-1 text-xs border border-gray-300 rounded-full hover:bg-gray-50">
            {s}
          </button>
        ))}
      </div>
      <div className="flex gap-2">
        <input value={input} onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && send.mutate(input)}
          placeholder="Pose ta question ici..."
          className="flex-1 px-4 py-2 border border-gray-300 rounded-lg text-sm" />
        <button onClick={() => send.mutate(input)} disabled={!input.trim() || send.isPending}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm disabled:opacity-50">
          Envoyer
        </button>
      </div>
    </div>
  );
}
```

---

## MVP Launch Checklist

| Task | Priority | Status |
|------|----------|--------|
| Supabase project setup + Prisma schema | P0 — Day 1 | ☐ |
| FastAPI skeleton + JWT auth | P0 — Day 1 | ☐ |
| User register + login endpoints | P0 — Week 1 | ☐ |
| Admin exam CRUD + PDF upload | P0 — Week 1 | ☐ |
| Admin exercise + correction CRUD | P0 — Week 1 | ☐ |
| Exam list + filter page (FE) | P0 — Week 2 | ☐ |
| Exercise view page (FE) | P0 — Week 2 | ☐ |
| Answer submission endpoint | P0 — Week 2 | ☐ |
| AI correction engine (Google Gemini SDK) | P0 — Week 2 | ☐ |
| CorrectionPanel — 6-step UI | P0 — Week 3 | ☐ |
| Darija beta toggle (lang=DZ) — UI + prompt routing | P1 — Week 3 | ☐ |
| Chat endpoint + message storage | P1 — Week 3 | ☐ |
| FollowUpChat UI + quick suggestions | P1 — Week 3 | ☐ |
| Error handling + loading states | P1 — Week 3 | ☐ |
| Mobile responsive polish | P1 — Week 4 | ☐ |
| Deploy FastAPI → Railway | P0 — Week 4 | ☐ |
| Deploy React → Vercel + custom domain | P0 — Week 4 | ☐ |

---

*Built for Tunisian BAC students. Ship fast. Teach better.*
*Subject: Informatique (BAC Tunisien) | Stack: React + FastAPI + Gemini AI + PostgreSQL | Lang: FR + DZ (beta)*
