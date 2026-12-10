
import { BrowserRouter, Routes, Route } from "react-router-dom";

// Import halaman
import LandingPage from "./pages/LandingPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import EventsPage from "./pages/EventsPage.jsx";
import ParticipantsPage from "./pages/ParticipantsPage.jsx";
import AIContentPage from "./pages/AIContentPage.jsx";
import AnalyticsPage from "./pages/AnalyticsPage.jsx";
import SettingsPage from "./pages/SettingsPage.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />

        <Route path="/login" element={<LoginPage />} />

        <Route path="/register" element={<RegisterPage />} />

        <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
        <Route path="/events" element={<ProtectedRoute><EventsPage /></ProtectedRoute>} />
        <Route path="/participants" element={<ProtectedRoute><ParticipantsPage /></ProtectedRoute>} />
        <Route path="/ai-content" element={<ProtectedRoute><AIContentPage /></ProtectedRoute>} />
        <Route path="/analytics" element={<ProtectedRoute><AnalyticsPage /></ProtectedRoute>} />
        <Route path="/settings" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />

        {/* Alias URL lama */}
        <Route path="/dasboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />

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
