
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
import UserManagementPage from "./pages/UserManagementPage.jsx";
import ClientPage from "./pages/ClientPage.jsx";
import ClientHomePage from "./pages/client/ClientHomePage.jsx";
import ClientEventsPage from "./pages/client/ClientEventsPage.jsx";
import ClientMyEventsPage from "./pages/client/ClientMyEventsPage.jsx";
import ClientProfilePage from "./pages/client/ClientProfilePage.jsx";
import RoleRoute from "./components/RoleRoute.jsx";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />

        <Route path="/login" element={<LoginPage />} />

        <Route path="/register" element={<RegisterPage />} />

        <Route path="/dashboard" element={<RoleRoute role="admin"><DashboardPage /></RoleRoute>} />
        <Route path="/events" element={<RoleRoute role="admin"><EventsPage /></RoleRoute>} />
        <Route path="/participants" element={<RoleRoute role="admin"><ParticipantsPage /></RoleRoute>} />
        <Route path="/ai-content" element={<RoleRoute role="admin"><AIContentPage /></RoleRoute>} />
        <Route path="/analytics" element={<RoleRoute role="admin"><AnalyticsPage /></RoleRoute>} />
        <Route path="/settings" element={<RoleRoute role="admin"><SettingsPage /></RoleRoute>} />
        <Route path="/admin/users" element={<RoleRoute role="admin"><UserManagementPage /></RoleRoute>} />
        <Route
          path="/client"
          element={
            <RoleRoute role="user">
              <ClientPage />
            </RoleRoute>
          }
        >
          <Route index element={<ClientHomePage />} />
          <Route path="events" element={<ClientEventsPage />} />
          <Route path="my-events" element={<ClientMyEventsPage />} />
          <Route path="profile" element={<ClientProfilePage />} />
        </Route>

        {/* Alias URL lama */}
        <Route path="/dasboard" element={<RoleRoute role="admin"><DashboardPage /></RoleRoute>} />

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
