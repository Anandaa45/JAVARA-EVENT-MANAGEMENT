
import { useState } from "react";
import { Eye, EyeOff, Leaf } from "lucide-react";
import "./LoginPage.css";

function LoginPage() {
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = (e) => {
    e.preventDefault();
    alert("Halaman Login JAVARA berhasil digunakan. Autentikasi belum diaktifkan.");
  };

  return (
    <div className="login-container">
      <div className="login-brand">
        <Leaf size={32} />
        <h1>JAVARA</h1>
        <p>INDIGENOUS INDONESIA</p>
      </div>

      <div className="login-card">
        <h2>Welcome Back</h2>
        <p>Silakan masuk ke akun JAVARA Anda.</p>

        <form onSubmit={handleLogin}>
          <label>Email Address</label>
          <input
            type="email"
            placeholder="Masukkan email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />

          <label>Password</label>
          <div className="password-field">
            <input
              type={showPassword ? "text" : "password"}
              placeholder="Masukkan password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
            >
              {showPassword ? <EyeOff /> : <Eye />}
            </button>
          </div>

          <button className="login-submit" type="submit">
            Sign In
          </button>
        </form>

        <p className="login-footer">
          JAVARA — Event Management Platform
        </p>
      </div>
    </div>
  );
}

export default LoginPage;
