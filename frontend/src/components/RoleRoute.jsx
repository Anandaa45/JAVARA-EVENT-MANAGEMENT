import { Navigate, useLocation } from "react-router-dom";

export default function RoleRoute({ role, children }) {
  const location = useLocation();
  const token = localStorage.getItem("javara_token");
  let user;
  try {
    user = JSON.parse(localStorage.getItem("javara_user") || "{}");
  } catch {
    user = null;
  }
  if (!token || !user || typeof user !== "object" || !user.role) {
    localStorage.removeItem("javara_token");
    localStorage.removeItem("javara_user");
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  return user.role === role ? children : <Navigate to={user.role === "admin" ? "/dashboard" : "/client"} replace />;
}

