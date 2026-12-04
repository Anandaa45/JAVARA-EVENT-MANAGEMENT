
import { BrowserRouter, Routes, Route } from "react-router-dom";

// Import halaman
import LandingPage from "./pages/LandingPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Halaman utama */}
        <Route
          path="/"
          element={<LandingPage />}
        />

        {/* Halaman login */}
        <Route
          path="/login"
          element={<LoginPage />}
        />

        {/* Admin Dashboard */}
        <Route
          path="/dashboard"
          element={<DashboardPage />}
        />

        {/* Alias untuk URL yang salah ketik */}
        <Route
          path="/dasboard"
          element={<DashboardPage />}
        />

        {/* Halaman tidak ditemukan */}
        <Route
          path="*"
          element={
            <div style={{ padding: "50px", textAlign: "center" }}>
              <h1>404</h1>
              <p>Halaman tidak ditemukan.</p>
            </div>
          }
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
