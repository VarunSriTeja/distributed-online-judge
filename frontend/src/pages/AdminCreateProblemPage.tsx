import { useState, type FormEvent } from "react";
import axios from "axios";
import client from "../api/client";
import type { Difficulty, Problem } from "../types";

const initialForm = {
  title: "",
  slug: "",
  difficulty: "EASY" as Difficulty,
  statement: "",
  input_format: "",
  output_format: "",
  constraints: "",
  sample_input: "",
  sample_output: "",
};

export function AdminCreateProblemPage() {
  const [form, setForm] = useState(initialForm);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function update<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setMessage("");
    setSubmitting(true);
    try {
      const res = await client.post<Problem>("/admin/problems", form);
      setMessage(`Created problem id=${res.data.id} slug=${res.data.slug}`);
      setForm(initialForm);
    } catch (err) {
      const detail = axios.isAxiosError(err) ? err.response?.data?.detail : null;
      setError(detail || "Failed to create problem.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="page">
      <h1>Admin: Create Problem</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Title
          <input value={form.title} onChange={(e) => update("title", e.target.value)} required />
        </label>
        <label>
          Slug
          <input value={form.slug} onChange={(e) => update("slug", e.target.value)} required />
        </label>
        <label>
          Difficulty
          <select
            value={form.difficulty}
            onChange={(e) => update("difficulty", e.target.value as Difficulty)}
          >
            <option value="EASY">EASY</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="HARD">HARD</option>
          </select>
        </label>
        <label>
          Statement
          <textarea
            rows={4}
            value={form.statement}
            onChange={(e) => update("statement", e.target.value)}
            required
          />
        </label>
        <label>
          Input Format
          <textarea
            rows={2}
            value={form.input_format}
            onChange={(e) => update("input_format", e.target.value)}
            required
          />
        </label>
        <label>
          Output Format
          <textarea
            rows={2}
            value={form.output_format}
            onChange={(e) => update("output_format", e.target.value)}
            required
          />
        </label>
        <label>
          Constraints
          <textarea
            rows={2}
            value={form.constraints}
            onChange={(e) => update("constraints", e.target.value)}
            required
          />
        </label>
        <label>
          Sample Input
          <textarea
            rows={2}
            value={form.sample_input}
            onChange={(e) => update("sample_input", e.target.value)}
            required
          />
        </label>
        <label>
          Sample Output
          <textarea
            rows={2}
            value={form.sample_output}
            onChange={(e) => update("sample_output", e.target.value)}
            required
          />
        </label>
        <button type="submit" disabled={submitting}>
          {submitting ? "Creating..." : "Create Problem"}
        </button>
      </form>
      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}
    </div>
  );
}
