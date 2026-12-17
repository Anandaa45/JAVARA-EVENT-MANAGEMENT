const app = require("../server");

const requiredEndpoints = [
    ["/api/health", "success"],
    ["/api/health/db", "connected"],
    ["/api/events?limit=2", "success"],
    ["/api/participants", "success"],
    ["/api/stats/dashboard", "success"],
    ["/api/stats/history", "success"],
    ["/api/activity", "success"],
    ["/api/ai-content", "success"],
];

async function verifyApi() {
    const server = await new Promise((resolve, reject) => {
        const instance = app.listen(0, (error) => {
            if (error) reject(error);
            else resolve(instance);
        });
        instance.once("error", reject);
    });
    const address = server.address();
    if (!address || typeof address === "string") {
        throw new Error("Server verifikasi tidak mendapatkan port lokal.");
    }
    const { port } = address;
    try {
        const results = [];
        for (const [endpoint, expected] of requiredEndpoints) {
            const response = await fetch(`http://127.0.0.1:${port}${endpoint}`);
            const payload = await response.json();
            const value = endpoint === "/api/health/db" ? payload.database : payload.status;
            if (!response.ok || value !== expected) throw new Error(`${endpoint}: expected ${expected}, received ${value}`);
            results.push(`${endpoint} OK`);
        }
        const email = `verify-${Date.now()}@example.test`;
        const register = await fetch(`http://127.0.0.1:${port}/api/auth/register`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ full_name: "API Verification", email, password: "Verification123!" }) });
        if (!register.ok) throw new Error(`/api/auth/register: HTTP ${register.status}`);
        const login = await fetch(`http://127.0.0.1:${port}/api/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password: "Verification123!" }) });
        const loginPayload = await login.json();
        if (!login.ok || !loginPayload.token) throw new Error(`/api/auth/login: HTTP ${login.status}`);
        await app.locals.db.query("DELETE FROM users WHERE email = $1", [email]);
        results.push("/api/auth/register OK", "/api/auth/login OK");
        console.log(results.join("\n"));
        console.log("API verification berhasil.");
    } finally {
        await new Promise((resolve) => server.close(resolve));
        await app.locals.db.end();
    }
}

verifyApi().catch((error) => {
    console.error(`API verification gagal: ${error.message}`);
    process.exitCode = 1;
});
