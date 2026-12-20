const express = require("express");
const { requireAuth, requireAdmin } = require("./auth");
const router = express.Router();

router.get("/mine", requireAuth, async (req, res) => {
    try {
        const result = await req.app.locals.db.query(
            `SELECT p.id, p.event_id, p.attendance_status, p.registered_at,
                    e.name AS event_name, e.description, e.event_date, e.location, e.capacity, e.status AS event_status
             FROM participants p JOIN events e ON e.id = p.event_id
             WHERE LOWER(p.email) = LOWER($1) ORDER BY p.registered_at DESC`,
            [req.user.email]
        );
        res.json({ status: "success", data: result.rows });
    } catch (error) {
        res.status(500).json({ status: "error", message: "Daftar event Anda gagal diambil." });
    }
});

router.get("/", async (req, res) => {
    try {
        const result = await req.app.locals.db.query(
            `SELECT p.id, p.event_id, p.full_name, p.email, p.attendance_status, p.registered_at, e.name AS event_name
             FROM participants p JOIN events e ON e.id = p.event_id ORDER BY p.registered_at DESC`
        );
        res.json({ status: "success", data: result.rows });
    } catch (error) {
        console.error(`GET /api/participants failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Peserta gagal diambil.", detail: error.code || error.message });
    }
});

router.post("/", requireAuth, requireAdmin, async (req, res) => {
    const { event_id, full_name, email, attendance_status = "registered" } = req.body;
    if (!event_id || !full_name || !email) return res.status(400).json({ status: "error", message: "event_id, full_name, dan email wajib diisi." });
    try {
        const result = await req.app.locals.db.query(
            `INSERT INTO participants (event_id, full_name, email, attendance_status)
             VALUES ($1, $2, $3, $4)
             RETURNING id, event_id, full_name, email, attendance_status, registered_at`,
            [event_id, full_name.trim(), email.trim().toLowerCase(), attendance_status]
        );
        res.status(201).json({ status: "success", data: result.rows[0] });
    } catch (error) {
        const duplicate = error.code === "23505";
        res.status(duplicate ? 409 : 500).json({ status: "error", message: duplicate ? "Peserta sudah terdaftar pada event ini." : "Peserta gagal dibuat.", detail: error.code || error.message });
    }
});

router.put("/:id", requireAuth, requireAdmin, async (req, res) => {
    const { full_name, email, attendance_status } = req.body;
    if (!full_name || !email || !attendance_status) return res.status(400).json({ status: "error", message: "full_name, email, dan attendance_status wajib diisi." });
    try {
        const result = await req.app.locals.db.query(
            "UPDATE participants SET full_name = $1, email = $2, attendance_status = $3 WHERE id = $4 RETURNING id, event_id, full_name, email, attendance_status, registered_at",
            [full_name.trim(), email.trim().toLowerCase(), attendance_status, req.params.id]
        );
        if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Peserta tidak ditemukan." });
        res.json({ status: "success", data: result.rows[0] });
    } catch (error) { res.status(error.code === "23505" ? 409 : 500).json({ status: "error", message: "Peserta gagal diperbarui.", detail: error.code || error.message }); }
});

router.delete("/:id", requireAuth, requireAdmin, async (req, res) => {
    const result = await req.app.locals.db.query("DELETE FROM participants WHERE id = $1 RETURNING id", [req.params.id]);
    if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Peserta tidak ditemukan." });
    res.json({ status: "success", message: "Peserta berhasil dihapus." });
});

module.exports = router;
