import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function NavBar() {
  const { user, token, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="navbar">
      <Link to="/" className="brand">
        Online Judge
      </Link>
      <Link to="/">Problems</Link>
      {token && <Link to="/submissions/me">My Submissions</Link>}
      {user?.role === "ADMIN" && (
        <>
          <Link to="/admin/problems/new">Admin: Create Problem</Link>
          <Link to="/admin/testcases/new">Admin: Add Test Case</Link>
        </>
      )}
      <span className="nav-spacer" />
      {token ? (
        <button onClick={handleLogout}>Logout</button>
      ) : (
        <>
          <Link to="/login">Login</Link>
          <Link to="/signup">Signup</Link>
        </>
      )}
    </nav>
  );
}
