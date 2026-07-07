import type { Difficulty, SubmissionStatus, Verdict } from "../types";

const VERDICT_CLASSES: Record<Verdict, string> = {
  PENDING: "badge badge-pending",
  ACCEPTED: "badge badge-accepted",
  WRONG_ANSWER: "badge badge-failed",
  TIME_LIMIT_EXCEEDED: "badge badge-failed",
  RUNTIME_ERROR: "badge badge-failed",
  COMPILATION_ERROR: "badge badge-failed",
  INTERNAL_ERROR: "badge badge-failed",
};

const STATUS_CLASSES: Record<SubmissionStatus, string> = {
  QUEUED: "badge badge-pending",
  RUNNING: "badge badge-pending",
  COMPLETED: "badge badge-accepted",
  FAILED: "badge badge-failed",
};

const DIFFICULTY_CLASSES: Record<Difficulty, string> = {
  EASY: "badge badge-easy",
  MEDIUM: "badge badge-medium",
  HARD: "badge badge-hard",
};

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  return <span className={VERDICT_CLASSES[verdict]}>{verdict.replace(/_/g, " ")}</span>;
}

export function StatusBadge({ status }: { status: SubmissionStatus }) {
  return <span className={STATUS_CLASSES[status]}>{status}</span>;
}

export function DifficultyBadge({ difficulty }: { difficulty: Difficulty }) {
  return <span className={DIFFICULTY_CLASSES[difficulty]}>{difficulty}</span>;
}
