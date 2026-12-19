import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.jsx";
import "./index.css";
import "./App.css";
import "./ui-refresh.css";
import "./dark-theme.css";

// Terapkan tema tersimpan sebelum render untuk mencegah flash tema
const storedTheme = localStorage.getItem("javara-theme");
if (storedTheme === "dark") {
  document.documentElement.classList.add("dark-mode");
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
