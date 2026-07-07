import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import axios from "axios";
import client from "../api/client";
import { StatusBadge, VerdictBadge } from "../components/Badge";
import { useProblemLookup } from "../hooks/useProblemLookup";
import type { Submission } from "../types";

export function SubmissionDetailPage() {
  const { submissionId } = useParams<{ submissionId: string }>();
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [error, setError] = useState("");
  const intervalRef = useRef<number | null>(null);
  const problemLookup = useProblemLookup();

  useEffect(() => {
    function stopPolling() {
      if (intervalRef.current !== null) {
        window.clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    }

    async function fetchSubmission() {
      try {
        const res = await client.get<Submission>(`/submissions/${submissionId}`);
        setSubmission(res.data);
        if (res.data.status === "COMPLETED" || res.data.status === "FAILED") {
          stopPolling();
        }
      } catch (err) {
        const detail = axios.isAxiosError(err) ? err.response?.data?.detail : null;
        setError(detail || "Failed to load submission.");
        stopPolling();
      }
    }

    fetchSubmission();
    intervalRef.current = window.setInterval(fetchSubmission, 1000);

    return stopPolling;
  }, [submissionId]);

  if (error) return <p className="error">{error}</p>;
  if (!submission) return <p className="loading">Loading submission...</p>;

  const isPolling = submission.status === "QUEUED" || submission.status === "RUNNING";
  const problem = problemLookup[submission.problem_id];

  return (
    <div className="page">
      <h1>Submission #{submission.id}</h1>
      <p>
        <strong>Problem:</strong>{" "}
        {problem ? (
          <Link to={`/problems/${problem.slug}`}>{problem.title}</Link>
        ) : (
          `#${submission.problem_id}`
        )}
      </p>
      <p>
        <strong>Language:</strong> {submission.language}
      </p>
      <p>
        <strong>Status:</strong> <StatusBadge status={submission.status} />
        {isPolling && <span className="loading"> — refreshing every second...</span>}
      </p>
      <p>
        <strong>Verdict:</strong> <VerdictBadge verdict={submission.verdict} />
      </p>
      <p>
        <strong>Runtime:</strong> {submission.runtime_ms ?? "-"} ms
      </p>
      <p>
        <strong>Memory:</strong> {submission.memory_kb ?? "-"} KB
      </p>
      {submission.error_message && (
        <>
          <h3>Error</h3>
          <pre>{submission.error_message}</pre>
        </>
      )}
    </div>
  );
}
