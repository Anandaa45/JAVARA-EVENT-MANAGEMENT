const express = require("express");
const crypto = require("crypto");
const router = express.Router();
const secret = process.env.AUTH_SECRET || "javara-development-secret";

function hashPassword(password, salt = crypto.randomBytes(16).toString("hex")) { return `${salt}:${crypto.scryptSync(password, salt, 64).toString("hex")}`; }
function validPassword(password, stored) { const [salt, hash] = stored.split(":"); const candidate = crypto.scryptSync(password, salt, 64).toString("hex"); return crypto.timingSafeEqual(Buffer.from(candidate, "hex"), Buffer.from(hash, "hex")); }
function createToken(user) { const payload = Buffer.from(JSON.stringify({ sub: user.id, email: user.email, role: user.role, exp: Date.now() + 8 * 60 * 60 * 1000 })).toString("base64url"); const signature = crypto.createHmac("sha256", secret).update(payload).digest("base64url"); return `${payload}.${signature}`; }
function verifyToken(token) { const [payload, signature] = (token || "").split("."); if (!payload || !signature) return null; const expected = crypto.createHmac("sha256", secret).update(payload).digest("base64url"); if (signature !== expected) return null; const data = JSON.parse(Buffer.from(payload, "base64url").toString()); return data.exp > Date.now() ? data : null; }
async function requireAuth(req, res, next) {
    const tokenUser = verifyToken(req.headers.authorization?.replace("Bearer ", ""));
    if (!tokenUser) return res.status(401).json({ status: "error", message: "Token tidak valid atau sudah kedaluwarsa." });
    try {
        const result = await req.app.locals.db.query("SELECT id, full_name, email, role FROM users WHERE id = $1", [tokenUser.sub]);
        if (!result.rows[0]) return res.status(401).json({ status: "error", message: "Akun sudah tidak tersedia." });
        req.user = { ...tokenUser, ...result.rows[0], sub: result.rows[0].id };
        next();
    } catch (error) {
        res.status(503).json({ status: "error", message: "Verifikasi akun gagal dilakukan." });
    }
}
function requireAdmin(req, res, next) { if (req.user.role !== "admin") return res.status(403).json({ status: "error", message: "Akses ini khusus administrator." }); next(); }

router.post("/register", async (req, res) => {
    const { full_name, email, password } = req.body;
    if (!full_name || !email || !password || password.length < 8) return res.status(400).json({ status: "error", message: "Nama, email, dan password minimal 8 karakter wajib diisi." });
    try {
        const result = await req.app.locals.db.query("INSERT INTO users (full_name, email, password_hash, role) VALUES ($1, $2, $3, 'user') RETURNING id, full_name, email, role", [full_name.trim(), email.trim().toLowerCase(), hashPassword(password)]);
        res.status(201).json({ status: "success", data: result.rows[0] });
    } catch (error) {
        console.error(`Registrasi gagal: ${error.code || error.message}`);
        const duplicate = error.code === "23505";
        res.status(duplicate ? 409 : 503).json({
            status: "error",
            message: duplicate ? "Email sudah terdaftar." : "Database belum dapat diakses. Jalankan PostgreSQL lalu coba lagi.",
        });
    }
});

router.post("/login", async (req, res) => {
    const { email, password } = req.body;
    if (!email || !password) return res.status(400).json({ status: "error", message: "Email dan password wajib diisi." });
    try {
        const result = await req.app.locals.db.query("SELECT id, full_name, email, role, password_hash FROM users WHERE email = $1", [email.trim().toLowerCase()]);
        const user = result.rows[0];
        if (!user || !validPassword(password, user.password_hash)) return res.status(401).json({ status: "error", message: "Email atau password salah." });
        delete user.password_hash;
        res.json({ status: "success", token: createToken(user), data: user });
    } catch (error) {
        console.error(`Login gagal: ${error.code || error.message}`);
        res.status(503).json({ status: "error", message: "Database belum dapat diakses. Jalankan PostgreSQL lalu coba lagi." });
    }
});

router.get("/me", requireAuth, async (req, res) => { const result = await req.app.locals.db.query("SELECT id, full_name, email, role, created_at FROM users WHERE id = $1", [req.user.sub]); if (!result.rows[0]) return res.status(404).json({ status: "error", message: "User tidak ditemukan." }); res.json({ status: "success", data: result.rows[0] }); });
router.post("/logout", requireAuth, (req, res) => res.json({ status: "success", message: "Logout berhasil. Hapus token di client." }));

module.exports = { router, requireAuth, requireAdmin };
