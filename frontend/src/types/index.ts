export interface Topic {
  slug: string;
  name: string;
}

export interface Technology {
  slug: string;
  name: string;
  description: string;
  icon: string;
  color: string;
  topics: Topic[];
  mcq_count: number;
  coding_count: number;
}

export interface Difficulty {
  slug: string;
  name: string;
  sort_order: number;
}

export interface MCQ {
  id: string;
  technology: string;
  topic: string;
  difficulty: string;
  category: string;
  question: string;
  options: string[];
  tags: string[];
}

export interface GeneratedQuestion {
  technology: string;
  topic: string;
  difficulty: string;
  category: string;
  question: string;
  options: string[];
  correct_index: number;
  explanation: string;
  tags: string[];
  source?: 'ai' | 'verified_bank' | 'dynamic_engine';
}

export interface QuizStartResponse {
  attempt_id: string;
  technology: string;
  difficulty: string;
  total: number;
  questions: MCQ[];
}

export interface QuizSubmitResponse {
  attempt_id: string;
  total: number;
  attempted: number;
  correct: number;
  wrong: number;
  unanswered: number;
  percentage: number;
}

export interface MCQReview {
  id: string;
  question: string;
  options: string[];
  correct_index: number;
  explanation: string;
  selected_index: number | null;
  is_correct: boolean;
}

export interface QuizResultResponse {
  attempt_id: string;
  technology: string;
  difficulty: string;
  total: number;
  attempted: number;
  correct: number;
  wrong: number;
  unanswered: number;
  percentage: number;
  questions: MCQReview[];
}

export interface CodingQuestionListItem {
  id: string;
  technology: string;
  topic: string;
  difficulty: string;
  title: string;
  slug: string;
}

export interface VisibleTestCase {
  id: string;
  description: string;
  args: unknown[];
  expected: unknown;
}

export interface CodingQuestionDetail {
  id: string;
  technology: string;
  topic: string;
  difficulty: string;
  title: string;
  slug: string;
  problem_statement: string;
  input_format: string;
  output_format: string;
  constraints: string;
  examples: { input: string; output: string }[];
  starter_code: string;
  function_name: string;
  hints: string[];
  expected_complexity: string;
  visible_tests: VisibleTestCase[];
}

export interface TestResult {
  status: 'PASS' | 'FAIL' | 'ERROR';
  label: string;
  passed: boolean;
  input: unknown;
  expected: unknown;
  actual: unknown;
  error: string | null;
}

export interface CodingSubmitResponse {
  submission_id: string;
  question_id: string;
  status: 'PASSED' | 'FAILED' | 'ERROR';
  tests_passed: number;
  tests_total: number;
  results: TestResult[];
}

export interface DashboardResponse {
  total_quiz_attempts: number;
  total_coding_submissions: number;
  coding_solved: number;
  average_quiz_percentage: number;
  technologies: { technology: string; attempts: number; accuracy: number }[];
  difficulty_breakdown: { difficulty: string; attempts: number; accuracy: number }[];
  weakest_topics: { topic: string; answered: number; accuracy: number }[];
  recent_activity: {
    type: 'quiz' | 'coding';
    technology: string;
    difficulty?: string;
    title?: string;
    percentage?: number;
    status?: string;
    at: string | null;
  }[];
  recommendation: { label: string; reason: string };
}
