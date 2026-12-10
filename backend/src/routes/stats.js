const express = require("express");
const router = express.Router();

router.get("/dashboard", async (req, res) => {
    try {
        const db = req.app.locals.db;
        const [events, participants, upcoming, attendance] = await Promise.all([
            db.query("SELECT COUNT(*)::int AS total FROM events"),
            db.query("SELECT COUNT(*)::int AS total FROM participants"),
            db.query("SELECT COUNT(*)::int AS total FROM events WHERE event_date >= NOW() AND status <> 'completed'"),
            db.query("SELECT COALESCE(ROUND(100.0 * COUNT(*) FILTER (WHERE attendance_status = 'attended') / NULLIF(COUNT(*), 0), 1), 0)::float AS rate FROM participants"),
        ]);
        res.json({ status: "success", data: { total_events: events.rows[0].total, total_participants: participants.rows[0].total, upcoming_events: upcoming.rows[0].total, attendance_rate: attendance.rows[0].rate } });
    } catch (error) {
        console.error(`GET /api/stats/dashboard failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Statistik dashboard gagal diambil.", detail: error.code || error.message });
    }
});

router.get("/history", async (req, res) => {
    try {
        const result = await req.app.locals.db.query(`
            SELECT TO_CHAR(months.month, 'Mon') AS month,
                   COUNT(DISTINCT e.id)::int AS events,
                   COUNT(p.id)::int AS participants
            FROM generate_series(DATE_TRUNC('month', NOW()) - INTERVAL '5 months', DATE_TRUNC('month', NOW()), INTERVAL '1 month') months(month)
            LEFT JOIN events e ON DATE_TRUNC('month', e.created_at) = months.month
            LEFT JOIN participants p ON p.event_id = e.id
            GROUP BY months.month ORDER BY months.month
        `);
        res.json({ status: "success", data: result.rows });
    } catch (error) { res.status(500).json({ status: "error", message: "Riwayat statistik gagal diambil.", detail: error.code || error.message }); }
});

module.exports = router;
