export type Role = "USER" | "ADMIN";

export interface User {
  id: number;
  name: string;
  email: string;
  role: Role;
  created_at: string;
}

export type Difficulty = "EASY" | "MEDIUM" | "HARD";

export interface Problem {
  id: number;
  title: string;
  slug: string;
  difficulty: Difficulty;
  statement: string;
  input_format: string;
  output_format: string;
  constraints: string;
  sample_input: string;
  sample_output: string;
  created_by: number;
  created_at: string;
  updated_at: string;
}

export interface TestCase {
  id: number;
  problem_id: number;
  input_data: string;
  expected_output: string;
  is_sample: boolean;
  is_hidden: boolean;
  created_at: string;
}

export type Language = "python" | "cpp";

export type SubmissionStatus = "QUEUED" | "RUNNING" | "COMPLETED" | "FAILED";

export type Verdict =
  | "PENDING"
  | "ACCEPTED"
  | "WRONG_ANSWER"
  | "TIME_LIMIT_EXCEEDED"
  | "RUNTIME_ERROR"
  | "COMPILATION_ERROR"
  | "INTERNAL_ERROR";

export interface Submission {
  id: number;
  user_id: number;
  problem_id: number;
  language: Language;
  source_code: string;
  status: SubmissionStatus;
  verdict: Verdict;
  runtime_ms: number | null;
  memory_kb: number | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}
