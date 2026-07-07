import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";
import { DifficultyBadge } from "../components/Badge";
import type { Problem } from "../types";

export function ProblemListPage() {
  const [problems, setProblems] = useState<Problem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    client
      .get<Problem[]>("/problems")
      .then((res) => setProblems(res.data))
      .catch(() => setError("Failed to load problems."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <h1>Problems</h1>
      {error && <p className="error">{error}</p>}
      {loading && !error && <p className="loading">Loading problems...</p>}
      {!loading && !error && problems.length === 0 && (
        <p className="empty-state">No problems yet. Check back soon!</p>
      )}
      {!loading && problems.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>Title</th>
              <th>Slug</th>
              <th>Difficulty</th>
            </tr>
          </thead>
          <tbody>
            {problems.map((p) => (
              <tr key={p.id}>
                <td>
                  <Link to={`/problems/${p.slug}`}>{p.title}</Link>
                </td>
                <td>{p.slug}</td>
                <td>
                  <DifficultyBadge difficulty={p.difficulty} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
