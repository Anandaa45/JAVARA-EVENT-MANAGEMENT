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

module.exports = router;
