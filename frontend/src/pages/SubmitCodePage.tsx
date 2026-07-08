import { useEffect, useState, type FormEvent } from "react";
import Editor, { loader } from "@monaco-editor/react";
import * as monaco from "monaco-editor/esm/vs/editor/editor.api.js";
import editorWorker from "monaco-editor/esm/vs/editor/editor.worker?worker";
import "monaco-editor/esm/vs/basic-languages/cpp/cpp.contribution";
import "monaco-editor/esm/vs/basic-languages/python/python.contribution";
import { useParams } from "react-router-dom";
import axios from "axios";
import client from "../api/client";
import { DifficultyBadge, StatusBadge, VerdictBadge } from "../components/Badge";
import type { Language, Problem, Submission } from "../types";

window.MonacoEnvironment = {
  getWorker() {
    return new editorWorker();
  },
};

loader.config({ monaco });

const STARTER_CODE: Record<Language, string> = {
  python: `a, b = map(int, input().split())
print(a + b)`,
  cpp: `#include <bits/stdc++.h>
using namespace std;

int main() {
    long long a, b;
    cin >> a >> b;
    cout << a + b << endl;
    return 0;
}`,
};

function isTerminalStatus(status: Submission["status"]) {
  return status === "COMPLETED" || status === "FAILED";
}

export function SubmitCodePage() {
  const { slug } = useParams<{ slug: string }>();
  const [problem, setProblem] = useState<Problem | null>(null);
  const [language, setLanguage] = useState<Language>("python");
  const [sourceCode, setSourceCode] = useState(STARTER_CODE.python);
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [polling, setPolling] = useState(false);

  useEffect(() => {
    client
      .get<Problem>(`/problems/${slug}`)
      .then((res) => setProblem(res.data))
      .catch(() => setError("Problem not found."));
  }, [slug]);

  useEffect(() => {
    if (!submission || isTerminalStatus(submission.status)) {
      setPolling(false);
      return;
    }

    let cancelled = false;
    const submissionId = submission.id;
    setPolling(true);

    async function fetchSubmission() {
      try {
        const res = await client.get<Submission>(`/submissions/${submissionId}`);
        if (cancelled) return;
        setSubmission(res.data);
        if (isTerminalStatus(res.data.status)) {
          setPolling(false);
        }
      } catch (err) {
        if (cancelled) return;
        const detail = axios.isAxiosError(err) ? err.response?.data?.detail : null;
        setError(detail || "Failed to refresh submission status.");
        setPolling(false);
      }
    }

    const intervalId = window.setInterval(fetchSubmission, 1000);

    return () => {
      cancelled = true;
      window.clearInterval(intervalId);
    };
  }, [submission?.id, submission?.status]);

  function handleLanguageChange(nextLanguage: Language) {
    setLanguage(nextLanguage);
    setSourceCode(STARTER_CODE[nextLanguage]);
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    if (!problem) return;
    if (!sourceCode.trim()) {
      setError("Source code is required.");
      return;
    }

    setSubmission(null);
    setSubmitting(true);
    try {
      const res = await client.post<Submission>("/submissions", {
        problem_id: problem.id,
        language,
        source_code: sourceCode,
      });
      setSubmission(res.data);
    } catch (err) {
      const detail = axios.isAxiosError(err) ? err.response?.data?.detail : null;
      setError(detail || "Submission failed.");
    } finally {
      setSubmitting(false);
    }
  }

  if (!problem) return <p className={error ? "error" : "loading"}>{error || "Loading problem..."}</p>;

  const isBusy = submitting || polling;

  return (
    <div className="page submit-page">
      <div className="submit-layout">
        <section className="submit-panel problem-panel" aria-labelledby="submit-problem-title">
          <div className="problem-heading">
            <h1 id="submit-problem-title">{problem.title}</h1>
            <DifficultyBadge difficulty={problem.difficulty} />
          </div>

          <section className="problem-section">
            <h2>Statement</h2>
            <p>{problem.statement}</p>
          </section>

          <section className="problem-section">
            <h2>Input Format</h2>
            <p>{problem.input_format}</p>
          </section>

          <section className="problem-section">
            <h2>Output Format</h2>
            <p>{problem.output_format}</p>
          </section>

          <section className="problem-section">
            <h2>Constraints</h2>
            <p>{problem.constraints}</p>
          </section>

          <section className="problem-section">
            <h2>Sample Input</h2>
            <pre className="sample-block">{problem.sample_input}</pre>
          </section>

          <section className="problem-section">
            <h2>Sample Output</h2>
            <pre className="sample-block">{problem.sample_output}</pre>
          </section>
        </section>

        <section className="submit-panel editor-panel" aria-labelledby="submit-editor-title">
          <h2 id="submit-editor-title">Submit Code</h2>
          <form className="submit-form" onSubmit={handleSubmit}>
            <label className="language-field">
              Language
              <select
                value={language}
                onChange={(e) => handleLanguageChange(e.target.value as Language)}
                disabled={isBusy}
              >
                <option value="python">python</option>
                <option value="cpp">cpp</option>
              </select>
            </label>

            <div className="editor-frame">
              <Editor
                height="420px"
                language={language === "python" ? "python" : "cpp"}
                value={sourceCode}
                theme="vs-dark"
                loading={<p className="loading editor-loading">Loading editor...</p>}
                options={{
                  automaticLayout: true,
                  fontSize: 14,
                  minimap: { enabled: false },
                  scrollBeyondLastLine: false,
                  tabSize: language === "python" ? 4 : 4,
                  wordWrap: "on",
                }}
                onChange={(value) => setSourceCode(value ?? "")}
              />
            </div>

            <button type="submit" disabled={isBusy}>
              {submitting ? "Submitting..." : polling ? "Judging..." : "Submit"}
            </button>
          </form>

          <section className="result-panel" aria-live="polite">
            <h2>Result</h2>
            {!submission && !submitting && <p className="empty-state">No submission yet.</p>}
            {submitting && <p className="loading">Submitting...</p>}
            {submission && (
              <>
                <dl className="result-grid">
                  <div>
                    <dt>Status</dt>
                    <dd>
                      <StatusBadge status={submission.status} />
                    </dd>
                  </div>
                  <div>
                    <dt>Verdict</dt>
                    <dd>
                      <VerdictBadge verdict={submission.verdict} />
                    </dd>
                  </div>
                  <div>
                    <dt>Runtime</dt>
                    <dd>{submission.runtime_ms ?? "-"} ms</dd>
                  </div>
                  <div>
                    <dt>Memory</dt>
                    <dd>{submission.memory_kb ?? "-"} KB</dd>
                  </div>
                </dl>
                <div className="result-error-box">
                  <h3>Error Message</h3>
                  {submission.error_message ? (
                    <pre>{submission.error_message}</pre>
                  ) : (
                    <p className="muted-text">None</p>
                  )}
                </div>
                {polling && <p className="loading">Refreshing every second...</p>}
              </>
            )}
            {error && <p className="error">{error}</p>}
          </section>
        </section>
      </div>
    </div>
  );
}
