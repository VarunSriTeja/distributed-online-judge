import { useState, type FormEvent } from "react";
import axios from "axios";
import client from "../api/client";
import type { TestCase } from "../types";

export function AdminAddTestCasePage() {
  const [problemId, setProblemId] = useState("");
  const [inputData, setInputData] = useState("");
  const [expectedOutput, setExpectedOutput] = useState("");
  const [isSample, setIsSample] = useState(false);
  const [isHidden, setIsHidden] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setMessage("");
    setSubmitting(true);
    try {
      const res = await client.post<TestCase>(`/admin/problems/${problemId}/testcases`, {
        input_data: inputData,
        expected_output: expectedOutput,
        is_sample: isSample,
        is_hidden: isHidden,
      });
      setMessage(`Created test case id=${res.data.id} for problem_id=${res.data.problem_id}`);
      setInputData("");
      setExpectedOutput("");
      setIsSample(false);
      setIsHidden(true);
    } catch (err) {
      const detail = axios.isAxiosError(err) ? err.response?.data?.detail : null;
      setError(detail || "Failed to add test case.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page">
      <h1>Admin: Add Test Case</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Problem ID
          <input
            type="number"
            value={problemId}
            onChange={(e) => setProblemId(e.target.value)}
            required
          />
        </label>
        <label>
          Input Data
          <textarea rows={3} value={inputData} onChange={(e) => setInputData(e.target.value)} required />
        </label>
        <label>
          Expected Output
          <textarea
            rows={3}
            value={expectedOutput}
            onChange={(e) => setExpectedOutput(e.target.value)}
            required
          />
        </label>
        <label className="checkbox-label">
          <input type="checkbox" checked={isSample} onChange={(e) => setIsSample(e.target.checked)} />
          Is Sample
        </label>
        <label className="checkbox-label">
          <input type="checkbox" checked={isHidden} onChange={(e) => setIsHidden(e.target.checked)} />
          Is Hidden
        </label>
        <button type="submit" disabled={submitting}>
          {submitting ? "Adding..." : "Add Test Case"}
        </button>
      </form>
      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
