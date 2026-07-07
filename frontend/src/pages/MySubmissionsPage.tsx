import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";
import { StatusBadge, VerdictBadge } from "../components/Badge";
import { useProblemLookup } from "../hooks/useProblemLookup";
import type { Submission } from "../types";

export function MySubmissionsPage() {
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const problemLookup = useProblemLookup();

  useEffect(() => {
    client
      .get<Submission[]>("/submissions/me")
      .then((res) => setSubmissions(res.data))
      .catch(() => setError("Failed to load submissions."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <h1>My Submissions</h1>
      {error && <p className="error">{error}</p>}
      {loading && !error && <p className="loading">Loading submissions...</p>}
      {!loading && !error && submissions.length === 0 && (
        <p className="empty-state">
          You haven't submitted anything yet. <Link to="/">Browse problems</Link> to get started.
        </p>
      )}
      {!loading && submissions.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Problem</th>
              <th>Language</th>
              <th>Status</th>
              <th>Verdict</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {submissions.map((s) => {
              const problem = problemLookup[s.problem_id];
              return (
                <tr key={s.id}>
                  <td>
                    <Link to={`/submissions/${s.id}`}>{s.id}</Link>
                  </td>
                  <td>{problem ? problem.title : `#${s.problem_id}`}</td>
                  <td>{s.language}</td>
                  <td>
                    <StatusBadge status={s.status} />
                  </td>
                  <td>
                    <VerdictBadge verdict={s.verdict} />
                  </td>
                  <td>{new Date(s.created_at).toLocaleString()}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
    </div>
  );
}
