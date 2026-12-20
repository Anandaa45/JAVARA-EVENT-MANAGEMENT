
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Leaf, Eye, EyeOff } from "lucide-react";
import ThemeToggle from "../components/ThemeToggle.jsx";
import "./RegisterPage.css";
import { apiUrl } from "../lib/api.js";

function RegisterPage() {
  const navigate = useNavigate();

  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const [formData, setFormData] = useState({
    fullName: "",
    email: "",
    password: "",
    confirmPassword: "",
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (formData.password !== formData.confirmPassword) {
      alert("Password dan konfirmasi password tidak sama.");
      return;
    }

    if (formData.password.length < 8) {
      alert("Password minimal 8 karakter.");
      return;
    }

    try {
      const response = await fetch(apiUrl("/api/auth/register"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ full_name: formData.fullName, email: formData.email, password: formData.password }) });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(payload.message || "Registrasi gagal.");
      navigate("/login");
    } catch (error) {
      alert(error instanceof TypeError
        ? "Backend tidak dapat dihubungi. Pastikan server berjalan di http://localhost:5001."
        : error.message);
    }
  };

  return (
    <div className="register-page">
      <ThemeToggle className="theme-toggle-floating" />
      <div className="register-container">

        <div className="register-brand">
          <div className="register-logo">
            <Leaf size={30} />
          </div>

          <h1>JAVARA</h1>
          <p>INDIGENOUS INDONESIA</p>
        </div>

        <div className="register-header">
          <h2>Create Your Account</h2>
          <p>Join JAVARA Event Management</p>
        </div>

        <form onSubmit={handleSubmit} className="register-form">

          <div className="register-input-group">
            <label htmlFor="fullName">Full Name</label>
            <input
              id="fullName"
              type="text"
              name="fullName"
              placeholder="Enter your full name"
              value={formData.fullName}
              onChange={handleChange}
              autoComplete="name"
              required
            />
          </div>

          <div className="register-input-group">
            <label htmlFor="email">Email Address</label>
            <input
              id="email"
              type="email"
              name="email"
              placeholder="Enter your email"
              value={formData.email}
              onChange={handleChange}
              autoComplete="email"
              required
            />
          </div>

          <div className="register-input-group">
            <label htmlFor="password">Password</label>

            <div className="register-password-wrapper">
              <input
                id="password"
                type={showPassword ? "text" : "password"}
                name="password"
                placeholder="Minimum 8 characters"
                value={formData.password}
                onChange={handleChange}
                autoComplete="new-password"
                minLength={8}
                required
              />

              <button
                type="button"
                className="register-password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </div>

          <div className="register-input-group">
            <label htmlFor="confirmPassword">Confirm Password</label>

            <div className="register-password-wrapper">
              <input
                id="confirmPassword"
                type={showConfirmPassword ? "text" : "password"}
                name="confirmPassword"
                placeholder="Confirm your password"
                value={formData.confirmPassword}
                onChange={handleChange}
                autoComplete="new-password"
                required
              />

              <button
                type="button"
                className="register-password-toggle"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                aria-label={
                  showConfirmPassword
                    ? "Hide confirm password"
                    : "Show confirm password"
                }
              >
                {showConfirmPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </div>

          <button type="submit" className="register-submit">
            Create Account
          </button>

        </form>

        <div className="register-footer">
          <p>
            Already have an account?
            <Link to="/login"> Login</Link>
          </p>

          <Link to="/" className="register-back-home">
            Back to Home
          </Link>
        </div>

      </div>
    </div>
  );
}

export default RegisterPage;
