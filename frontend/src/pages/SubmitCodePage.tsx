import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";
import axios from "axios";
import client from "../api/client";
import type { Language, Problem, Submission } from "../types";

export function SubmitCodePage() {
  const { slug } = useParams<{ slug: string }>();
  const [problem, setProblem] = useState<Problem | null>(null);
  const [language, setLanguage] = useState<Language>("python");
  const [sourceCode, setSourceCode] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    client
      .get<Problem>(`/problems/${slug}`)
      .then((res) => setProblem(res.data))
      .catch(() => setError("Problem not found."));
  }, [slug]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    if (!problem) return;
    setSubmitting(true);
    try {
      const res = await client.post<Submission>("/submissions", {
        problem_id: problem.id,
        language,
        source_code: sourceCode,
      });
      navigate(`/submissions/${res.data.id}`);
    } catch (err) {
      const detail = axios.isAxiosError(err) ? err.response?.data?.detail : null;
      setError(detail || "Submission failed.");
      setSubmitting(false);
    }
  }

  if (!problem) return <p className={error ? "error" : "loading"}>{error || "Loading problem..."}</p>;

  return (
    <div className="page">
      <h1>Submit Code — {problem.title}</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Language
          <select value={language} onChange={(e) => setLanguage(e.target.value as Language)}>
            <option value="python">Python</option>
            <option value="cpp">C++</option>
          </select>
        </label>
        <label>
          Source Code
          <textarea
            rows={16}
            value={sourceCode}
            onChange={(e) => setSourceCode(e.target.value)}
            required
          />
        </label>
        <button type="submit" disabled={submitting}>
          {submitting ? "Submitting..." : "Submit"}
        </button>
      </form>
      {error && <p className="error">{error}</p>}
    </div>
  );
}
