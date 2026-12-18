const express = require("express");
const crypto = require("crypto");
const { requireAuth, requireAdmin } = require("./auth");

const router = express.Router();

const hashPassword = (password, salt = crypto.randomBytes(16).toString("hex")) =>
    `${salt}:${crypto.scryptSync(password, salt, 64).toString("hex")}`;

function validateUser(body, { isNew = false } = {}) {
    const errors = [];
    if (!body.full_name || typeof body.full_name !== "string" || body.full_name.trim().length < 3) errors.push("Nama minimal 3 karakter.");
    if (!body.email || typeof body.email !== "string" || !/^\S+@\S+\.\S+$/.test(body.email.trim())) errors.push("Email tidak valid.");
    if (isNew && (!body.password || typeof body.password !== "string" || body.password.length < 8)) errors.push("Password minimal 8 karakter.");
    if (body.password !== undefined && body.password !== "" && (typeof body.password !== "string" || body.password.length < 8)) errors.push("Password minimal 8 karakter.");
    if (body.role && !["admin", "user"].includes(body.role)) errors.push("Role harus admin atau user.");
    return errors;
}

router.use(requireAuth, requireAdmin);

router.get("/", async (req, res) => {
    try {
        const result = await req.app.locals.db.query("SELECT id, full_name, email, role, created_at, updated_at FROM users ORDER BY created_at DESC, id DESC");
        res.json({ status: "success", data: result.rows });
    } catch (error) {
        console.error(`GET /api/users failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Daftar pengguna gagal diambil." });
    }
});

router.post("/", async (req, res) => {
    const errors = validateUser(req.body, { isNew: true });
    if (errors.length) return res.status(400).json({ status: "error", errors });
    const { full_name, email, password, role = "user" } = req.body;
    try {
        const result = await req.app.locals.db.query(
            "INSERT INTO users (full_name, email, password_hash, role) VALUES ($1, $2, $3, $4) RETURNING id, full_name, email, role, created_at, updated_at",
            [full_name.trim(), email.trim().toLowerCase(), hashPassword(password), role]
        );
        res.status(201).json({ status: "success", data: result.rows[0] });
    } catch (error) {
        if (error.code === "23505") return res.status(409).json({ status: "error", message: "Email sudah terdaftar." });
        console.error(`POST /api/users failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Pengguna gagal ditambahkan." });
    }
});

router.put("/:id", async (req, res) => {
    const errors = validateUser(req.body);
    if (errors.length) return res.status(400).json({ status: "error", errors });
    const { full_name, email, password, role = "user" } = req.body;
    if (Number(req.params.id) === req.user.sub && role !== "admin") return res.status(400).json({ status: "error", message: "Role akun Anda sendiri tidak dapat diubah." });
    try {
        const fields = [full_name.trim(), email.trim().toLowerCase(), role, req.params.id];
        const passwordClause = password ? ", password_hash = $5" : "";
        if (password) fields.splice(3, 0, hashPassword(password));
        const idPosition = password ? 5 : 4;
        const result = await req.app.locals.db.query(
            `UPDATE users SET full_name = $1, email = $2, role = $3${passwordClause}, updated_at = NOW() WHERE id = $${idPosition} RETURNING id, full_name, email, role, created_at, updated_at`,
            fields
        );
        if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Pengguna tidak ditemukan." });
        res.json({ status: "success", data: result.rows[0] });
    } catch (error) {
        if (error.code === "23505") return res.status(409).json({ status: "error", message: "Email sudah terdaftar." });
        res.status(500).json({ status: "error", message: "Pengguna gagal diperbarui." });
    }
});

router.delete("/:id", async (req, res) => {
    if (Number(req.params.id) === req.user.sub) return res.status(400).json({ status: "error", message: "Akun yang sedang digunakan tidak dapat dihapus." });
    try {
        const result = await req.app.locals.db.query("DELETE FROM users WHERE id = $1 RETURNING id", [req.params.id]);
        if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Pengguna tidak ditemukan." });
        res.json({ status: "success", message: "Pengguna berhasil dihapus." });
    } catch (error) {
        res.status(500).json({ status: "error", message: "Pengguna gagal dihapus." });
    }
});

module.exports = router;
