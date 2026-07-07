import { Routes, Route } from "react-router-dom";
import { NavBar } from "./components/NavBar";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { SignupPage } from "./pages/SignupPage";
import { LoginPage } from "./pages/LoginPage";
import { ProblemListPage } from "./pages/ProblemListPage";
import { ProblemDetailPage } from "./pages/ProblemDetailPage";
import { SubmitCodePage } from "./pages/SubmitCodePage";
import { MySubmissionsPage } from "./pages/MySubmissionsPage";
import { SubmissionDetailPage } from "./pages/SubmissionDetailPage";
import { AdminCreateProblemPage } from "./pages/AdminCreateProblemPage";
import { AdminAddTestCasePage } from "./pages/AdminAddTestCasePage";

export default function App() {
  return (
    <>
      <NavBar />
      <main>
        <Routes>
          <Route path="/" element={<ProblemListPage />} />
          <Route path="/signup" element={<SignupPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/problems/:slug" element={<ProblemDetailPage />} />
          <Route
            path="/problems/:slug/submit"
            element={
              <ProtectedRoute>
                <SubmitCodePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/submissions/me"
            element={
              <ProtectedRoute>
                <MySubmissionsPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/submissions/:submissionId"
            element={
              <ProtectedRoute>
                <SubmissionDetailPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/problems/new"
            element={
              <ProtectedRoute adminOnly>
                <AdminCreateProblemPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin/testcases/new"
            element={
              <ProtectedRoute adminOnly>
                <AdminAddTestCasePage />
              </ProtectedRoute>
            }
          />
        </Routes>
      </main>
    </>
  );
}
