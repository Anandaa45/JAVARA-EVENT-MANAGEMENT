const configuredBaseUrl =
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  (import.meta.env.PROD
    ? "https://javaraeventmanagement-bcd.vercel.app"
    : "http://localhost:5001");

export const API_BASE_URL = configuredBaseUrl.replace(/\/$/, "");
export const apiUrl = (path) => `${API_BASE_URL}${path}`;
