import { Navigate } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "../context/AuthContext";

export function ProtectedRoute({
  children,
  adminOnly = false,
}: {
  children: ReactNode;
  adminOnly?: boolean;
}) {
  const { user, token, loading } = useAuth();

  if (loading) return <p className="loading">Loading...</p>;
  if (!token) return <Navigate to="/login" replace />;
  if (adminOnly && user?.role !== "ADMIN") {
    return <p className="error">Admin access required. Ask an existing admin to promote your account.</p>;
  }

  return <>{children}</>;
}
