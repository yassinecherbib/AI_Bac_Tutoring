// ========== Enums ==========

export type Role = 'STUDENT' | 'ADMIN';
export type Lang = 'FR' | 'DZ';
export type Session = 'PRINCIPALE' | 'CONTROLE';
export type SubmissionStatus = 'PENDING' | 'CORRECTED' | 'FAILED';
export type MessageRole = 'USER' | 'ASSISTANT';

// ========== User ==========

export interface User {
    id: string;
    email: string;
    full_name: string;
    role: Role;
    preferred_lang: Lang;
    created_at: string;
}

export interface AuthTokens {
    access_token: string;
    refresh_token: string;
    token_type: string;
    user: User;
}

// ========== Exam ==========

export interface Exam {
    id: string;
    year: number;
    session: Session;
    section: string;
    pdf_url: string | null;
    description: string | null;
    created_at: string;
    created_by_id: string;
    exercise_count?: number;
    exercises?: Exercise[];
}

// ========== Exercise ==========

export interface Exercise {
    id: string;
    exam_id: string;
    exercise_number: number;
    title: string | null;
    topic: string;
    question_text: string;
    question_image_url: string | null;
    max_points: number;
    created_at: string;
    exams?: { year: number; session: Session };
    official_correction?: OfficialCorrection;
}

export interface OfficialCorrection {
    id: string;
    exercise_id: string;
    content: string;
    key_steps: string[] | null;
    key_concepts: string[] | null;
    created_at: string;
    updated_at: string;
}

// ========== Submission & Correction ==========

export interface AiCorrection {
    id: string;
    submission_id: string;
    step_correct: string;
    step_break: string;
    step_why_wrong: string;
    step_principle: string;
    step_solution: string;
    step_recap: string;
    language: Lang;
    detected_errors: DetectedError[] | null;
    missing_concepts: string[] | null;
    prerequisite_topics: string[] | null;
    score_estimate: number | null;
    created_at: string;
}

export interface DetectedError {
    type: 'logique' | 'syntaxe' | 'conceptuel' | 'calcul' | 'incomplet';
    description: string;
}

export interface Submission {
    id: string;
    user_id: string;
    exercise_id: string;
    answer_text: string;
    status: SubmissionStatus;
    submitted_at: string;
    ai_corrections?: AiCorrection[];
}

export interface SubmissionResponse {
    submission_id: string;
    status: string;
    correction: AiCorrection;
}

// ========== Chat ==========

export interface ChatMessage {
    id: string;
    correction_id: string;
    user_id: string;
    role: MessageRole;
    content: string;
    created_at: string;
}

// ========== Practice Questions ==========

export type QuestionType = 'vrai_faux' | 'fill_table' | 'text' | 'code';

export interface PracticeOption {
    id: string;
    label: string;
    /** Pre-rendered HTML content for complex formatting (tables, code blocks) */
    contentHtml?: string;
}

export interface PracticeQuestion {
    id: string;
    exerciseLabel: string; // e.g. "Exercice 1"
    questionLabel: string; // e.g. "Question 1a"
    type: QuestionType;
    /** The question prompt, may contain markdown/code */
    questionText: string;
    /** Optional code block shown above the question */
    codeBlock?: string;
    /** For vrai_faux: list of propositions the user marks V or F */
    options?: PracticeOption[];
    /** Correct answers keyed by option id: 'V' or 'F', or the correct text */
    correctAnswers?: Record<string, string>;
    /** Points for this question */
    points?: number;
}
