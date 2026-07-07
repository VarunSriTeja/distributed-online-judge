import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import client from "../api/client";
import { DifficultyBadge } from "../components/Badge";
import type { Problem } from "../types";

export function ProblemDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const [problem, setProblem] = useState<Problem | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    client
      .get<Problem>(`/problems/${slug}`)
      .then((res) => setProblem(res.data))
      .catch(() => setError("Problem not found."));
  }, [slug]);

  if (error) return <p className="error">{error}</p>;
  if (!problem) return <p className="loading">Loading problem...</p>;

  return (
    <div className="page">
      <h1>{problem.title}</h1>
      <p>
        <DifficultyBadge difficulty={problem.difficulty} />
      </p>
      <h3>Statement</h3>
      <p>{problem.statement}</p>
      <h3>Input Format</h3>
      <p>{problem.input_format}</p>
      <h3>Output Format</h3>
      <p>{problem.output_format}</p>
      <h3>Constraints</h3>
      <p>{problem.constraints}</p>
      <h3>Sample Input</h3>
      <pre>{problem.sample_input}</pre>
      <h3>Sample Output</h3>
      <pre>{problem.sample_output}</pre>
      <Link to={`/problems/${problem.slug}/submit`}>
        <button>Submit Code</button>
      </Link>
    </div>
  );
}
