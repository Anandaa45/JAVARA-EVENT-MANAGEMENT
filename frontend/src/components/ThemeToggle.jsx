import { useEffect, useState } from "react";
import { Sun, Moon } from "lucide-react";
import "./ThemeToggle.css";

export default function ThemeToggle({ className = "" }) {
  const [isDark, setIsDark] = useState(() => {
    return localStorage.getItem("javara-theme") === "dark";
  });

  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add("dark-mode");
      localStorage.setItem("javara-theme", "dark");
    } else {
      document.documentElement.classList.remove("dark-mode");
      localStorage.setItem("javara-theme", "light");
    }
  }, [isDark]);

  return (
    <button
      type="button"
      className={`theme-toggle-btn ${className}`.trim()}
      onClick={() => setIsDark(!isDark)}
      aria-label="Toggle Light/Dark mode"
      title={isDark ? "Switch to Light Mode" : "Switch to Dark Mode"}
    >
      <Sun className="sun-icon" size={16} />
      <div className={`toggle-switch ${isDark ? "dark" : ""}`}>
        <div className="toggle-thumb" />
      </div>
      <Moon className="moon-icon" size={16} />
    </button>
  );
}
