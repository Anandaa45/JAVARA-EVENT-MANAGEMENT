
import { useState } from "react";
import { Eye, EyeOff, Leaf, ArrowLeft } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import ThemeToggle from "../components/ThemeToggle.jsx";
import "./LoginPage.css";
import { apiUrl } from "../lib/api.js";

function LoginPage() {
  const navigate = useNavigate();

  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");

    if (!email.trim() || !password.trim()) {
      setError("Email dan password wajib diisi.");
      return;
    }

    if (password.length < 8) {
      setError("Password minimal 8 karakter.");
      return;
    }

    try {
      setIsSubmitting(true);
      const response = await fetch(apiUrl("/api/auth/login"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
      const payload = await response.json();
      if (!response.ok) throw new Error(payload.message || "Login gagal.");
      localStorage.setItem("javara_token", payload.token);
      localStorage.setItem("javara_user", JSON.stringify(payload.data));
      navigate(payload.data.role === "admin" ? "/dashboard" : "/client");
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? "Backend tidak dapat dihubungi. Pastikan server backend berjalan di port 5001."
          : requestError.message || "Tidak dapat menghubungi backend. Coba lagi."
      );
    }
    finally { setIsSubmitting(false); }
  };

  return (
    <div className="login-container">
      <ThemeToggle className="theme-toggle-floating" />
      <div className="login-brand">
        <Leaf size={32} />
        <h1>JAVARA</h1>
        <p>INDIGENOUS INDONESIA</p>
      </div>

      <div className="login-card">
        <h2>Welcome Back</h2>
        <p>Silakan masuk ke akun JAVARA Anda.</p>

        <form onSubmit={handleLogin}>
          <label htmlFor="login-email">Email Address</label>

          <input
            id="login-email"
            type="email"
            placeholder="Masukkan email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="email"
            required
          />

          <label htmlFor="login-password">Password</label>

          <div className="password-field">
            <input
              id="login-password"
              type={showPassword ? "text" : "password"}
              placeholder="Masukkan password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              minLength={8}
              required
            />

            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              aria-label={
                showPassword ? "Sembunyikan password" : "Tampilkan password"
              }
            >
              {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
            </button>
          </div>

          {error && (
            <p role="alert" style={{ color: "#dc2626", fontSize: "13px" }}>
              {error}
            </p>
          )}

          <button className="login-submit" type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Signing in…" : "Sign In"}
          </button>
        </form>

        <div style={{ textAlign: "center", marginTop: "20px" }}>
          <p>
            Belum memiliki akun?{" "}
            <Link to="/register">Create Account</Link>
          </p>

          <Link
            to="/"
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              marginTop: "12px",
              textDecoration: "none",
            }}
          >
            <ArrowLeft size={16} />
            Back to Home
          </Link>
        </div>

        <p className="login-footer">
          JAVARA — Event Management Platform
        </p>

      </div>
    </div>
  );
}

export default LoginPage;
