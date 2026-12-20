const express = require("express");
const { requireAuth, requireAdmin } = require("./auth");

const router = express.Router();

function getPool(req) {
    return req.app.locals.db;
}

function validateEvent(body) {
    const errors = [];
    if (!body.name || typeof body.name !== "string" || body.name.trim().length < 3) {
        errors.push("name wajib diisi minimal 3 karakter");
    }
    if (!body.event_date || Number.isNaN(Date.parse(body.event_date))) {
        errors.push("event_date wajib menggunakan tanggal yang valid");
    }
    if (body.capacity !== undefined && (!Number.isInteger(Number(body.capacity)) || Number(body.capacity) < 0)) {
        errors.push("capacity harus berupa angka 0 atau lebih");
    }
    return errors;
}

router.get("/", async (req, res) => {
    try {
        const page = Math.max(Number.parseInt(req.query.page, 10) || 1, 1);
        const limit = Math.min(Math.max(Number.parseInt(req.query.limit, 10) || 20, 1), 100);
        const offset = (page - 1) * limit;
        const values = [];
        const filters = [];
        if (req.query.status) { values.push(req.query.status); filters.push(`status = $${values.length}`); }
        if (req.query.search) { values.push(`%${req.query.search}%`); filters.push(`(name ILIKE $${values.length} OR location ILIKE $${values.length})`); }
        const where = filters.length ? `WHERE ${filters.join(" AND ")}` : "";
        const count = await getPool(req).query(`SELECT COUNT(*)::int AS total FROM events ${where}`, values);
        values.push(limit, offset);
        const result = await getPool(req).query(
            `SELECT e.id, e.name, e.description, e.event_date, e.location, e.capacity, e.status, e.created_at, e.updated_at,
                    (SELECT COUNT(*)::int FROM participants p WHERE p.event_id = e.id) AS participant_count
             FROM events e ${where} ORDER BY e.event_date ASC, e.id ASC LIMIT $${values.length - 1} OFFSET $${values.length}`,
            values
        );
        res.json({ status: "success", data: result.rows, pagination: { page, limit, total: count.rows[0].total, total_pages: Math.ceil(count.rows[0].total / limit) } });
    } catch (error) {
        console.error(`GET /api/events failed: ${error.code || error.message}`);
        res.status(500).json({
            status: "error",
            message: "Event gagal diambil.",
            detail: error.code || error.message,
        });
    }
});

router.post("/:id/register", requireAuth, async (req, res) => {
    if (req.user.role !== "user") return res.status(403).json({ status: "error", message: "Pendaftaran event hanya tersedia untuk client." });
    const eventId = Number(req.params.id);
    if (!Number.isSafeInteger(eventId) || eventId < 1) return res.status(400).json({ status: "error", message: "ID event tidak valid." });
    const db = getPool(req);
    let client;
    try {
        client = await db.connect();
        await client.query("BEGIN");
        const eventResult = await client.query(
            "SELECT id, capacity, status, event_date FROM events WHERE id = $1 FOR UPDATE",
            [eventId]
        );
        const event = eventResult.rows[0];
        if (!event) {
            await client.query("ROLLBACK");
            return res.status(404).json({ status: "error", message: "Event tidak ditemukan." });
        }
        if (event.status !== "published" || new Date(event.event_date) <= new Date()) {
            await client.query("ROLLBACK");
            return res.status(409).json({ status: "error", message: "Pendaftaran event ini tidak sedang dibuka." });
        }
        const countResult = await client.query("SELECT COUNT(*)::int AS total FROM participants WHERE event_id = $1", [event.id]);
        if (event.capacity > 0 && countResult.rows[0].total >= event.capacity) {
            await client.query("ROLLBACK");
            return res.status(409).json({ status: "error", message: "Kuota event sudah penuh." });
        }
        const result = await client.query(
            `INSERT INTO participants (event_id, full_name, email, attendance_status)
             VALUES ($1, $2, $3, 'registered')
             RETURNING id, event_id, full_name, email, attendance_status, registered_at`,
            [event.id, req.user.full_name, req.user.email.trim().toLowerCase()]
        );
        await client.query("COMMIT");
        res.status(201).json({ status: "success", data: result.rows[0] });
    } catch (error) {
        if (client) await client.query("ROLLBACK").catch(() => {});
        const duplicate = error.code === "23505";
        res.status(duplicate ? 409 : 500).json({ status: "error", message: duplicate ? "Anda sudah terdaftar pada event ini." : "Pendaftaran event gagal." });
    } finally {
        client?.release();
    }
});

router.get("/:id", async (req, res) => {
    try {
        const result = await getPool(req).query(
            `SELECT e.id, e.name, e.description, e.event_date, e.location, e.capacity, e.status, e.created_at, e.updated_at,
                    COUNT(p.id)::int AS participant_count
             FROM events e LEFT JOIN participants p ON p.event_id = e.id
             WHERE e.id = $1 GROUP BY e.id`,
            [req.params.id]
        );
        if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Event tidak ditemukan." });
        res.json({ status: "success", data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ status: "error", message: "Detail event gagal diambil." });
    }
});

router.post("/", requireAuth, requireAdmin, async (req, res) => {
    const errors = validateEvent(req.body);
    if (errors.length) return res.status(400).json({ status: "error", errors });

    const { name, description = null, event_date, location = null, capacity = 0, status = "published" } = req.body;
    try {
        const result = await getPool(req).query(
            `INSERT INTO events (name, description, event_date, location, capacity, status)
             VALUES ($1, $2, $3, $4, $5, $6)
             RETURNING id, name, description, event_date, location, capacity, status, created_at, updated_at`,
            [name.trim(), description, event_date, location, Number(capacity), status]
        );
        res.status(201).json({ status: "success", data: result.rows[0] });
    } catch (error) {
        console.error(`POST /api/events failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Event gagal dibuat." });
    }
});

router.put("/:id", requireAuth, requireAdmin, async (req, res) => {
    const errors = validateEvent(req.body);
    if (errors.length) return res.status(400).json({ status: "error", errors });

    const { name, description = null, event_date, location = null, capacity = 0, status = "draft" } = req.body;
    try {
        const result = await getPool(req).query(
            `UPDATE events SET name = $1, description = $2, event_date = $3, location = $4,
             capacity = $5, status = $6, updated_at = NOW() WHERE id = $7
             RETURNING id, name, description, event_date, location, capacity, status, created_at, updated_at`,
            [name.trim(), description, event_date, location, Number(capacity), status, req.params.id]
        );
        if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Event tidak ditemukan." });
        res.json({ status: "success", data: result.rows[0] });
    } catch (error) {
        res.status(500).json({ status: "error", message: "Event gagal diperbarui." });
    }
});

router.delete("/:id", requireAuth, requireAdmin, async (req, res) => {
    try {
        const result = await getPool(req).query("DELETE FROM events WHERE id = $1 RETURNING id", [req.params.id]);
        if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Event tidak ditemukan." });
        res.json({ status: "success", message: "Event berhasil dihapus." });
    } catch (error) {
        res.status(500).json({ status: "error", message: "Event gagal dihapus." });
    }
});

module.exports = router;
